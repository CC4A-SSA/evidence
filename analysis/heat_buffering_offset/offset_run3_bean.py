"""Offset run 3, common bean add-on: heat buffering m for a crop whose heat row is piecewise in window mean temperature.

Decision 0026, point 4, applied to common bean (stream B's row of 23 Dec 2026). Indicative, Pending expert review.

common_bean's heat row is not in degree days: loss = p x (T - base), 0 to 100 %, where T is the window mean of the daily
mean air temperature ((Tmin + Tmax) / 2) over the whole crop cycle. offset_run3.py handles only exp_dd forms, so this
script does the same run for that form. Cooling follows the 0015 / 0026 rule: every day's Tmax is lowered by dT and
Tmin is unchanged, so the daily mean falls by dT / 2. A sensitivity ("both") lowers Tmin too, so the mean falls by dT.

Same stores, calendar, window construction (whole dekads from the sowing dekad, 0-1 of the cycle), MapSPAM 2020
weights and tier schemes as offset_run3.py: "bands" (season-years whose control T is inside B's band for the tier,
from data/hazard_loss_rule.csv) and "loss" (draft 0014 loss bands on the control loss, 10 / 25 / 50 %).

    <cc4a-hazards>/.venv/bin/python -I offset_run3_bean.py <dekads.zarr> <calendar.zarr> <SPAM physical area CSV> \
        <region> <out.txt>
"""

from __future__ import annotations

import csv
import sys

import numpy as np
import zarr

from offset_run3 import DT, LOSS_BANDS, REPO, TIERS, crop_areas, doy_to_dekad, wq

CROP, CODE = "common_bean", "bean"


def bean_row() -> dict:
    with open(REPO / "data" / "loss_functions.csv", newline="", encoding="utf-8") as f:
        r = next(x for x in csv.DictReader(f) if x["commodity"] == CROP and x["hazard"] == "heat")
    assert r["form"] == "piecewise", r["form"]
    return {"base": float(r["metric_base_c"]), "p": (float(r["param_central"]), float(r["param_high"])),
            "win": (float(r["window_start_frac"]), float(r["window_end_frac"]))}


