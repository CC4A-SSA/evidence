"""Groundnut heat: tier bands for the season degree-day row (Pete, 11 Dec 2026: "Accept as proposed").

The groundnut heat row in data/loss_functions.csv counts sine degree days above 30 C over the whole season,
from the calendar's `sowing` over the calendar cycle (128 days in both cubes; 13 whole dekads). Today's tiers
(decision 0009 T2) are counted in the crop's heat window, so the general heat bands do not fit season degree
days. As for sorghum (sorghum_wide_window.py, bands-only), this script groups season-years by today's T2 tier
and prints p25 / median / p75 of the row's metric in each tier, for the groundnut rows of
data/hazard_loss_rule.csv. It holds no data and imports nothing from cc4a-hazards; it reads that package's
stores only (zarr), read only:

    python3 -I groundnut_season_bands.py <dekads.zarr> <calendar.zarr> <SPAM physical area CSV> <sahel|kenya> <out.txt>

Today's tiers: groundnut thresholds 30 / 36.5 / 43 C (data/crop_thresholds_inputs.csv); moderate when Tmax is
at or above 30 C on at least 10 % of the window's valid days (at least 3), severe and extreme when at least 5
days reach 36.5 and 43 C (decision 0009 T2, as in sorghum_wide_window.py). Window: the calendar's groundnut
heat window, heat_start 45 d and heat_days 82 d in every cell, rounded to whole dekads from sowing: dekads
4-11 (days 40-120). It is also the crop table's window (cc4a-hazards crops.heat_window: start 35-55 d,
70-95 d long; midpoints 45 and 82.5 d). Weights: MapSPAM 2020 groundnut physical area.
"""

from __future__ import annotations

import math
import sys

import numpy as np
import zarr

from sorghum_wide_window import crop_areas, doy_to_dekad

BASE = 30.0
THR = (30.0, 36.5, 43.0)
K = (0.0013, 0.0004, 0.0022)  # central, low, high (loss_functions groundnut heat row)
VALIDITY_DD = 170  # about 20 % loss at the central k: the long-cycle range of validity


def wq(v, wt, qs):
    o = np.argsort(v)
    v, wt = v[o], wt[o]
    c = (np.cumsum(wt) - 0.5 * wt) / wt.sum()
    return [float(np.interp(q, c, v)) for q in qs]


