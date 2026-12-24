"""Tier bands for a heat row whose metric is season sine degree days from sowing over the calendar cycle.

Generalises groundnut_season_bands.py (11 Dec 2026) to any crop in the calendar. Added 15 Dec 2026 for pearl
millet (Pete, 15 Dec 2026: "Use calendar": the row counts from the calendar's sowing date over the calendar
cycle, window 0 to 1). Groups season-years by today's T2 tier (decision 0009) and prints p25 / median / p75 of the
row's metric in each tier, for data/hazard_loss_rule.csv. Holds no data and imports nothing from cc4a-hazards;
reads its stores only (zarr), read only:

    python3 -I season_dd_bands.py <dekads.zarr> <calendar.zarr> <SPAM physical area CSV> <region> <out.txt> \
        <crop> <spam code> <base C> <moderate,severe,extreme C> <k central,low,high> <tier window: cycle|heat> \
        [<break DD> <k2 central,low,high>]

With a break and second rates (exp_dd_two_slope, groundnut, Pete 15 Dec 2026) it also prints the mean loss and the
share of crop-area-years above the break under the two-slope form.

An argument window=a,b (anywhere) sums the metric over fractions a to b of the calendar cycle instead of the whole
cycle, in whole dekads rounded outwards (start floor(a C), end ceil(b C), as sorghum_wide_window.py does); tier window
"cycle" then means that same window, the row's own (Pete, 15 Dec 2026: "Own window, all"). Added for pigeon pea
(window=0.5,0.9; "Own bands", 15 Dec 2026).

An argument days=s,L (anywhere) sums the metric from s to s + L days after sowing instead, cut at maturity (Pete,
16 Dec 2026, "Cap at cycle"; maize and the general cereal rows, days=0,150). As the cc4a-hazards seasons stage (v4,
decision 0031) does it: the window opens at sowing + s and ends at sowing + min(s + L, cycle days), in days after
1 January (365-day years); a dekad counts when its midpoint falls on or after the opening and before the end. Tier
window "cycle" again means that same window.

An argument season=crop (anywhere) takes, cell by cell, the calendar season in which the crop has a cycle: season 1
where it has one there, else season 2. Without it every cell reads season 1, as before. Added 24 Dec 2026 for pigeon
pea, which cc4a-hazards calendar v15 (decision 0043; Pete, 24 Dec 2026, "Yes, season 2") sows in season 2 only in
two-season cells, leaving season 1 without a date there; reading season 1 alone would drop those cells.

Tier window "cycle": today's tiers counted over the same window as the metric, sowing to the calendar cycle
(as Pete ruled for sorghum and pigeon pea on 13 Dec 2026, "A: loss window"). "heat": counted in the calendar's
heat window (heat_start, heat_days), as groundnut_season_bands.py does. Moderate when Tmax is at or above the
moderate threshold on at least 10 % of the window's valid days (at least 3); severe and extreme when at least
5 days reach their thresholds. Weights: MapSPAM 2020 physical area of the crop.
"""

from __future__ import annotations

import math
import sys

import numpy as np
import zarr

from sorghum_wide_window import crop_areas, doy_to_dekad


def dekad_midpoints():
    """Midpoints of the dekads of two 365-day years, in days after 1 January of the first (as cc4a-hazards seasons)."""
    ml = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    mids, day = [], 0
    for _ in range(2):
        for n in ml:
            for first, length in ((0, 10), (10, 10), (20, n - 20)):
                mids.append(day + first + length / 2)
            day += n
    return np.array(mids)


def wq(v, wt, qs):
    o = np.argsort(v)
    v, wt = v[o], wt[o]
    c = (np.cumsum(wt) - 0.5 * wt) / wt.sum()
    return [float(np.interp(q, c, v)) for q in qs]


