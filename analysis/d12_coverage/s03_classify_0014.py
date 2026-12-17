"""Step 3 (0014): loss-defined hazard class and tier per D12 site-season.

Decision 0014 (draft, Pending expert review): a season's tier comes from the loss its crop's own
loss functions predict, not from hazard cut-offs. Pete ruled the D12 re-tier on 16 Dec 2026
("Approve") and its open points on 16 Dec 2026 (via the orchestrator).

Per site-season, from cc4a-evidence `data/loss_functions.csv` at the pinned commit PIN:

- drought loss  Ld = ky (1 - rain / requirement), clipped to 0-1; requirement = ccw_rain_low_mm
  (crop_thresholds_inputs.csv at PIN), rain over the D12 season window (CHIRPS v3 from 1981,
  ERA5-Land before), as in step 3 (0009). Irrigated trials (Mbita): Ld = 0.
- heat loss     Lh = 1 - exp(-k DD), DD = single-sine degree days above the row's metric_base_c,
  from the daily maximum less its 0010 offset and the daily minimum less its own 0027 offset
  (steps 3a and 3b). Window per crop (CROP_WINDOW below). Crops whose heat form is "none"
  (cassava) have no heat estimate (0014 point 5).
- combined      L = 1 - (1 - Ld)(1 - Lh) (0002 point 7).
- tier from L by the band set B2 (Pete, 9 Dec 2026): none < 10 %, moderate < 25 %, severe < 50 %,
  extreme from 50 %.
- class: hot_dry when Ld and Lh are both at least 10 %; heat or drought when only one is; when L
  reaches 10 % but neither alone does, the class of the larger component (Pete, 16 Dec 2026:
  "Larger component"; flagged in class_by_larger). A heat-class season with rain above the
  crop's ccw_rain_high_mm is "excess" (kept out, as in step 3). normal = class none.

Maize (released 17 Dec 2026, orchestrator): heat over sowing to min(150 days, cycle), the window of
the maize row at PIN (stream B's capped-window commit da8aae5; "Cap at cycle", "Extend to cereals",
Pete 16 Dec 2026). Sahel maize heat stays in use, flagged "Pending expert review" with the caveat in
decision 0018 (Pete, 17 Dec 2026, "Keep, flag"). Two kinds of maize season are flagged
maize_heat_pending_review (kept in every estimate):
  maize_heat_sahel     the site lies in the Sahel calendar run's box (cc4a-hazards Sahel run)
  dd_above_valid_max   main degree days above the maize row's valid_metric_max (120 DD, the range of
                       the trials behind the function, Lobell et al. 2011)
The held mechanism stays (HELD) for any later crop that waits on new bands; it is empty now.

Variants (columns suffixed _<variant>):
  main          central parameters, both offsets
  se_plus       both offsets moved by +1 SE (cooler); se_minus by -1 SE (warmer)
  tmax_only     the minimum shifted by the maximum's offset (decision 0015, before 0027)
  era5l         uncorrected ERA5-Land temperatures
  p_high/p_low  ky and k at the rows' high / low parameters
  cal_cycle     sorghum: the calendar v7 cycle at the cell instead of the trial's (Gampela)
  d12_window    pearl millet: the D12 onset sowing and 90-day window instead of the calendar's
Seasons before 1981 use ERA5-Land in every variant and carry climate_flag (as in step 3).

Inputs: OUT/site_seasons.csv, OUT/climate/, OUT/site_tmax_offsets_0010.csv,
OUT/site_tmin_offsets_0027.csv, OUT/site_calendar_v7.csv. Output: OUT/0014/season_tiers_0014.csv.
"""

import io
import math
import subprocess

import numpy as np
import pandas as pd

import config as C

