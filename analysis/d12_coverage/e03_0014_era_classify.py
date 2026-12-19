"""All-ERA step 3 on decision 0014: loss-defined hazard class and tier per ERA site-season.

Internal. Pending expert review. Pete, 19 Dec 2026 (via the orchestrator): "Re-class on 0014 first
(Recommended)", i.e. re-class all ERA site-seasons by predicted loss before the classes are shared.
This step writes the 0014 classes only. It does not rerun the estimates (e04 to e06 still use the
0009 classes of e03_era_classify_estimate.py).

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
    none, deferred_*  no heat estimate: the season is classed on drought only (heat_estimate False)
  Window: days from sowing where the row gives them (maize: 0 to min(150 days, cycle)); a fraction of
  the trial's own cycle in whole dekads where it gives fractions (sorghum and pigeon pea 0.5-0.9,
  pearl millet and groundnut 0-1); rice 95 days after sowing for 55 days (0007, as D12 step 3).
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

Inputs (d12_era_all, read only): site_seasons.csv, climate/, site_tmax_offsets_0010.csv,
site_tmin_offsets_0027.csv (D12 step 3b on the all-ERA sites, no download), season_tiers.csv (the
0009 classes, for the change count). Output: d12_era_all/0014/season_classes_0014.csv.
Run:  python3 -I e03_0014_era_classify.py   (git on PATH)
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
HEAT_FORMS = ("exp_dd", "exp_dd_two_slope")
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


def classify_all(s, thr, rows, offs):
    recs = []
    for r in s.itertuples():
        clim = pd.read_csv(E.CLIMATE / f"{r.lat:.4f}_{r.lon:.4f}.csv", parse_dates=["date"]).set_index("date")
        t = thr.loc[r.crop]
        key = LOSS_ROW.get(r.crop, r.crop)
        dr, hr = rows[(key, "drought")], rows.get((key, "heat"))
        ox, sx, on, sn = offs[(r.lat, r.lon)]
        lo, hi = r.plant_lo, r.plant_hi
        ons = None
        if (hi - lo).days >= E.ONSET_MIN_RANGE:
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
    t = pd.read_csv(E.OUT / "season_tiers.csv")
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
    return res


if __name__ == "__main__":
    main()
