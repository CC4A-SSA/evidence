"""Groundnut heat, two-slope refit on season degree days over the calendar v6 cycle (stream B, 16 Dec 2026).

Pete, 16 Dec 2026 (relayed by the orchestrator): "Recheck, then push". The crop-model session's C18 (scoping note,
Part C) reran groundnut on the new Tmin offset (cc4a-hazards decision 0027) and calendar v6 (decision 0028), and put
the break at 170-200 degree days in the pipeline's heat window. The groundnut heat row counts season degree days from
sowing over the calendar cycle, which v6 shortens from 128 to 106-111 days. groundnut_two_slope_season.py (15 Dec)
fitted on the model's season of 120 days; this script refits on the v6 cycle.

Metric: sine degree days above 30 C from the model's sowing date (each year's, as the collector's ddA_season) over
the site-season's v6 groundnut cycle rounded to whole dekads (as the loss row counts it: rint(cycle / 10) x 10 days),
on the weather each run used, shifted by the run's temperature level (as scripts/sweep_collect.py does). Fits as in
C16 part 2 and groundnut_two_slope_season.py: level means, warm side of the irrigated peak, levels with mean yield at
least 10 % of the site's best, one intercept per site-season, ln Y = a - k1 min(DD, H) - k2 max(DD - H, 0), breaks
100-400. Also prints the same fit on ddA_win (C18's metric) as a check, and local rates by band of the new metric.

Reads the crop-model session's files read only (runs/sweep_groundnut_p2*_t27*, weather/pipeline/calendar_points.json)
and holds no data:

    python3 -I groundnut_two_slope_v6.py <cc4a-crop-models folder> [<calendar file in weather/pipeline/> <results suffix>]

Defaults: calendar_points_20261215_v6.json and no suffix (the 16 Dec 2026 refit on v6). For calendar v7 (16 Dec 2026,
cycle 98 days at the eight sites): calendar_points_20261216_v7.json _v7, which reads the crop-model session's v7
re-collection (sweep_groundnut_p2*_t27_v7_results.csv; same runs, window degree days on the v7 window).
"""
import csv
import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(sys.argv[1])
WA = ["bambey", "nioro", "maradi", "richardtoll", "samaru", "sotuba", "nyankpala", "numan"]
SAHEL = ["bambey", "nioro", "maradi", "richardtoll"]
HS = list(range(100, 425, 25))
BANDS = [0, 100, 200, 300, 400, 500, 600, 800, 2000]
CAL_FILE = sys.argv[2] if len(sys.argv) > 2 else "calendar_points_20261215_v6.json"
SUF = sys.argv[3] if len(sys.argv) > 3 else ""
CAL = json.loads((ROOT / "weather/pipeline" / CAL_FILE).read_text())
TAGS = (("_p2_t27", "Chinese 90d"), ("_p2_chico_t27", "Chico"), ("_p2_fmix_t27", "F_MIX3 120d"))


def sine_dd(tx, tn, base):
    if tn >= base:
        return (tx + tn) / 2 - base
    if tx <= base:
        return 0.0
    avg, amp = (tx + tn) / 2, (tx - tn) / 2
    th = math.asin((base - avg) / amp)
    return ((avg - base) * (math.pi / 2 - th) + amp * math.cos(th)) / math.pi


def cycle_dd(tag):
    """(site, season, t, year) -> sine DD above 30 C from the model's sowing over the v6 cycle in whole dekads."""
    out, cyc = {}, {}
    for sd in sorted(p for p in (ROOT / "runs" / f"sweep_groundnut{tag}").iterdir() if p.is_dir()):
        site, season = sd.name.rsplit("_s", 1)
        if site not in WA:
            continue
        n = int(round(CAL[site][season]["groundnut"]["cycle_days"] / 10)) * 10
        cyc[(site, season)] = n
        wx = {date.fromisoformat(r["date"]): (float(r["tmax"]), float(r["tmin"])) for r in csv.DictReader(open(sd / "weather_used.csv"))}
        levels = sorted({sc.name.split("_")[0] for sc in sd.iterdir() if sc.is_dir()})
        for r in csv.DictReader(open(sd / "sowing.csv")):
            d0 = date.fromisoformat(r["sowing"])
            days = [wx[d0 + timedelta(days=k)] for k in range(n)]
            for tcode in levels:
                t = int(tcode[2:]) * (1 if tcode[1] == "p" else -1)
                out[(site, int(season), t, int(r["year"]))] = sum(sine_dd(tx + t, tn + t, 30.0) for tx, tn in days)
    return out, cyc


