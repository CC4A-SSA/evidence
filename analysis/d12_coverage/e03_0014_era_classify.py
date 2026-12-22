"""All-ERA step 3 on decision 0014: loss-defined hazard class and tier per ERA site-season.

Internal. Pending expert review. Pete, 19 Dec 2026 (via the orchestrator): "Re-class on 0014 first
(Recommended)", i.e. re-class all ERA site-seasons by predicted loss before the classes are shared.
Pete, 19 Dec 2026 (via the orchestrator): "Move to 0014 classes (Recommended)": the all-ERA estimates
(within-trial m here, e04 to e06) run on these classes, with the 0014 predicted loss as L_C.

Windows (decision 0011, unchanged; e03's own functions): planting range narrowed by CHIRPS onset when
it is >= 20 days wide; 3 x 3 grid of planting dates x window ends; a season is date-stable only if its
class and tier are the same in all 9 windows. Main: unstable seasons are "unclassified".

Per window, from cc4a-evidence `data/loss_functions.csv` and `data/crop_thresholds_inputs.csv` at the
commit recorded in `loss_functions_commit`:

- drought  Ld = ky (1 - rain / ccw_rain_low_mm), clipped 0-1 (ky = the crop's ky_shortfall
  param_central); rain = CHIRPS v3 over the window. Irrigated trials: Ld = 0. No rain (before 1981):
  "unclassified".
- heat     the crop's own heat row (HEAT ROWS below). Degree days = single-sine degree days above the
  row's metric_base_c from CHIRTS-ERA5 Tmax less its 0010 offset and Tmin less its 0027 offset.
    exp_dd            Lh = 1 - exp(-k DD)
    exp_dd_two_slope  Lh = 1 - exp(-(k1 min(DD, break) + k2 max(DD - break, 0)))
    piecewise         Lh = p (T - metric_base_c), clipped 0-1, T = window mean of the daily mean
                      temperature ((Tmin + Tmax) / 2, both corrected) (common bean, decision 0013 amendment
                      of 23 Dec 2026; as build.py). For these rows dd_central holds T, not degree days.
    none, deferred_*  no heat estimate: the season is classed on drought only (heat_estimate False)
  Window: days from sowing where the row gives them (maize: 0 to min(150 days, cycle)); a fraction of
  the trial's own cycle in whole dekads where it gives fractions (sorghum, pigeon pea and lentil
  0.5-0.9; pearl millet, groundnut, soybean and common bean 0-1); rice 95 days after sowing for 55 days
  (0007, as D12 step 3).
- combined L = 1 - (1 - Ld)(1 - Lh); tier by band set B2 (none < 10 %, moderate < 25 %,
  severe < 50 %, extreme from 50 %). A crop with no ccw_rain_low_mm at the commit (cowpea, potato) is
  "unclassified" unless irrigated. Class as D12 s03_classify_0014.classify (hot_dry when both
  components reach 10 %, else the one that does, else the larger one, flagged class_by_larger).
  A heat-class season with rain above ccw_rain_high_mm is "excess".

Heat for crops with no heat row (Pete, 19 Dec 2026, via the orchestrator: "Drought only, marked
(Recommended)"): those crops are classed on drought alone and carry heat_assessed = "no", so a
"normal" label is not read as heat-free. Crops with a heat row carry heat_assessed = "yes".
Sensitivity columns at the central window: class_drought_only (Ld alone, every crop) and the +/-1 SE
offset check (both offsets moved together).

Estimates (estimates()): each run folder gets season_tiers.csv with the 0014 hazard (normal, drought,
heat, hot_dry, excess; "other" = unclassified), tier and the central-window Ld, Lh and L. D12's s04
estimator (s04_estimate.estimate, unchanged) then gives the within-trial m on the multi-season groups.
L_C for a cell is the mean 0014 predicted loss of its stress seasons: Ld for drought, Lh for heat, L
for hot_dry (as D12 s04_estimate_0014.lpred); the control-arm check uses each season's Ld. Runs:
  OUT                   main: date-stable seasons only
  OUT/sens_central      every season at its central window
  OUT/sens_reported_range  grid over the full reported planting range (no onset narrowing), stable only
  OUT/sens_no94         main, without the recovered_94 seasons
cell_stability.csv uses the +/-1 SE classes (class_se_cooler, class_se_warmer) at the central window.

Inputs (d12_era_all, read only): site_seasons.csv, climate/, site_tmax_offsets_0010.csv,
site_tmin_offsets_0027.csv (D12 step 3b on the all-ERA sites, no download), comparisons.csv,
0009/season_tiers.csv (the 0009 classes of e03_era_classify_estimate.py, for the change count only).
Outputs: d12_era_all/0014/season_classes_0014.csv, 0014/season_classes_0014_reported_range.csv and the
s04 outputs in each run folder.
Run:  python3 -I e03_0014_era_classify.py [estimates]   (git on PATH; "estimates" skips the re-class)
"""

