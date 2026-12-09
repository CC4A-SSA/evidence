"""Sahel: pearl millet and sorghum heat loss on real pipeline degree days; yield test; groundnut level check.

Decision 0014 point 9. Holds no data and imports nothing from cc4a-hazards: it reads that package's
stores only (zarr), read only. Any Python with numpy and zarr:

    python3 -I sahel_real_dd.py <dekads.zarr> <old dekads.zarr> <calendar.zarr> <SPAM physical area CSV> \
        <hvstat data CSV> <hvstat boundary GPKG> <out.txt>

Stores used on 9 Dec 2026: Sahel dekads 8265609813f91507 (sine degree days, Tmin and Tmax both offset-
corrected), calendar e383843ec43d2cd7 (cc4a-hazards 0017, proposed). Windows at the calendar's usual onset
(cc4a-hazards 0016), the same dekads every year in a cell. Crop-area weighted (MapSPAM 2020).

For each crop: season sine degree days above the base, onset to +150 days (15 dekads) and onset to the
calendar cycle (whole dekads, rounded); loss 1 - exp(-k DD) at k 0.01 and 0.017; tiers by 10 / 25 / 50 %.
Today's tiers (decision 0009, T2 thresholds): moderate when days with Tmax above heat_moderate_c in the heat
window reach 10 % of the window's days (at least 3); severe and extreme at 5 days above their thresholds
(the N1 guard is not applied). Today's metric: Tmax degree days above the base over the heat window (from
the hot-day ladder), k 0.01. Pearl millet also at bases 30 and 32.5 C as sensitivity.

Yield test as decision 0009 section 5: HarvestStat main rain-fed season, admin-unit log yields detrended
linearly per unit (>= 10 years); unit-year predicted loss = crop-area mean over cells whose centres fall in
the unit; Spearman rho, partial on drought loss, and in unit-years with drought loss under 10 %; 1000
bootstrap draws over units.

Groundnut level check: sine degree days above 35 C over the dekads 11-20 June to 11-20 November (16 dekads,
160 days; the paper's window is 10 June to 20 November), 2019 and 2020, groundnut-area weighted over
13.5-14.5 N, 16.5-14 W, and at the cells nearest Kaolack, Kaffrine and Koumpentoum.
"""

from __future__ import annotations

import csv
import math
import sqlite3
import struct
import sys
from collections import defaultdict

import numpy as np
import zarr

SPAM_STEP = 1 / 12
BANDS = (0.10, 0.25, 0.50)
RNG = np.random.default_rng(20261209)
CROPS = {
    # base, thresholds (T2), heat window (+dekads, length) as cc4a-hazards crops rounds them,
    # drought ky and requirement (mm), drought window dekads, SPAM code, calendar name
    "pearl_millet": dict(base=36.0, thr=(36.0, 39.5, 43.0), hw=(6, 5), ky=0.7, req=250.0, dk=11, code="pmil"),
    "sorghum": dict(base=32.5, thr=(32.5, 34.75, 37.0), hw=(4, 6), ky=0.9, req=400.0, dk=11, code="sorg"),
}
MAIN_SEASONS = {"main", "wet"}
OFF_SYSTEMS = {"irrigated", "recessional (ps)", "surface water", "dam irrigation", "parastatal recessional"}


def tier_of(loss):
    return (loss >= BANDS[0]).astype(np.int8) + (loss >= BANDS[1]) + (loss >= BANDS[2])


def crop_areas(path, lats, lons, codes):
    pixel = np.floor((90 - lats) / SPAM_STEP).astype(np.int64) * 10**6 + np.floor((lons + 180) / SPAM_STEP).astype(np.int64)
    keys, count = np.unique(pixel, return_counts=True)
    shared = dict(zip(keys.tolist(), count.tolist()))
    area = {}
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            k = int(np.floor((90 - float(row["y"])) / SPAM_STEP)) * 10**6 + int(np.floor((float(row["x"]) + 180) / SPAM_STEP))
            if k in shared:
                area[k] = {c: float(row[c + "_a"]) for c in codes}
    return {c: np.array([area.get(int(k), {}).get(c, 0.0) / shared[int(k)] for k in pixel]) for c in codes}