for tag, nm in TAGS:
    d = pd.read_csv(ROOT / "runs" / f"sweep_groundnut{tag}{SUF}_results.csv")
    d = d[d.site.isin(WA)].copy()
    dd, cyc = cycle_dd(tag)
    d["ddA_cyc"] = [dd[(s, int(se), int(t), int(y))] for s, se, t, y in zip(d.site, d.season, d.t, d.year)]
    print(f"\n######## {tag}: {nm}; v6 cycle (whole dekads) by site-season: "
          + ", ".join(f"{s}_{se} {n}" for (s, se), n in sorted(cyc.items())))
    d["ss"] = d.site + "_s" + d.season.astype(str)
    d["y"] = np.where(d.failed == 1, 0.0, d.yield_kg)
    irr_m = d[d.water == "irr"].groupby(["ss", "t"]).y.mean().unstack("t")
    peak, best = irr_m.idxmax(axis=1), irr_m.max(axis=1)
    t0 = d[(d.t == 0) & (d.water == "irr")].groupby("site")[["ddA_cyc", "ddA_season", "ddA_win"]].mean().round(0)
    print("today's climate, irrigated, mean DD30: " + "; ".join(f"{s} cycle {v.ddA_cyc:.0f} / 120 d {v.ddA_season:.0f} / window {v.ddA_win:.0f}" for s, v in t0.iterrows()))
    for metric in ("ddA_win", "ddA_cyc"):
        m = d.groupby(["ss", "water", "t"]).agg(Y=("y", "mean"), DD=(metric, "mean")).reset_index()
        m = m[(m.t >= m.ss.map(peak)) & (m.Y >= 0.1 * m.ss.map(best))]
        for sites, lab in ((SAHEL, "Sahel4"), (WA, "WA8")):
            for w in ("irr", "r100"):
                z = m[(m.water == w) & m.ss.str.split("_").str[0].isin(sites)]
                if len(z) < 10:
                    continue
                S = pd.get_dummies(z.ss).astype(float).values
                ly = np.log(z.Y.values)
                out = []
                for H in HS:
                    X = np.column_stack([S, -np.minimum(z.DD, H), -np.maximum(z.DD - H, 0)])
                    b, *_ = np.linalg.lstsq(X, ly, rcond=None)
                    out.append((float(((ly - X @ b) ** 2).sum()), H, b[-2], b[-1]))
                sse, H, k1, k2 = min(out)
                at = {o[1]: o for o in out}
                print(f"{nm:12} {metric:8} {lab:6} {w:4} n{len(z):3} DDmax {z.DD.max():4.0f} best H {H}: k1 {k1:.4f} k2 {k2:.4f} | "
                      + " ".join(f"H{h}:{at[h][2]:.4f}/{at[h][3]:.4f}" for h in (150, 200, 250, 300)))
    # local rate between neighbouring levels, by band of the cycle metric
    m = d.groupby(["ss", "water", "t"]).agg(Y=("y", "mean"), DD=("ddA_cyc", "mean")).reset_index().sort_values(["ss", "water", "t"])
    rows = []
    for (ss, w), g in m.groupby(["ss", "water"]):
        g = g.reset_index(drop=True)
        for i in range(len(g) - 1):
            a, b = g.iloc[i], g.iloc[i + 1]
            if min(a.Y, b.Y) >= 0.1 * best[ss] and b.DD - a.DD >= 5:
                rows.append(dict(water=w, dd=(a.DD + b.DD) / 2, k=-(np.log(b.Y) - np.log(a.Y)) / (b.DD - a.DD)))
    r = pd.DataFrame(rows)
    r["band"] = pd.cut(r.dd, BANDS, right=False)
    for w in ("irr", "r100"):
        t = r[r.water == w].groupby("band", observed=True).k.agg(n="size", med="median")
        print(f"local rate {w:4} " + "  ".join(f"{i.left}-{i.right}: n{v.n} {v.med:.4f}" for i, v in t.iterrows()))