PIN = "8a181864dc6f664bfa5f7aed9163ef42f0d73224"  # cc4a-evidence main after B's da8aae5 (orchestrator, 17 Dec 2026)
BANDS = {"name": "B2", "floor": 0.10, "severe": 0.25, "extreme": 0.50}
HELD = {}  # crop -> reason; maize released 17 Dec 2026
SAHEL_RUN = "sahel"  # calendar run whose maize heat is Pending expert review (Pete, 17 Dec 2026, "Keep, flag")
CAP_DAYS = 150  # maize: sowing to min(150 days, cycle) (Pete, 16 Dec 2026, "Cap at cycle")
RICE_HEAT_WINDOW = (95, 55)  # rice row has no window fractions: the 0007 heat window (step 3 config)
VARIANTS = ("main", "se_plus", "se_minus", "tmax_only", "era5l", "p_high", "p_low", "cal_cycle", "d12_window")
OUT = C.OUT / "0014"


def at_pin(path):
    return subprocess.run(["git", "-C", str(C.REPO), "show", f"{PIN}:{path}"],
                          capture_output=True, text=True, check=True).stdout


def loss_rows():
    lf = pd.read_csv(io.StringIO(at_pin("data/loss_functions.csv")))
    lf = lf[lf["commodity"].isin(["maize", "sorghum", "rice", "cassava", "pearl_millet"])]
    return {(r.commodity, r.hazard): r for r in lf.itertuples()}


def sine_dd(tmin, tmax, base):
    """Single-sine degree days above base (Baskerville and Emin 1969), per day (as step 3)."""
    tmin, tmax = np.asarray(tmin, float), np.asarray(tmax, float)
    m, w = (tmax + tmin) / 2, (tmax - tmin) / 2
    out = np.where(tmin >= base, m - base, 0.0)
    part = (tmax > base) & (tmin < base) & (w > 0)
    th = np.arcsin(np.clip((base - m[part]) / w[part], -1, 1))
    out[part] = ((m[part] - base) * (math.pi / 2 - th) + w[part] * np.cos(th)) / math.pi
    return np.where(np.isnan(tmin) | np.isnan(tmax), np.nan, out)


def dekad_window(sow, cycle_days, f0, f1):
    """Days [a, b] from fraction f0 to f1 of a cycle in whole dekads (as A2's era_rebin_0014 F3)."""
    n = int(np.rint(cycle_days / 10))
    d0, d1 = int(np.floor(f0 * n + 1e-9)), int(np.ceil(f1 * n - 1e-9))
    d1 = max(d1, d0 + 1)
    return sow + pd.Timedelta(days=10 * d0), sow + pd.Timedelta(days=10 * d1 - 1)


def heat_window(r, row, cal, variant):
    """Start and end date of the heat count for one season, and a note on its basis."""
    sow, end = r.window_start, r.window_end
    cycle = (end - sow).days
    if r.crop == "maize":
        n = min(CAP_DAYS, cycle)
        return sow, sow + pd.Timedelta(days=n - 1), f"sowing to min(150, cycle={cycle}) d"
    if r.crop == "sorghum":
        cyc, basis = cycle, "trial cycle"
        if variant == "cal_cycle" and cal is not None and pd.notna(cal["cycle_days"]):
            cyc, basis = int(cal["cycle_days"]), "calendar v7 cycle"
        a, b = dekad_window(sow, cyc, float(row.window_start_frac), float(row.window_end_frac))
        return a, b, f"{row.window_start_frac}-{row.window_end_frac} of {basis} {cyc} d, whole dekads"
    if r.crop == "pearl_millet":
        if variant == "d12_window" or cal is None or pd.isna(cal["cycle_days"]):
            return sow, end, "D12 window (onset sowing + 90 d)"
        s = pd.Timestamp(year=sow.year, month=1, day=1) + pd.Timedelta(days=int(cal["sowing_doy"]) - 1)
        a, b = dekad_window(s, int(cal["cycle_days"]), float(row.window_start_frac), float(row.window_end_frac))
        return a, b, f"calendar v7 sowing day {int(cal['sowing_doy'])}, cycle {int(cal['cycle_days'])} d"
    if r.crop == "rice":
        a = sow + pd.Timedelta(days=RICE_HEAT_WINDOW[0])
        return a, min(a + pd.Timedelta(days=RICE_HEAT_WINDOW[1] - 1), end), "0007 heat window (95, 55) d"
    return None, None, "no heat function"