def bean_bands() -> dict:
    out = {}
    with open(REPO / "data" / "hazard_loss_rule.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["commodity"] == CROP and r["hazard"] == "heat":
                out[TIERS.index(r["stress_level"])] = (float(r["band_low"]), float(r["band_high"]))
    return out


def main(argv: list[str]) -> int:
    g = zarr.open_group(argv[1], mode="r")
    cal = zarr.open_group(argv[2], mode="r")
    spam, region = argv[3], argv[4]
    out = open(argv[5], "w", encoding="utf-8")
    dts = sorted({d for v in DT.values() for d in v})

    def say(t=""):
        print(t, flush=True)
        out.write(t + "\n")

    nt = g["time"].shape[0]
    years = nt // 36
    lat, lon = np.asarray(g["lat"][:]), np.asarray(g["lon"][:])
    glat, glon = np.meshgrid(lat, lon, indexing="ij")
    land = np.asarray(g["tmax_valid_days"][:36]).sum(axis=0) > 0
    for i in range(36, nt, 360):
        land |= np.asarray(g["tmax_valid_days"][i:i + 360]).sum(axis=0) > 0
    lr, bands = bean_row(), bean_bands()
    names = cal["crop"].attrs["flag_meanings"].split()
    ci = names.index(CROP)
    w_all = crop_areas(spam, glat[land], glon[land], [CODE])[CODE]
    cyc_all = np.asarray(cal["cycle_days"][ci, 0])[land].astype(float)
    sow_all = np.asarray(cal["sowing"][0])[land].astype(np.int64)
    keep = (w_all > 0) & (cyc_all > 0) & (sow_all >= 0)
    cells = np.flatnonzero(land.ravel())[keep]
    w = w_all[keep]
    n = cells.size
    C = np.rint(cyc_all[keep] / 10).astype(int)
    start = doy_to_dekad(sow_all[keep])
    mo = np.floor(lr["win"][0] * C + 1e-9).astype(int)
    mL = np.maximum(np.ceil(lr["win"][1] * C - 1e-9).astype(int) - mo, 1)
    say(f"{region}: dekads {argv[1]}; calendar {argv[2]}. ΔT {DT}. Indicative, Pending expert review.")
    say(f"\n=== {CROP}: piecewise, base {lr['base']} C, p {lr['p']} per C; window {lr['win'][0]:g}-{lr['win'][1]:g} of the "
        f"cycle (length dekads median {np.median(mL):.0f}); cells {n}, area {w.sum():,.0f} ha; bands {bands}")

    T = np.full((years, n), np.nan)
    cc = np.arange(n)
    flat = lambda x: x.reshape(x.shape[0], -1)[:, cells]  # noqa: E731
    for y in range(years):
        a, b = y * 36, min(y * 36 + 72, nt)
        cs = {}
        for k in ("tmax_sum", "tmin_sum", "tmax_valid_days", "tmin_valid_days"):
            v = flat(np.asarray(g[k][a:b])).astype(np.float64)
            if k.endswith("_sum"):
                v = np.where(v == -2147483648, 0, v) * 0.1
            cs[k] = np.concatenate([np.zeros((1, n)), np.cumsum(v, axis=0)])
        top = cs["tmax_sum"].shape[0] - 1
        i0, i1 = start + mo, start + mo + mL
        ok = (i0 >= 0) & (i1 <= top)
        j0, j1 = np.clip(i0, 0, top), np.clip(i1, 0, top)
        s = {k: cs[k][j1, cc] - cs[k][j0, cc] for k in cs}
        good = ok & (s["tmax_valid_days"] > 0) & (s["tmin_valid_days"] > 0)
        tx = s["tmax_sum"] / np.maximum(s["tmax_valid_days"], 1)
        tn = s["tmin_sum"] / np.maximum(s["tmin_valid_days"], 1)
        T[y] = np.where(good, (tx + tn) / 2, np.nan)

    ok = np.isfinite(T)
    W = np.broadcast_to(w[None, :], T.shape)
    say(f"  crop-area-years {W[ok].sum() / w.sum():.1f}; window mean T area-weighted p10 / median / p90 "
        + " / ".join(f"{x:.2f}" for x in wq(T[ok], W[ok], (0.1, 0.5, 0.9))))
    loss = lambda t, p: np.clip(p * (t - lr["base"]), 0.0, 1.0)  # noqa: E731
    for which, kname in ((0, "central p"), (1, "high p")):
        p = lr["p"][which]
        LC = loss(T, p)
        LT = {d: loss(T - d / 2, p) for d in dts}
        LTb = {d: loss(T - d, p) for d in dts}
        lband = (LC >= LOSS_BANDS[0]).astype(int) + (LC >= LOSS_BANDS[1]) + (LC >= LOSS_BANDS[2])
        say(f"  -- {kname}: mean control loss {100 * float((W[ok] * np.nan_to_num(LC)[ok]).sum() / W[ok].sum()):.1f} %")
        schemes = [("bands", lambda t: (T >= bands[t][0]) & (T <= bands[t][1]) if t in bands else np.zeros_like(ok)),
                   ("loss", lambda t: lband == t)]
        for sname, sel_of in schemes:
            for t in range(4):
                tier = ok & sel_of(t)
                share = 100 * W[tier].sum() / W[ok].sum()
                sel = tier & (np.nan_to_num(LC) >= 0.005)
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
                    parts.append(f"dT {d:g}: {m:.2f} [{p10:.2f}-{p90:.2f}] (both {mb:.2f})")
                rng = f" T {bands[t][0]:g}-{bands[t][1]:g}" if sname == "bands" and t in bands else ""
                say(f"     {sname:5s} {TIERS[t]:8s}{rng} share {share:5.1f} % | mean L_C {100 * float((ws * lcs).sum() / ws.sum()):5.1f} % | "
                    + "; ".join(parts))
    out.close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
