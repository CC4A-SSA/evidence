"""All-ERA step 1: screen ERA 2026.1 paired comparisons for the 12 CC4A practices in SSA, with season dates.

Season dates follow decision 0011 (all Pending expert review):
- planting and harvest ranges exactly as ERA records them (Plant.Start..Plant.End, Harvest.Start..End);
  a missing end is set to the start, as ERA does;
- planting missing in 2026.1: ERA issue #94 corrected date where one exists (flag recovered_94), else
  ERA's est_pday nearby median (same crop, M.Year and season; coordinates rounded 5 -> 1 decimals);
- harvest kept only if the season length is plausible (ERA checks: > 50 days and within 60 % of the crop
  norm); otherwise the window end is planting + the crop's 25th/50th/75th percentile season length;
- multi-year averages, year conflicts and pre-1981 windows get no tier.

Rainfall onset narrowing and the 3 x 3 window grid need CHIRPS, so they run in e03.

Writes, to config_era_all.OUT:
- screen.csv: one row per ERA row x CC4A practice screened (SSA, yield outcome), with the reason it is or
  is not used and the date flags;
- comparisons.csv: usable rows averaged to comparison group x season;
- site_seasons.csv: unique point x crop x date ranges, with the fetch range e02 needs;
- cycle_norms.csv: crop season-length norms (ERA rule).

Run:  python -I e01_era_screen.py
"""

import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).parent))
import config as C  # noqa: E402
import config_era_all as E  # noqa: E402

DATES = ["Plant.Start", "Plant.End", "Harvest.Start", "Harvest.End"]


def load(path, sha, shape, md5=None):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == sha, f"{path.name}: sha256 is not the pinned {sha}"
    if md5:
        assert hashlib.md5(raw).hexdigest() == md5, f"{path.name}: md5 is not the release manifest's {md5}"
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
    d = pd.DataFrame(cols)
    for c in DATES:
        if c in d:
            d[c] = pd.to_datetime(d[c], errors="coerce")  # year-9999 sentinels (ERA hold NN0549) -> NaT
    return d


def practices(plist):
    codes = set(str(plist or "").split("-"))
    hit = [p for p, cs in E.PRACTICE_CODES.items() if codes & cs]
    # A comparison that hits both C2.1 and C2.2 counts under C2.2 only: green manure with no-till/min-till
    # (the CA bundle), and since decision 0020 green manure with mulch and no tillage arm (Pete, 18 Dec 2026,
    # "C2.2 only, flagged (Recommended)"). The green-manure code stays in `bundle`; Pending expert review.
    if "C2.2" in hit and "C2.1" in hit:
        hit.remove("C2.1")
    return hit, codes


def mid(a, b):
    return a + (b - a) / 2


def d12_exclusions():
    lte = pd.read_csv(C.ERA_PKG, usecols=["Code", "Site.ID"])
    return {(a, b) for a, b in zip(lte["Code"], lte["Site.ID"])}


def sub_practice(codes):
    """C2.1 sub-practice from the row's green-manure codes (decision 0020, config_era_all.C21_SUB_PRACTICE):
    C2.1a, C2.1b, "both" when a comparison carries codes of each, or "unclear" for a C2.1 code outside
    C21_SUB_PRACTICE (the register's levels; A1, 19 Dec 2026). Pending expert review."""
    subs = {E.C21_SUB_PRACTICE.get(c, "unclear") for c in codes & E.PRACTICE_CODES["C2.1"]}
    if "unclear" in subs:
        return "unclear"
    return "both" if len(subs) > 1 else subs.pop()


def screen(d, dataset):
    rows = []
    for i, r in enumerate(d.itertuples(index=False)):
        hit, codes = practices(getattr(r, "plist"))
        for p in hit:
            # gm_bundle: a C2.2 row whose contrast also carries green manure (b11*, b12*), counted under C2.2
            # only (decision 0020 point 5; Pete, 18 Dec 2026, "C2.2 only, flagged (Recommended)").
            rows.append((i, p, sorted(codes - E.PRACTICE_CODES[p]),
                         sub_practice(codes) if p == "C2.1" else "",
                         p == "C2.2" and bool(codes & E.PRACTICE_CODES["C2.1"])))
    s = pd.DataFrame(rows, columns=["row", "practice_id", "other_codes", "sub_practice", "gm_bundle"])
    s = s.join(d.reset_index(drop=True), on="row")
    s["dataset"] = dataset
    s["bundle"] = s["other_codes"].map(lambda v: "-".join(v))
    return s


