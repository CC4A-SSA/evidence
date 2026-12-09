"""Loss-defined tiers against hazard-defined tiers on the Kenya cube (decision 0014 draft).

Holds no data. Reads the cc4a-hazards Kenya dekad and onset stores (read only) through
that package, so run it with the cc4a-hazards environment, from the cc4a-hazards folder:

    cd <cc4a-hazards> && .venv/bin/python <this file> runs/kenya.yaml <SPAM physical area CSV> <out.txt>

For each crop it builds, per cell and season year (window from each year's rainfall onset,
first season only, as cc4a-hazards scripts/heat_tier_change.py):

- heat: today's tier (0009 section 1: moderate at 10 % of window days, at least 3, above
  heat_moderate_c; severe and extreme at 5 days above their thresholds; N1 guard), degree
  days of daily Tmax above the base over the heat window, and the loss 1 - exp(-k DD);
- drought: season rainfall (onset to the end of the crop cycle) over the requirement, today's
  tier (below 1.0 / 0.8 / 0.6) and the loss min(1, ky (1 - x));
- for maize, the combined loss 1 - (1 - Ld)(1 - Lh) (decision 0002 point 7);
- the loss-defined tier under two sets of bands, and the share of season-years (crop-area
  weighted) whose tier changes.

It also runs the Lobell check for maize: degree days above 30 C from onset to 150 days
against the heat window, and Tmax degree days against a sinusoidal-day equivalent with a
12 C daily range (Lobell et al. 2011 integrate within the day).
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
from cc4a_hazards.crops import heat_window, stage_windows  # noqa: E402
from cc4a_hazards.dekad_cube import NO_COUNT, STORE  # noqa: E402
from cc4a_hazards.runner import is_complete, output_dir  # noqa: E402
from cc4a_hazards.stages import get_stage  # noqa: E402
from cc4a_hazards.store import array_of  # noqa: E402

# Parameters as in cc4a-evidence data/loss_functions.csv on 9 Dec 2026 (central, low, high).
HEAT_K = {"maize": (0.01, 0.01, 0.017), "sorghum": (0.01, 0.01, 0.017)}
DROUGHT_KY = {"maize": 1.25, "sorghum": 0.9, "common_bean": 1.15, "cowpea": 1.24,
              "groundnut": 0.70, "pearl_millet": 0.70}
KY_HIGH = 2.5
REQUIREMENT = {"maize": 500, "sorghum": 400, "common_bean": 400, "cowpea": 500,
               "groundnut": 400, "pearl_millet": 250}  # tables/crop_thresholds.csv
# Tier thresholds now in cc4a-evidence crop_thresholds_inputs (package table may lag).
THRESH = {"maize": (30.0, 33.0, 36.0), "sorghum": (32.5, 34.75, 37.0)}
B1 = (0.005, 0.25, 0.50)
BANDS = {"B1 (0/25/50)": B1, "B2 (10/25/50)": (0.10, 0.25, 0.50)}
# Other band sets (literature check, 0014): LDT_BANDS='{"name": [floor, sev, ext], ...}' replaces BANDS;
# every line then also reports the share of season-years whose tier differs from B1.
if os.environ.get("LDT_BANDS"):
    BANDS = {k: tuple(v) for k, v in json.loads(os.environ["LDT_BANDS"]).items()}
MOD_SHARE, MOD_MIN, ACUTE = 0.10, 3, 5
RANGE_C = float(os.environ.get("LDT_RANGE_C", "12.0"))  # assumed daily range for the sine-day check


def tier_of(loss: np.ndarray, edges: tuple[float, float, float]) -> np.ndarray:
    return (loss >= edges[0]).astype(np.int8) + (loss >= edges[1]) + (loss >= edges[2])


def sinus_dd(tmax: float, base: float = 30.0, rng: float = RANGE_C) -> float:
    """Mean over a day of max(T - base, 0) for a sine between tmax - rng and tmax."""
    t = np.linspace(0, 2 * math.pi, 721)
    temp = tmax - rng / 2 + rng / 2 * np.sin(t)
    return float(np.clip(temp - base, 0, None).mean())


def main(argv: list[str]) -> int:
    cfg = load_run(Path(argv[1]))
    out = open(argv[3], "w", encoding="utf-8")

    def say(*a: object) -> None:
        print(*a)
        print(*a, file=out)

    # LDT_DEKAD_DIR pins a finished dekad store (e.g. data/kenya/dekads/a2f7d18a9accfe61, the
    # store of the 9 Dec runs) when the package's current settings point at one not yet built.
    dek_dir = Path(os.environ["LDT_DEKAD_DIR"]) if os.environ.get("LDT_DEKAD_DIR") else output_dir(cfg, get_stage("dekads"))
    group = zarr.open_group(dek_dir / STORE, mode="r")
    assert is_complete(dek_dir)
    ladder = np.asarray(array_of(group, "threshold")[:], dtype=np.float64)
    valid = np.asarray(array_of(group, "tmax_valid_days")[:]).astype(np.int32)
    land = valid.sum(axis=0) > 0
    n_dek = valid.shape[0]
    lat = np.asarray(array_of(group, "lat")[:]); lon = np.asarray(array_of(group, "lon")[:])
    glat, glon = np.meshgrid(lat, lon, indexing="ij")
    areas = crop_area(Path(argv[2]), glat[land], glon[land])
    onset = _onset_dekads(cfg, land)  # (years, cells), -1 = no season
    # Window placement (cc4a-hazards 0016, Pete 9 Dec 2026: windows at the usual onset).
    # LDT_ONSET=each (default, each year's own onset), median (the median of the years' onset
    # dekads in each cell, the pipeline's proposal), or mean_start (the onset store's
    # climatological first-season start). Fixed placements put the window in every year,
    # including years with no season.
    mode = os.environ.get("LDT_ONSET", "each")
    if mode != "each":
        rows = np.arange(onset.shape[0])[:, None]
        if mode == "median":
            doy = np.where(onset >= 0, onset - rows * 36, np.nan)
            ok = np.isfinite(doy).any(axis=0)
            usual = np.full(onset.shape[1], -1, dtype=np.int64)
            usual[ok] = np.rint(np.nanmedian(doy[:, ok], axis=0)).astype(np.int64)
        elif mode == "mean_start":
            og = zarr.open_group(output_dir(cfg, get_stage("onset")) / "onset.zarr", mode="r")
            ms = np.asarray(array_of(og, "mean_start")[0], dtype=np.int64)[land]
            ok = ms >= 0
            dates = np.datetime64("2001-01-01") + ms[ok].astype("timedelta64[D]")
            month = dates.astype("datetime64[M]").astype(int) % 12
            day = (dates - dates.astype("datetime64[M]").astype("datetime64[D]")).astype(int)
            usual = np.full(onset.shape[1], -1, dtype=np.int64)
            usual[ok] = month * 3 + np.minimum(day // 10, 2)
        else:
            raise SystemExit(f"LDT_ONSET={mode}?")
        onset = np.where(usual[None, :] >= 0, rows * 36 + usual[None, :], -1)
    cells = np.arange(onset.shape[1])[None, :]
    hot = array_of(group, "hot_days")

    rain = np.asarray(array_of(group, "rain_sum")[:])[:, land].astype(np.float64)
    rain[rain < 0] = 0
    rain *= 0.1
    rain_cum = np.concatenate([np.zeros((1, rain.shape[1])), np.cumsum(rain, axis=0)])
    del rain

    def window(start_off: int, length: int):
        starts = onset + start_off
        usable = (onset >= 0) & (starts + length <= n_dek)
        safe = np.where(usable, starts, 0)
        return usable, (lambda cum: cum[safe + length, cells] - cum[safe, cells])

    def rung_window_counts(rungs: list[int], wins: dict) -> dict:
        """Days above each rung within each window, one rung at a time (memory)."""
        res = {name: {} for name in wins}
        for r in rungs:
            c = np.asarray(hot[:, r])[:, land].astype(np.int32)
            c[c == NO_COUNT] = 0
            cum = np.concatenate([np.zeros((1, c.shape[1]), np.int32), np.cumsum(c, axis=0)])
            for name, (_, f) in wins.items():
                res[name][r] = f(cum)
        return res

    def w(code: str) -> np.ndarray:
        return areas.get(code, np.zeros(int(land.sum())))

    say(f"{cfg.name}: {cfg.first_year}-{cfg.last_year}, {int(land.sum())} land cells; "
        f"crop-area weighted shares of season-years (first season, window from onset; placement: {mode}).")

    heat_loss_central: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for crop, (kc, kl, kh) in HEAT_K.items():
        hw = heat_window(crop)
        _t = THRESH[crop]
        th = type('T', (), {'moderate': _t[0], 'severe': _t[1], 'extreme': _t[2]})
        offset = round((hw.start_min + hw.start_max) / 2 / 10)
        length = max(1, round((hw.days_min + (hw.days_max or hw.days_min)) / 2 / 10))
        wins = {"heat": window(offset, length), "sow150": window(0, 15)}
        if crop == "maize":
            # Stage sensitivity (Lobell et al. 2011, SI Fig. S3): 21 days around silking. The dekad
            # data allow 2 dekads; silking taken at about day 60 after onset (cc4a-hazards maize
            # stages 3-4 start at day 40-65 and end at day 55-85), so dekads 5 and 6 (days 50-69).
            wins["silk"] = window(5, 2)
        base = th.moderate
        r0 = rung_at_or_below(ladder, 30.0 if crop == "maize" else base)
        rungs = list(range(min(r0, rung_at_or_below(ladder, base)), ladder.size))
        counts = rung_window_counts(rungs, wins)
        usable = wins["heat"][0]
        days_cum = np.concatenate([np.zeros((1, int(land.sum())), np.int32),
                                   np.cumsum(valid[:, land], axis=0)])
        ndays = wins["heat"][1](days_cum)

        def dd_from(cnt: dict, b: float) -> np.ndarray:
            s = rung_at_or_below(ladder, b)
            tot = 0.0
            for k in range(s, ladder.size):
                step = (ladder[k + 1] - ladder[k]) if k + 1 < ladder.size else 0.5
                tot = tot + cnt[k] * step
            return tot

        dd = dd_from(counts["heat"], base)
        # today's hazard tier
        need = np.maximum(np.ceil(MOD_SHARE * ndays - 1e-9), MOD_MIN)
        mod = counts["heat"][rung_at_or_below(ladder, th.moderate)] >= need
        sev = counts["heat"][rung_at_or_below(ladder, th.severe)] >= ACUTE
        ext = counts["heat"][rung_at_or_below(ladder, th.extreme)] >= ACUTE
        haz = np.where(sev & mod & ~ext, 2, np.where(ext & mod, 3, mod.astype(np.int8)))
        wt = np.broadcast_to(w(hw_code(crop)), haz.shape) * usable
        say(f"\nHEAT {crop}: base {base} C, k {kc} (low {kl}, high {kh}); window +{offset} dekads, {length} long; "
            f"crop area {w(hw_code(crop)).sum():,.0f} ha")
        say("  today's tier shares (none/mod/sev/ext): " + share_str(haz, wt))
        for label, k in (("central", kc), ("high", kh)):
            loss = 1 - np.exp(-k * dd)
            for bname, edges in BANDS.items():
                lt = tier_of(loss, edges)
                say(f"  loss tier, k {label} {k}, {bname}: " + share_str(lt, wt)
                    + f" | changed {100 * (wt * (lt != haz)).sum() / wt.sum():.1f} %"
                    + f" | vs B1 {100 * (wt * (lt != tier_of(loss, B1))).sum() / wt.sum():.1f} %")
        heat_loss_central[crop] = (1 - np.exp(-kc * dd), usable)
        if crop == "maize":
            dd30_w = dd_from(counts["heat"], 30.0)
            dd30_150 = dd_from(counts["sow150"], 30.0)
            # sinusoidal-day equivalent from the Tmax distribution in half-degree bins
            def sin_dd(cnt: dict) -> np.ndarray:
                s = rung_at_or_below(ladder, 30.0 - RANGE_C / 2)
                s = max(s if s is not None else rungs[0], rungs[0])
                tot = 0.0
                for k in range(s, ladder.size):
                    nxt = cnt[k + 1] if k + 1 < ladder.size else 0
                    mid = ladder[k] + ((ladder[k + 1] - ladder[k]) / 2 if k + 1 < ladder.size else 0.25)
                    tot = tot + (cnt[k] - nxt) * sinus_dd(mid)
                return tot
            sd_w, sd_150 = sin_dd(counts["heat"]), sin_dd(counts["sow150"])
            m = usable & (wt > 0)
            ww = wt[m]
            def wmean(a): return float((a[m] * ww).sum() / ww.sum())
            say("  LOBELL CHECK (maize, crop-area weighted mean per season-year, degree days above 30 C):")
            say(f"    Tmax DD, heat window {wmean(dd30_w):.1f}; Tmax DD, onset to +150 d {wmean(dd30_150):.1f}")
            say(f"    sinusoidal-day DD ({RANGE_C:g} C range), heat window {wmean(sd_w):.1f}; onset to +150 d {wmean(sd_150):.1f}")
            for name, a in (("Tmax window (today)", dd30_w), ("Tmax 150 d", dd30_150),
                            ("sinus window", sd_w), ("sinus 150 d (Lobell's basis)", sd_150)):
                say(f"    mean loss at k 0.01 with {name}: {100 * wmean(1 - np.exp(-0.01 * a)):.1f} %")
            # Stage-weighted sensitivity: sine DD in the 2 dekads around silking x 0.07 (SI Fig. S3,
            # optimal management, read off the figure; approximate). Labelled sensitivity only.
            sd_silk = sin_dd(counts["silk"])
            l_stage = 1 - np.exp(-0.07 * sd_silk)
            l_season = 1 - np.exp(-0.01 * sd_150)
            l_today = 1 - np.exp(-0.01 * dd30_w)
            say(f"    STAGE SENSITIVITY: sinusoidal-day DD, 2 dekads around silking {wmean(sd_silk):.2f}; "
                f"mean loss at k 0.07: {100 * wmean(l_stage):.1f} %")
            for bname, edges in BANDS.items():
                ts, tl, tt = tier_of(l_stage, edges), tier_of(l_season, edges), tier_of(l_today, edges)
                say(f"      {bname}: stage {share_str(np.where(m, ts, -1), np.where(m, wt, 0))} | "
                    f"season (Lobell's basis) {share_str(np.where(m, tl, -1), np.where(m, wt, 0))} | "
                    f"stage vs season changed {100 * (wt * m * (ts != tl)).sum() / (wt * m).sum():.1f} % | "
                    f"stage vs today changed {100 * (wt * m * (ts != tt)).sum() / (wt * m).sum():.1f} %")

        # REAL pipeline degree days (cc4a-hazards dekads v3: degree_days(time, base, lat, lon), sine
        # day between offset-corrected Tmin and Tmax, hundredths). Only when the store has them.
        if "degree_days" in group.array_keys():
            bases = [float(b) for b in np.asarray(group["base"][:])]
            b_real = 30.0 if crop == "maize" else base
            if b_real not in bases:
                say(f"  REAL DD: base {b_real} not in the store ({bases})")
            else:
                raw = np.asarray(group["degree_days"][:, bases.index(b_real)])[:, land]
                ddr = np.where(raw == 65535, 0, raw).astype(np.float64) * 0.01
                cum_dd = np.concatenate([np.zeros((1, ddr.shape[1])), np.cumsum(ddr, axis=0)])
                del raw, ddr
                u150, f150 = wins["sow150"]
                real150 = f150(cum_dd)
                tx = np.asarray(group["tmax_sum"][:])[:, land].astype(np.float64)
                tn = np.asarray(group["tmin_sum"][:])[:, land].astype(np.float64)
                vx = np.asarray(group["tmax_valid_days"][:])[:, land].astype(np.float64)
                vn = np.asarray(group["tmin_valid_days"][:])[:, land].astype(np.float64)
                tx[tx < -2e9] = 0; tn[tn < -2e9] = 0
                def csum(a): return np.concatenate([np.zeros((1, a.shape[1])), np.cumsum(a, axis=0)])
                sx, sn, cx, cn = (f150(csum(a)) for a in (tx * 0.1, tn * 0.1, vx, vn))
                del tx, tn, vx, vn
                with np.errstate(invalid="ignore", divide="ignore"):
                    mean_tx = sx / cx
                    rng_d = mean_tx - sn / cn
                mr = u150 & usable & (wt > 0) & np.isfinite(rng_d)
                wr = wt * mr
                def wmr(a): return float((np.where(mr, a, 0) * wr).sum() / wr.sum())
                l_today = 1 - np.exp(-kc * dd)
                say(f"  REAL DD (pipeline sine degree days above {b_real} C, onset to +150 d, store dekads):")
                rv = rng_d[mr]; ww = wr[mr]; o = np.argsort(rv); cw = np.cumsum(ww[o]) / ww.sum()
                say(f"    daily range Tmax - Tmin over the window: crop-area weighted mean {wmr(rng_d):.1f} C, "
                    f"weighted median {rv[o][np.searchsorted(cw, 0.5)]:.1f} C (5-95 % {rv[o][np.searchsorted(cw, 0.05)]:.1f}-{rv[o][np.searchsorted(cw, 0.95)]:.1f})")
                say(f"    mean sine DD {wmr(real150):.2f}; Tmax DD in heat window (today) {wmr(dd):.2f}")
                for label, k in (("central", kc), ("high", kh)):
                    lr = 1 - np.exp(-k * real150)
                    say(f"    k {label} {k}: mean loss {100 * wmr(lr):.1f} % (today's metric at this k {100 * wmr(1 - np.exp(-k * dd)):.1f} %)")
                    for bname, edges in BANDS.items():
                        tr = tier_of(lr, edges)
                        say(f"      {bname}: {share_str(np.where(mr, tr, -1), wr)} | changed vs today's tiers "
                            f"{100 * (wr * (tr != haz)).sum() / wr.sum():.1f} % | vs today's metric as loss tiers "
                            f"{100 * (wr * (tr != tier_of(1 - np.exp(-k * dd), edges))).sum() / wr.sum():.1f} %")
                lr = 1 - np.exp(-kc * real150)
                cool = mr & (mean_tx < 28)
                say(f"    Lobell text check (season mean Tmax < 28 C should show little loss): share of season-years below 28 C "
                    f"{100 * (wt * cool).sum() / wr.sum():.1f} %; mean loss there {100 * (np.where(cool, lr, 0) * wt).sum() / max((wt * cool).sum(), 1e-9):.2f} %, "
                    f"at 28 C or above {100 * (np.where(mr & ~cool, lr, 0) * wt).sum() / max((wt * (mr & ~cool)).sum(), 1e-9):.1f} %")
                if crop == "maize":
                    real_silk = wins["silk"][1](cum_dd)
                    ls = 1 - np.exp(-0.07 * real_silk)
                    say(f"    STAGE SENSITIVITY (real DD, 2 dekads around silking x 0.07): mean DD {wmr(real_silk):.2f}, mean loss {100 * wmr(ls):.1f} %")
                    for bname, edges in BANDS.items():
                        ts_ = tier_of(ls, edges)
                        say(f"      {bname}: {share_str(np.where(mr, ts_, -1), wr)} | vs season-long "
                            f"{100 * (wr * (ts_ != tier_of(lr, edges))).sum() / wr.sum():.1f} %")
                del cum_dd

    for crop, ky in DROUGHT_KY.items():
        sw = stage_windows(crop)
        last = sw[-1]
        end = (last.end_min + (last.end_max or last.end_min)) / 2
        length = max(1, round(end / 10))
        usable, f = window(0, length)
        x = f(rain_cum) / REQUIREMENT[crop]
        haz = (x < 1.0).astype(np.int8) + (x < 0.8) + (x < 0.6)
        code = hw_code(crop)
        wt = np.broadcast_to(w(code), haz.shape) * usable
        say(f"\nDROUGHT {crop}: ky {ky}, requirement {REQUIREMENT[crop]} mm, season {length} dekads from onset; "
            f"crop area {w(code).sum():,.0f} ha")
        say("  today's tier shares (none/mod/sev/ext): " + share_str(haz, wt))
        for bname, edges in BANDS.items():
            cut = [1 - e / ky for e in edges]
            say(f"  {bname}: implied rainfall-fraction edges {cut[0]:.2f} / {cut[1]:.2f} / {cut[2]:.2f}")
            for label, k in (("central", ky), ("high", KY_HIGH)):
                loss = np.clip(k * (1 - x), 0, 1)
                lt = tier_of(loss, edges)
                say(f"    loss tier, ky {label} {k}: " + share_str(lt, wt)
                    + f" | changed {100 * (wt * (lt != haz)).sum() / wt.sum():.1f} %"
                    + f" | vs B1 {100 * (wt * (lt != tier_of(loss, B1))).sum() / wt.sum():.1f} %")
        if crop == "maize":
            ld = np.clip(ky * (1 - x), 0, 1)
            lh, uh = heat_loss_central["maize"]
            comb = 1 - (1 - ld) * (1 - lh)
            hz_h = None
            for bname, edges in BANDS.items():
                lt = tier_of(comb, edges)
                say(f"  COMBINED maize, {bname}: " + share_str(lt, wt * uh)
                    + f" | seasons where the combined tier exceeds both single tiers "
                    f"{100 * (wt * uh * ((lt > tier_of(ld, edges)) & (lt > tier_of(lh, edges)))).sum() / (wt * uh).sum():.1f} %")
    out.close()
    return 0


def hw_code(crop: str) -> str:
    from cc4a_hazards.crops import stages_of
    return stages_of(crop)[0].mapspam_code or ""


def share_str(level: np.ndarray, wt: np.ndarray) -> str:
    tot = wt.sum()
    return " / ".join(f"{100 * (wt * (level == k)).sum() / tot:.1f}" for k in range(4))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
