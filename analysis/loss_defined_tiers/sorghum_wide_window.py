"""Sorghum heat: a wide, approximate flowering window as a fraction of the cycle (decision 0014 point 9).

Pete, 9 Dec 2026: keep a flowering window for sorghum, but approximate and wide, not precise. Holds no data
and imports nothing from cc4a-hazards; it reads that package's stores only (zarr), read only:

    python3 -I sorghum_wide_window.py <dekads.zarr> <calendar.zarr> <SPAM physical area CSV> \
        <hvstat data CSV> <hvstat boundary GPKG> <sahel|kenya> <out.txt> [bands-only]

With bands-only (added 10 Dec 2026) it stops after printing the T2 BANDS block: p25 / median / p75 of
sine DD in 0.5-0.9 of the cycle among season-years in each of today's T2 tiers, used for the sorghum and
pigeon pea rows of data/hazard_loss_rule.csv. The T2 tiers are counted in the loss window, 0.5-0.9 of the
cycle (Pete, 13 Dec 2026: "A: loss window"). An optional last argument "tiers-T" counts them in the
crop-table window instead (days 40-100), as the bands of 10 Dec 2026 did.

Stores used on 9 Dec 2026: Sahel dekads 8265609813f91507 with calendar e383843ec43d2cd7; Kenya dekads
f3949d0570514eac with calendar 713f2211b833bf80 (sine degree days between offset-corrected Tmin and Tmax;
calendar = cc4a-hazards 0017, proposed). First season; windows at the calendar's usual onset, the same
dekads every year in a cell (cc4a-hazards 0016). Sorghum-area weighted (MapSPAM 2020). Base 32.5 C.
Bands 10 / 25 / 50 %.

Windows, in whole dekads from the usual onset; C = calendar cycle in dekads (rint(cycle_days / 10)):
  T    today's crop-table heat window (cc4a-hazards crops: +4 dekads, 6 dekads; days 40-100), Tmax
       degree days from the hot-day ladder, k 0.01 = the current loss_functions row. Every window is also
       run on Tmax degree days at k 0.01 (today's construction) and on sine degree days (Lobell's)
  TC   the calendar's own heat window per cell (heat_start, heat_days rounded to dekads), as T
  F1   fraction 0.4-0.7 of the cycle: start floor(0.4 C), end ceil(0.7 C) (outward, so never narrower)
  F2   fraction 0.35-0.75 (width check)
  F3   fraction 0.5-0.9
  M    maturity-anchored: flowering = maturity - 32 days (the calendar's photoperiod rule, applied to every
       cell), window from 3 dekads before to 2 dekads after the flowering dekad (5 dekads)
  S    whole season, onset to the calendar cycle
Rates: k 0.01 per degree day, and for the windows the season-anchored rate k 0.01 / window share
(nominal share for F1-F3: 0.3, 0.4, 0.4; per cell 5 / C for M).
Shift test: each window moved one dekad earlier and later, same length; share of crop-area-years whose tier
changes against the unshifted window, and the mean loss.

Yield test as decision 0009 section 5 (HarvestStat main season, Sahel 'main'/'wet', Kenya 'Long'; log yield
detrended per unit with >= 10 years; Spearman rho, partial on drought loss, drought loss < 10 %; 1000
bootstrap draws over units). Rank tests do not depend on k.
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
BASE = 32.5
KY, REQ, DK = 0.9, 400.0, 11
OFF_SYSTEMS = {"irrigated", "recessional (ps)", "surface water", "dam irrigation", "parastatal recessional"}
SEASONS = {"sahel": {"main", "wet"}, "kenya": {"long"}}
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


def units_of(gpkg, lon, lat, cand, keep):
    """Return an array of fnid per cell (only for cells in cand, units in keep), even-odd test."""
    con = sqlite3.connect(f"file:{gpkg}?mode=ro", uri=True)
    table = con.execute("select table_name from gpkg_contents where data_type='features'").fetchone()[0]
    out = np.full(lon.shape, "", dtype=object)
    for fnid, blob in con.execute(f'select fnid, geom from "{table}"'):
        if fnid not in keep:
            continue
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
    cal = zarr.open_group(argv[2], mode="r")
    region = argv[6]
    out = open(argv[7], "w")
    def say(t=""):
        print(t, flush=True); out.write(t + "\n")

    nt = g["time"].shape[0]
    years = nt // 36
    t0 = int(np.asarray(g["time"][:1])[0])
    first_year = int(str(np.datetime64("1980-01-01") + np.timedelta64(t0, "D"))[:4])
    lat = np.asarray(g["lat"][:]); lon = np.asarray(g["lon"][:])
    glat, glon = np.meshgrid(lat, lon, indexing="ij")
    land = np.asarray(g["tmax_valid_days"][:]).sum(axis=0) > 0
    w_all = crop_areas(argv[3], glat[land], glon[land], ["sorg"])["sorg"]
    names = cal["crop"].attrs["flag_meanings"].split(); ci = names.index("sorghum")
    cyc_all = np.asarray(cal["cycle_days"][ci, 0])[land].astype(float)
    # windows start at sowing where the calendar has it (cc4a-hazards 0020: onset + 15 d in one-season West Africa)
    start_var = "sowing" if "sowing" in cal else "onset"
    on_all = np.asarray(cal[start_var][0])[land].astype(np.int64)
    keep = (w_all > 0) & (cyc_all > 0) & (on_all >= 0)
    cells = np.flatnonzero(land.ravel())[keep]
    w = w_all[keep]; cyc = cyc_all[keep]
    hs = np.asarray(cal["heat_start"][ci, 0])[land][keep].astype(float)
    hd = np.asarray(cal["heat_days"][ci, 0])[land][keep].astype(float)
    src = np.asarray(cal["cycle_source"][ci, 0])[land][keep]
    smean = cal["cycle_source"].attrs["flag_meanings"].split()
    usual = doy_to_dekad(on_all[keep])
    clat, clon = glat[land][keep], glon[land][keep]
    n = cells.size
    C = np.rint(cyc / 10).astype(int)
    say(f"windows start at calendar variable: {start_var}")
    say(f"{region}: {first_year}-{first_year + years - 1}; sorghum cells {n}, sorghum area {w.sum():,.0f} ha "
        f"(of {w_all.sum():,.0f} ha on land); calendar cycle rules: "
        + "; ".join(f"{smean[s]} {100 * w[src == s].sum() / w.sum():.0f} % (cycle median {np.median(cyc[src == s]):.0f} d)" for s in np.unique(src)))
    for s in np.unique(src):
        m = src == s
        say(f"  {smean[s]}: today's crop-table window days 40-100 = {np.median(40 / cyc[m]):.2f}-{np.median(100 / cyc[m]):.2f} of the cycle; "
            f"calendar heat window {np.median(hs[m]):.0f}+{np.median(hd[m]):.0f} d = {np.median(hs[m] / cyc[m]):.2f}-{np.median((hs[m] + hd[m]) / cyc[m]):.2f}; "
            f"flowering at maturity - 32 d = {np.median((cyc[m] - 32) / cyc[m]):.2f}")

    # windows: (offset dekads from onset, length dekads), per cell
    def frac(a, b):
        s = np.floor(a * C + 1e-9).astype(int); e = np.ceil(b * C - 1e-9).astype(int)
        return s, np.maximum(e - s, 1)
    fl = np.rint((cyc - 32) / 10).astype(int)
    W = {
        "T": (np.full(n, 4), np.full(n, 6)),
        "TC": (np.rint(hs / 10).astype(int), np.maximum(np.rint(hd / 10).astype(int), 1)),
        "F1 0.4-0.7": frac(0.4, 0.7),
        "F2 0.35-0.75": frac(0.35, 0.75),
        "F3 0.5-0.9": frac(0.5, 0.9),
        "M flowering -3/+2 dek": (fl - 3, np.full(n, 5)),
        "S season": (np.zeros(n, int), C),
    }
    share = {"F1 0.4-0.7": 0.3, "F2 0.35-0.75": 0.4, "F3 0.5-0.9": 0.4, "M flowering -3/+2 dek": 5 / C}
    for k_, (o, L) in W.items():
        say(f"  window {k_}: start dekad median {np.median(o):.0f} (10-90 % {np.percentile(o, 10):.0f}-{np.percentile(o, 90):.0f}), "
            f"length median {np.median(L):.0f}; share of cycle (median) {np.median(L / C):.2f}; "
            f"covers flowering (maturity - 32 d) in {100 * (w * ((o <= fl) & (fl < o + L))).sum() / w.sum():.0f} % of area")

    # per-year cumulative sums of sine DD, Tmax DD (ladder) and rain over sorghum cells
    ib = [float(x) for x in np.asarray(g["base"][:])].index(BASE)
    ladder = np.asarray(g["threshold"][:], dtype=np.float64)
    rb = int(np.flatnonzero(ladder <= BASE + 1e-9)[-1])
    steps = np.diff(np.append(ladder, ladder[-1] + 0.5))
    shifts = (-1, 0, 1)
    sine = {(k_, d): np.full((years, n), np.nan, np.float32) for k_ in W for d in shifts}
    tmx = {(k_, d): np.full((years, n), np.nan, np.float32) for k_ in W for d in shifts}
    rain = np.full((years, n), np.nan, np.float32)
    # today's T2 tiers (decision 0009), counted in the loss window 0.5-0.9 of the cycle (Pete, 13 Dec 2026,
    # "A: loss window"); "tiers-T" as the last argument counts them in the crop-table window (days 40-100)
    tier_win = "T" if argv[-1] == "tiers-T" else "F3 0.5-0.9"
    tw_o, tw_L = W[tier_win]
    say(f"  T2 tiers counted in window: {tier_win}")
    THR = (32.5, 34.75, 37.0)
    def rung(t):
        return int(np.flatnonzero(ladder <= np.floor(t * 10 + 1e-9) / 10 + 1e-9)[-1])
    t2cnt = {t: np.full((years, n), np.nan, np.float32) for t in THR}
    t2days = np.full((years, n), np.nan, np.float32)
    span = 36 + 36
    for y in range(years):
        a = y * 36; b = min(a + span, nt)
        flat = lambda x: x.reshape(x.shape[0], -1)[:, cells]
        dd = flat(np.asarray(g["degree_days"][a:b, ib])).astype(np.float32)
        dd = np.where(dd == 65535, 0, dd) * 0.01
        hot = np.asarray(g["hot_days"][a:b, rb:])
        hot = hot.reshape(hot.shape[0], hot.shape[1], -1)[:, :, cells].astype(np.float32)
        hot[hot == 255] = 0
        td = (hot * steps[rb:][None, :, None]).sum(1)
        vd = flat(np.asarray(g["tmax_valid_days"][a:b])).astype(np.float32)
        hk = {t: hot[:, rung(t) - rb, :] for t in THR}
        rr = flat(np.asarray(g["rain_sum"][a:b])).astype(np.float32)
        rr = np.where(rr < 0, 0, rr) * 0.1
        cs = {nm: np.concatenate([np.zeros((1, n)), np.cumsum(x, axis=0, dtype=np.float64)])
              for nm, x in [("dd", dd), ("td", td), ("rr", rr), ("vd", vd)] + [(f"h{t}", hk[t]) for t in THR]}
        cc = np.arange(n); top = cs["dd"].shape[0] - 1
        def wsum(nm, start, length):
            i0 = usual + start; i1 = i0 + length
            ok = (i0 >= 0) & (i1 <= top)
            return np.where(ok, cs[nm][np.clip(i1, 0, top), cc] - cs[nm][np.clip(i0, 0, top), cc], np.nan)
        for k_, (o, L) in W.items():
            for d in shifts:
                sine[(k_, d)][y] = wsum("dd", o + d, L)
                tmx[(k_, d)][y] = wsum("td", o + d, L)
        rain[y] = wsum("rr", np.zeros(n, int), np.full(n, DK))
        t2days[y] = wsum("vd", tw_o, tw_L)
        for t in THR:
            t2cnt[t][y] = wsum(f"h{t}", tw_o, tw_L)
    ld = np.clip(KY * (1 - rain / REQ), 0, 1)

    base_ok = np.isfinite(sine[("S season", 0)]) & np.isfinite(tmx[("T", 0)])
    for d in shifts:
        for k_ in W:
            base_ok &= np.isfinite(sine[(k_, d)])
    ww = np.where(base_ok, w[None, :], 0.0)
    def wm(a): return float((np.where(base_ok, np.nan_to_num(a), 0) * ww).sum() / ww.sum())
    def sh(t): return " / ".join(f"{100 * (ww * (t == k)).sum() / ww.sum():.1f}" for k in range(4))
    def diff(t1, t2): return 100 * float((ww * (t1 != t2)).sum() / ww.sum())
    say(f"  crop-area-years used: {ww.sum() / w.sum():.1f} (all windows and shifts complete)")

    # bands for hazard_loss_rule: p25 / median / p75 of sine DD (0.5-0.9 window) among season-years in each T2 tier
    need = np.maximum(np.ceil(0.10 * np.nan_to_num(t2days) - 1e-9), 3)
    mod = np.nan_to_num(t2cnt[THR[0]]) >= need
    t2 = np.where(mod & (np.nan_to_num(t2cnt[THR[2]]) >= 5), 3, np.where(mod & (np.nan_to_num(t2cnt[THR[1]]) >= 5), 2, mod.astype(int)))
    ok2 = base_ok & np.isfinite(t2days)
    def wq(v, wt, qs):
        o = np.argsort(v); v, wt = v[o], wt[o]; c = (np.cumsum(wt) - 0.5 * wt) / wt.sum()
        return [float(np.interp(q, c, v)) for q in qs]
    x = sine[("F3 0.5-0.9", 0)]
    say(f"  T2 BANDS (today's tiers counted in {tier_win}; sine DD above 32.5 C in 0.5-0.9 of the cycle):")
    for lev, nm in ((1, "moderate"), (2, "severe"), (3, "extreme")):
        m_ = ok2 & (t2 == lev)
        wt = np.broadcast_to(w[None, :], m_.shape)[m_]
        if wt.sum() == 0:
            say(f"    {nm}: no season-years"); continue
        p25, p50, p75 = wq(x[m_], wt, (0.25, 0.5, 0.75))
        say(f"    {nm}: share {100 * wt.sum() / (ww.sum()):.1f} % of crop-area-years; p25 {p25:.2f}, median {p50:.2f}, p75 {p75:.2f}; "
            f"loss at k 0.025: {100 * (1 - math.exp(-0.025 * p50)):.0f} % ({100 * (1 - math.exp(-0.025 * p25)):.0f}-{100 * (1 - math.exp(-0.0425 * p75)):.0f} %)")
    if "bands-only" in argv[8:]:
        out.close(); return

    l_cur = 1 - np.exp(-0.01 * tmx[("T", 0)]); t_cur = tier_of(l_cur)
    say("\n  window, metric, k: mean DD; mean loss; tiers none/moderate/severe/extreme; tier differs from current row; "
        "shift -1 / +1 dekad: mean loss, tier changed vs unshifted")
    rows = [("T", "Tmax DD", 0.01, tmx), ("TC", "Tmax DD", 0.01, tmx)]
    for k_ in W:
        if k_ not in ("T", "TC"):
            rows.append((k_, "Tmax DD", 0.01, tmx))
        rows.append((k_, "sine DD", 0.01, sine))
        if k_ in share:
            rows.append((k_, "sine DD", 0.01 / share[k_], sine))
    res = {}
    for k_, metric, kk, src_ in rows:
        kv = kk
        loss = {d: 1 - np.exp(-kv * src_[(k_, d)]) for d in shifts}
        t = {d: tier_of(np.nan_to_num(loss[d])) for d in shifts}
        klab = "0.01" if np.isscalar(kv) and kv == 0.01 else (f"{kv:.3f}" if np.isscalar(kv) else f"0.01 x C/5 (median {np.median(kv):.3f})")
        say(f"  {k_:22s} {metric:7s} k {klab:28s}: DD {wm(src_[(k_, 0)]):6.1f}; loss {100 * wm(loss[0]):5.1f} %; tiers {sh(t[0])}; "
            f"vs current {diff(t[0], t_cur):5.1f} %; shift -1: {100 * wm(loss[-1]):5.1f} % ({diff(t[-1], t[0]):4.1f} %), "
            f"+1: {100 * wm(loss[1]):5.1f} % ({diff(t[1], t[0]):4.1f} %)")
        res[(k_, metric, klab)] = loss[0]

    # yield test
    hv = defaultdict(lambda: [0.0, 0.0])
    with open(argv[4], newline="") as f:
        for r in csv.DictReader(f):
            if r["product"].strip().lower() != "sorghum" or r["qc_flag"] != "0":
                continue
            if r["season_name"].strip().lower() not in SEASONS[region] or r["crop_production_system"].strip().lower() in OFF_SYSTEMS:
                continue
            try:
                a_, pr = float(r["area"]), float(r["production"])
            except ValueError:
                continue
            if a_ > 0 and pr > 0:
                hv[(r["fnid"], int(r["harvest_year"]))][0] += pr
                hv[(r["fnid"], int(r["harvest_year"]))][1] += a_
    byu = defaultdict(dict)
    for (u, y), (p, a_) in hv.items():
        byu[u][y] = math.log(p / a_)
    anom = {}
    for u, ys in byu.items():
        if len(ys) < 10:
            continue
        yy = np.array(sorted(ys)); lyv = np.array([ys[y] for y in yy])
        bfit = np.polyfit(yy, lyv, 1)
        for y, v in zip(yy, lyv - np.polyval(bfit, yy)):
            anom[(u, int(y))] = float(v)
    ukeep = {u for u, _ in anom}
    unit = units_of(argv[5], clon, clat, np.ones(n, bool), ukeep) if ukeep else np.full(n, "", dtype=object)
    say(f"\n  YIELD TEST: units with >= 10 years {len(ukeep)}; sorghum cells mapped to them {int((unit != '').sum())}")
    variants = {k[0] + " (" + k[1] + ")": v for k, v in res.items() if k[2] == "0.01"}
    rows_ = []
    for u in sorted(ukeep):
        cm = unit == u
        if not cm.any():
            continue
        for yi in range(years):
            y = first_year + yi
            if (u, y) not in anom:
                continue
            wc = w[cm] * base_ok[yi, cm]
            if wc.sum() == 0:
                continue
            vals = {k: float((np.nan_to_num(v[yi, cm]) * wc).sum() / wc.sum()) for k, v in variants.items()}
            vals["ld"] = float((np.nan_to_num(ld[yi, cm]) * wc).sum() / wc.sum())
            rows_.append((u, y, anom[(u, y)], vals))
    if len(rows_) < 30:
        say(f"  too few unit-years ({len(rows_)})")
        out.close(); return
    units = sorted({r[0] for r in rows_}); U = np.array([units.index(r[0]) for r in rows_])
    A = np.array([r[2] for r in rows_]); Lv = {k: np.array([r[3][k] for r in rows_]) for k in list(variants) + ["ld"]}
    say(f"  {len(rows_)} unit-years, {len(units)} units, years {min(r[1] for r in rows_)}-{max(r[1] for r in rows_)}; rho < 0 = more loss, lower yield")
    for label, fn, sel in (("all", lambda a, b, c: spearman(a, b), np.ones(len(A), bool)),
                           ("partial on drought loss", partial_spearman, np.ones(len(A), bool)),
                           ("drought loss < 10 %", lambda a, b, c: spearman(a, b), Lv["ld"] < 0.10)):
        if sel.sum() < 30:
            say(f"    {label}: n {int(sel.sum())}, too few"); continue
        for k in variants:
            pt = fn(A[sel], Lv[k][sel], Lv["ld"][sel])
            bs = []
            for _ in range(1000):
                pick = RNG.integers(0, len(units), len(units))
                idx = np.concatenate([np.flatnonzero((U == p) & sel) for p in pick])
                if len(idx) >= 10:
                    bs.append(fn(A[idx], Lv[k][idx], Lv["ld"][idx]))
            lo, hi = np.nanpercentile(bs, [2.5, 97.5])
            say(f"    {label} (n {int(sel.sum())}), {k}: rho {pt:+.3f} ({lo:+.3f} to {hi:+.3f})")
    out.close()


if __name__ == "__main__":
    main(sys.argv)
