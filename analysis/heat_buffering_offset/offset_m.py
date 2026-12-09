"""Indicative heat buffering from tree cooling (draft decision 0015). Pending expert review.

Holds no data. Reads the cc4a-hazards dekad and onset stores read only, through that package,
in the same way as ../loss_defined_tiers/kenya_test.py (stream B). Run from the cc4a-hazards folder:

    cd <cc4a-hazards>
    CC4A_HAZARDS_DATA=<cc4a-hazards>/data .venv/bin/python <this file> runs/kenya.yaml <spam2020V1r2_SSA_A_TA.csv> <out.txt>

For each crop with an exp_dd heat function and a heat window in cc4a-hazards (maize, sorghum,
pearl millet), per cell and season year (first season, window from that year's onset):

- control degree days DD_C above the crop's base (heat_moderate_c) over the heat window, from the
  hot-day counts on the half-degree Tmax ladder; loss L_C = 1 - exp(-k DD_C);
- practice degree days with every day's Tmax lowered by dT: DD_T = degree days above base + dT
  (interpolated between ladder rungs); L_T likewise; m = 1 - L_T / L_C.

Two degree-day bases:
- "tmax" (main): sum of (Tmax - base) over days, as the pipeline and today's tiers use;
- "sine" (sensitivity): a sinusoidal day between Tmax - 12 C and Tmax, as Lobell et al. 2011
  integrate within the day; the offset is applied to Tmax before the integration.

Tiers: today's tier (decision 0009: moderate at 10 % of window days, at least 3; severe and
extreme at 5 days; same rule as kenya_test.py) and the loss bands of draft 0014 on L_C
(0.5 / 25 / 50 %).

m by tier = 1 - sum(w L_T) / sum(w L_C) over seasons in the tier (w = crop physical area);
spread = area-weighted 10th and 90th percentiles of the per-season m (seasons with L_C >= 0.5 %).
Bands default to 0014 B2 (10 / 25 / 50 %); OFFSET_BANDS and OFFSET_DT override them.

Optional 4th argument "cropland": keep only cells with crop area (needed for the Sahel cube).
Optional 5th argument: comma-separated crops to run (default all three).
"""

from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import zarr

HAZ = Path.cwd()
sys.path[:0] = [str(HAZ / "scripts"), str(HAZ / "src")]

from heat_tier_change import _onset_dekads  # noqa: E402
from heat_tier_check import crop_area, rung_at_or_below  # noqa: E402

from cc4a_hazards.config import load_run  # noqa: E402
from cc4a_hazards.crops import heat_window, stages_of  # noqa: E402
from cc4a_hazards.dekad_cube import NO_COUNT, STORE  # noqa: E402
from cc4a_hazards.runner import is_complete, output_dir  # noqa: E402
from cc4a_hazards.stages import get_stage  # noqa: E402
from cc4a_hazards.store import array_of  # noqa: E402

# cc4a-evidence data/loss_functions.csv and tables/crop_thresholds.csv, 9 Dec 2026.
K = 0.01  # central exp_dd slope for all three (Lobell et al. 2011, general cereal rule)
THRESH = {"maize": (30.0, 33.0, 36.0), "sorghum": (32.5, 34.75, 37.0), "pearl_millet": (36.0, 39.5, 43.0)}
# Measured cooling under trees, as a daily-Tmax offset (low, central, high), C. See the note.
# Run 2 (9 Dec 2026, after the full-text reads E-1159 to E-1175): daily-maximum cooling under
# trees is usually 0-2 C and only close to the trees. Low / central / high = 0.5 / 1.0 / 2.0 C;
# 2.5 and 6.0 C kept as sensitivity. Run 1 used C3.1 (1.0, 2.5, 6.0) and C3.2 (1.2, 3.4, 6.0).
DT = {"trees (C3.1, C3.2)": (0.5, 1.0, 2.0, 2.5, 6.0)}
# Optional override, e.g. OFFSET_DT='{"mulch (C2.1, C2.2)": [0.5, 1.0, 2.0]}' (run 3, other practices).
if os.environ.get("OFFSET_DT"):
    DT = {k: tuple(v) for k, v in json.loads(os.environ["OFFSET_DT"]).items()}
