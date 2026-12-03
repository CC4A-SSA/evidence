"""Step 3: Tmax level offset per site, then drought, heat and compound tiers per site-season.

Temperature: CHIRTS-ERA5 Tmax corrected by the cc4a-hazards 0010 (proposed) station
offsets, interpolated to the site (inverse distance, power 2, stations within 500 km);
ERA5-Land before 1981 and as the sensitivity. Rain: CHIRPS v3 from 1981, ERA5-Land before.
"""

import io
import math
import subprocess

import numpy as np
import pandas as pd

import config as C

PIN = "main"  # cc4a-evidence commit the thresholds are read from (recorded in the output)


def thresholds():
    sha = subprocess.run(["git", "-C", str(C.REPO), "rev-parse", "--short", PIN],
                         capture_output=True, text=True, check=True).stdout.strip()
    csv = subprocess.run(["git", "-C", str(C.REPO), "show", f"{PIN}:data/crop_thresholds_inputs.csv"],
                         capture_output=True, text=True, check=True).stdout
    t = pd.read_csv(io.StringIO(csv)).set_index("commodity")
    return t, sha


def haversine(lat1, lon1, lat2, lon2):
    p = np.pi / 180
    a = (np.sin((lat2 - lat1) * p / 2) ** 2
         + np.cos(lat1 * p) * np.cos(lat2 * p) * np.sin((lon2 - lon1) * p / 2) ** 2)
    return 2 * 6371 * np.arcsin(np.sqrt(a))


def site_offsets(points):
    st = pd.read_csv(C.STATIONS, dtype={"station": str})
    st = st[st["used"].astype(str) == "True"]
    rows = []
    for lat, lon in points:
        d = haversine(lat, lon, st["lat"].to_numpy(), st["lon"].to_numpy())
        near = d < 500
        i = int(np.argmin(d))
        if near.any():
            w = 1 / np.maximum(d[near], 1) ** 2
            off = float(np.sum(w * st["bias"].to_numpy()[near]) / np.sum(w))
        else:
            off = 0.0
        rows.append({"lat": lat, "lon": lon, "tmax_offset_c": round(off, 2),
                     "n_stations_500km": int(near.sum()), "nearest_station": st["name"].iloc[i],
                     "nearest_km": round(float(d[i]))})
    return pd.DataFrame(rows)


def sine_dd(tmin, tmax, base):
    """Single-sine degree days above base (Baskerville and Emin 1969), per day."""
    tmin, tmax = np.asarray(tmin, float), np.asarray(tmax, float)
    m, w = (tmax + tmin) / 2, (tmax - tmin) / 2
    out = np.where(tmin >= base, m - base, 0.0)
    part = (tmax > base) & (tmin < base) & (w > 0)
    th = np.arcsin(np.clip((base - m[part]) / w[part], -1, 1))
    out[part] = ((m[part] - base) * (math.pi / 2 - th) + w[part] * np.cos(th)) / math.pi
    return np.where(np.isnan(tmin) | np.isnan(tmax), np.nan, out)


def heat_tier(tmax, thr, rule):
    n = int(np.isfinite(tmax).sum())
    if n == 0 or pd.isna(thr["heat_moderate_c"]):
        return "unclassified", {}
    days = {k: int(np.nansum(tmax > thr[f"heat_{k}_c"])) if pd.notna(thr[f"heat_{k}_c"]) else 0
            for k in ("moderate", "severe", "extreme")}
    tier = "none"
    if days["moderate"] >= max(math.ceil(rule["share"] * n), rule["min_days"]):
        tier = "moderate"
    if days["severe"] >= rule["sev_days"] and pd.notna(thr["heat_severe_c"]):
        tier = "severe"
    if days["extreme"] >= rule["ext_days"] and pd.notna(thr["heat_extreme_c"]):
        tier = "extreme"
    return tier, days


def drought_tier(ratio):
    if pd.isna(ratio):
        return "unclassified"
    for k in ("extreme", "severe", "moderate"):
        if ratio < C.DROUGHT_EDGES[k]:
            return k
    return "none"


ORDER = {"none": 0, "moderate": 1, "severe": 2, "extreme": 3}


def compound(d, h):
    if C.COMPOUND_RULE != "0009_hot_dry":
        raise NotImplementedError(C.COMPOUND_RULE)
    if d not in ORDER or h not in ORDER or ORDER[d] == 0 or ORDER[h] == 0:
        return "none" if (d in ORDER and h in ORDER) else "unclassified"
    return max(d, h, key=ORDER.get)