def main(argv):
    g = zarr.open_group(argv[1], mode="r")
    cal = zarr.open_group(argv[2], mode="r")
    region = argv[4]
    out = open(argv[5], "w")

    def say(t=""):
        print(t, flush=True)
        out.write(t + "\n")

    nt = g["time"].shape[0]
    years = nt // 36
    t0 = int(np.asarray(g["time"][:1])[0])
    first_year = int(str(np.datetime64("1980-01-01") + np.timedelta64(t0, "D"))[:4])
    lat = np.asarray(g["lat"][:])
    lon = np.asarray(g["lon"][:])
    glat, glon = np.meshgrid(lat, lon, indexing="ij")
    land = np.asarray(g["tmax_valid_days"][:]).sum(axis=0) > 0
    w_all = crop_areas(argv[3], glat[land], glon[land], ["grou"])["grou"]
    names = cal["crop"].attrs["flag_meanings"].split()
    ci = names.index("groundnut")
    cyc_all = np.asarray(cal["cycle_days"][ci, 0])[land].astype(float)
    sow_all = np.asarray(cal["sowing"][0])[land].astype(np.int64)
    keep = (w_all > 0) & (cyc_all > 0) & (sow_all >= 0)
    cells = np.flatnonzero(land.ravel())[keep]
    w = w_all[keep]
    n = cells.size
    C = np.rint(cyc_all[keep] / 10).astype(int)
    hs = np.rint(np.asarray(cal["heat_start"][ci, 0])[land][keep] / 10).astype(int)
    hd = np.maximum(np.rint(np.asarray(cal["heat_days"][ci, 0])[land][keep] / 10).astype(int), 1)
    start = doy_to_dekad(sow_all[keep])
    say(f"{region}: {first_year}-{first_year + years - 1}; groundnut cells {n}, area {w.sum():,.0f} ha; "
        f"cycle {np.median(cyc_all[keep]):.0f} d median ({np.median(C)} dekads); tier window dekads "
        f"{np.median(hs):.0f}-{np.median(hs + hd) - 1:.0f} after sowing (10-90 % start {np.percentile(hs, 10):.0f}-"
        f"{np.percentile(hs, 90):.0f}, length {np.percentile(hd, 10):.0f}-{np.percentile(hd, 90):.0f})")

    ib = [float(x) for x in np.asarray(g["base"][:])].index(BASE)
    ladder = np.asarray(g["threshold"][:], dtype=np.float64)
    rungs = [int(np.flatnonzero(np.isclose(ladder, t))[0]) for t in THR]
    season = np.full((years, n), np.nan)
    days = np.full((years, n), np.nan)
    cnt = {t: np.full((years, n), np.nan) for t in THR}
    cc = np.arange(n)
    for y in range(years):
        a = y * 36
        b = min(a + 72, nt)
        flat = lambda x: x.reshape(x.shape[0], -1)[:, cells]
        dd = flat(np.asarray(g["degree_days"][a:b, ib])).astype(np.float64)
        dd = np.where(dd == 65535, 0, dd) * 0.01
        vd = flat(np.asarray(g["tmax_valid_days"][a:b])).astype(np.float64)
        hot = np.asarray(g["hot_days"][a:b])
        hot = hot.reshape(hot.shape[0], hot.shape[1], -1)[:, :, cells].astype(np.float64)
        hot[hot == 255] = 0
        cs = {"dd": dd, "vd": vd} | {t: hot[:, r, :] for t, r in zip(THR, rungs)}
        cs = {k: np.concatenate([np.zeros((1, n)), np.cumsum(v, axis=0)]) for k, v in cs.items()}
        top = cs["dd"].shape[0] - 1

        def wsum(k, off, length):
            i0 = start + off
            i1 = i0 + length
            ok = (i0 >= 0) & (i1 <= top)
            return np.where(ok, cs[k][np.clip(i1, 0, top), cc] - cs[k][np.clip(i0, 0, top), cc], np.nan)

        season[y] = wsum("dd", np.zeros(n, int), C)
        days[y] = wsum("vd", hs, hd)
        for t in THR:
            cnt[t][y] = wsum(t, hs, hd)

    ok = np.isfinite(season) & np.isfinite(days)
    need = np.maximum(np.ceil(0.10 * np.nan_to_num(days) - 1e-9), 3)
    mod = np.nan_to_num(cnt[THR[0]]) >= need
    tier = np.where(mod & (np.nan_to_num(cnt[THR[2]]) >= 5), 3,
                    np.where(mod & (np.nan_to_num(cnt[THR[1]]) >= 5), 2, mod.astype(int)))
    W = np.broadcast_to(w[None, :], season.shape)
    tot = W[ok].sum()
    say(f"  crop-area-years used: {tot / w.sum():.1f}")
    v_all = season[ok]
    say("  season DD30, all crop-area-years, 10/25/50/75/90/99 %: "
        + " / ".join(f"{q:.0f}" for q in wq(v_all, W[ok], (0.10, 0.25, 0.50, 0.75, 0.90, 0.99)))
        + f"; above {VALIDITY_DD}: {100 * W[ok][v_all > VALIDITY_DD].sum() / tot:.1f} %; mean loss at k "
        + " / ".join(f"{k}: {100 * float((W[ok] * (1 - np.exp(-k * v_all))).sum() / tot):.1f} %" for k in K))
    say("  BANDS (today's T2 tiers in the heat window; sine DD above 30 C, sowing to the calendar cycle):")
    for lev, nm in ((0, "none"), (1, "moderate"), (2, "severe"), (3, "extreme")):
        m = ok & (tier == lev)
        wt = W[m]
        if wt.sum() == 0:
            say(f"    {nm}: no season-years")
            continue
        p25, p50, p75 = wq(season[m], wt, (0.25, 0.5, 0.75))
        beyond = 100 * wt[season[m] > VALIDITY_DD].sum() / wt.sum()
        say(f"    {nm}: share {100 * wt.sum() / tot:.1f} % of crop-area-years; p25 {p25:.1f}, median {p50:.1f}, p75 {p75:.1f}; "
            f"loss at k {K[0]}: {100 * (1 - math.exp(-K[0] * p50)):.1f} % (p25-p75 {100 * (1 - math.exp(-K[0] * p25)):.1f}-"
            f"{100 * (1 - math.exp(-K[0] * p75)):.1f} %; at k {K[2]} {100 * (1 - math.exp(-K[2] * p50)):.1f} %); "
            f"beyond {VALIDITY_DD} DD: {beyond:.1f} %")
    out.close()


if __name__ == "__main__":
    main(sys.argv)