import io
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import config as C  # noqa: E402
import config_era_all as E  # noqa: E402
import e03_era_classify_estimate as E3  # noqa: E402  (onset, grid; sets C.OUT to d12_era_all)
import s03_classify_0014 as S14  # noqa: E402  (sine_dd, dekad_window, classify, B2 bands)
import s04_estimate  # noqa: E402

REF = "main"
LOSS_ROW = {"taro": "other_roots"}  # ERA crops with no row of their own: the group row (flagged loss_row_proxy)
RICE_HEAT_WINDOW = S14.RICE_HEAT_WINDOW  # (95, 55): rice row has no window (0007)
HEAT_FORMS = ("exp_dd", "exp_dd_two_slope", "piecewise")
DAY = pd.Timedelta(days=1)
OUT = E.OUT / "0014"


def at_ref(path):
    return subprocess.run(["git", "-C", str(C.REPO), "show", f"{REF}:{path}"],
                          capture_output=True, text=True, check=True).stdout


def ref_sha():
    return subprocess.run(["git", "-C", str(C.REPO), "rev-parse", REF],
                          capture_output=True, text=True, check=True).stdout.strip()


def loss_rows():
    lf = pd.read_csv(io.StringIO(at_ref("data/loss_functions.csv")))
    return {(r.commodity, r.hazard): r for r in lf.itertuples()}


def heat_window(crop, row, p, e):
    """Start and end of the heat count for a window sown on p and ending on e, and its basis."""
    cycle = (e - p).days
    if crop == "rice":
        a = p + RICE_HEAT_WINDOW[0] * DAY
        return a, min(a + (RICE_HEAT_WINDOW[1] - 1) * DAY, e), "0007 rice window (95, 55) d"
    if pd.notna(row.window_length_days):
        a = p + int(row.window_start_days) * DAY
        n = min(int(row.window_length_days), cycle)
        return a, a + (n - 1) * DAY, f"sowing + {int(row.window_start_days)} to min({int(row.window_length_days)}, cycle) d"
    if pd.notna(row.window_start_frac):
        a, b = S14.dekad_window(p, cycle, float(row.window_start_frac), float(row.window_end_frac))
        return a, b, f"{row.window_start_frac:g}-{row.window_end_frac:g} of the trial cycle, whole dekads"
    return p, e, "whole window"


def heat_loss(row, dd, k_shift=None):
    if row.form == "piecewise":  # dd = window mean temperature (C)
        return float(np.clip(float(row.param_central) * (dd - float(row.metric_base_c)), 0, 1))
    if row.form == "exp_dd":
        return 1 - math.exp(-float(row.param_central) * dd)
    brk = float(row.metric_break)
    return 1 - math.exp(-(float(row.param_central) * min(dd, brk) + float(row.param2_central) * max(dd - brk, 0.0)))