VARIANTS = ("main", "off_plus_se", "off_minus_se", "chirts_raw", "era5l")


def heat_not_informative(res):
    """Per site x crop and temperature variant: a heat tier that is the same non-"none" tier in
    every season carries no contrast. Set it to "unclassified", flag it, and recompute the
    compound tier, the +/-1 SE flip and the normal flag (config.HEAT_CONSTANT_NOT_INFORMATIVE)."""
    res = res.copy()
    for k in VARIANTS:
        col = f"heat_tier_{k}"
        res[f"heat_not_informative_{k}"] = False
        for _, g in res.groupby(["lat", "lon", "crop"]):
            tiers = set(g[col])
            if len(tiers) == 1 and tiers.pop() in ("moderate", "severe", "extreme"):
                res.loc[g.index, col] = "unclassified"
                res.loc[g.index, f"heat_not_informative_{k}"] = True
    res["heat_not_informative"] = res["heat_not_informative_main"]
    res["compound_tier"] = [compound(a, b) for a, b in zip(res["drought_tier"], res["heat_tier_main"])]
    for k in ("off_plus_se", "off_minus_se"):
        res[f"compound_tier_{k}"] = [compound(a, b) for a, b in zip(res["drought_tier"], res[f"heat_tier_{k}"])]
    h = res["heat_tier_main"]
    res["heat_tier_flips_1se"] = (res["heat_tier_off_plus_se"] != h) | (res["heat_tier_off_minus_se"] != h)
    hn = h.isin(["none", "unclassified"])
    res["normal"] = np.where(res["irrigated_no_drought"], hn,
                             (res["drought_tier"] == "none") & ~res["excess"].astype(bool) & hn)
    n = res.loc[res["heat_not_informative"], ["lat", "lon", "crop"]].drop_duplicates()
    if len(n):
        print("heat tier constant (not informative):", n.to_dict("records"))
    return res