def doy_to_dekad(doy):
    ok = doy >= 0
    d = np.datetime64("2001-01-01") + np.where(ok, doy, 0).astype("timedelta64[D]")
    m = d.astype("datetime64[M]").astype(int) % 12
    day = (d - d.astype("datetime64[M]").astype("datetime64[D]")).astype(int)
    return np.where(ok, m * 3 + np.minimum(day // 10, 2), -1)


def wkb_rings(b):
    pos = 0

    def geom():
        nonlocal pos
        bo = "<" if b[pos] == 1 else ">"
        pos += 1
        (t,) = struct.unpack_from(bo + "I", b, pos); pos += 4
        dim = 3 if (t // 1000 in (1, 2) or t & 0x80000000) else 2
        t = (t & 0xFFFF) % 1000
        if t == 3:
            (nr,) = struct.unpack_from(bo + "I", b, pos); pos += 4
            for _ in range(nr):
                (npt,) = struct.unpack_from(bo + "I", b, pos); pos += 4
                xy = np.frombuffer(b, dtype=bo + "f8", count=npt * dim, offset=pos).reshape(npt, dim)
                pos += 8 * npt * dim
                yield xy[:, 0].copy(), xy[:, 1].copy()
        elif t == 6:
            (ng,) = struct.unpack_from(bo + "I", b, pos); pos += 4
            for _ in range(ng):
                yield from geom()
        else:
            raise SystemExit(f"WKB type {t}")

    yield from geom()


def units_of(gpkg, lon, lat, cand):
    """Return an array of fnid per cell (only for cells in cand), even-odd test with bounding boxes."""
    con = sqlite3.connect(f"file:{gpkg}?mode=ro", uri=True)
    table = con.execute("select table_name from gpkg_contents where data_type='features'").fetchone()[0]
    out = np.full(lon.shape, "", dtype=object)
    for fnid, blob in con.execute(f'select fnid, geom from "{table}"'):
        env = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[(blob[3] >> 1) & 7]
        rings = list(wkb_rings(memoryview(blob)[8 + env:]))
        xs = np.concatenate([r[0] for r in rings]); ys = np.concatenate([r[1] for r in rings])
        sel = np.flatnonzero(cand & (out == "") & (lon >= xs.min()) & (lon <= xs.max()) & (lat >= ys.min()) & (lat <= ys.max()))
        if not sel.size:
            continue
        px, py = lon[sel], lat[sel]
        res = np.zeros(sel.size, dtype=bool)
        for x, y in rings:
            x0, y0, x1, y1 = x[:-1], y[:-1], x[1:], y[1:]
            for k in range(len(x0)):
                c = (y0[k] > py) != (y1[k] > py)
                if c.any():
                    xi = x0[k] + (py - y0[k]) * (x1[k] - x0[k]) / (y1[k] - y0[k] + 1e-300)
                    res ^= c & (px < xi)
        out[sel[res]] = fnid
    return out


def spearman(a, b):
    return float(np.corrcoef(np.argsort(np.argsort(a)), np.argsort(np.argsort(b)))[0, 1])


def partial_spearman(a, b, c):
    ra, rb, rc = (np.argsort(np.argsort(v)).astype(float) for v in (a, b, c))
    X = np.c_[np.ones_like(rc), rc]
    res = lambda r: r - X @ np.linalg.lstsq(X, r, rcond=None)[0]
    return float(np.corrcoef(res(ra), res(rb))[0, 1])


def main(argv):
    g = zarr.open_group(argv[1], mode="r")
    old = zarr.open_group(argv[2], mode="r")
    cal = zarr.open_group(argv[3], mode="r")
    out = open(argv[7], "w")
    def say(t=""):
        print(t, flush=True); out.write(t + "\n")

    say(f"Stores: new {argv[1]}; old {argv[2]}; calendar {argv[3]}.")
    # spot-check
    rng = np.random.default_rng(1)
    nt = g["time"].shape[0]
    ts = sorted(rng.choice(nt, 8, replace=False).tolist())
    for k in ("rain_sum", "tmax_sum", "tmax_max", "tmax_valid_days"):
        same = all(np.array_equal(np.asarray(g[k][t]), np.asarray(old[k][t])) for t in ts)
        say(f"  spot-check {k} in 8 dekads: {'identical' if same else 'DIFFERS'}")
    ladder = np.asarray(g["threshold"][:], dtype=np.float64)
    same = all(np.array_equal(np.asarray(g["hot_days"][t, r]), np.asarray(old["hot_days"][t, r])) for t in ts for r in (14, 29, 40))
    say(f"  spot-check hot_days (3 rungs, 8 dekads): {'identical' if same else 'DIFFERS'}")
    valid_all = np.asarray(g["tmax_valid_days"][:]).sum(axis=0) > 0
    lat = np.asarray(g["lat"][:]); lon = np.asarray(g["lon"][:])
    glat, glon = np.meshgrid(lat, lon, indexing="ij")
    land = valid_all
    clat, clon = glat[land], glon[land]
    bases = [float(x) for x in np.asarray(g["base"][:])]
    t0 = int(np.asarray(g["time"][:1])[0])
    first_year = int(str(np.datetime64("1980-01-01") + np.timedelta64(t0, "D"))[:4])
    years = nt // 36
    r30 = int(np.flatnonzero(ladder <= 30 + 1e-9)[-1])
    # plausibility of degree_days at 30 against the ladder in 300 cells
    cells = np.argwhere(land)[rng.choice(int(land.sum()), 300, replace=False)]
    dd = np.stack([np.asarray(g["degree_days"][:, bases.index(30.0), i, j]) for i, j in cells], 1).astype(float)
    dd[dd == 65535] = np.nan; dd *= 0.01
    hot = np.stack([np.asarray(g["hot_days"][:, r30:, i, j]) for i, j in cells], 2).astype(float); hot[hot == 255] = 0
    step = np.diff(np.append(ladder[r30:], ladder[-1] + 0.5))
    tdd = (hot * step[None, :, None]).sum(1)
    say(f"  degree_days at 30 C, 300 cells x {nt} dekads: above 0 with no day above 30 C: {int(((dd > 0.05) & (hot[:, 0, :] == 0)).sum())}; "
        f"above the ladder Tmax sum: {int((dd > tdd + 0.5).sum())}; ladder/sine total {np.nansum(tdd) / np.nansum(dd):.2f}")
    del dd, hot, tdd

    areas = crop_areas(argv[4], clat, clon, ["pmil", "sorg", "grou"])
    names = cal["crop"].attrs["flag_meanings"].split()
    usual = doy_to_dekad(np.asarray(cal["onset"][0])[land].astype(np.int64))
    say(f"Sahel: {int(land.sum())} land cells, {first_year}-{first_year + years - 1}; cells with a usual onset {(usual >= 0).sum()}.")

    def window_sum(arr_fn, starts_doy_dek, off, length, dtype=np.float32):
        """Sum over dekads [start+off, start+off+length) per year and cell; arr_fn(a, b) returns array[a:b][:, land]."""
        res = np.full((years, land.sum()), np.nan, dtype=dtype)
        for y in range(years):
            a = y * 36
            blk = arr_fn(a, min(a + 36 + 20, nt))
            idx = starts_doy_dek + off
            ok = (starts_doy_dek >= 0) & (idx + length <= blk.shape[0])
            cs = np.concatenate([np.zeros((1, blk.shape[1]), np.float64), np.cumsum(blk, axis=0, dtype=np.float64)])
            ii = np.where(ok, idx, 0); cc = np.arange(blk.shape[1])
            res[y] = np.where(ok, cs[np.minimum(ii + length, cs.shape[0] - 1), cc] - cs[ii, cc], np.nan)
        return res

    def dd_fn_raw(base):
        ib = bases.index(base)
        def f(a, b):
            x = np.asarray(g["degree_days"][a:b, ib])[:, land]
            return np.where(x == 65535, 0, x).astype(np.float32) * 0.01
        return f

    def hot_fn(r):
        def f(a, b):
            x = np.asarray(g["hot_days"][a:b, r])[:, land].astype(np.float32)
            return np.where(x == 255, 0, x)
        return f

    def plain_fn(name, scale=1.0, fill=None):
        def f(a, b):
            x = np.asarray(g[name][a:b])[:, land].astype(np.float32)
            if fill is not None:
                x[x <= fill] = 0
            return x * scale
        return f

    def rung(t):
        return int(np.flatnonzero(ladder <= np.floor(t * 10 + 1e-9) / 10 + 1e-9)[-1])

    # HarvestStat units for the test
    hv = {}
    with open(argv[5], newline="") as f:
        for r in csv.DictReader(f):
            if r["season_name"].strip().lower() not in MAIN_SEASONS or r["crop_production_system"].strip().lower() in OFF_SYSTEMS:
                continue
            if r["qc_flag"] != "0":
                continue
            p = r["product"].strip().lower()
            crop = "sorghum" if p == "sorghum" else "pearl_millet" if p in ("millet", "millet (pearl)", "pearl millet") else None
            if crop is None:
                continue
            try:
                a_, pr = float(r["area"]), float(r["production"])
            except ValueError:
                continue
            if a_ > 0 and pr > 0:
                hv.setdefault(crop, defaultdict(lambda: [0.0, 0.0]))
                hv[crop][(r["fnid"], int(r["harvest_year"]))][0] += pr
                hv[crop][(r["fnid"], int(r["harvest_year"]))][1] += a_
    cand = (areas["pmil"] + areas["sorg"]) > 0
    unit = units_of(argv[6], clon, clat, cand)
    say(f"Cells with millet or sorghum area mapped to a HarvestStat unit: {int((unit != '').sum())} of {int(cand.sum())}.")

    for crop, P in CROPS.items():
        w = areas[P["code"]]
        cyc = np.asarray(cal["cycle_days"][names.index(crop), 0])[land].astype(np.float64)
        cyc_dek = np.where(cyc > 0, np.rint(cyc / 10), 15).astype(int)
        say(f"\n=== {crop}: crop area {w.sum():,.0f} ha; calendar cycle (crop-area median) {np.median(np.repeat(cyc[w > 0], 1)):.0f} d")
        # today's tiers and metric
        off, length = P["hw"]
        ndays = window_sum(plain_fn("tmax_valid_days"), usual, off, length)
        cnt = {t: window_sum(hot_fn(rung(t)), usual, off, length) for t in P["thr"]}
        need = np.maximum(np.ceil(0.10 * ndays - 1e-9), 3)
        mod = cnt[P["thr"][0]] >= need; sev = cnt[P["thr"][1]] >= 5; ext = cnt[P["thr"][2]] >= 5
        today = np.where(ext & mod, 3, np.where(sev & mod, 2, mod.astype(np.int8)))
        rb = rung(P["base"])
        tmaxdd = np.zeros_like(ndays)
        for r in range(rb, ladder.size):
            st = (ladder[r + 1] - ladder[r]) if r + 1 < ladder.size else 0.5
            tmaxdd = tmaxdd + window_sum(hot_fn(r), usual, off, length) * st
        l_today = 1 - np.exp(-0.01 * tmaxdd)
        rain = window_sum(plain_fn("rain_sum", 0.1, fill=-1e8), usual, 0, P["dk"])
        ld = np.clip(P["ky"] * (1 - rain / P["req"]), 0, 1)
        m = np.isfinite(ndays) & np.isfinite(l_today) & (w[None, :] > 0)
        ww = np.where(m, w[None, :], 0.0)
        def wm(a): return float((np.where(m, np.nan_to_num(a), 0) * ww).sum() / ww.sum())
        def sh(t): return " / ".join(f"{100 * (ww * (t == k)).sum() / ww.sum():.1f}" for k in range(4))
        say(f"  today's T2 tiers {sh(today)}; today's metric (Tmax DD above {P['base']} C, heat window, k 0.01): mean Tmax DD {wm(tmaxdd):.1f}, mean loss {100 * wm(l_today):.1f} %, as loss tiers {sh(tier_of(l_today))}")
        bases_run = [P["base"]] + ([30.0, 32.5] if crop == "pearl_millet" else [])
        res_loss = {}
        for b in bases_run:
            for wname in ("onset +150 d", "onset + calendar cycle"):
                if wname == "onset +150 d":
                    s = window_sum(dd_fn_raw(b), usual, 0, 15)
                else:
                    s = np.full((years, land.sum()), np.nan, dtype=np.float32)
                    for L in np.unique(cyc_dek):
                        sel = cyc_dek == L
                        part = window_sum(dd_fn_raw(b), np.where(sel, usual, -1), 0, int(L))
                        s[:, sel] = part[:, sel]
                for k in (0.01, 0.017):
                    l = 1 - np.exp(-k * s)
                    t = tier_of(np.nan_to_num(l))
                    say(f"  base {b} C, {wname}, k {k}: mean sine DD {wm(s):.2f}; mean loss {100 * wm(l):.1f} %; tiers {sh(t)}; "
                        f"changed vs today's T2 tiers {100 * (ww * (t != today)).sum() / ww.sum():.1f} %")
                    if k == 0.01 and wname == "onset +150 d":
                        res_loss[b] = l
        # yield test
        anom = {}
        byu = defaultdict(dict)
        for (u, y), (p, a_) in hv.get(crop, {}).items():
            byu[u][y] = math.log(p / a_)
        for u, ys in byu.items():
            if len(ys) < 10:
                continue
            yy = np.array(sorted(ys)); lyv = np.array([ys[y] for y in yy])
            bfit = np.polyfit(yy, lyv, 1)
            for y, v in zip(yy, lyv - np.polyval(bfit, yy)):
                anom[(u, int(y))] = float(v)
        variants = {f"base {b}": res_loss[b] for b in res_loss}
        variants["today"] = l_today
        rows = []
        for u in sorted({u for u, _ in anom}):
            cm = (unit == u) & (w > 0)
            if not cm.any():
                continue
            for yi in range(years):
                y = first_year + yi
                if (u, y) not in anom:
                    continue
                wc = w[cm] * np.isfinite(l_today[yi, cm])
                if wc.sum() == 0:
                    continue
                vals = {k: float((np.nan_to_num(v[yi, cm]) * wc).sum() / wc.sum()) for k, v in variants.items()}
                vals["ld"] = float((np.nan_to_num(ld[yi, cm]) * wc).sum() / wc.sum())
                rows.append((u, y, anom[(u, y)], vals))
        if len(rows) < 30:
            say(f"  YIELD TEST: too few unit-years ({len(rows)})")
            continue
        units = sorted({r[0] for r in rows}); U = np.array([units.index(r[0]) for r in rows])
        A = np.array([r[2] for r in rows]); L = {k: np.array([r[3][k] for r in rows]) for k in list(variants) + ["ld"]}
        say(f"  YIELD TEST: {len(rows)} unit-years, {len(units)} units, years {min(r[1] for r in rows)}-{max(r[1] for r in rows)}; rho < 0 = more loss, lower yield")
        for label, fn, sel in (("all", lambda a, b, c: spearman(a, b), np.ones(len(A), bool)),
                               ("partial on drought loss", partial_spearman, np.ones(len(A), bool)),
                               ("drought loss < 10 %", lambda a, b, c: spearman(a, b), L["ld"] < 0.10)):
            if sel.sum() < 30:
                say(f"    {label}: n {int(sel.sum())}, too few"); continue
            for k in variants:
                pt = fn(A[sel], L[k][sel], L["ld"][sel])
                bs = []
                for _ in range(1000):
                    pick = RNG.integers(0, len(units), len(units))
                    idx = np.concatenate([np.flatnonzero((U == p) & sel) for p in pick])
                    if len(idx) >= 10:
                        bs.append(fn(A[idx], L[k][idx], L["ld"][idx]))
                lo, hi = np.nanpercentile(bs, [2.5, 97.5])
                say(f"    {label} (n {int(sel.sum())}), {k}: rho {pt:+.3f} ({lo:+.3f} to {hi:+.3f})")

    # groundnut level check (Senegal Groundnut Basin)
    box = (clat >= 13.5) & (clat <= 14.5) & (clon >= -16.5) & (clon <= -14.0)
    say(f"\n=== Groundnut level check: cells in 13.5-14.5 N, 16.5-14 W: {int(box.sum())} (groundnut area {areas['grou'][box].sum():,.0f} ha)")
    if box.any():
        ib = bases.index(35.0)
        for y in (2019, 2020):
            a = (y - first_year) * 36 + 5 * 3 + 1
            b = (y - first_year) * 36 + 10 * 3 + 2
            x = np.asarray(g["degree_days"][a:b, ib])[:, land].astype(np.float64)
            x = np.where(x == 65535, np.nan, x) * 0.01
            s = np.nansum(x, axis=0)
            wg = areas["grou"] * box
            mean = float((s * wg).sum() / wg.sum()) if wg.sum() > 0 else float(np.nanmean(s[box]))
            q = np.nanpercentile(s[box], [10, 50, 90])
            say(f"  {y}: groundnut-area weighted DD35 {mean:.1f} (box cells 10/50/90 %: {q[0]:.1f} / {q[1]:.1f} / {q[2]:.1f}); "
                f"loss at k 0.01 {100 * (1 - math.exp(-0.01 * mean)):.1f} %, k 0.025 {100 * (1 - math.exp(-0.025 * mean)):.1f} %")
            for place, (pla, plo) in (("Kaolack", (14.15, -16.07)), ("Kaffrine", (14.10, -15.55)), ("Koumpentoum", (13.98, -14.55))):
                i = int(np.argmin((clat - pla) ** 2 + (clon - plo) ** 2))
                say(f"    {place} (cell {clat[i]:.3f}, {clon[i]:.3f}): DD35 {s[i]:.1f}")
    out.close()


if __name__ == "__main__":
    main(sys.argv)