def classify(ld, lh):
    """Class and tier from Ld and Lh (Lh NaN = no heat estimate) under the B2 bands."""
    f = BANDS["floor"]
    lh0 = 0.0 if pd.isna(lh) else lh
    L = 1 - (1 - ld) * (1 - lh0)
    tier = ("none" if L < f else "moderate" if L < BANDS["severe"] else "severe" if L < BANDS["extreme"]
            else "extreme")
    larger = False
    if L < f:
        cls = "none"
    elif ld >= f and lh0 >= f:
        cls = "hot_dry"
    elif lh0 >= f:
        cls = "heat"
    elif ld >= f:
        cls = "drought"
    else:
        cls, larger = ("heat" if lh0 > ld else "drought"), True
    return L, cls, tier, larger


def main():
    rows_lf = loss_rows()
    mh = rows_lf[("maize", "heat")]
    assert (mh.window_start_days, mh.window_length_days) == (0, CAP_DAYS), "maize heat window changed at PIN"
    thr = pd.read_csv(io.StringIO(at_pin("data/crop_thresholds_inputs.csv"))).set_index("commodity")
    s = pd.read_csv(C.OUT / "site_seasons.csv", parse_dates=["window_start", "window_end"])
    ox = pd.read_csv(C.OUT / "site_tmax_offsets_0010.csv").set_index(["lat", "lon"])
    on = pd.read_csv(C.OUT / "site_tmin_offsets_0027.csv").set_index(["lat", "lon"])
    cal = pd.read_csv(C.OUT / "site_calendar_v7.csv").set_index(["lat", "lon", "crop"])
    OUT.mkdir(exist_ok=True)
    recs = []
    for r in s.itertuples():
        clim = pd.read_csv(C.CLIMATE / f"{r.lat:.4f}_{r.lon:.4f}.csv", parse_dates=["date"]).set_index("date")
        w = clim.loc[r.window_start:r.window_end]
        t = thr.loc[r.crop]
        dr, hr = rows_lf[(r.crop, "drought")], rows_lf[(r.crop, "heat")]
        pre81 = r.window_start < pd.Timestamp("1981-01-01")
        rain = w["rain_era5l"].sum() if pre81 else w["rain_chirps3"].sum(min_count=1)
        ratio = rain / t["ccw_rain_low_mm"]
        excess = bool(rain > t["ccw_rain_high_mm"]) and not r.irrigated_no_drought
        o_x, se_x = ox.loc[(r.lat, r.lon), "tmax_offset_c"], ox.loc[(r.lat, r.lon), "se_c"]
        o_n, se_n = on.loc[(r.lat, r.lon), "tmin_offset_c"], on.loc[(r.lat, r.lon), "se_c"]
        se_x, se_n = (0.0 if pd.isna(se_x) else se_x), (0.0 if pd.isna(se_n) else se_n)
        c = cal.loc[(r.lat, r.lon, r.crop)] if (r.lat, r.lon, r.crop) in cal.index else None
        out = {"season_key": r.season_key, "held": r.crop in HELD, "held_reason": HELD.get(r.crop, ""),
               "rain_mm": round(float(rain), 1), "rain_source": "era5_land" if pre81 else "chirps_v3",
               "requirement_mm": t["ccw_rain_low_mm"], "rain_ratio": round(float(ratio), 3), "excess": excess,
               "climate_flag": "era5land_pre1981" if pre81 else "",
               "tmax_offset_c": o_x, "tmax_offset_se_c": se_x, "tmin_offset_c": o_n, "tmin_offset_se_c": se_n,
               "heat_form": hr.form, "heat_base_c": hr.metric_base_c,
               "loss_functions_commit": PIN, "band_set": BANDS["name"],
               "calendar_key": "" if c is None else c["calendar_key"]}
        for v in VARIANTS:
            pk = "param_high" if v == "p_high" else "param_low" if v == "p_low" else "param_central"
            ky = float(getattr(dr, pk))
            ld = 0.0 if r.irrigated_no_drought else float(np.clip(ky * (1 - ratio), 0, 1))
            lh, dd, ndays, basis = np.nan, np.nan, 0, "no heat function"
            if hr.form == "exp_dd":
                a, b, basis = heat_window(r, hr, c, v)
                hw = clim.loc[a:b]
                ndays = len(hw)
                if pre81 or v == "era5l":
                    tx, tn = hw["tmax_era5l"], hw["tmin_era5l"]
                else:
                    sx = {"se_plus": se_x, "se_minus": -se_x}.get(v, 0.0)
                    sn = {"se_plus": se_n, "se_minus": -se_n}.get(v, 0.0)
                    tx = hw["tmax_chirts"] - (o_x + sx)
                    tn = hw["tmin_chirts"] - ((o_x if v == "tmax_only" else o_n) + sn)
                dd = float(np.nansum(sine_dd(tn.to_numpy(), tx.to_numpy(), float(hr.metric_base_c))))
                lh = 1 - math.exp(-float(getattr(hr, pk)) * dd)
                if v == "main":
                    out.update({"heat_from": a.date(), "heat_to": b.date(), "heat_window_days": ndays,
                                "heat_basis": basis,
                                "tmax_mean_main": round(float(tx.mean()), 2),
                                "tmin_mean_main": round(float(tn.mean()), 2)})
                    for kk in ("moderate", "severe", "extreme"):  # descriptors (0014 point 3)
                        out[f"days_above_{kk}_main"] = int(np.nansum(tx > t[f"heat_{kk}_c"])) \
                            if pd.notna(t[f"heat_{kk}_c"]) else np.nan
            L, cls, tier, larger = classify(ld, lh)
            if cls == "heat" and excess:
                cls, tier = "excess", "none"
            out.update({f"Ld_{v}": round(ld, 4), f"Lh_{v}": np.nan if pd.isna(lh) else round(lh, 4),
                        f"dd_{v}": np.nan if pd.isna(dd) else round(dd, 2), f"L_{v}": round(L, 4),
                        f"class_{v}": cls, f"tier_{v}": tier, f"class_by_larger_{v}": larger,
                        f"normal_{v}": cls == "none" and not excess})
        vmax = hr.valid_metric_max if r.crop == "maize" else np.nan
        out["maize_heat_sahel"] = bool(r.crop == "maize" and c is not None and c["calendar_run"] == SAHEL_RUN)
        out["dd_above_valid_max"] = bool(pd.notna(vmax) and pd.notna(out["dd_main"]) and out["dd_main"] > vmax)
        out["maize_heat_pending_review"] = out["maize_heat_sahel"] or out["dd_above_valid_max"]
        recs.append(out)
    res = s.merge(pd.DataFrame(recs), on="season_key")
    res.to_csv(OUT / "season_tiers_0014.csv", index=False)
    live = res[~res["held"]]
    print("pin", PIN[:7], "| seasons", len(res), "| held", int(res["held"].sum()), "| not held", len(live))
    print(live.groupby(["crop", "class_main", "tier_main"]).size().to_string())
    print("class set by the larger component (main):", int(live["class_by_larger_main"].sum()))
    print("normal (main):", int(live["normal_main"].sum()), "of", len(live))
    print("maize heat Pending expert review: Sahel box", int(live["maize_heat_sahel"].sum()),
          "| above valid range", int(live["dd_above_valid_max"].sum()))
    return res


if __name__ == "__main__":
    main()
