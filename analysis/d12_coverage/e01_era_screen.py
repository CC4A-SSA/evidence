"""All-ERA step 1: screen ERA 2026.1 paired comparisons for the 12 CC4A practices in SSA.

Writes, to config_era_all.OUT:
- screen.csv: one row per ERA row x CC4A practice screened (SSA, yield outcome), with the
  reason it is or is not used;
- comparisons.csv: usable rows, averaged to comparison group x season (yields, lnRR, reps);
- site_seasons.csv: unique point x crop x window, in the D12 format (s03 reads the same keys).

Run (any Python with pandas and pyarrow; data are Pete's own ERA release, read-only):
    python e01_era_screen.py
"""

import hashlib

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

import config as C
import config_era_all as E


def load(path, sha, shape):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest == sha, f"{path.name}: sha256 {digest} is not the pinned {sha}"
    t = pq.read_table(path)
    assert (t.num_rows, t.num_columns) == shape, (t.num_rows, t.num_columns)
    cols = {}
    for n in t.column_names:
        c = t[n]
        if pa.types.is_string(c.type) or pa.types.is_large_string(c.type):
            # A few free-text cells are not valid UTF-8; decode them leniently.
            cols[n] = [None if x is None else x.decode("utf-8", "replace") for x in c.cast(pa.binary()).to_pylist()]
        else:
            cols[n] = c.to_pandas()
    return pd.DataFrame(cols)


def practices(plist):
    codes = set(str(plist or "").split("-"))
    hit = [p for p, cs in E.PRACTICE_CODES.items() if codes & cs]
    # Mulch or green manure together with no-till/min-till is C2.2 (the CA bundle), not C2.1.
    if "C2.2" in hit and "C2.1" in hit:
        hit.remove("C2.1")
    return hit, codes


def mid(a, b):
    a, b = pd.to_datetime(a), pd.to_datetime(b)
    return a + (b - a) / 2 if pd.notna(a) and pd.notna(b) else (a if pd.notna(a) else b)


def d12_exclusions():
    lte = pd.read_csv(C.ERA_PKG, usecols=["Code", "Site.ID"])
    return {(a, b) for a, b in zip(lte["Code"], lte["Site.ID"])}


def screen(d, dataset):
    rows = []
    for i, r in enumerate(d.itertuples(index=False)):
        hit, codes = practices(getattr(r, "plist"))
        for p in hit:
            rows.append((i, p, sorted(codes - E.PRACTICE_CODES[p])))
    s = pd.DataFrame(rows, columns=["row", "practice_id", "other_codes"])
    s = s.join(d.reset_index(drop=True), on="row")
    s["dataset"] = dataset
    s["bundle"] = s["other_codes"].map(lambda v: "-".join(v))
    return s


