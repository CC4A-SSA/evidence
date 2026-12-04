"""All-ERA step 3: tiers per site-season and within-group m, with D12's own code unchanged.

Runs D12 steps 3 (s03_classify) and 4 (s04_estimate) on the all-ERA set by pointing the
shared config at config_era_all.OUT. Step 3a (0010 Tmax offsets) runs first, separately, with
the cc4a-hazards venv: e03a_era_offsets.py.

- Climate files without ERA5-Land (all post-1981 points) get empty ERA5-Land columns, so
  s03's sensitivity variant reads as unclassified there.
- Heat windows and unclassified crops are extended to the all-ERA crops (config_era_all).
- s04 sees only multi-season groups (>= 3 seasons); its trial_id is ERA study Code + site.

Run with any Python with pandas (git on PATH):  python e03_era_classify_estimate.py
"""

import pandas as pd

import config as C
import config_era_all as E

C.OUT = E.OUT
C.CLIMATE = E.CLIMATE
C.HEAT_UNCLASSIFIED = E.HEAT_UNCLASSIFIED
C.HEAT_WINDOW = {**E.HEAT_WINDOW, **{c: None for c in E.HEAT_UNCLASSIFIED if c not in E.HEAT_WINDOW}}

import s03_classify  # noqa: E402  (after the config is pointed at the all-ERA folder)
import s04_estimate  # noqa: E402

ERA5L = ["rain_era5l", "tmax_era5l", "tmin_era5l"]


def prep_climate():
    for f in sorted(E.CLIMATE.glob("*.csv")):
        d = pd.read_csv(f)
        miss = [c for c in ERA5L if c not in d.columns]
        for c in ("rain_chirps3", "tmax_chirts", "tmin_chirts"):
            if c not in d.columns:
                miss.append(c)
        if miss:
            for c in miss:
                d[c] = float("nan")
            d.to_csv(f, index=False)


def paired_seasons():
    g = pd.read_csv(E.OUT / "comparisons.csv")
    s = pd.read_csv(E.OUT / "site_seasons.csv")
    have = {p.stem for p in E.CLIMATE.glob("*.csv")}
    off = pd.read_csv(E.OUT / "site_tmax_offsets_0010.csv")
    have &= {f"{a:.4f}_{b:.4f}" for a, b in zip(off["lat"], off["lon"])}
    s["have_climate"] = (s["lat"].map("{:.4f}".format) + "_" + s["lon"].map("{:.4f}".format)).isin(have)
    print("site-seasons with climate and offsets:", int(s["have_climate"].sum()), "of", len(s))
    s[s["have_climate"]].drop(columns="have_climate").to_csv(E.OUT / "site_seasons_classify.csv", index=False)
    g = g[g["season_key"].isin(s.loc[s["have_climate"], "season_key"])]
    m = g[g["route"].eq("multi_season")].copy()
    m["lte_id"] = m["Code"]
    m["trial_id"] = "ERA-" + m["Code"] + "-" + m["site"].astype(str)
    m["practice_note"] = "ERA 2026.1 " + m["bundle"].fillna("").map(lambda b: f"bundle with {b}" if b else "single practice")
    m["treatment"], m["control"] = m["T_descrip"], m["C_descrip"]
    m["season_label"] = m["season"]
    m["yield_t"], m["yield_c"] = m["treatment_yield"], m["control_yield"]
    m.to_csv(E.OUT / "paired_seasons.csv", index=False)
    print("paired seasons (multi-season groups):", len(m), "| groups:", m["group_id"].nunique())


def main():
    prep_climate()
    paired_seasons()
    # s03 reads OUT/site_seasons.csv: classify only the site-seasons that have climate.
    full = E.OUT / "site_seasons.csv"
    keep = pd.read_csv(full)
    try:
        pd.read_csv(E.OUT / "site_seasons_classify.csv").to_csv(full, index=False)
        s03_classify.main()
    finally:
        keep.to_csv(full, index=False)
    s04_estimate.main()


if __name__ == "__main__":
    main()
