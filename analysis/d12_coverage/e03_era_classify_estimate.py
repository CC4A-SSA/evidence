"""All-ERA step 3: date-stable tiers per site-season (decision 0011) and within-group m (D12 estimator).

For each site-season (decision 0011, all Pending expert review):
1. Planting range = Plant.Start..Plant.End as ERA records it. Where it is >= 20 days wide, CHIRPS onset
   (ERA est_pday_rain rule: the day after the first 3-day sum > 30 mm, scanned from Plant.Start - 5 days)
   narrows it to onset..onset + 14 days, clipped to Plant.End, if the onset falls inside the range.
2. 3 x 3 window grid: planting at the start, middle and end of the range x three window ends (earliest,
   middle and latest reported harvest; or planting + the crop's 25th/50th/75th percentile season length).
   The heat window (cc4a-hazards 0007, days after sowing) moves with each planting date.
3. Drought, heat and compound tiers and the D12 hazard class in every window, with D12's own functions
   (s03_classify), central 0010 Tmax offset. A season is date-stable only if its hazard class and tier
   are the same in all 9 windows. The +/-1 SE offset check runs on the central window, as in D12.
4. Main run: unstable seasons are set to unclassified.

Since 20 Dec 2026 these 0009 tiers are kept for comparison only, in OUT/0009/ (Pete, 20 Dec 2026, via
the orchestrator: "Move to 0014 classes (Recommended)"). The estimates (s04 within-trial m, e04 to
e06) run on the 0014 classes of e03_0014_era_classify.py, which also uses onset(), grid(),
paired_seasons() and with_c21_split() from this module.

Step 3a (0010 offsets, e03a_era_offsets.py, cc4a-hazards venv) runs first.
Run:  python -I e03_era_classify_estimate.py   (git on PATH; reads thresholds from the repo's main; 0009 comparison only)
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import config as C  # noqa: E402
import config_era_all as E  # noqa: E402

C.OUT = E.OUT
C.CLIMATE = E.CLIMATE
C.HEAT_UNCLASSIFIED = E.HEAT_UNCLASSIFIED
C.HEAT_WINDOW = {**E.HEAT_WINDOW, **{c: None for c in E.HEAT_UNCLASSIFIED if c not in E.HEAT_WINDOW}}

import s03_classify as S3  # noqa: E402
import s04_estimate  # noqa: E402

RULE = {"share": C.HEAT_MODERATE_SHARE, "min_days": C.HEAT_MODERATE_MIN_DAYS,
        "sev_days": C.HEAT_SEVERE_DAYS, "ext_days": C.HEAT_EXTREME_DAYS}
DAY = pd.Timedelta(days=1)


def onset(rain, lo, hi):
    """ERA est_pday_rain first window, as ERA describes it (decision 0011, point 5)."""
    w = rain.loc[lo - E.ONSET_DAYS_BEFORE * DAY:hi]
    if w.isna().any() or len(w) < E.ONSET_WIDTH:
        return None
    s = w.rolling(E.ONSET_WIDTH).sum()  # sum of the 3 days ending on each day
    hit = s[s > E.ONSET_MM]
    if hit.empty:
        return None
    d = hit.index[0] + DAY
    return d if lo <= d <= hi else None


def grid(r, lo, hi):
    """The 9 (planting, end) windows; index 4 is the central one."""
    ps = [lo, lo + (hi - lo) // 2, hi]
    out = []
    for p in ps:
        if r.harvest_basis == "reported":
            ends = [r.h_lo, r.h_lo + (r.h_hi - r.h_lo) // 2, r.h_hi]
        else:
            ends = [p + int(c) * DAY for c in (r.c25, r.c50, r.c75)]
        out += [(p, e) for e in ends]
    return out


def tiers(clim, r, thr, p, e, off):
    """D12 s03 logic for one window; returns drought, heat, compound, normal, excess and the numbers."""
    w = clim.loc[p:e]
    rain = w["rain_chirps3"].sum(min_count=1) if not w["rain_chirps3"].isna().any() else np.nan
    ratio = rain / thr["ccw_rain_low_mm"]
    dt_ = "unclassified" if r.irrigated_no_drought else S3.drought_tier(ratio)
    excess = bool(rain > thr["ccw_rain_high_mm"]) and not r.irrigated_no_drought
    hw = C.HEAT_WINDOW[r.crop]
    if hw is None:
        hwin = w
    else:
        a = p + hw[0] * DAY
        hwin = w.loc[a:min(a + (hw[1] - 1) * DAY, e)]
    res = {"rain_mm": rain, "rain_ratio": ratio, "excess": excess, "heat_window_days": len(hwin)}
    for k, o in off.items():
        tx = hwin["tmax_chirts"] - o
        if r.crop in C.HEAT_UNCLASSIFIED or tx.isna().all():
            h, days = "unclassified", {}
        else:
            h, days = S3.heat_tier(tx.to_numpy(), thr, RULE)
        res[f"heat_tier_{k}"] = h
        if k == "main":
            res["dd_main"] = (float(np.nansum(S3.sine_dd(hwin["tmin_chirts"].to_numpy(), tx.to_numpy(),
                                                          thr["heat_moderate_c"])))
                              if h != "unclassified" else np.nan)
            res.update({f"days_{kk}_main": v for kk, v in days.items()})
    h = res["heat_tier_main"]
    res["drought_tier"] = dt_
    res["compound_tier"] = S3.compound(dt_, h)
    for k in ("off_plus_se", "off_minus_se"):
        if f"heat_tier_{k}" in res:
            res[f"compound_tier_{k}"] = S3.compound(dt_, res[f"heat_tier_{k}"])
    hn = h in ("none", "unclassified")
    res["normal"] = bool(hn) if r.irrigated_no_drought else bool(dt_ == "none" and not excess and hn)
    res["hazard"], res["tier"] = s04_estimate.hazard_class(res)
    return res


def classify(s, thr, offd, sed, narrow):
    rows = []
    for r in s.itertuples():
        clim = pd.read_csv(E.CLIMATE / f"{r.lat:.4f}_{r.lon:.4f}.csv", parse_dates=["date"]).set_index("date")
        t = thr.loc[r.crop]
        o, se = offd[(r.lat, r.lon)], sed[(r.lat, r.lon)]
        lo, hi = r.plant_lo, r.plant_hi
        on = None
        if narrow and (hi - lo).days >= E.ONSET_MIN_RANGE:
            on = onset(clim["rain_chirps3"], lo, hi)
            if on is not None:
                lo, hi = on, min(on + E.ONSET_SPREAD * DAY, hi)
        wins = grid(r, lo, hi)
        res = [tiers(clim, r, t, p, e, {"main": o}) for p, e in wins]
        c = tiers(clim, r, t, *wins[4], {"main": o, "off_plus_se": o + se, "off_minus_se": o - se})
        classes = [(x["hazard"], x["tier"]) for x in res]
        dset = sorted({x["drought_tier"] for x in res})
        hset = sorted({x["heat_tier_main"] for x in res})
        out = {"season_key": r.season_key, **c,
               "plant_used_lo": lo.date(), "plant_used_hi": hi.date(),
               "onset": on.date() if on is not None else None, "plant_onset_narrowed": on is not None,
               "window_central_start": wins[4][0].date(), "window_central_end": wins[4][1].date(),
               "drought_tiers_9": "|".join(dset), "heat_tiers_9": "|".join(hset),
               "classes_9": "|".join(sorted({f"{a}:{b}" for a, b in classes})),
               "drought_date_stable": len(dset) == 1, "heat_date_stable": len(hset) == 1,
               "date_stable": len(set(classes)) == 1,
               "tmax_offset_c": o, "tmax_offset_se_c": se, "climate_flag": ""}
        out["heat_tier_flips_1se"] = (c["heat_tier_off_plus_se"] != c["heat_tier_main"]
                                      or c["heat_tier_off_minus_se"] != c["heat_tier_main"])
        rows.append(out)
    return s.merge(pd.DataFrame(rows).drop(columns=["hazard", "tier"]), on="season_key")


def stable_only(t):
    """Main run: a season that is not date-stable carries no class (decision 0011, point 9)."""
    t = t.copy()
    bad = ~t["date_stable"]
    for c in ["drought_tier", "heat_tier_main", "heat_tier_off_plus_se", "heat_tier_off_minus_se",
              "compound_tier", "compound_tier_off_plus_se", "compound_tier_off_minus_se"]:
        t.loc[bad, c] = "unclassified"
    t.loc[bad, ["normal", "excess"]] = False
    t["climate_flag"] = np.where(bad, "date_unstable", t["climate_flag"])
    return t


def paired_seasons(have_keys):
    g = pd.read_csv(E.OUT / "comparisons.csv")
    g = g[g["season_key"].isin(have_keys)]
    m = g[g["route"].eq("multi_season")].copy()
    m["lte_id"] = m["Code"]
    m["trial_id"] = "ERA-" + m["Code"] + "-" + m["site"].astype(str)
    m["practice_note"] = "ERA 2026.1 " + m["bundle"].fillna("").map(lambda b: f"bundle with {b}" if b else "single practice")
    gm = m["gm_bundle"].fillna(False).astype(bool)  # set in e01 from the ERA codes (decision 0020 point 5)
    m.loc[gm, "practice_note"] += "; " + E.C22_GREEN_MANURE_NOTE
    m["treatment"], m["control"] = m["T_descrip"], m["C_descrip"]
    m["season_label"] = m["season"]
    m["yield_t"], m["yield_c"] = m["treatment_yield"], m["control_yield"]
    return with_c21_split(m)


def with_c21_split(m):
    """Add C2.1a / C2.1b copies of C2.1 rows (practice_id = sub-practice, group_id suffixed), decision 0020."""
    sp = m[m["practice_id"].eq("C2.1") & m["sub_practice"].isin(E.C21_SPLIT)].copy()
    sp["practice_id"] = sp["sub_practice"]
    sp["group_id"] = sp["group_id"] + "-" + sp["sub_practice"]
    return pd.concat([m, sp], ignore_index=True)


def main():
    thr, sha = S3.thresholds()
    s = pd.read_csv(E.OUT / "site_seasons.csv", parse_dates=["plant_lo", "plant_hi", "h_lo", "h_hi"])
    off = pd.read_csv(E.OUT / "site_tmax_offsets_0010.csv")
    offd = {(r.lat, r.lon): r.tmax_offset_c for r in off.itertuples()}
    sed = {(r.lat, r.lon): (0.0 if pd.isna(r.se_c) else r.se_c) for r in off.itertuples()}
    have = {p.stem for p in E.CLIMATE.glob("*.csv")}
    ok = [(f"{a:.4f}_{b:.4f}" in have) and ((a, b) in offd) for a, b in zip(s["lat"], s["lon"])]
    print("site-seasons with climate and offsets:", sum(ok), "of", len(s))
    s = s[ok].reset_index(drop=True)

    t = classify(s, thr, offd, sed, narrow=True)
    t["thresholds_commit"] = sha
    tr = classify(s, thr, offd, sed, narrow=False)
    print("date-stable (onset-narrowed):", int(t["date_stable"].sum()), "of", len(t),
          "| onset narrowed:", int(t["plant_onset_narrowed"].sum()),
          "| date-stable (reported range):", int(tr["date_stable"].sum()))
    print("drought stable:", int(t["drought_date_stable"].sum()), "| heat stable:", int(t["heat_date_stable"].sum()))
    # Since 20 Dec 2026 (Pete: "Move to 0014 classes (Recommended)") the estimates run on the 0014 classes
    # (e03_0014_era_classify.py). The 0009 tiers are kept for comparison only, in OUT/0009/.
    out = E.OUT / "0009"
    out.mkdir(exist_ok=True)
    t.to_csv(out / "season_tiers_grid.csv", index=False)
    tr.to_csv(out / "season_tiers_grid_reported_range.csv", index=False)
    stable_only(t).to_csv(out / "season_tiers.csv", index=False)


if __name__ == "__main__":
    main()