def one_window(clim, r, t, dr, hr, p, e, ox, on):
    """Ld, Lh, L, class and tier for one window; ox, on = Tmax and Tmin offsets."""
    w = clim.loc[p:e]
    rain = w["rain_chirps3"].sum(min_count=1) if not w["rain_chirps3"].isna().any() else np.nan
    res = {"rain_mm": rain, "rain_ratio": rain / t["ccw_rain_low_mm"],
           "excess": bool(rain > t["ccw_rain_high_mm"]) and not r.irrigated_no_drought,
           "Ld": np.nan, "Lh": np.nan, "dd": np.nan, "L": np.nan, "class_by_larger": False,
           "heat_from": None, "heat_to": None, "heat_days": 0, "heat_basis": "no heat estimate"}
    if pd.isna(rain) or (pd.isna(t["ccw_rain_low_mm"]) and not r.irrigated_no_drought):
        res.update({"class": "unclassified", "tier": "unclassified"})  # no rain, or no rain requirement
        return res
    ld = 0.0 if r.irrigated_no_drought else float(np.clip(float(dr.param_central) * (1 - res["rain_ratio"]), 0, 1))
    lh = np.nan
    if hr is not None and hr.form in HEAT_FORMS:
        a, b, basis = heat_window(r.crop, hr, p, e)
        hw = clim.loc[a:b]
        tx, tn = hw["tmax_chirts"] - ox, hw["tmin_chirts"] - on
        if len(hw) and not (tx.isna().all() or tn.isna().all()):
            if hr.form == "piecewise":
                dd = float(np.nanmean((tx + tn).to_numpy() / 2))
            else:
                dd = float(np.nansum(S14.sine_dd(tn.to_numpy(), tx.to_numpy(), float(hr.metric_base_c))))
            lh = heat_loss(hr, dd)
            res.update({"dd": dd, "heat_from": a.date(), "heat_to": b.date(), "heat_days": len(hw),
                        "heat_basis": basis})
    L, cls, tier, larger = S14.classify(ld, lh)
    if cls == "heat" and res["excess"]:
        cls, tier = "excess", "none"
    res.update({"Ld": ld, "Lh": lh, "L": L, "class": "normal" if cls == "none" else cls, "tier": tier,
                "class_by_larger": larger})
    return res


def classify_all(s, thr, rows, offs, narrow=True):
    recs = []
    for r in s.itertuples():
        clim = pd.read_csv(E.CLIMATE / f"{r.lat:.4f}_{r.lon:.4f}.csv", parse_dates=["date"]).set_index("date")
        t = thr.loc[r.crop]
        key = LOSS_ROW.get(r.crop, r.crop)
        dr, hr = rows[(key, "drought")], rows.get((key, "heat"))
        ox, sx, on, sn = offs[(r.lat, r.lon)]
        lo, hi = r.plant_lo, r.plant_hi
        ons = None
        if narrow and (hi - lo).days >= E.ONSET_MIN_RANGE:
            ons = E3.onset(clim["rain_chirps3"], lo, hi)
            if ons is not None:
                lo, hi = ons, min(ons + E.ONSET_SPREAD * DAY, hi)
        wins = E3.grid(r, lo, hi)
        res = [one_window(clim, r, t, dr, hr, p, e, ox, on) for p, e in wins]
        c = res[4]
        cp = one_window(clim, r, t, dr, hr, *wins[4], ox + sx, on + sn)  # cooler
        cm = one_window(clim, r, t, dr, hr, *wins[4], ox - sx, on - sn)  # warmer
        dro = S14.classify(c["Ld"], np.nan) if pd.notna(c["Ld"]) else (np.nan, "unclassified", "unclassified", False)
        classes = {(x["class"], x["tier"]) for x in res}
        out = {"season_key": r.season_key, "loss_row": key, "loss_row_proxy": key != r.crop,
               "heat_form": "" if hr is None else hr.form,
               "heat_estimate": hr is not None and hr.form in HEAT_FORMS,
               "heat_assessed": "yes" if (hr is not None and hr.form in HEAT_FORMS) else "no",
               "heat_base_c": np.nan if hr is None else hr.metric_base_c,
               "ky": float(dr.param_central), "requirement_mm": t["ccw_rain_low_mm"],
               "plant_used_lo": lo.date(), "plant_used_hi": hi.date(), "plant_onset_narrowed": ons is not None,
               "window_central_start": wins[4][0].date(), "window_central_end": wins[4][1].date(),
               "rain_mm": None if pd.isna(c["rain_mm"]) else round(float(c["rain_mm"]), 1),
               "rain_ratio": None if pd.isna(c["rain_ratio"]) else round(float(c["rain_ratio"]), 3),
               "excess": c["excess"],
               "heat_from": c["heat_from"], "heat_to": c["heat_to"], "heat_window_days": c["heat_days"],
               "heat_basis": c["heat_basis"],
               "dd_central": None if pd.isna(c["dd"]) else round(c["dd"], 2),
               "Ld_central": None if pd.isna(c["Ld"]) else round(c["Ld"], 4),
               "Lh_central": None if pd.isna(c["Lh"]) else round(c["Lh"], 4),
               "L_central": None if pd.isna(c["L"]) else round(c["L"], 4),
               "class_central": c["class"], "tier_central": c["tier"], "class_by_larger": c["class_by_larger"],
               "classes_9": "|".join(sorted(f"{a}:{b}" for a, b in classes)),
               "date_stable": len(classes) == 1 and c["class"] != "unclassified",
               "class_se_cooler": cp["class"], "tier_se_cooler": cp["tier"],
               "class_se_warmer": cm["class"], "tier_se_warmer": cm["tier"],
               "flips_1se": (cp["class"], cp["tier"]) != (c["class"], c["tier"])
               or (cm["class"], cm["tier"]) != (c["class"], c["tier"]),
               "class_drought_only": "normal" if dro[1] == "none" else dro[1], "tier_drought_only": dro[2],
               "tmax_offset_c": ox, "tmax_offset_se_c": sx, "tmin_offset_c": on, "tmin_offset_se_c": sn,
               "dd_above_valid_max": bool(hr is not None and pd.notna(getattr(hr, "valid_metric_max", np.nan))
                                          and pd.notna(c["dd"]) and c["dd"] > hr.valid_metric_max)}
        st = out["date_stable"]
        out["class"] = c["class"] if st else "unclassified"
        out["tier"] = c["tier"] if st else "unclassified"
        recs.append(out)
    return s.merge(pd.DataFrame(recs), on="season_key")


