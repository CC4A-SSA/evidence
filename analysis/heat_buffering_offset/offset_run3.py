"""Offset run 3: heat buffering m for practices that cool the crop by dT (draft decision 0015). Pending expert review.

Pete approved run 3 on 16 Dec 2026 ("Approve"): practices other than trees, ΔT up to 3 C, on stream B's bands,
on the cc4a-hazards calendar v7 with the separate Tmin offset (cc4a-hazards decision 0027). Replaces offset_m.py
for this run, because the loss rows now count sine degree days between Tmin and Tmax over windows set on the
calendar cycle (offset_m.py used a Tmax-only ladder, a fixed 12 C daily range and the crop-table heat windows).

Holds no data and imports nothing from cc4a-hazards; reads its stores only (zarr), read only. Needs numpy and zarr
(the cc4a-hazards virtual environment has both):

    <cc4a-hazards>/.venv/bin/python -I offset_run3.py <dekads.zarr> <calendar.zarr> <SPAM physical area CSV> \
        <region> <out.txt> [crop,crop,...]

ΔT values: OFFSET_DT, a JSON map of label to ΔT list (default {"run 3": [0.25, 0.5, 1, 2, 3]}). m for a given ΔT does
not depend on the practice, so the practice ranges are read off this grid in the note.

Per crop (data/loss_functions.csv and data/hazard_loss_rule.csv of cc4a-evidence, read at run time for the bands),
first calendar season, windows in whole dekads from the sowing dekad as season_dd_bands.py (maize: sowing to
min(150 days, cycle), dekads whose midpoint falls inside, as its days=0,150):

- control DD: the store's sine degree days above the row's base (Tmin and Tmax each corrected by its own offset),
  summed over the row's window; loss L_C from the row's form (exp_dd, or exp_dd_two_slope for groundnut);
- practice DD: every day's Tmax lowered by dT, Tmin unchanged (the 0015 rule cools the daily maximum).
  The store keeps degree days only at fixed bases, so the practice sum is rebuilt for each dekad from the Tmax
  ladder (hot_days: days with Tmax in each half-degree bin, at the bin's middle) and the dekad's mean Tmin, and
  applied as a ratio: DD_T = DD_C x rebuilt(dT) / rebuilt(0). Seasons where the rebuild gives 0 but the store
  does not keep DD_T = DD_C (no buffering; counted). A sensitivity lowers Tmin by dT too ("both").
- m = 1 - sum(w L_T) / sum(w L_C) over the season-years of a tier (w = MapSPAM 2020 physical area);
  spread = area-weighted p10-p90 of the per-season m (seasons with L_C >= 0.5 %).

Tiers, three ways:
- "T2": today's tiers (decision 0009) counted in the row's tier window, as stream B built the bands
  (moderate: Tmax at or above the moderate threshold on >= 10 % of valid days, at least 3; severe and extreme:
  >= 5 days at their thresholds);
- "bands": season-years whose control DD falls inside B's band (p25-p75) for a tier, from hazard_loss_rule.csv;
- "loss": draft 0014 loss bands on L_C, 10 / 25 / 50 % (Pete, 9 Dec 2026).
"""

from __future__ import annotations

import csv
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import zarr

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(HERE.parent / "loss_defined_tiers"))
from season_dd_bands import dekad_midpoints  # noqa: E402
from sorghum_wide_window import crop_areas, doy_to_dekad  # noqa: E402

DT = {"run 3": [0.25, 0.5, 1.0, 2.0, 3.0]}
if os.environ.get("OFFSET_DT"):
    DT = {k: [float(x) for x in v] for k, v in json.loads(os.environ["OFFSET_DT"]).items()}
LOSS_BANDS = (0.10, 0.25, 0.50)
TIERS = ("none", "moderate", "severe", "extreme")

