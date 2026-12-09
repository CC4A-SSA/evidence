"""Flowering weight on a normalised season (decision 0014 point 9; Pete's idea, tested, not decided).

Holds no data and imports nothing from cc4a-hazards: it reads that package's stores only (zarr),
read only, so it does not depend on uncommitted pipeline code. Inputs: the rebuilt Kenya dekad store
(sine degree days), the season calendar store, the onset store, MapSPAM 2020 physical area, and
HarvestStat Africa v1.2 (data table and boundary file). Any Python with numpy and zarr:

    python3 -I <this file> <dekads.zarr> <calendar.zarr> <onset.zarr> <SPAM physical area CSV> \
        <hvstat data CSV> <hvstat boundary GPKG> <out.txt>

Stores used on 9 Dec 2026: dekads f3949d0570514eac, calendar 713f2211b833bf80 (cc4a-hazards 0017,
proposed), onset 20cd46c6d112589c.

Maize, first season, degree days above 30 C (pipeline sine day between offset-corrected Tmin and
Tmax). The season is normalised to s in 0-1 over a cycle of C days from the window start. Variants
(k per degree day; season mean of the weights is 1, anchored to Lobell's 0.01 per degree day):
  W0  whole season, k 0.01 (the decided basis)
  W1  k 0.01 / 0.3 inside s 0.4-0.7, 0 elsewhere (Pete's sketch)
  W2  k 0.02 inside s 0.4-0.7, 0.01 x (1 - 0.6) / 0.7 outside (softer)
  W3  k 0.07 in 21 days centred on s 0.5, 0 elsewhere (Lobell's SI Fig. S3 silking stage)
  T   today's metric: daily Tmax minus 30 over the cc4a-hazards heat window, k 0.01 (comparator)
Cycle C: 150 days (Lobell), and the calendar's per-cell maize cycle (cc4a-hazards 0013, thermal time).
Dekads: a dekad's degree days are spread evenly over its 10 days, so a window edge inside a dekad
takes the matching fraction (the 'coarse' line instead rounds each dekad to in or out).
Placement: the calendar's usual onset (main), the onset store's mean_start, and each year's onset.

Yield test (as decision 0009 section 5): Kenya maize, HarvestStat 'Long' season, qc_flag 0,
production over area per admin unit (fnid) and year; log yield detrended linearly per unit (units with
at least 10 years). Unit-year predicted loss = crop-area-weighted mean over cells whose centres fall in
the unit. Spearman rank correlation of anomaly with each variant's loss: all unit-years; partial on
drought loss (ky 1.25, rain over 500 mm in 12 dekads from the window start); and unit-years with
drought loss under 10 %. 95 % intervals from 1000 bootstrap draws over units, also for the difference
from W0.
"""

from __future__ import annotations

import csv
import math
import sqlite3
import struct
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import zarr

# Maize heat window of cc4a-hazards (crops: start day 40-65, 50-65 days long), in dekads from the
# window start, as kenya_test.py rounds it: +5 dekads, 6 long.
HW_OFF, HW_LEN = 5, 6
SPAM_STEP = 1 / 12
NO_DATE = -32768


def crop_area(path, lats, lons, code="maiz"):
    """Physical area (ha) of one MapSPAM crop falling to each cell (cells sharing a 5' pixel split it)."""
    pixel = np.floor((90 - lats) / SPAM_STEP).astype(np.int64) * 10**6 + np.floor((lons + 180) / SPAM_STEP).astype(np.int64)
    keys, count = np.unique(pixel, return_counts=True)
    shared = dict(zip(keys.tolist(), count.tolist()))
    area = {}
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            k = int(np.floor((90 - float(row["y"])) / SPAM_STEP)) * 10**6 + int(np.floor((float(row["x"]) + 180) / SPAM_STEP))
            if k in shared:
                area[k] = float(row[code + "_a"])
    return np.array([area.get(int(k), 0.0) / shared[int(k)] for k in pixel])


def rung_at_or_below(ladder, t):
    tenths = np.floor(t * 10 + 1e-9) / 10
    return int(np.flatnonzero(ladder <= tenths + 1e-9)[-1])


