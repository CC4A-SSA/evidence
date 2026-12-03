"""Drought tier check (decision 0009, section 4): which drought metric orders field losses
and gives a slope that matches the ky in use?

Compares three drought metrics on the same rainfed maize control-arm seasons:
  (a) rain ratio      s = max(0, 1 - P / requirement)            (decision 0001, as now)
  (b) rain over ETc   s = max(0, 1 - P / sum(Kc * ET0))           (FAO-56 Kc curve, Hargreaves ET0)
  (c) water balance   s = 1 - sum(ETa) / sum(ETc)                 (FAO-56 single-Kc bucket)
where P is window rainfall. Tiers use the same shortfall cut-offs for every metric
(decision 0001: moderate s > 0, severe s > 0.2, extreme s > 0.4).

Model: Y_ij = Yx_i * (1 - ky * s_ij) for arm i in season j, with an arm-specific potential Yx_i,
fitted by weighted least squares (each trial-season weighs 1). The fitted ky is compared with
the ky in use (maize 1.25, low 1.1) by a bootstrap over trials.

Inputs are read-only: the D12 folder (paired_seasons_classified.csv, season_tiers.csv,
climate/*.csv). Outputs and the SoilGrids cache go to --out. The input data are internal
(ERA LTE); this script holds no data and writes nothing into the repository.

Usage:
  python3 check.py --d12 <D12 folder> --out <output folder> [--boot 2000] [--seed 1]

Method choices and references: docs/decisions/0009-heat-day-rule-and-compound-class.md, section 4.
Pending expert review.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import time
import urllib.request
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

import numpy as np

KY_USE = 1.25          # maize, loss_functions central
KY_LOW = 1.10          # maize, loss_functions low
CUTS = (0.0, 0.2, 0.4)  # decision 0001 shortfall cut-offs (ratio < 1, < 0.8, < 0.6)
TIERS = ("none", "moderate", "severe", "extreme")

# FAO-56 maize (grain): stage fractions from Table 11 (20/35/40/30 d of 125 d), Kc from Table 12.
STAGE_FRAC = (20 / 125, 35 / 125, 40 / 125, 30 / 125)
KC_INI, KC_MID, KC_END = 0.30, 1.20, 0.35
P_BASE = 0.55          # FAO-56 Table 22, maize
ZR_MIN, ZR_MAX = 0.30, 1.00   # m; FAO-56 Table 22 gives 1.0-1.7 m for maize; 1.0 used
AWC_DEFAULT = 120.0    # mm per m, used when SoilGrids has no value
SPINUP_DAYS = 90
EXCLUDE_SITES_SUBSTR = ("Mbita",)  # supplemental irrigation (D12 decision 0008)


# ---------------------------------------------------------------- inputs

def read_csv(p: Path) -> list[dict]:
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


def season_set(d12: Path) -> tuple[list[dict], dict]:
    """Control-arm yields: SSA, maize, rainfed, arms with >= 4 seasons; heat-tier and
    excess seasons dropped afterwards. Returns rows and the season_tiers lookup."""
    P = read_csv(d12 / "paired_seasons_classified.csv")
    T = {r["season_key"]: r for r in read_csv(d12 / "season_tiers.csv")}
    arms: dict[tuple, dict] = defaultdict(dict)
    for r in P:
        if r["region"] != "SSA" or r["crop"] != "maize" or r["irrigated_no_drought"] == "True":
            continue
        if any(s in r["site"] for s in EXCLUDE_SITES_SUBSTR):
            continue
        arms[(r["trial_id"], r["control"])][r["season_key"]] = r
    rows = []
    for (trial, arm), seasons in arms.items():
        if len(seasons) < 4:
            continue
        for sk, r in seasons.items():
            t = T[sk]
            if t["heat_tier_main"] != "none" or t["excess"] == "True":
                continue
            rows.append({"trial_id": trial, "arm": arm, "season_key": sk, "site": r["site"],
                         "season_label": r["season_label"], "yield": float(r["yield_c"]),
                         "lat": float(t["lat"]), "lon": float(t["lon"]),
                         "start": date.fromisoformat(t["window_start"]),
                         "end": date.fromisoformat(t["window_end"]),
                         "rain_source": t["rain_source"], "rain_mm_d12": float(t["rain_mm"]),
                         "requirement": float(t["requirement_mm"]),
                         "tmax_offset": float(t["tmax_offset_c"] or 0.0),
                         "tier_d12": t["drought_tier"]})
    return rows, T


def climate_file(d12: Path, lat: float, lon: float) -> Path:
    best, bd = None, 1e9
    for f in (d12 / "climate").glob("*.csv"):
        a, b = f.stem.split("_")
        d = (float(a) - lat) ** 2 + (float(b) - lon) ** 2
        if d < bd:
            best, bd = f, d
    if bd > 0.01:
        raise ValueError(f"no climate file near {lat},{lon}")
    return best


def load_daily(p: Path) -> dict[date, dict]:
    out = {}
    for r in read_csv(p):
        out[date.fromisoformat(r["date"])] = {k: (float(v) if v not in ("", "nan", "NaN") else math.nan)
                                              for k, v in r.items() if k != "date"}
    return out


# ---------------------------------------------------------------- ET0 and soils

def ra_mm(lat_deg: float, doy: int) -> float:
    """Extraterrestrial radiation (FAO-56 eq. 21), as mm/day of evaporation (x 0.408)."""
    phi = math.radians(lat_deg)
    dr = 1 + 0.033 * math.cos(2 * math.pi * doy / 365)
    dec = 0.409 * math.sin(2 * math.pi * doy / 365 - 1.39)
    ws = math.acos(max(-1.0, min(1.0, -math.tan(phi) * math.tan(dec))))
    ra = (24 * 60 / math.pi) * 0.0820 * dr * (ws * math.sin(phi) * math.sin(dec)
                                              + math.cos(phi) * math.cos(dec) * math.sin(ws))
    return 0.408 * ra


def et0_hargreaves(tmax: float, tmin: float, lat: float, doy: int) -> float:
    """Hargreaves and Samani (1985); FAO-56 eq. 52."""
    if tmax < tmin:
        tmax, tmin = tmin, tmax
    return 0.0023 * ra_mm(lat, doy) * ((tmax + tmin) / 2 + 17.8) * math.sqrt(tmax - tmin)


def soilgrids_awc(lat: float, lon: float, cache: dict) -> tuple[float, str]:
    """Available water (mm per m) from SoilGrids 2.0 wv0033 - wv1500, depth-weighted 0-100 cm.
    Nudges to nearby pixels when the point has no value (e.g. a lake-shore pixel)."""
    key = f"{lat:.4f},{lon:.4f}"
    if key in cache:
        return cache[key]["awc"], cache[key]["src"]
    depths = ("0-5cm", "5-15cm", "15-30cm", "30-60cm", "60-100cm")
    thick = (5, 10, 15, 30, 40)
    for dlat, dlon in [(0, 0), (0.01, 0), (-0.01, 0), (0, 0.01), (0, -0.01), (0.02, 0.02), (-0.02, -0.02)]:
        q = "&".join([f"lon={lon + dlon}", f"lat={lat + dlat}", "property=wv0033", "property=wv1500",
                      *[f"depth={d}" for d in depths], "value=mean"])
        u = "https://rest.isric.org/soilgrids/v2.0/properties/query?" + q
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "evidence-scan"}), timeout=60))
        except Exception:
            time.sleep(2)
            continue
        vals = {}
        for L in d["properties"]["layers"]:
            vals[L["name"]] = [x["values"]["mean"] for x in L["depths"]]
        if all(v is not None for v in vals.get("wv0033", [None])) and all(v is not None for v in vals.get("wv1500", [None])):
            # mapped units (10^-2 cm3/cm3) * 10  ->  fraction = v / 1000
            awc = sum((a - b) / 1000 * t * 10 for a, b, t in zip(vals["wv0033"], vals["wv1500"], thick))  # mm in 0-100 cm
            src = "soilgrids" if (dlat, dlon) == (0, 0) else f"soilgrids_nudged_{dlat}_{dlon}"
            cache[key] = {"awc": round(awc, 1), "src": src}
            return cache[key]["awc"], src
        time.sleep(1)
    cache[key] = {"awc": AWC_DEFAULT, "src": "default"}
    return AWC_DEFAULT, "default"


# ---------------------------------------------------------------- metrics

def kc_curve(n: int) -> np.ndarray:
    l1, l2, l3, _ = (round(f * n) for f in STAGE_FRAC)
    kc = np.empty(n)
    for i in range(n):
        if i < l1:
            kc[i] = KC_INI
        elif i < l1 + l2:
            kc[i] = KC_INI + (KC_MID - KC_INI) * (i - l1) / max(l2, 1)
        elif i < l1 + l2 + l3:
            kc[i] = KC_MID
        else:
            kc[i] = KC_MID + (KC_END - KC_MID) * (i - l1 - l2 - l3) / max(n - l1 - l2 - l3, 1)
    return kc


def zr_curve(n: int, zr_max: float) -> np.ndarray:
    l12 = round((STAGE_FRAC[0] + STAGE_FRAC[1]) * n)
    return np.array([ZR_MIN + (zr_max - ZR_MIN) * min(i / max(l12, 1), 1.0) for i in range(n)])


def season_weather(daily: dict, s: date, e: date, rain_source: str, offset: float,
                   lat: float, temp_source: str = "chirts") -> tuple[np.ndarray, np.ndarray]:
    days = [s + timedelta(k) for k in range((e - s).days + 1)]
    rain, et0 = [], []
    rk = "rain_chirps3" if rain_source == "chirps_v3" else "rain_era5l"
    for d in days:
        w = daily[d]
        rain.append(w[rk])
        if temp_source == "chirts" and not math.isnan(w["tmax_chirts"]):
            tx, tn = w["tmax_chirts"] - offset, w["tmin_chirts"]
        else:
            tx, tn = w["tmax_era5l"], w["tmin_era5l"]
        et0.append(et0_hargreaves(tx, tn, lat, d.timetuple().tm_yday))
    return np.array(rain), np.array(et0)


def bucket(daily: dict, r: dict, et0_win: np.ndarray, awc_mm_per_m: float, zr_max: float,
           temp_source: str) -> tuple[float, float]:
    """FAO-56 single-Kc soil water balance (ch. 8): root-zone depletion Dr, Ks below RAW.
    Spin-up of 90 days before the window at Kc_ini from half-full. No runoff; water above
    field capacity drains. Returns (sum ETa, sum ETc) over the window."""
    s0 = r["start"] - timedelta(SPINUP_DAYS)
    rain_sp, et0_sp = season_weather(daily, s0, r["start"] - timedelta(1), r["rain_source"],
                                     r["tmax_offset"], r["lat"], temp_source)
    rain_w, _ = season_weather(daily, r["start"], r["end"], r["rain_source"], r["tmax_offset"],
                               r["lat"], temp_source)
    n = len(rain_w)
    kc, zr = kc_curve(n), zr_curve(n, zr_max)
    # spin-up on a bare-soil layer of ZR_MIN
    taw = awc_mm_per_m * ZR_MIN
    dr = 0.5 * taw
    for p, e0 in zip(rain_sp, et0_sp):
        dr = min(max(dr - p + KC_INI * e0 * max(0.0, (taw - dr) / taw), 0.0), taw)
    eta_sum = etc_sum = 0.0
    taw_prev = taw
    for i in range(n):
        taw = awc_mm_per_m * zr[i]
        # Roots grow into soil assumed at the same relative depletion as the current root zone
        # (conservative for seasonal climates, where the subsoil dries between seasons).
        dr = dr * taw / taw_prev
        taw_prev = taw
        etc = kc[i] * et0_win[i]
        p_adj = min(max(P_BASE + 0.04 * (5 - etc), 0.1), 0.8)
        raw = p_adj * taw
        ks = 1.0 if dr <= raw else max(0.0, (taw - dr) / ((1 - p_adj) * taw))
        eta = ks * etc
        dr = min(max(dr - rain_w[i] + eta, 0.0), taw)
        eta_sum += eta
        etc_sum += etc
    return eta_sum, etc_sum


def tier(s: float) -> str:
    if s <= CUTS[0]:
        return "none"
    if s <= CUTS[1]:
        return "moderate"
    if s <= CUTS[2]:
        return "severe"
    return "extreme"


# ---------------------------------------------------------------- fit

def fit_ky(Y: np.ndarray, S: np.ndarray, arm: np.ndarray, w: np.ndarray,
           grid=np.arange(-1.0, 4.0001, 0.005)) -> tuple[float, np.ndarray]:
    """Y = Yx_arm * (1 - ky*S), weighted LS; profile over ky with Yx closed form."""
    arms = np.unique(arm)
    best, bk, byx = 1e300, None, None
    for ky in grid:
        f = 1 - ky * S
        sse, yx = 0.0, {}
        for a in arms:
            m = arm == a
            den = np.sum(w[m] * f[m] ** 2)
            yx[a] = np.sum(w[m] * Y[m] * f[m]) / den if den > 0 else np.nan
            sse += np.sum(w[m] * (Y[m] - yx[a] * f[m]) ** 2)
        if sse < best:
            best, bk, byx = sse, ky, yx
    return float(bk), np.array([byx[a] for a in arm])


def summarise(rows: list[dict], key: str, boot: int, rng) -> dict:
    Y = np.array([r["yield"] for r in rows])
    S = np.array([r[key] for r in rows])
    arm = np.array([f'{r["trial_id"]}|{r["arm"]}' for r in rows])
    ts = np.array([f'{r["trial_id"]}|{r["season_key"]}' for r in rows])
    trial = np.array([r["trial_id"] for r in rows])
    n_in_ts = {t: int(np.sum(ts == t)) for t in np.unique(ts)}
    w = np.array([1.0 / n_in_ts[t] for t in ts])
    ky, yx = fit_ky(Y, S, arm, w)
    loss = 1 - Y / yx
    # per trial-season means (one value per trial-season)
    tsl = defaultdict(list)
    for t, l, s in zip(ts, loss, S):
        tsl[t].append((l, s))
    ts_loss = {t: (float(np.mean([a for a, _ in v])), float(v[0][1])) for t, v in tsl.items()}
    by_tier = {}
    for tr in TIERS:
        v = [(l, s) for l, s in ts_loss.values() if tier(s) == tr]
        by_tier[tr] = {"n": len(v),
                       "loss_obs": float(np.mean([a for a, _ in v])) if v else math.nan,
                       "s_mean": float(np.mean([b for _, b in v])) if v else math.nan,
                       "loss_pred_ky_use": float(KY_USE * np.mean([b for _, b in v])) if v else math.nan}
    L = np.array([a for a, _ in ts_loss.values()])
    Ss = np.array([b for _, b in ts_loss.values()])
    r = float(np.corrcoef(L, Ss)[0, 1]) if np.std(Ss) > 0 else math.nan
    # bootstrap over trials (clusters)
    trials = np.unique(trial)
    kys = []
    for _ in range(boot):
        pick = rng.choice(trials, size=len(trials), replace=True)
        idx = np.concatenate([np.where(trial == t)[0] for t in pick])
        # make arms unique per draw so a trial drawn twice gets two potentials
        arm_b = np.concatenate([np.char.add(arm[np.where(trial == t)[0]], f"#{k}") for k, t in enumerate(pick)])
        kb, _ = fit_ky(Y[idx], S[idx], arm_b, w[idx], grid=np.arange(-2.0, 6.0001, 0.02))
        kys.append(kb)
    lo, hi = (float(np.percentile(kys, 2.5)), float(np.percentile(kys, 97.5))) if kys else (math.nan, math.nan)
    tiers_present = [t for t in TIERS[1:] if by_tier[t]["n"] >= 3]
    seq = [by_tier["none"]["loss_obs"]] + [by_tier[t]["loss_obs"] for t in tiers_present]
    ordered = all(b > a for a, b in zip(seq, seq[1:])) and len(tiers_present) >= 2
    covers = lo <= KY_USE <= hi
    # robustness: leave one trial out (refit ky; with so few trials one trial can carry the slope)
    loto = {}
    for t in trials:
        m = trial != t
        loto[t] = fit_ky(Y[m], S[m], arm[m], w[m])[0]
    informative = {t: v for t, v in loto.items() if abs(v - ky) > 0.01}
    loto_min_t = min(loto, key=loto.get)
    # robust = no single trial moves the fitted ky by more than half of it
    robust = all(abs(v - ky) <= 0.5 * abs(ky) for v in loto.values())
    return {"metric": key, "n_rows": len(rows), "n_trial_seasons": len(ts_loss), "n_trials": len(trials),
            "n_trials_informative": len(informative) if informative else 0,
            "ky_fit": ky, "ky_lo95": lo, "ky_hi95": hi, "r_loss_s": r,
            "ky_loto_min": loto[loto_min_t], "ky_loto_min_trial": loto_min_t, "ky_loto_max": max(loto.values()),
            "ordered": ordered, "covers_ky_use": covers, "covers_ky_low": lo <= KY_LOW <= hi,
            "passes": bool(ordered and covers), "robust_loto": bool(robust),
            "tiers_tested": ",".join(tiers_present),
            **{f"{t}_{k}": v for t in TIERS for k, v in by_tier[t].items()}}


# ---------------------------------------------------------------- main

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--d12", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--boot", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(a.seed)
    rows, _ = season_set(a.d12)

    cache_p = a.out / "soilgrids_awc_cache.json"
    cache = json.loads(cache_p.read_text()) if cache_p.exists() else {}
    daily_cache: dict[Path, dict] = {}
    for r in rows:
        f = climate_file(a.d12, r["lat"], r["lon"])
        daily = daily_cache.setdefault(f, load_daily(f))
        rain, et0 = season_weather(daily, r["start"], r["end"], r["rain_source"], r["tmax_offset"], r["lat"])
        _, et0_e5 = season_weather(daily, r["start"], r["end"], r["rain_source"], r["tmax_offset"], r["lat"], "era5l")
        etc = float(np.sum(kc_curve(len(rain)) * et0))
        etc_e5 = float(np.sum(kc_curve(len(rain)) * et0_e5))
        P = float(np.sum(rain))
        awc, src = soilgrids_awc(r["lat"], r["lon"], cache)
        r.update({"rain_mm": round(P, 1), "et0_mm": round(float(np.sum(et0)), 1), "etc_mm": round(etc, 1),
                  "etc_era5l_mm": round(etc_e5, 1), "awc_mm_per_m": awc, "awc_source": src,
                  "s_a_rain_ratio": max(0.0, 1 - P / r["requirement"]),
                  "s_b_rain_etc": max(0.0, 1 - P / etc),
                  "s_b_rain_etc_era5l": max(0.0, 1 - P / etc_e5)})
        for tag, awc_v, zr, ts in [("s_c_bucket", awc, ZR_MAX, "chirts"),
                                   ("s_c_bucket_awc_default", AWC_DEFAULT, ZR_MAX, "chirts"),
                                   ("s_c_bucket_zr15", awc, 1.5, "chirts"),
                                   ("s_c_bucket_era5l", awc, ZR_MAX, "era5l")]:
            e_w = et0 if ts == "chirts" else et0_e5
            eta_s, etc_s = bucket(daily, r, e_w, awc_v, zr, ts)
            r[tag] = max(0.0, 1 - eta_s / etc_s)
    cache_p.write_text(json.dumps(cache, indent=1))

    keys = ["s_a_rain_ratio", "s_b_rain_etc", "s_c_bucket",
            "s_b_rain_etc_era5l", "s_c_bucket_awc_default", "s_c_bucket_zr15", "s_c_bucket_era5l"]
    res = [summarise(rows, k, a.boot, rng) for k in keys]

    cols = ["trial_id", "arm", "site", "season_label", "season_key", "yield", "rain_mm", "rain_mm_d12",
            "requirement", "et0_mm", "etc_mm", "etc_era5l_mm", "awc_mm_per_m", "awc_source", "tier_d12", *keys]
    with open(a.out / "season_metrics.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    with open(a.out / "metric_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(res[0].keys()))
        w.writeheader()
        for x in res:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in x.items()})
    for x in res:
        print(f'{x["metric"]:24s} ky {x["ky_fit"]:.2f} [{x["ky_lo95"]:.2f}, {x["ky_hi95"]:.2f}] r {x["r_loss_s"]:.2f} '
              f'ordered {x["ordered"]} covers {x["covers_ky_use"]} loto {x["ky_loto_min"]:.2f}({x["ky_loto_min_trial"]})-{x["ky_loto_max"]:.2f} robust {x["robust_loto"]} | '
              + " ".join(f'{t}:{x[t + "_n"]}/{x[t + "_loss_obs"]:.2f}/{x[t + "_loss_pred_ky_use"]:.2f}' for t in TIERS))


if __name__ == "__main__":
    main()