def classes_0009():
    """The 0009 class of each season in e03's main run (unstable seasons unclassified)."""
    t = pd.read_csv(E.OUT / "0009" / "season_tiers.csv")
    hc = t.apply(s04_estimate.hazard_class, axis=1, result_type="expand")
    t["class_0009"], t["tier_0009"] = hc[0], hc[1]
    bad = ~t["date_stable"].astype(bool) | t["rain_mm"].isna()
    t.loc[bad, ["class_0009", "tier_0009"]] = "unclassified"
    return t[["season_key", "class_0009", "tier_0009"]]


def main():
    sha = ref_sha()
    rows = loss_rows()
    thr = pd.read_csv(io.StringIO(at_ref("data/crop_thresholds_inputs.csv"))).set_index("commodity")
    s = pd.read_csv(E.OUT / "site_seasons.csv", parse_dates=["plant_lo", "plant_hi", "h_lo", "h_hi"])
    ox = pd.read_csv(E.OUT / "site_tmax_offsets_0010.csv").set_index(["lat", "lon"])
    on = pd.read_csv(E.OUT / "site_tmin_offsets_0027.csv").set_index(["lat", "lon"])
    z = lambda v: 0.0 if pd.isna(v) else float(v)  # noqa: E731
    offs = {k: (float(ox.loc[k, "tmax_offset_c"]), z(ox.loc[k, "se_c"]),
                float(on.loc[k, "tmin_offset_c"]), z(on.loc[k, "se_c"])) for k in ox.index}
    missing = sorted({c for c in s["crop"] if (LOSS_ROW.get(c, c), "drought") not in rows})
    assert not missing, f"no drought row for {missing}"
    OUT.mkdir(exist_ok=True)
    res = classify_all(s, thr, rows, offs)
    res = res.merge(classes_0009(), on="season_key", how="left")
    res["class_changed"] = res["class"].ne(res["class_0009"])
    res["class_tier_changed"] = res["class_changed"] | res["tier"].ne(res["tier_0009"])
    res["loss_functions_commit"] = sha
    res["band_set"] = S14.BANDS["name"]
    res["status"] = "Pending expert review"
    res.to_csv(OUT / "season_classes_0014.csv", index=False)
    rr = classify_all(s, thr, rows, offs, narrow=False)
    rr["loss_functions_commit"] = sha
    rr["status"] = "Pending expert review"
    rr.to_csv(OUT / "season_classes_0014_reported_range.csv", index=False)

    print("loss functions at", REF, sha[:7], "| seasons", len(res), "| date-stable", int(res["date_stable"].sum()))
    print("heat estimate:", res.groupby("crop")["heat_estimate"].first().to_dict())
    print("\n0014 class x tier (main):")
    print(res.groupby(["class", "tier"]).size().to_string())
    print("\nchange vs 0009: class", int(res["class_changed"].sum()), "| class or tier",
          int(res["class_tier_changed"].sum()))
    print(pd.crosstab(res["class_0009"], res["class"], margins=True).to_string())
    print("\nby larger component:", int(res["class_by_larger"].sum()), "| flips at +/-1 SE:",
          int(res["flips_1se"].sum()), "| dd above valid max:", int(res["dd_above_valid_max"].sum()))
    st = res[res["date_stable"]]
    print("drought-only vs main, central, date-stable seasons: class differs",
          int(st["class_central"].ne(st["class_drought_only"]).sum()))
    print("reported range (no onset narrowing): date-stable", int(rr["date_stable"].sum()))
    return res