def main():
    ag = load(E.ERA_AG, E.ERA_AG_SHA, E.ERA_AG_SHAPE)
    ls = load(E.ERA_LS, E.ERA_LS_SHA, E.ERA_LS_SHAPE)
    ag = ag[ag["ISO.3166.1.alpha.3"].isin(E.SSA) & ag["Out.SubInd"].eq("Crop Yield")]
    ls = ls[ls["ISO.3166.1.alpha.3"].isin(E.SSA) & ls["Out.Pillar"].eq("Productivity")]
    s = pd.concat([screen(ag, "era_compiled"), screen(ls, "era_compiled_ls")], ignore_index=True)
    s["commodity"] = s["Product"].map(E.CROP).fillna(s["Product"].str.lower().str.replace(" ", "_"))

    # Season dates.
    s["plant"] = [mid(a, b) for a, b in zip(s["Plant.Start"], s["Plant.End"])]
    s["harvest"] = [mid(a, b) for a, b in zip(s["Harvest.Start"], s["Harvest.End"])]
    s["cycle_days"] = (s["harvest"] - s["plant"]).dt.days
    ok_cycle = s["cycle_days"].between(E.MIN_CYCLE, E.MAX_CYCLE)
    med = s[ok_cycle & s["dataset"].eq("era_compiled")].groupby("commodity")["cycle_days"].agg(["median", "size"])
    med = med[med["size"] >= 10]["median"].round().astype(int).to_dict()
    s["window_start"] = s["plant"].dt.normalize()
    s["window_end"] = np.where(ok_cycle, s["harvest"],
                               s["plant"] + pd.to_timedelta(s["commodity"].map(med).fillna(E.DEFAULT_CYCLE), unit="D"))
    s["window_end"] = pd.to_datetime(s["window_end"]).dt.normalize()
    s["window_basis"] = np.where(ok_cycle, "planting_to_harvest", "planting_plus_median_cycle")

    # Reasons, in order; the first that applies is recorded.
    thr = set(pd.read_csv(C.REPO / "data" / "crop_thresholds_inputs.csv")["commodity"])
    excl = d12_exclusions()
    s["reason"] = ""
    conds = [
        ("livestock: no field season dates", s["dataset"].eq("era_compiled_ls") & s["plant"].isna()),
        ("livestock: pen or feeding trial, no field climate exposure", s["dataset"].eq("era_compiled_ls")),
        ("commodity has no Stream B thresholds", ~s["commodity"].isin(thr)),
        ("no coordinates", s["Latitude"].isna() | s["Longitude"].isna()),
        ("no planting date", s["plant"].isna()),
        ("no yield pair (MeanT/MeanC)", s["MeanT"].isna() | s["MeanC"].isna() | (s["MeanT"] <= 0) | (s["MeanC"] <= 0)),
        ("already in D12 (ERA LTE package)", pd.Series([(a, b) in excl for a, b in zip(s["Code"], s["Site.ID"])],
                                                       index=s.index)),
    ]
    for why, m in conds:
        s.loc[m & s["reason"].eq(""), "reason"] = why
    s["usable"] = s["reason"].eq("")
    s["pre1981"] = s["window_start"] < pd.Timestamp("1981-01-01")
    s["irrigated_no_drought"] = s["Irrigation.T"].astype(bool) & s["Irrigation.C"].astype(bool)
    keep = ["dataset", "Index", "Code", "Country", "Site.ID", "Latitude", "Longitude", "practice_id", "bundle",
            "PrName", "Product", "commodity", "M.Year", "plant", "harvest", "window_start", "window_end",
            "window_basis", "Rep", "MeanT", "MeanC", "yi", "T.Descrip", "C.Descrip", "plist", "base.list",
            "pre1981", "irrigated_no_drought", "reason", "usable"]
    E.OUT.mkdir(parents=True, exist_ok=True)
    s[keep].to_csv(E.OUT / "screen.csv", index=False)

    # Comparison group x season (several rows per group-season: sub-plots, EU, outcomes).
    u = s[s["usable"]].copy()
    u["lat"], u["lon"] = u["Latitude"].round(4), u["Longitude"].round(4)
    u["group_id"] = (u["Code"] + "|" + u["Site.ID"].astype(str) + "|" + u["commodity"] + "|" + u["practice_id"]
                     + "|" + u["T.Descrip"].astype(str) + "|" + u["C.Descrip"].astype(str))
    u["group_id"] = "ERA-" + u["group_id"].map(lambda v: hashlib.sha1(v.encode()).hexdigest()[:10])
    u["season"] = u["M.Year"].astype(str)
    g = u.groupby(["group_id", "season"]).agg(
        Code=("Code", "first"), Country=("Country", "first"), site=("Site.ID", "first"), lat=("lat", "first"),
        lon=("lon", "first"), practice_id=("practice_id", "first"), bundle=("bundle", "first"),
        commodity=("commodity", "first"), window_start=("window_start", "min"), window_end=("window_end", "max"),
        window_basis=("window_basis", "first"), treatment_yield=("MeanT", "mean"), control_yield=("MeanC", "mean"),
        reps=("Rep", "median"), n_rows=("Index", "size"), pre1981=("pre1981", "any"),
        irrigated_no_drought=("irrigated_no_drought", "all"), T_descrip=("T.Descrip", "first"),
        C_descrip=("C.Descrip", "first")).reset_index()
    g["lnRR"] = np.log(g["treatment_yield"] / g["control_yield"])
    g["crop"] = g["commodity"]
    g["region"] = "SSA"
    g["season_key"] = (g["lat"].map("{:.4f}".format) + "_" + g["lon"].map("{:.4f}".format) + "|" + g["crop"]
                       + "|" + g["window_start"].dt.date.astype(str) + "|" + g["window_end"].dt.date.astype(str))
    n = g.groupby("group_id")["season"].nunique()
    g["n_seasons_group"] = g["group_id"].map(n)
    g["route"] = np.where(g["n_seasons_group"] >= E.MULTI_MIN_SEASONS, "multi_season", "single_season")
    g.to_csv(E.OUT / "comparisons.csv", index=False)

    ss = g.groupby("season_key").agg(lat=("lat", "first"), lon=("lon", "first"), crop=("crop", "first"),
                                     region=("region", "first"), window_start=("window_start", "first"),
                                     window_end=("window_end", "first"),
                                     irrigated_no_drought=("irrigated_no_drought", "all")).reset_index()
    ss.to_csv(E.OUT / "site_seasons.csv", index=False)

    print("screened practice-rows:", len(s), "| usable:", int(s["usable"].sum()))
    print(s.groupby(["practice_id", "reason"]).size().unstack(fill_value=0).to_string())
    print("median cycle days:", med)
    print("group-seasons:", len(g), "| groups:", g["group_id"].nunique(),
          "| multi-season groups:", g.loc[g["route"].eq("multi_season"), "group_id"].nunique())
    print("points:", ss[["lat", "lon"]].drop_duplicates().shape[0], "| site-seasons:", len(ss),
          "| pre-1981 site-seasons:", int((ss["window_start"] < "1981-01-01").sum()))


if __name__ == "__main__":
    main()