# --- dates ---------------------------------------------------------------------------------------

def add_issue94(s):
    """Fill missing 2026.1 dates from ERA's issue #94 corrected source (decision 0011, point 2)."""
    i94 = pd.read_csv(E.ISSUE94_DATES, dtype={"M.Year": str},
                      parse_dates=["plant_start", "plant_end", "harvest_start", "harvest_end"])
    key = ["Code", "Site.ID", "M.Year", "Product"]
    m = s[key].astype(str).merge(i94.astype({k: str for k in key}), on=key, how="left")
    m.index = s.index
    s["recovered_94"] = False
    hold = s["Code"].isin(E.ISSUE94_HOLD_CODES)
    fp = s["Plant.Start"].isna() & m["plant_start"].notna() & ~hold
    s.loc[fp, "Plant.Start"], s.loc[fp, "Plant.End"] = m.loc[fp, "plant_start"], m.loc[fp, "plant_end"]
    fh = s["Harvest.Start"].isna() & m["harvest_start"].notna() & ~hold
    s.loc[fh, "Harvest.Start"], s.loc[fh, "Harvest.End"] = m.loc[fh, "harvest_start"], m.loc[fh, "harvest_end"]
    s["recovered_94"] = fp | fh
    s["recovered_94_plant"] = fp
    return s


def est_pday(s, ref):
    """ERA est_pday, first step only (decision 0011, point 6): median planting range of records with the
    same crop (then crop subtype), M.Year.Start/End and season, coordinates rounded 5 -> 1 decimals.
    Irrigated-both trials are skipped (rice excepted), and locations mixing seasons 1/2 with blank
    seasons are skipped, as in ERA."""
    s["plant_estimated"] = False
    ok = ref["Plant.Start"].notna() & ~(ref["Irrigation.C"] & ref["Irrigation.T"] & ref["Product"].ne("Rice"))
    ref = ref[ok & ref["Latitude"].notna()].copy()
    ref["Plant.End"] = ref["Plant.End"].fillna(ref["Plant.Start"])
    need = s["Plant.Start"].isna() & ~s["Code"].isin(E.ISSUE94_HOLD_CODES) & s["Latitude"].notna()
    tkey = ["M.Year.Start", "M.Year.End", "Season.Start", "Season.End"]
    for level in ("Product.Simple", "Product.Subtype"):
        for dec in range(5, 0, -1):
            r = ref.assign(la=ref["Latitude"].round(dec), lo=ref["Longitude"].round(dec))
            mixed = r.groupby(["la", "lo"])["Season.Start"].agg(lambda v: v.isna().any() and v.notna().any())
            r = r[~r.set_index(["la", "lo"]).index.map(mixed).astype(bool)]
            k = ["la", "lo", level] + tkey
            med = r.groupby(k, dropna=False).agg(ps=("Plant.Start", "median"), pe=("Plant.End", "median"))
            med.index = med.index.map(lambda t: "|".join(map(str, t)))
            todo = need & s["Plant.Start"].isna()
            if not todo.any():
                return s
            q = s.loc[todo].assign(la=s["Latitude"].round(dec), lo=s["Longitude"].round(dec))
            code = q[k].astype(str).agg("|".join, axis=1)
            hit = code.map(med["ps"])
            got = hit.notna()
            idx = q.index[got]
            s.loc[idx, "Plant.Start"] = hit[got].dt.normalize()
            s.loc[idx, "Plant.End"] = code[got].map(med["pe"]).dt.normalize()
            s.loc[idx, "plant_estimated"] = True
            s.loc[idx, "plant_estimate_level"] = f"{dec}-{'P' if level == 'Product.Simple' else 'P.Sub'}"
    return s