# crop: SPAM code, metric window (frac a, b), ("days", from, length) after sowing cut at maturity, or "heat"
# (calendar heat window); tier window ("own" or "heat")
CROPS = {
    # Maize row of 16 Dec 2026 (decision 0018, Pete "Cap at cycle"): sowing to min(150 days, calendar cycle), a dekad
    # counting when its midpoint falls inside, as season_dd_bands.py days=0,150 and the cc4a-hazards seasons stage v4.
    # Rerun 17 Dec 2026. Sahel maize kept, flagged Pending expert review (Pete, 17 Dec 2026: "Keep, flag").
    "maize": ("maiz", ("days", 0, 150), "own"),
    "sorghum": ("sorg", (0.5, 0.9), "own"),
    "pigeon_pea": ("pige", (0.5, 0.9), "own"),
    "pearl_millet": ("pmil", (0.0, 1.0), "own"),
    "groundnut": ("grou", (0.0, 1.0), "heat"),
    "rice": ("rice", "heat", "heat"),
    # Soybean row of stream B, 23 Dec 2026: whole cycle, base 30 C, B's bands (decision 0026 legume rerun).
    "soybean": ("soyb", (0.0, 1.0), "own"),
}


def rows(name: str) -> list[dict]:
    with open(REPO / "data" / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def loss_row(commodity: str) -> dict:
    r = next(x for x in rows("loss_functions.csv") if x["commodity"] == commodity and x["hazard"] == "heat")
    f = lambda k: float(r[k]) if r[k] else None  # noqa: E731
    return {"form": r["form"], "base": f("metric_base_c"), "k": (f("param_central"), f("param_high")),
            "brk": f("metric_break"), "k2": (f("param2_central"), f("param2_high")), "vmax": f("valid_metric_max")}


def thresholds(commodity: str) -> tuple[float, float, float]:
    with open(REPO / "tables" / "crop_thresholds.csv", newline="", encoding="utf-8") as f:
        r = next(x for x in csv.DictReader(f) if x["commodity"] == commodity)
    return float(r["heat_moderate_c"]), float(r["heat_severe_c"]), float(r["heat_extreme_c"])


def b_bands(commodity: str) -> dict:
    out = {}
    for r in rows("hazard_loss_rule.csv"):
        if r["commodity"] == commodity and r["hazard"] == "heat" and "sine degree days" in r["unit"]:
            out[TIERS.index(r["stress_level"])] = (float(r["band_low"]), float(r["band_high"]))
    return out


def loss(dd, lr, which: int):
    k = lr["k"][which]
    if lr["form"] == "exp_dd_two_slope":
        return 1 - np.exp(-(k * np.minimum(dd, lr["brk"]) + lr["k2"][which] * np.maximum(dd - lr["brk"], 0)))
    return 1 - np.exp(-k * dd)


def above(tmin, tmax, base):
    """Sine degree days above base per day (cc4a_hazards.degree_days.above, decision 0015)."""
    mean = (tmax + tmin) / 2
    half = np.maximum((tmax - tmin) / 2, 0.0)
    crosses = (mean - half < base) & (mean + half > base)
    safe = np.where(crosses, half, 1.0)
    ang = np.arcsin(np.clip((base - mean) / safe, -1.0, 1.0))
    part = ((mean - base) * (np.pi / 2 - ang) + safe * np.cos(ang)) / np.pi
    return np.where(crosses, part, np.maximum(mean - base, 0.0))


def wq(v, wt, qs):
    o = np.argsort(v)
    v, wt = v[o], wt[o]
    c = (np.cumsum(wt) - 0.5 * wt) / wt.sum()
    return [float(np.interp(q, c, v)) for q in qs]


def main(argv: list[str]) -> int:
    g = zarr.open_group(argv[1], mode="r")
    cal = zarr.open_group(argv[2], mode="r")
    spam, region = argv[3], argv[4]
    out = open(argv[5], "w", encoding="utf-8")
    crops = argv[6].split(",") if len(argv) > 6 else list(CROPS)
    dts = sorted({d for v in DT.values() for d in v})

    def say(t=""):
        print(t, flush=True)
        out.write(t + "\n")

    nt = g["time"].shape[0]
    years = nt // 36
    t0 = int(np.asarray(g["time"][:1])[0])
    first_year = int(str(np.datetime64("1980-01-01") + np.timedelta64(t0, "D"))[:4])
    lat, lon = np.asarray(g["lat"][:]), np.asarray(g["lon"][:])
    glat, glon = np.meshgrid(lat, lon, indexing="ij")
    land = np.asarray(g["tmax_valid_days"][:36]).sum(axis=0) > 0
    for i in range(36, nt, 360):
        land |= np.asarray(g["tmax_valid_days"][i:i + 360]).sum(axis=0) > 0
    ladder = np.asarray(g["threshold"][:], dtype=np.float64)
    bases = [float(x) for x in np.asarray(g["base"][:])]
    names = cal["crop"].attrs["flag_meanings"].split()
    say(f"{region}: {first_year}-{first_year + years - 1}; dekads {argv[1]}; calendar {argv[2]}. "
        f"ΔT {DT}. Indicative, Pending expert review.")

    for crop in crops:
        code, win, tier_win = CROPS[crop]
        commodity = crop.split("_1")[0] if crop.startswith("maize") else crop
        lr = loss_row(commodity)
        base = lr["base"]
        thr = thresholds(commodity)
        bands = b_bands(commodity)
        ci = names.index(commodity)
        w_all = crop_areas(spam, glat[land], glon[land], [code])[code]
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
        if win == "heat":
            mo, mL = hs, hd
        elif win[0] == "days":
            # as season_dd_bands.py days=s,L: open at sowing + s, end at sowing + min(s + L, cycle); a dekad counts
            # when its midpoint falls on or after the opening and before the end
            sow = sow_all[keep].astype(float)
            first = sow + win[1]
            end = np.maximum(first, sow + np.minimum(win[1] + win[2], cyc_all[keep]))
            mid = dekad_midpoints()
            i0, i1 = np.searchsorted(mid, first, side="left"), np.searchsorted(mid, end, side="left")
            start, mo, mL = i0, np.zeros(n, dtype=int), np.maximum(i1 - i0, 1)
        else:
            mo = np.floor(win[0] * C + 1e-9).astype(int)
            mL = np.maximum(np.ceil(win[1] * C - 1e-9).astype(int) - mo, 1)
        to, tl = (hs, hd) if tier_win == "heat" else (mo, mL)
        ib = bases.index(base)
        lo = int(np.flatnonzero(ladder <= base + 1e-9)[-1])
        rk = list(range(lo, ladder.size))
        mids = [(ladder[k] + ladder[k + 1]) / 2 if k + 1 < ladder.size else ladder[k] + 0.5 for k in rk]
        trung = [int(np.flatnonzero(ladder <= np.floor(t * 10 + 1e-9) / 10 + 1e-9)[-1]) for t in thr]
        say(f"\n=== {crop}: base {base} C, form {lr['form']}, k {lr['k']}"
            + (f", break {lr['brk']}, k2 {lr['k2']}" if lr["brk"] else "")
            + f"; cells {n}, area {w.sum():,.0f} ha; metric window "
            + (f"calendar heat window (start dekad median {np.median(mo):.0f}, length {np.median(mL):.0f})" if win == "heat"
               else f"sowing + {win[1]} to {win[1] + win[2]} days cut at the cycle (length dekads median {np.median(mL):.0f}, "
                    f"10-90 % {np.percentile(mL, 10):.0f}-{np.percentile(mL, 90):.0f})" if win[0] == "days"
               else f"{win[0]:g}-{win[1]:g} of the cycle (dekads {np.median(mo):.0f}-{np.median(mo + mL) - 1:.0f} median)")
            + f"; tiers counted in {tier_win} window; thresholds {thr}")

        S = np.full((years, n), np.nan)
        A = {d: np.full((years, n), np.nan) for d in [0.0] + dts}
        Bo = {d: np.full((years, n), np.nan) for d in dts}
        days = np.full((years, n), np.nan)
        cnt = {t: np.full((years, n), np.nan) for t in thr}
        cc = np.arange(n)
        flat = lambda x: x.reshape(x.shape[0], -1)[:, cells]  # noqa: E731
        for y in range(years):
            a, b = y * 36, min(y * 36 + 72, nt)
            dd = flat(np.asarray(g["degree_days"][a:b, ib])).astype(np.float64)
            dd = np.where(dd == 65535, 0, dd) * 0.01
            vd = flat(np.asarray(g["tmax_valid_days"][a:b])).astype(np.float64)
            tnv = flat(np.asarray(g["tmin_valid_days"][a:b])).astype(np.float64)
            tns = flat(np.asarray(g["tmin_sum"][a:b])).astype(np.float64)
            tmin = np.where(tnv > 0, tns / np.maximum(tnv, 1) / 10, np.nan)
            hot = np.asarray(g["hot_days"][a:b, lo:])
            hot = hot.reshape(hot.shape[0], hot.shape[1], -1)[:, :, cells].astype(np.float64)
            hot[hot == 255] = 0
            reb = {d: np.zeros_like(dd) for d in [0.0] + dts}
            reb_b = {d: np.zeros_like(dd) for d in dts}
            tm = np.nan_to_num(tmin, nan=-99.0)
            for j, k in enumerate(rk):
                nk = hot[:, j] - (hot[:, j + 1] if j + 1 < len(rk) else 0)
                if not nk.any():
                    continue
                for d in [0.0] + dts:
                    reb[d] += nk * above(tm, mids[j] - d, base)
                for d in dts:
                    reb_b[d] += nk * above(tm - d, mids[j] - d, base)
            cs = {"dd": dd, "vd": vd} | {("r", d): v for d, v in reb.items()} | {("b", d): v for d, v in reb_b.items()}
            for t, r in zip(thr, trung):
                hh = np.asarray(g["hot_days"][a:b, r])
                hh = flat(hh).astype(np.float64)
                hh[hh == 255] = 0
                cs[("t", t)] = hh
            cs = {k_: np.concatenate([np.zeros((1, n)), np.cumsum(v, axis=0)]) for k_, v in cs.items()}
            top = cs["dd"].shape[0] - 1

            def wsum(key, off, length):
                i0 = start + off
                i1 = i0 + length
                ok = (i0 >= 0) & (i1 <= top)
                return np.where(ok, cs[key][np.clip(i1, 0, top), cc] - cs[key][np.clip(i0, 0, top), cc], np.nan)

            S[y] = wsum("dd", mo, mL)
            for d in A:
                A[d][y] = wsum(("r", d), mo, mL)
            for d in dts:
                Bo[d][y] = wsum(("b", d), mo, mL)
            days[y] = wsum("vd", to, tl)
            for t in thr:
                cnt[t][y] = wsum(("t", t), to, tl)

        ok = np.isfinite(S) & np.isfinite(days)
        W = np.broadcast_to(w[None, :], S.shape)
        need = np.maximum(np.ceil(0.10 * np.nan_to_num(days) - 1e-9), 3)
        mod = np.nan_to_num(cnt[thr[0]]) >= need
        t2 = np.where(mod & (np.nan_to_num(cnt[thr[2]]) >= 5), 3, np.where(mod & (np.nan_to_num(cnt[thr[1]]) >= 5), 2, mod.astype(int)))
        a0 = A[0.0]
        nobuf = ok & (S > 0) & ~(a0 > 0)
        cal_m = ok & (S > 1)
        say(f"  crop-area-years {W[ok].sum() / w.sum():.1f}; mean control DD {float((W[ok] * S[ok]).sum() / W[ok].sum()):.2f}; "
            f"rebuild check (season DD > 1): rebuilt / stored, area-weighted p10 / median / p90 "
            + (" / ".join(f"{x:.2f}" for x in wq(a0[cal_m] / S[cal_m], W[cal_m], (0.1, 0.5, 0.9))) if cal_m.any() else "n/a")
            + f"; seasons with stored DD but rebuilt 0 (kept unbuffered): {100 * W[nobuf].sum() / W[ok & (S > 0)].sum() if (ok & (S > 0)).any() else 0:.1f} % of area-years with DD")
        ratio = {d: np.where(a0 > 0, A[d] / np.where(a0 > 0, a0, 1), 1.0) for d in dts}
        ratio_b = {d: np.where(a0 > 0, Bo[d] / np.where(a0 > 0, a0, 1), 1.0) for d in dts}
        for which, kname in ((0, "central k"), (1, "high k")):
            LC = loss(S, lr, which)
            LT = {d: loss(S * np.clip(ratio[d], 0, 1), lr, which) for d in dts}
            LTb = {d: loss(S * np.clip(ratio_b[d], 0, 1), lr, which) for d in dts}
            lband = (LC >= LOSS_BANDS[0]).astype(int) + (LC >= LOSS_BANDS[1]) + (LC >= LOSS_BANDS[2])
            say(f"  -- {kname}: mean control loss {100 * float((W[ok] * LC[ok]).sum() / W[ok].sum()):.1f} % (area-weighted, all season-years)")
            vmax = lr["vmax"]
            hi = ok & (S > vmax) if vmax else np.zeros_like(ok)
            if vmax:
                say(f"     above the row's valid_metric_max ({vmax:g} DD): {100 * W[hi].sum() / W[ok].sum():.1f} % of area-years, "
                    f"{100 * float((W[hi] * LC[hi]).sum() / (W[ok] * LC[ok]).sum()):.1f} % of control loss")
            schemes = [("T2", lambda t: t2 == t), ("loss", lambda t: lband == t)]
            if bands:
                schemes.insert(1, ("bands", lambda t: (S >= bands[t][0]) & (S <= bands[t][1]) if t in bands else np.zeros_like(ok)))
            for sname, sel_of in schemes:
                for t in range(4):
                    tier = ok & sel_of(t)
                    share = 100 * W[tier].sum() / W[ok].sum()
                    sel = tier & (LC >= 0.005)
                    ws = W[sel]
                    if ws.sum() == 0:
                        say(f"     {sname:5s} {TIERS[t]:8s} share {share:5.1f} % | no season-years with loss")
                        continue
                    lcs = LC[sel]
                    parts = []
                    for d in dts:
                        m = 1 - float((ws * LT[d][sel]).sum() / (ws * lcs).sum())
                        mb = 1 - float((ws * LTb[d][sel]).sum() / (ws * lcs).sum())
                        p10, p90 = wq(1 - LT[d][sel] / lcs, ws, (0.1, 0.9))
                        # share of this m's avoided loss that comes from seasons above valid_metric_max
                        av = ws * (lcs - LT[d][sel])
                        hx = f", >{vmax:g} DD {100 * float(av[hi[sel]].sum() / av.sum()):.0f} %" if vmax and av.sum() > 0 else ""
                        parts.append(f"dT {d:g}: {m:.2f} [{p10:.2f}-{p90:.2f}] (both {mb:.2f}{hx})")
                    rng = f" DD {bands[t][0]:g}-{bands[t][1]:g}" if sname == "bands" and t in bands else ""
                    hs_ = f" ({100 * W[tier & hi].sum() / W[tier].sum():.0f} % >{vmax:g} DD)" if vmax and W[tier].sum() > 0 else ""
                    say(f"     {sname:5s} {TIERS[t]:8s}{rng} share {share:5.1f} %{hs_} | mean L_C {100 * float((ws * lcs).sum() / ws.sum()):5.1f} % | "
                        + "; ".join(parts))
    out.close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