def main(rule=None):
    rule = rule or {"share": C.HEAT_MODERATE_SHARE, "min_days": C.HEAT_MODERATE_MIN_DAYS,
                    "sev_days": C.HEAT_SEVERE_DAYS,
                    "ext_days": C.HEAT_EXTREME_DAYS}
    thr, sha = thresholds()
    s = pd.read_csv(C.OUT / "site_seasons.csv", parse_dates=["window_start", "window_end"])
    # IDW offsets (first run) are kept for comparison; the 0010 regression-kriging offsets
    # (step 3a) are used when present (orchestrator, 30 Nov 2026).
    off = site_offsets(sorted({(a, b) for a, b in zip(s["lat"], s["lon"])}))
    india = s.groupby(["lat", "lon"])["region"].first()
    off["tmax_offset_c"] = [0.0 if india[(a, b)] == "India" else v
                            for a, b, v in zip(off["lat"], off["lon"], off["tmax_offset_c"])]
    off.to_csv(C.OUT / "site_tmax_offsets_idw.csv", index=False)
    k10 = C.OUT / "site_tmax_offsets_0010.csv"
    if k10.exists():
        o = pd.read_csv(k10)
        offd = {(r.lat, r.lon): r.tmax_offset_c for r in o.itertuples()}
        sed = {(r.lat, r.lon): (0.0 if pd.isna(r.se_c) else r.se_c) for r in o.itertuples()}
        offset_method = "0010_regression_kriging"
    else:
        offd = {(r.lat, r.lon): r.tmax_offset_c for r in off.itertuples()}
        sed = {k: 0.0 for k in offd}
        offset_method = "idw_flagged"
    rows = []
    for r in s.itertuples():
        clim = pd.read_csv(C.CLIMATE / f"{r.lat:.4f}_{r.lon:.4f}.csv", parse_dates=["date"]).set_index("date")
        w = clim.loc[r.window_start:r.window_end]
        t = thr.loc[r.crop]
        req_lo, req_hi = t["ccw_rain_low_mm"], t["ccw_rain_high_mm"]
        pre81 = r.window_start < pd.Timestamp("1981-01-01")
        rain = w["rain_era5l"].sum() if pre81 else w["rain_chirps3"].sum(min_count=1)
        rain_src = "era5_land" if pre81 else "chirps_v3"
        ratio = rain / req_lo
        dt_ = "unclassified" if r.irrigated_no_drought else drought_tier(ratio)
        excess = bool(rain > req_hi) and not r.irrigated_no_drought
        hw = C.HEAT_WINDOW[r.crop]
        if hw is None:
            hwin = w
        else:
            a = r.window_start + pd.Timedelta(days=hw[0])
            hwin = w.loc[a:min(a + pd.Timedelta(days=hw[1] - 1), r.window_end)]
        pre80 = r.window_start < pd.Timestamp("1981-01-01")  # CHIRTS-ERA5 mirror starts 1981
        o, se = offd[(r.lat, r.lon)], sed[(r.lat, r.lon)]
        temps = {
            "main": ((hwin["tmax_era5l"] if pre80 else hwin["tmax_chirts"] - o),
                     hwin["tmin_era5l"] if pre80 else hwin["tmin_chirts"]),
            # Stability: offset +/- 1 SE of the cell's correction (a larger offset is cooler).
            "off_plus_se": ((hwin["tmax_era5l"] if pre80 else hwin["tmax_chirts"] - (o + se)),
                            hwin["tmin_era5l"] if pre80 else hwin["tmin_chirts"]),
            "off_minus_se": ((hwin["tmax_era5l"] if pre80 else hwin["tmax_chirts"] - (o - se)),
                             hwin["tmin_era5l"] if pre80 else hwin["tmin_chirts"]),
            "chirts_raw": (hwin.get("tmax_chirts"), hwin.get("tmin_chirts")),
            "era5l": (hwin["tmax_era5l"], hwin["tmin_era5l"]),
        }
        out = {"season_key": r.season_key, "rain_mm": round(float(rain), 1), "rain_source": rain_src,
               "rain_era5l_mm": round(float(w["rain_era5l"].sum()), 1), "requirement_mm": req_lo,
               "rain_ratio": round(float(ratio), 3), "drought_tier": dt_, "excess": excess,
               "heat_window_days": len(hwin), "temp_source": "era5_land" if pre80 else "chirts_era5_corrected",
               # Heat tiers from uncorrected ERA5-Land Tmax are not comparable (orchestrator, 30 Nov).
               "climate_flag": "era5land_pre1981" if pre80 else "",
               "tmax_offset_c": o, "tmax_offset_se_c": se, "offset_method": offset_method,
               "tmax_uncorrected_no_station": r.region == "India",
               "thresholds_commit": sha}
        for k, (tx, tn) in temps.items():
            if tx is None or tx.isna().all():
                out[f"heat_tier_{k}"] = "unclassified"
                continue
            tier, days = heat_tier(tx.to_numpy(), t, rule)
            if r.crop in C.HEAT_UNCLASSIFIED:
                tier = "unclassified"
            out[f"heat_tier_{k}"] = tier
            out[f"dd_{k}"] = round(float(np.nansum(sine_dd(tn.to_numpy(), tx.to_numpy(), t["heat_moderate_c"]))), 1)
            for kk, v in days.items():
                out[f"days_{kk}_{k}"] = v
            out[f"tmax_mean_{k}"] = round(float(tx.mean()), 2)
        h = out["heat_tier_main"]
        out["compound_tier"] = compound(dt_, h)
        for k in ("off_plus_se", "off_minus_se"):
            out[f"compound_tier_{k}"] = compound(dt_, out[f"heat_tier_{k}"])
        out["heat_tier_flips_1se"] = (out["heat_tier_off_plus_se"] != h) or (out["heat_tier_off_minus_se"] != h)
        dn = dt_ in ("none",) and not excess
        hn = h in ("none", "unclassified")
        # Irrigated trials (Mbita): drought is not classified, so normal means no heat tier.
        out["normal"] = bool(hn) if r.irrigated_no_drought else bool(dn and hn)
        rows.append(out)
    res = s.merge(pd.DataFrame(rows), on="season_key")
    if C.HEAT_CONSTANT_NOT_INFORMATIVE:
        res = heat_not_informative(res)
    res.to_csv(C.OUT / "season_tiers.csv", index=False)
    print(res.groupby(["region", "drought_tier"]).size().unstack(fill_value=0))
    print(res.groupby(["heat_tier_main"]).size())
    print("normal:", int(res["normal"].sum()), "of", len(res), "| offsets:", offset_method,
          "| heat tier flips at +/-1 SE:", int(res["heat_tier_flips_1se"].sum()))
    return res


if __name__ == "__main__":
    main()