def main(argv):
    win = next((a for a in argv if a.startswith("window=")), "window=0,1")
    dwin = next((a for a in argv if a.startswith("days=")), None)
    by_crop = "season=crop" in argv
    argv = [a for a in argv if not a.startswith(("window=", "days=", "season="))]
    wa, wb = (float(x) for x in win.split("=")[1].split(","))
    g = zarr.open_group(argv[1], mode="r")
    cal = zarr.open_group(argv[2], mode="r")
    region, crop, code = argv[4], argv[6], argv[7]
    base = float(argv[8])
    thr = tuple(float(x) for x in argv[9].split(","))
    ks = tuple(float(x) for x in argv[10].split(","))
    tier_win = argv[11]
    assert tier_win in ("cycle", "heat")
    brk = float(argv[12]) if len(argv) > 13 else None
    k2s = tuple(float(x) for x in argv[13].split(",")) if brk is not None else None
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
    w_all = crop_areas(argv[3], glat[land], glon[land], [code])[code]
    names = cal["crop"].attrs["flag_meanings"].split()
    ci = names.index(crop)
    cyc2 = np.asarray(cal["cycle_days"][ci])[:, land].astype(float)
    # season index per cell: 0 everywhere, or (season=crop) the first season in which the crop has a cycle
    si = np.where(cyc2[0] > 0, 0, 1) if by_crop else np.zeros(cyc2.shape[1], dtype=int)
    pick = lambda a: np.take_along_axis(a, si[None, :], axis=0)[0]
    cyc_all = pick(cyc2)
    sow_all = pick(np.asarray(cal["sowing"][:])[:, land]).astype(np.int64)
    keep = (w_all > 0) & (cyc_all > 0) & (sow_all >= 0)
    cells = np.flatnonzero(land.ravel())[keep]
    w = w_all[keep]
    n = cells.size
    C = np.rint(cyc_all[keep] / 10).astype(int)
    start = doy_to_dekad(sow_all[keep])
    if dwin:
        ds, dl = (int(x) for x in dwin.split("=")[1].split(","))
        sow, cyc = sow_all[keep].astype(float), cyc_all[keep]
        first = sow + ds
        end = np.maximum(first, sow + np.minimum(ds + dl, cyc))
        mid = dekad_midpoints()
        i0, i1 = np.searchsorted(mid, first, side="left"), np.searchsorted(mid, end, side="left")
        start, mo, mL = i0, np.zeros_like(i0), np.maximum(i1 - i0, 1)
        wa, wb = ds, ds + dl          # labels only: days, not fractions
    else:
        mo = np.floor(wa * C + 1e-9).astype(int)
        mL = np.maximum(np.ceil(wb * C - 1e-9).astype(int) - mo, 1)
    if tier_win == "heat":
        to = np.rint(pick(np.asarray(cal["heat_start"][ci])[:, land])[keep] / 10).astype(int)
        tl = np.maximum(np.rint(pick(np.asarray(cal["heat_days"][ci])[:, land])[keep] / 10).astype(int), 1)
    else:
        to, tl = mo, mL
    if by_crop:
        say(f"season=crop: season 1 in {int((si[keep] == 0).sum())} cells ({w[si[keep] == 0].sum():,.0f} ha), "
            f"season 2 in {int((si[keep] == 1).sum())} cells ({w[si[keep] == 1].sum():,.0f} ha)")
    say(f"{region}: {first_year}-{first_year + years - 1}; {crop} cells {n}, area {w.sum():,.0f} ha; cycle "
        f"{np.median(cyc_all[keep]):.0f} d median (10-90 % {np.percentile(cyc_all[keep], 10):.0f}-"
        f"{np.percentile(cyc_all[keep], 90):.0f}); metric window {wa:g}-{wb:g} {'days, cut at the cycle' if dwin else 'of the cycle'} (dekads {np.median(mo):.0f}-"
        f"{np.median(mo + mL) - 1:.0f}); base {base} C; thresholds {thr}; tiers counted in: {tier_win} "
        f"(dekads {np.median(to):.0f}-{np.median(to + tl) - 1:.0f} after sowing, median)")

    ib = [float(x) for x in np.asarray(g["base"][:])].index(base)
    ladder = np.asarray(g["threshold"][:], dtype=np.float64)
    # rung at or below the threshold, read to 0.1 C (as sorghum_wide_window.py: 34.75 uses the 34.7 rung's ladder step)
    rungs = [int(np.flatnonzero(ladder <= np.floor(t * 10 + 1e-9) / 10 + 1e-9)[-1]) for t in thr]
    season = np.full((years, n), np.nan)
    days = np.full((years, n), np.nan)
    cnt = {t: np.full((years, n), np.nan) for t in thr}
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
        cs = {"dd": dd, "vd": vd} | {t: hot[:, r, :] for t, r in zip(thr, rungs)}
        cs = {k: np.concatenate([np.zeros((1, n)), np.cumsum(v, axis=0)]) for k, v in cs.items()}
        top = cs["dd"].shape[0] - 1

        def wsum(k, off, length):
            i0 = start + off
            i1 = i0 + length
            ok = (i0 >= 0) & (i1 <= top)
            return np.where(ok, cs[k][np.clip(i1, 0, top), cc] - cs[k][np.clip(i0, 0, top), cc], np.nan)

        season[y] = wsum("dd", mo, mL)
        days[y] = wsum("vd", to, tl)
        for t in thr:
            cnt[t][y] = wsum(t, to, tl)

    ok = np.isfinite(season) & np.isfinite(days)
    need = np.maximum(np.ceil(0.10 * np.nan_to_num(days) - 1e-9), 3)
    mod = np.nan_to_num(cnt[thr[0]]) >= need
    tier = np.where(mod & (np.nan_to_num(cnt[thr[2]]) >= 5), 3,
                    np.where(mod & (np.nan_to_num(cnt[thr[1]]) >= 5), 2, mod.astype(int)))
    W = np.broadcast_to(w[None, :], season.shape)
    tot = W[ok].sum()
    v_all = season[ok]
    say(f"  crop-area-years used: {tot / w.sum():.1f}")
    say(f"  season DD{base:g}, all crop-area-years, 10/25/50/75/90/99 %: "
        + " / ".join(f"{q:.1f}" for q in wq(v_all, W[ok], (0.10, 0.25, 0.50, 0.75, 0.90, 0.99)))
        + "; mean loss at k " + " / ".join(f"{k}: {100 * float((W[ok] * (1 - np.exp(-k * v_all))).sum() / tot):.1f} %" for k in ks))
    if brk is not None:
        say(f"  two-slope, break {brk:g}: share above the break {100 * W[ok][v_all > brk].sum() / tot:.1f} %; mean loss "
            + " / ".join(f"k1 {a} k2 {b}: {100 * float((W[ok] * (1 - np.exp(-(a * np.minimum(v_all, brk) + b * np.maximum(v_all - brk, 0))))).sum() / tot):.1f} %"
                         for a, b in zip(ks, k2s)))
    say(f"  BANDS (today's T2 tiers counted in: {tier_win}; sine DD above {base:g} C in {wa:g}-{wb:g} "
        f"{'days after sowing, cut at the cycle' if dwin else 'of the calendar cycle'}):")
    say(f"  window length, dekads (area-weighted 10/50/90 %): " + " / ".join(f"{q:.0f}" for q in wq(mL.astype(float), w, (0.1, 0.5, 0.9))))
    for lev, nm in ((0, "none"), (1, "moderate"), (2, "severe"), (3, "extreme")):
        m = ok & (tier == lev)
        wt = W[m]
        if wt.sum() == 0:
            say(f"    {nm}: no season-years")
            continue
        p25, p50, p75 = wq(season[m], wt, (0.25, 0.5, 0.75))
        say(f"    {nm}: share {100 * wt.sum() / tot:.1f} % of crop-area-years; p25 {p25:.1f}, median {p50:.1f}, p75 {p75:.1f}; "
            f"loss at k {ks[0]}: {100 * (1 - math.exp(-ks[0] * p50)):.0f} % (low {100 * (1 - math.exp(-ks[1] * p25)):.0f}, "
            f"high {100 * (1 - math.exp(-ks[2] * p75)):.0f} %)")
    out.close()


if __name__ == "__main__":
    main(sys.argv)