STRESS = ("drought", "heat", "hot_dry")


def hazard_tier(cls, tier):
    """0014 class and tier as s04 reads them: unclassified -> "other"; normal and excess have tier none."""
    hz = np.where(cls.isin(STRESS + ("normal", "excess")), cls, "other")
    return hz, np.where(np.isin(hz, STRESS), tier, "none")


def season_frame(c, variant="main", stable=True):
    """Seasons with hazard, tier and the central-window Ld, Lh, L. variant: main, cooler or warmer (+/-1 SE).

    stable=True: date-unstable seasons are "other" (unclassified), as in the main run.
    """
    cls, tier = {"main": ("class_central", "tier_central"), "cooler": ("class_se_cooler", "tier_se_cooler"),
                 "warmer": ("class_se_warmer", "tier_se_warmer")}[variant]
    cls, tier = c[cls].where(c["date_stable"] | (not stable), "unclassified"), c[tier]
    t = c[["season_key", "rain_ratio", "rain_mm", "excess", "heat_assessed", "dd_above_valid_max",
           "date_stable", "flips_1se"]].copy()
    t["hazard"], t["tier"] = hazard_tier(cls, tier)
    t["Ld"], t["Lh"], t["L"] = c["Ld_central"], c["Lh_central"], c["L_central"]
    t["climate_flag"] = np.where(stable & ~c["date_stable"], "date_unstable", "")
    return t


def lpred(hz, s):
    """L_C of a cell: mean 0014 predicted loss of its stress seasons (as D12 s04_estimate_0014.lpred)."""
    col = {"drought": "Ld", "heat": "Lh", "hot_dry": "L"}.get(hz)
    return float(s[col].mean()) if col else np.nan


def run_s04(folder, c, p, stable=True):
    """s04's estimator (D12, unchanged) on the 0014 classes, with L_C = lpred and the control check on Ld."""
    folder.mkdir(parents=True, exist_ok=True)
    t = season_frame(c, stable=stable)
    t.to_csv(folder / "season_tiers.csv", index=False)
    p.to_csv(folder / "paired_seasons.csv", index=False)
    d = p.merge(t[["season_key", "hazard", "tier", "Ld", "Lh", "L", "rain_ratio", "rain_mm", "climate_flag"]],
                on="season_key", how="left")
    d["hazard"], d["tier"] = d["hazard"].fillna("other"), d["tier"].fillna("none")
    d["climate_flag"] = d["climate_flag"].fillna("")
    d.to_csv(folder / "paired_seasons_classified.csv", index=False)
    s04_estimate.stability_table(p, {"main": t, "plus": season_frame(c, "cooler", stable),
                                     "minus": season_frame(c, "warmer", stable)}, folder)
    try:
        s04_estimate.estimate(d, folder, "", lpred, lambda r: float(r.Ld), np.random.default_rng(C.SEED))
    except KeyError as e:  # s04 indexes an empty frame when no group has 2 normal + 1 stress season
        print(f"{folder.name}: no estimable comparison ({e})")


def estimates():
    c = pd.read_csv(OUT / "season_classes_0014.csv")
    rr = pd.read_csv(OUT / "season_classes_0014_reported_range.csv")
    p = E3.paired_seasons(set(c["season_key"]))
    print("paired seasons (multi-season groups):", len(p), "| groups:", p["group_id"].nunique())
    run_s04(E.OUT, c, p)
    run_s04(E.OUT / "sens_central", c, p, stable=False)
    run_s04(E.OUT / "sens_reported_range", rr, p)
    run_s04(E.OUT / "sens_no94", c, p[~p["recovered_94"].astype(bool)])


if __name__ == "__main__":
    if sys.argv[1:] != ["estimates"]:
        main()
    estimates()