def cycle_norms(ref):
    """ERA's season-length norms: rows with both ranges <= 7 days and seasons >= 30 days; median and
    quartiles per crop, >= 5 rows (decision 0011, point 7). From SSA ERA yield rows, any practice."""
    r = ref[ref["Plant.Start"].notna() & ref["Harvest.Start"].notna()].copy()
    r["commodity"] = r["Product"].map(E.CROP)
    pe, he = r["Plant.End"].fillna(r["Plant.Start"]), r["Harvest.End"].fillna(r["Harvest.Start"])
    r = r[((pe - r["Plant.Start"]).dt.days <= E.PRECISE_DAYS) & ((he - r["Harvest.Start"]).dt.days <= E.PRECISE_DAYS)]
    r["cycle"] = (mid(r["Harvest.Start"], he[r.index]) - mid(r["Plant.Start"], pe[r.index])).dt.days.round()
    r = r[r["cycle"] >= E.CYCLE_DERIVE_MIN].drop_duplicates(
        ["Code", "Site.ID", "M.Year", "commodity", "Plant.Start", "Harvest.Start", "cycle"])
    n = r.groupby("commodity")["cycle"].describe(percentiles=[.25, .5, .75])
    n = n[n["count"] >= E.CYCLE_MIN_ROWS][["count", "25%", "50%", "75%"]].round()
    n.columns = ["n_rows", "c25", "c50", "c75"]
    return n.astype(int)


def season_dates(s, norms):
    s = s.copy()
    s["Plant.End"] = s["Plant.End"].fillna(s["Plant.Start"])
    s["Harvest.End"] = s["Harvest.End"].fillna(s["Harvest.Start"])
    ps, pe, hs, he = (s[c] for c in DATES)
    w = (pe - ps).dt.days
    s["plant_range_days"] = w
    s["plant_month_only"] = ((ps.dt.day == 1) & (pe == pe + pd.offsets.MonthEnd(0))
                             & (ps.dt.month == pe.dt.month) & (ps.dt.year == pe.dt.year))
    s["plant_multi_month"] = (ps.dt.day == 1) & (pe == pe + pd.offsets.MonthEnd(0)) & ~s["plant_month_only"] & (w > 0)
    s["plant_range_wide"] = w > E.WIDE_DAYS
    cyc = (mid(hs, he) - mid(ps, pe)).dt.days
    s["cycle_reported_days"] = cyc
    med = s["commodity"].map(norms["c50"])
    s["cycle_implausible"] = hs.notna() & ((cyc <= E.CYCLE_SHORT) | (med.notna() & ((cyc - med).abs() / med > E.CYCLE_REL_DIFF)))
    s["harvest_basis"] = np.where(hs.notna() & ~s["cycle_implausible"], "reported", "imputed")
    s["harvest_imputed"] = s["harvest_basis"].eq("imputed")
    s["cycle_default"] = s["harvest_imputed"] & med.isna()
    for q, d in (("c25", -20), ("c50", 0), ("c75", 20)):
        s[q] = s["commodity"].map(norms[q]).fillna(E.DEFAULT_CYCLE + d)
    mys = pd.to_numeric(s["M.Year.Start"], errors="coerce")
    s["date_year_conflict"] = ((ps.dt.year - mys).abs() >= E.YEAR_CONFLICT) | (hs.notna() & (cyc < 0))
    mye = pd.to_numeric(s["M.Year.End"], errors="coerce")
    my = s["M.Year"].astype(str)
    s["multi_year_average"] = (mye > mys) | my.str.contains(r"\.\.", regex=True) | (my.str.len() > 6)
    s["myear_after_planting"] = ps.notna() & (ps.dt.year - mys == 1)
    s["plant_lo"], s["plant_hi"] = ps, pe
    s["h_lo"] = hs.where(s["harvest_basis"].eq("reported"))
    s["h_hi"] = he.where(s["harvest_basis"].eq("reported"))
    s["pre1981"] = ps < pd.Timestamp(E.PRE_CHIRPS)
    s["date_source"] = np.select([s["recovered_94_plant"], s["plant_estimated"], ps.notna()],
                                 ["era_issue94", "est_pday", "era_2026.1"], "none")
    return s