BANDS = (0.10, 0.25, 0.50)  # draft 0014 option B2, chosen by Pete on 9 Dec 2026 (runs 1 and 2 used B1: 0.005)
if os.environ.get("OFFSET_BANDS"):
    BANDS = tuple(json.loads(os.environ["OFFSET_BANDS"]))
MOD_SHARE, MOD_MIN, ACUTE = 0.10, 3, 5
RANGE_C = 12.0
TIERS = ("none", "moderate", "severe", "extreme")


def sinus_dd(tmax: np.ndarray, base: float, rng: float = RANGE_C) -> np.ndarray:
    t = np.linspace(0, 2 * math.pi, 361)[:, None]
    temp = tmax[None, :] - rng / 2 + rng / 2 * np.sin(t)
    return np.clip(temp - base, 0, None).mean(axis=0)


def wq(x: np.ndarray, w: np.ndarray, q: float) -> float:
    o = np.argsort(x); x, w = x[o], w[o]; c = np.cumsum(w)
    return float(np.interp(q * c[-1], c, x)) if c[-1] > 0 else float("nan")


def main(argv: list[str]) -> int:
    cfg = load_run(Path(argv[1]))
    out = open(argv[3], "w", encoding="utf-8")
    cropland = len(argv) > 4 and argv[4] == "cropland"
    crops = argv[5].split(",") if len(argv) > 5 else list(THRESH)

    def say(*a: object) -> None:
        print(*a, flush=True); print(*a, file=out, flush=True)

    d = output_dir(cfg, get_stage("dekads"))
    assert is_complete(d)
    group = zarr.open_group(d / STORE, mode="r")
    ladder = np.asarray(array_of(group, "threshold")[:], dtype=np.float64)
    valid_all = array_of(group, "tmax_valid_days")
    lat = np.asarray(array_of(group, "lat")[:]); lon = np.asarray(array_of(group, "lon")[:])
    n_dek = valid_all.shape[0]
    land = np.zeros((lat.size, lon.size), bool)
    for i in range(0, n_dek, 360):
        land |= np.asarray(valid_all[i:i + 360]).sum(axis=0) > 0
    glat, glon = np.meshgrid(lat, lon, indexing="ij")
    areas = crop_area(Path(argv[2]), glat[land], glon[land])
    codes = {c: stages_of(c)[0].mapspam_code for c in crops}
    if cropland:
        keep = np.zeros(int(land.sum()), bool)
        for c in codes.values():
            keep |= areas.get(c, 0) > 0
        idx = np.flatnonzero(land.ravel())
        land2 = np.zeros(land.size, bool); land2[idx[keep]] = True
        land = land2.reshape(land.shape)
        areas = {k: v[keep] for k, v in areas.items()}
    ncell = int(land.sum())
    onset = _onset_dekads(cfg, land)
    cells = np.arange(onset.shape[1])[None, :]
    hot = array_of(group, "hot_days")

    def colsel(arr, extra=()):  # read (dekad, lat, lon[, ...]) in blocks and keep land cells
        parts = []
        for i in range(0, n_dek, 360):
            parts.append(np.asarray(arr[(slice(i, i + 360),) + extra])[:, land])
        return np.concatenate(parts)

    valid = colsel(valid_all).astype(np.int32)
    say(f"{cfg.name}: {cfg.first_year}-{cfg.last_year}, {ncell} cells{' (cropland only)' if cropland else ''}; "
        f"k {K}; offsets {DT}. Indicative, Pending expert review.")

    for crop in crops:
        th = THRESH[crop]
        hw = heat_window(crop)
        off = round((hw.start_min + hw.start_max) / 2 / 10)
        length = max(1, round((hw.days_min + (hw.days_max or hw.days_min)) / 2 / 10))
        starts = onset + off
        usable = (onset >= 0) & (starts + length <= n_dek)
        safe = np.where(usable, starts, 0)
        f = lambda cum: cum[safe + length, cells] - cum[safe, cells]  # noqa: E731
        base = th[0]
        lo = rung_at_or_below(ladder, base - RANGE_C / 2)
        lo = 0 if lo is None else lo
        rungs = list(range(lo, ladder.size))
        cnt = {}
        for r in rungs:
            c = colsel(hot, (r,)).astype(np.int32)
            c[c == NO_COUNT] = 0
            cum = np.concatenate([np.zeros((1, ncell), np.int32), np.cumsum(c, axis=0)])
            cnt[r] = f(cum)
        days = f(np.concatenate([np.zeros((1, ncell), np.int32), np.cumsum(valid, axis=0)]))
        top = ladder.size - 1

        def dd_tmax(b: float) -> np.ndarray:
            """Degree days above b from the ladder counts (days above rung k between rungs)."""
            tot = np.zeros(onset.shape)
            for k in rungs:
                hi = ladder[k + 1] if k < top else ladder[k] + 0.5
                seg = np.clip(np.minimum(hi, 1e9) - np.maximum(ladder[k], b), 0, None)
                if seg > 0:
                    tot = tot + cnt[k] * seg
            return tot

        def dd_sine(b: float, dt: float) -> np.ndarray:
            tot = np.zeros(onset.shape)
            for k in rungs:
                n_in = cnt[k] - (cnt[k + 1] if k < top else 0)  # days with Tmax in [rung k, rung k+1)
                mid = ladder[k] + ((ladder[k + 1] - ladder[k]) / 2 if k < top else 0.25)
                tot = tot + n_in * float(sinus_dd(np.array([mid - dt]), b)[0])
            return tot

        need = np.maximum(np.ceil(MOD_SHARE * days - 1e-9), MOD_MIN)
        mod = cnt[rung_at_or_below(ladder, th[0])] >= need
        sev = cnt[rung_at_or_below(ladder, th[1])] >= ACUTE
        ext = cnt[rung_at_or_below(ladder, th[2])] >= ACUTE
        today = np.where(sev & mod & ~ext, 2, np.where(ext & mod, 3, mod.astype(np.int8)))
        w = np.broadcast_to(areas.get(codes[crop], np.zeros(ncell)), onset.shape) * usable
        say(f"\n=== {crop}: base {base} C, window +{off} dekads x {length}; crop area {areas.get(codes[crop], np.zeros(1)).sum():,.0f} ha")
        for basis in ("tmax", "sine"):
            ddc = dd_tmax(base) if basis == "tmax" else dd_sine(base, 0.0)
            lc = 1 - np.exp(-K * ddc)
            band = (lc >= BANDS[0]).astype(np.int8) + (lc >= BANDS[1]) + (lc >= BANDS[2])
            say(f"-- basis {basis}: mean control loss {100 * (w * lc).sum() / w.sum():.1f} % (area-weighted, all seasons)")
            for prac, dts in DT.items():
                res = {}
                for dt in sorted(set(dts)):
                    ddt = dd_tmax(base + dt) if basis == "tmax" else dd_sine(base, dt)
                    res[dt] = 1 - np.exp(-K * ddt)
                for tname, tier in (("today 0009", today), ("0014 bands", band)):
                    for t in range(4):
                        sel = (tier == t) & (w > 0) & (lc >= 0.005)
                        ws = w[sel]; share = 100 * w[(tier == t) & (w > 0)].sum() / w.sum()
                        if ws.sum() == 0:
                            say(f"   {prac:22s} {tname:10s} {TIERS[t]:8s} share {share:5.1f} % | no seasons with loss"); continue
                        cells_txt = []
                        for dt in dts:
                            lt = res[dt][sel]; lcs = lc[sel]
                            m = 1 - (ws * lt).sum() / (ws * lcs).sum()
                            ms = 1 - lt / lcs
                            cells_txt.append(f"dT {dt}: m {m:.2f} [{wq(ms, ws, .1):.2f}-{wq(ms, ws, .9):.2f}]")
                        say(f"   {prac:22s} {tname:10s} {TIERS[t]:8s} share {share:5.1f} % | mean L_C "
                            f"{100 * (ws * lc[sel]).sum() / ws.sum():5.1f} % | " + "; ".join(cells_txt))
    out.close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