def doy_to_dekad(doy):
    ok = doy >= 0
    d = np.datetime64("2001-01-01") + np.where(ok, doy, 0).astype("timedelta64[D]")
    m = d.astype("datetime64[M]").astype(int) % 12
    day = (d - d.astype("datetime64[M]").astype("datetime64[D]")).astype(int)
    return np.where(ok, m * 3 + np.minimum(day // 10, 2), -1)


def yearly_onset_dekads(onset_group, land, first_year):
    """Each season year's first-season onset as a dekad index from 1 January of first_year; -1 none."""
    years = np.asarray(onset_group["year"][:], dtype=np.int64)
    days = np.asarray(onset_group["onset"][:, 0], dtype=np.int64)[:, land]
    out = np.full((int(years[-1]) - first_year + 1, days.shape[1]), -1, dtype=np.int64)
    for i, y in enumerate(years):
        ok = days[i] != NO_DATE
        out[y - first_year, ok] = (y - first_year) * 36 + doy_to_dekad(days[i][ok])
    return out

BANDS = (0.10, 0.25, 0.50)
J = 19  # dekads gathered from the window start (190 days, covers the 179-day p95 cycle)
KY, REQ, DROUGHT_DEK = 1.25, 500.0, 12
RNG = np.random.default_rng(20261209)


def tier_of(loss):
    return (loss >= BANDS[0]).astype(np.int8) + (loss >= BANDS[1]) + (loss >= BANDS[2])


def frac(a, b, coarse=False):
    """(J, cells) share of each dekad's 10 days inside [a, b) days from the window start."""
    j = np.arange(J)[:, None] * 10.0
    f = np.clip(np.minimum(b[None, :], j + 10) - np.maximum(a[None, :], j), 0, 10) / 10.0
    return np.rint(f) if coarse else f


def variants(C, coarse=False):
    """{name: (J, cells) k per degree day} for cycle lengths C (cells)."""
    z = np.zeros_like(C)
    whole = frac(z, C, coarse)
    inner = frac(0.4 * C, 0.7 * C, coarse)
    return {
        "W0": 0.01 * whole,
        "W1": (0.01 / 0.3) * inner,
        "W2": 0.02 * inner + 0.01 * (1 - 0.3 * 2) / 0.7 * (whole - inner),
        "W3": 0.07 * frac(0.5 * C - 10.5, 0.5 * C + 10.5, coarse),
    }


def gather(cum, starts, length):
    """Window sums per (year, cell) from a cumulative (time+1, cells) array; nan where off the end."""
    n = cum.shape[0] - 1
    ok = (starts >= 0) & (starts + length <= n)
    s = np.where(ok, starts, 0)
    cells = np.arange(cum.shape[1])[None, :]
    return np.where(ok, cum[s + length, cells] - cum[s, cells], np.nan)


def gpkg_polygons(path, prefix):
    """{fnid: list of rings (lon, lat arrays)} from a GeoPackage, parsing its WKB by hand."""
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    table = con.execute("select table_name from gpkg_contents where data_type='features'").fetchone()[0]
    out = {}
    for fnid, blob in con.execute(f'select fnid, geom from "{table}" where fnid like ?', (prefix + "%",)):
        flags = blob[3]
        env = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[(flags >> 1) & 7]
        out[fnid] = list(wkb_rings(memoryview(blob)[8 + env:]))
    return out


def wkb_rings(b):
    pos = 0

    def read(fmt, n=1):
        nonlocal pos
        v = struct.unpack_from(fmt, b, pos)
        pos += struct.calcsize(fmt)
        return v

    def geom():
        nonlocal pos
        bo = "<" if b[pos] == 1 else ">"
        pos += 1
        (t,) = read(bo + "I")
        dim = 3 if (t // 1000 in (1, 2) or t & 0x80000000) else 2
        t = (t & 0xFFFF) % 1000
        if t == 3:
            (nr,) = read(bo + "I")
            for _ in range(nr):
                (npt,) = read(bo + "I")
                xy = np.frombuffer(b, dtype=bo + "f8", count=npt * dim, offset=pos).reshape(npt, dim)
                pos += 8 * npt * dim
                yield xy[:, 0].copy(), xy[:, 1].copy()
        elif t == 6:
            (ng,) = read(bo + "I")
            for _ in range(ng):
                yield from geom()
        else:
            raise SystemExit(f"WKB type {t} not handled")

    yield from geom()


def inside(lon, lat, rings):
    """Even-odd point-in-polygon over all rings (holes handled by parity)."""
    res = np.zeros(lon.shape, dtype=bool)
    for x, y in rings:
        x0, y0, x1, y1 = x[:-1], y[:-1], x[1:], y[1:]
        for k in range(len(x0)):
            c = ((y0[k] > lat) != (y1[k] > lat))
            if not c.any():
                continue
            xi = x0[k] + (lat - y0[k]) * (x1[k] - x0[k]) / (y1[k] - y0[k] + 1e-300)
            res ^= c & (lon < xi)
    return res


def spearman(a, b):
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])


def partial_spearman(a, b, c):
    ra, rb, rc = (np.argsort(np.argsort(v)).astype(float) for v in (a, b, c))
    def resid(r):
        X = np.c_[np.ones_like(rc), rc]
        return r - X @ np.linalg.lstsq(X, r, rcond=None)[0]
    return float(np.corrcoef(resid(ra), resid(rb))[0, 1])


def main(argv):
    group = zarr.open_group(argv[1], mode="r")
    cal = zarr.open_group(argv[2], mode="r")
    og = zarr.open_group(argv[3], mode="r")
    spam, hv_csv, hv_gpkg = argv[4], argv[5], argv[6]
    out = open(argv[7], "w")
    t0 = int(np.asarray(group["time"][:1])[0])
    first_year = int(str(np.datetime64("1980-01-01") + np.timedelta64(t0, "D"))[:4])
    def say(t=""):
        print(t); out.write(t + "\n")

    valid = np.asarray(group["tmax_valid_days"][:]).astype(np.int32)
    land = valid.sum(axis=0) > 0
    lat = np.asarray(group["lat"][:]); lon = np.asarray(group["lon"][:])
    glat, glon = np.meshgrid(lat, lon, indexing="ij")
    clat, clon = glat[land], glon[land]
    wt = crop_area(spam, clat, clon)
    bases = [float(x) for x in np.asarray(group["base"][:])]
    raw = np.asarray(group["degree_days"][:, bases.index(30.0)])[:, land]
    dd = np.where(raw == 65535, 0, raw).astype(np.float32) * 0.01
    del raw
    n_dek = dd.shape[0]
    rain = np.asarray(group["rain_sum"][:])[:, land].astype(np.float64)
    rain[rain < 0] = 0
    rain *= 0.1
    cum_rain = np.concatenate([np.zeros((1, rain.shape[1])), np.cumsum(rain, axis=0)])
    del rain
    # today's metric: Tmax degree days above 30 C from the hot-day ladder, over the heat window
    ladder = np.asarray(group["threshold"][:], dtype=np.float64)
    r30 = rung_at_or_below(ladder, 30.0)
    tdd = np.zeros(dd.shape, dtype=np.float32)
    for r in range(r30, ladder.size):
        step = (ladder[r + 1] - ladder[r]) if r + 1 < ladder.size else 0.5
        c = np.asarray(group["hot_days"][:, r])[:, land].astype(np.float32)
        c[c == 255] = 0
        tdd += c * step
    cum_tdd = np.concatenate([np.zeros((1, tdd.shape[1]), np.float32), np.cumsum(tdd, axis=0)])
    del tdd
    hw_off, hw_len = HW_OFF, HW_LEN

    # calendar: usual onset (season 1) and maize cycle per cell
    names = cal["crop"].attrs["flag_meanings"].split()
    cyc = np.asarray(cal["cycle_days"][names.index("maize"), 0])[land].astype(np.float64)
    cyc[cyc <= 0] = np.nan
    usual_doy = np.asarray(cal["onset"][0])[land].astype(np.int64)
    ms_doy = np.asarray(og["mean_start"][0])[land].astype(np.int64)
    yearly = yearly_onset_dekads(og, land, first_year)
    rows = np.arange(yearly.shape[0])[:, None]

    placements = {
        "usual onset (calendar, main)": np.where(doy_to_dekad(usual_doy)[None, :] >= 0, rows * 36 + doy_to_dekad(usual_doy)[None, :], -1),
        "mean_start (sensitivity)": np.where(doy_to_dekad(ms_doy)[None, :] >= 0, rows * 36 + doy_to_dekad(ms_doy)[None, :], -1),
        "each year's onset (sensitivity)": yearly,
    }
    cal_mdek = doy_to_dekad(usual_doy)
    say(f"Kenya maize, first season; {int(land.sum())} land cells; crop area {wt.sum():,.0f} ha. "
        f"Calendar maize cycle: median over maize cells {np.nanmedian(np.repeat(cyc[wt > 0], 1)):.0f} d "
        f"(cells with a cycle {np.isfinite(cyc).sum()}).")

    # cells -> HarvestStat units
    polys = gpkg_polygons(hv_gpkg, "KE")
    unit_of = np.full(clat.shape, "", dtype=object)
    for fnid, rings in polys.items():
        m = inside(clon, clat, rings) & (unit_of == "")
        unit_of[m] = fnid
    # yields: Long season, qc 0
    agg = defaultdict(lambda: [0.0, 0.0])
    with open(hv_csv, newline="") as f:
        for r in csv.DictReader(f):
            if r["country"] != "Kenya" or r["product"].strip().lower() != "maize" or r["season_name"] != "Long":
                continue
            if r["qc_flag"] != "0":
                continue
            try:
                a, p = float(r["area"]), float(r["production"])
            except ValueError:
                continue
            if a > 0 and p > 0:
                agg[(r["fnid"], int(r["harvest_year"]))][0] += p
                agg[(r["fnid"], int(r["harvest_year"]))][1] += a
    by_unit = defaultdict(dict)
    for (u, y), (p, a) in agg.items():
        by_unit[u][y] = math.log(p / a)
    anom = {}
    for u, ys in by_unit.items():
        if len(ys) < 10:
            continue
        yy = np.array(sorted(ys)); ly = np.array([ys[y] for y in yy])
        b = np.polyfit(yy, ly, 1)
        for y, v in zip(yy, ly - np.polyval(b, yy)):
            anom[(u, int(y))] = float(v)
    say(f"HarvestStat Kenya maize Long season: {len(by_unit)} units with yields, {len({u for u, _ in anom})} with >= 10 years, "
        f"{len(anom)} unit-years; cells mapped to a unit {int((unit_of != '').sum())}.")

    say(f"Stores: dekads {argv[1]}; calendar {argv[2]}; onset {argv[3]}. First year {first_year}.")
    big = np.isfinite(cyc) & (cyc > 10 * J) & (wt > 0)
    say(f"Calendar maize cycle over maize cells: 5-95 % {np.nanpercentile(cyc[wt > 0], 5):.0f}-{np.nanpercentile(cyc[wt > 0], 95):.0f} d, "
        f"max {np.nanmax(cyc[wt > 0]):.0f} d; cells longer than {10 * J} d (window truncated at {10 * J} d): {int(big.sum())} "
        f"({100 * wt[big].sum() / wt.sum():.1f} % of maize area).")
    for pname, starts in placements.items():
        say(f"\n=== Placement: {pname}")
        # gather degree days per dekad from the window start: (J, years, cells)
        G = np.full((J,) + starts.shape, np.nan, dtype=np.float32)
        cells = np.arange(starts.shape[1])[None, :]
        for j in range(J):
            idx = starts + j
            ok = (starts >= 0) & (idx < n_dek)
            G[j] = np.where(ok, dd[np.where(ok, idx, 0), cells], np.nan)
        today = 1 - np.exp(-0.01 * gather(cum_tdd, np.where(starts >= 0, starts + hw_off, -1), hw_len))
        ld = np.clip(KY * (1 - gather(cum_rain, starts, DROUGHT_DEK) / REQ), 0, 1)
        for cname, C in (("cycle 150 d", np.full(clat.shape, 150.0)), ("calendar cycle (0013)", cyc)):
            res = {}
            for coarse in (False, True):
                V = variants(np.nan_to_num(C, nan=0.0), coarse)
                for vname, K in V.items():
                    key = vname + (" coarse" if coarse else "")
                    if coarse and vname != "W1":
                        continue
                    expo = np.nansum(K[:, None, :] * G, axis=0)
                    complete = np.isfinite(G[: int(np.ceil(np.nanmax(C) / 10)) if np.isfinite(C).any() else J]).all(axis=0)
                    res[key] = np.where(complete & np.isfinite(C)[None, :] & (starts >= 0), 1 - np.exp(-expo), np.nan)
            res["T"] = today
            m = np.isfinite(res["W0"]) & np.isfinite(today) & (wt[None, :] > 0)
            w = np.where(m, wt[None, :], 0.0)
            def wm(a): return float((np.where(m, a, 0) * w).sum() / w.sum())
            def shares(t): return " / ".join(f"{100 * (w * (t == k)).sum() / w.sum():.1f}" for k in range(4))
            t0 = tier_of(np.nan_to_num(res["W0"]))
            say(f"  [{cname}]  season-years weighted {w.sum() / wt.sum():.1f} crop-area-years")
            for key in ("W0", "W1", "W1 coarse", "W2", "W3", "T"):
                tk = tier_of(np.nan_to_num(res[key]))
                say(f"    {key:10s} mean loss {100 * wm(res[key]):5.2f} %   tiers {shares(tk)}   "
                    f"tier differs from W0 {100 * (w * (tk != t0)).sum() / w.sum():5.1f} %")
            if cname != "cycle 150 d":
                continue
            # yield test: unit-year means
            yrs = first_year + np.arange(starts.shape[0])
            uy = {}
            for u in sorted({u for u, _ in anom}):
                cm = (unit_of == u) & (wt > 0)
                if not cm.any():
                    continue
                for yi, y in enumerate(yrs):
                    if (u, int(y)) not in anom:
                        continue
                    ww = wt[cm] * np.isfinite(res["W0"][yi, cm]) * np.isfinite(today[yi, cm])
                    if ww.sum() == 0:
                        continue
                    vals = {k: float((np.nan_to_num(res[k][yi, cm]) * ww).sum() / ww.sum()) for k in ("W0", "W1", "W2", "W3", "T")}
                    vals["ld"] = float((np.nan_to_num(ld[yi, cm]) * ww).sum() / ww.sum())
                    uy[(u, int(y))] = vals
            keys = sorted(uy)
            units = sorted({u for u, _ in keys})
            A = np.array([anom[k] for k in keys])
            L = {v: np.array([uy[k][v] for k in keys]) for v in ("W0", "W1", "W2", "W3", "T", "ld")}
            U = np.array([units.index(u) for u, _ in keys])
            say(f"    YIELD TEST: {len(keys)} unit-years in {len(units)} units (years {min(y for _, y in keys)}-{max(y for _, y in keys)}); "
                f"rho < 0 means more predicted loss goes with lower yield anomaly")
            dry_ok = L["ld"] < 0.10
            for label, fn, sel in (("all unit-years", lambda a, b, c: spearman(a, b), np.ones(len(A), bool)),
                                   ("partial on drought loss", partial_spearman, np.ones(len(A), bool)),
                                   ("drought loss < 10 %", lambda a, b, c: spearman(a, b), dry_ok)):
                pt = {v: fn(A[sel], L[v][sel], L["ld"][sel]) for v in ("W0", "W1", "W2", "W3", "T")}
                boots = {v: [] for v in pt}; diffs = {v: [] for v in pt}
                for _ in range(1000):
                    pick = RNG.integers(0, len(units), len(units))
                    idx = np.concatenate([np.flatnonzero((U == p) & sel) for p in pick])
                    if len(idx) < 10:
                        continue
                    b0 = fn(A[idx], L["W0"][idx], L["ld"][idx])
                    for v in pt:
                        bv = fn(A[idx], L[v][idx], L["ld"][idx]); boots[v].append(bv); diffs[v].append(bv - b0)
                say(f"      {label} (n {int(sel.sum())}):")
                for v in pt:
                    lo, hi = np.nanpercentile(boots[v], [2.5, 97.5]); dlo, dhi = np.nanpercentile(diffs[v], [2.5, 97.5])
                    say(f"        {v:3s} rho {pt[v]:+.3f} (95 % {lo:+.3f} to {hi:+.3f}); minus W0 {pt[v] - pt['W0']:+.3f} ({dlo:+.3f} to {dhi:+.3f})")
        del G
    out.close()


if __name__ == "__main__":
    main(sys.argv)