def main():
    ag = load(E.ERA_AG, E.ERA_AG_SHA, E.ERA_AG_SHAPE, E.ERA_AG_MD5)
    ls = load(E.ERA_LS, E.ERA_LS_SHA, E.ERA_LS_SHAPE)
    ref_all = ag.copy()  # est_pday reference: every ERA row with a planting date (as ERA does)
    ag = ag[ag["ISO.3166.1.alpha.3"].isin(E.SSA) & ag["Out.SubInd"].eq("Crop Yield")]
    ls = ls[ls["ISO.3166.1.alpha.3"].isin(E.SSA) & ls["Out.Pillar"].eq("Productivity")]
    norms = cycle_norms(ag)
    s = pd.concat([screen(ag, "era_compiled"), screen(ls, "era_compiled_ls")], ignore_index=True)
    s["commodity"] = s["Product"].map(E.CROP).fillna(s["Product"].str.lower().str.replace(" ", "_"))
    for c in DATES:
        s[c] = pd.to_datetime(s[c])
    s["plant_reported_2026_1"] = s["Plant.Start"].notna()
    s = add_issue94(s)
    s["plant_estimate_level"] = ""
    s["plant_estimated"] = False
    is_ag = s["dataset"].eq("era_compiled")
    sub = est_pday(s.loc[is_ag].copy(), ref_all)
    for c in ["Plant.Start", "Plant.End", "plant_estimated", "plant_estimate_level"]:
        s.loc[is_ag, c] = sub[c]
    s["plant_estimated"] = s["plant_estimated"].astype(bool)
    s = season_dates(s, norms)

    # Reasons, in order; the first that applies is recorded.
    thr = set(pd.read_csv(C.REPO / "data" / "crop_thresholds_inputs.csv")["commodity"])
    excl = d12_exclusions()
    s["reason"] = ""
    conds = [
        ("livestock: no field season dates", s["dataset"].eq("era_compiled_ls") & s["Plant.Start"].isna()),
        ("livestock: pen or feeding trial, no field climate exposure", s["dataset"].eq("era_compiled_ls")),
        ("commodity has no Stream B thresholds", ~s["commodity"].isin(thr)),
        ("no coordinates", s["Latitude"].isna() | s["Longitude"].isna()),
        ("multi-year average (no single season)", s["multi_year_average"]),
        ("planting date on ERA hold (issue #94)", s["Code"].isin(E.ISSUE94_HOLD_CODES) & s["Plant.Start"].isna()),
        ("no planting date", s["Plant.Start"].isna()),
        ("date year conflict", s["date_year_conflict"]),
        ("season before CHIRPS (pre-1981)", s["pre1981"]),
        ("no yield pair (MeanT/MeanC)", s["MeanT"].isna() | s["MeanC"].isna() | (s["MeanT"] <= 0) | (s["MeanC"] <= 0)),
        ("already in D12 (ERA LTE package)", pd.Series([(a, b) in excl for a, b in zip(s["Code"], s["Site.ID"])],
                                                       index=s.index)),
    ]
    for why, m in conds:
        s.loc[m & s["reason"].eq(""), "reason"] = why
    s["usable"] = s["reason"].eq("")
    s["irrigated_no_drought"] = s["Irrigation.T"].astype(bool) & s["Irrigation.C"].astype(bool)
    flags = ["date_source", "recovered_94", "plant_estimated", "plant_estimate_level", "plant_month_only",
             "plant_multi_month", "plant_range_wide", "plant_range_days", "harvest_basis", "harvest_imputed",
             "cycle_implausible", "cycle_default", "cycle_reported_days", "myear_after_planting",
             "multi_year_average", "date_year_conflict", "pre1981"]
    keep = ["dataset", "Index", "Code", "Country", "Site.ID", "Latitude", "Longitude", "practice_id", "bundle",
            "sub_practice", "gm_bundle", "PrName", "Product", "commodity", "M.Year", *DATES, "plant_lo", "plant_hi", "h_lo", "h_hi",
            "c25", "c50", "c75", "Rep", "MeanT", "MeanC", "yi", "T.Descrip", "C.Descrip", "plist", "base.list",
            *flags, "irrigated_no_drought", "reason", "usable"]
    E.OUT.mkdir(parents=True, exist_ok=True)
    s[keep].to_csv(E.OUT / "screen.csv", index=False)
    norms.to_csv(E.OUT / "cycle_norms.csv")

    # Comparison group x season (several rows per group-season: sub-plots, EU, outcomes).
    u = s[s["usable"]].copy()
    u["lat"], u["lon"] = u["Latitude"].round(4), u["Longitude"].round(4)
    u["group_id"] = (u["Code"] + "|" + u["Site.ID"].astype(str) + "|" + u["commodity"] + "|" + u["practice_id"]
                     + "|" + u["T.Descrip"].astype(str) + "|" + u["C.Descrip"].astype(str))
    u["group_id"] = "ERA-" + u["group_id"].map(lambda v: hashlib.sha1(v.encode()).hexdigest()[:10])
    u["season"] = u["M.Year"].astype(str)
    anyf = {f: (f, "any") for f in ["recovered_94", "plant_estimated", "plant_month_only", "plant_multi_month",
                                    "plant_range_wide", "harvest_imputed", "cycle_implausible", "cycle_default",
                                    "myear_after_planting"]}
    g = u.groupby(["group_id", "season"]).agg(
        Code=("Code", "first"), Country=("Country", "first"), site=("Site.ID", "first"), lat=("lat", "first"),
        lon=("lon", "first"), practice_id=("practice_id", "first"), bundle=("bundle", "first"),
        sub_practice=("sub_practice", "first"), gm_bundle=("gm_bundle", "first"), commodity=("commodity", "first"), plant_lo=("plant_lo", "min"), plant_hi=("plant_hi", "max"),
        h_lo=("h_lo", "min"), h_hi=("h_hi", "max"), n_imputed=("harvest_imputed", "sum"),
        c25=("c25", "first"), c50=("c50", "first"), c75=("c75", "first"),
        date_source=("date_source", lambda v: "+".join(sorted(set(v)))),
        treatment_yield=("MeanT", "mean"), control_yield=("MeanC", "mean"),
        reps=("Rep", "median"), n_rows=("Index", "size"),
        irrigated_no_drought=("irrigated_no_drought", "all"), T_descrip=("T.Descrip", "first"),
        C_descrip=("C.Descrip", "first"), **anyf).reset_index()
    # A group-season with any imputed row uses the imputed end for all its rows.
    g["harvest_basis"] = np.where(g["n_imputed"].gt(0) | g["h_lo"].isna(), "imputed", "reported")
    g.loc[g["harvest_basis"].eq("imputed"), ["h_lo", "h_hi"]] = pd.NaT
    g["lnRR"] = np.log(g["treatment_yield"] / g["control_yield"])
    g["crop"] = g["commodity"]
    g["region"] = "SSA"
    fmt = lambda v: "" if pd.isna(v) else pd.Timestamp(v).date().isoformat()  # noqa: E731
    g["season_key"] = (g["lat"].map("{:.4f}".format) + "_" + g["lon"].map("{:.4f}".format) + "|" + g["crop"]
                       + "|" + g["plant_lo"].map(fmt) + "|" + g["plant_hi"].map(fmt) + "|" + g["harvest_basis"]
                       + "|" + g["h_lo"].map(fmt) + "|" + g["h_hi"].map(fmt))
    n = g.groupby("group_id")["season"].nunique()
    g["n_seasons_group"] = g["group_id"].map(n)
    g["route"] = np.where(g["n_seasons_group"] >= E.MULTI_MIN_SEASONS, "multi_season", "single_season")
    g.to_csv(E.OUT / "comparisons.csv", index=False)

    ss = g.groupby("season_key").agg(
        lat=("lat", "first"), lon=("lon", "first"), crop=("crop", "first"), region=("region", "first"),
        plant_lo=("plant_lo", "first"), plant_hi=("plant_hi", "first"), harvest_basis=("harvest_basis", "first"),
        h_lo=("h_lo", "first"), h_hi=("h_hi", "first"), c25=("c25", "first"), c50=("c50", "first"),
        c75=("c75", "first"), irrigated_no_drought=("irrigated_no_drought", "all"),
        recovered_94=("recovered_94", "any"), plant_estimated=("plant_estimated", "any"),
        cycle_default=("cycle_default", "any")).reset_index()
    ss["fetch_start"] = ss["plant_lo"] - pd.Timedelta(days=E.ONSET_DAYS_BEFORE)
    ss["fetch_end"] = np.where(ss["harvest_basis"].eq("reported"), ss["h_hi"],
                               ss["plant_hi"] + pd.to_timedelta(ss["c75"], unit="D"))
    ss["fetch_end"] = pd.to_datetime(ss["fetch_end"])
    ss.to_csv(E.OUT / "site_seasons.csv", index=False)

    print("screened practice-rows:", len(s), "| usable:", int(s["usable"].sum()))
    print(s.groupby(["practice_id", "reason"]).size().unstack(fill_value=0).T.to_string())
    print("date source (usable rows):", s.loc[s["usable"], "date_source"].value_counts().to_dict())
    print("harvest basis (usable rows):", s.loc[s["usable"], "harvest_basis"].value_counts().to_dict())
    print("cycle norms:\n", norms.to_string())
    print("group-seasons:", len(g), "| groups:", g["group_id"].nunique(),
          "| multi-season groups:", g.loc[g["route"].eq("multi_season"), "group_id"].nunique())
    print("points:", ss[["lat", "lon"]].drop_duplicates().shape[0], "| site-seasons:", len(ss))


if __name__ == "__main__":
    main()
