"""Groundnut heat, second slope on season degree days (stream B, 15 Dec 2026; Pete: "Both now").

The crop-model session's C16 fits (scoping note, Part C) put a break of 200-300 and a rate of 0.0047-0.0068 above it on
degree days above 30 C in the pipeline's heat window (ddA_win). The groundnut heat row counts degree days over the season,
from sowing over the calendar cycle. This script repeats C16's two-slope fit (level means, warm side, one intercept per
site-season; same selection as scripts/groundnut_valid_range.py in cc4a-crop-models) on the model's season degree days
(ddA_season, sowing to 120 days), and on ddA_win as a check that it reproduces C16, for breaks 100-400. It then prints the
local rate between neighbouring temperature levels by band of season degree days.

It reads the crop-model session's result files, read only, and holds no data:

    python3 -I groundnut_two_slope_season.py <cc4a-crop-models folder>    (needs numpy and pandas)

Result on 15 Dec 2026: on ddA_win it gives C16's numbers (Chinese, Sahel 4, irrigated, break 250: 0.0012 / 0.0056). On
ddA_season the best break is 175-400 (median 325); at a break of 300, k2 is 0.0030-0.0036 irrigated and 0.0032-0.0044 at
full rain. Used for the groundnut heat row (break 300, k2 0.0034, 0.0030-0.0044; E-2012).
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(sys.argv[1])
WA = ["bambey", "nioro", "maradi", "richardtoll", "samaru", "sotuba", "nyankpala", "numan"]
SAHEL = ["bambey", "nioro", "maradi", "richardtoll"]
HS = list(range(100, 425, 25))
for tag, nm in (("_p2", "Chinese 90d"), ("_p2_chico", "Chico"), ("_p2_fmix", "F_MIX3 120d")):
    d = pd.read_csv(ROOT / "runs" / f"sweep_groundnut{tag}_results.csv")
    d = d[d.site.isin(WA)].copy(); d["ss"] = d.site + "_s" + d.season.astype(str)
    d["y"] = np.where(d.failed == 1, 0.0, d.yield_kg)
    irr_m = d[d.water == "irr"].groupby(["ss", "t"]).y.mean().unstack("t")
    peak, best = irr_m.idxmax(axis=1), irr_m.max(axis=1)
    for metric in ("ddA_win", "ddA_season"):
        m = d.groupby(["ss", "water", "t"]).agg(Y=("y", "mean"), DD=(metric, "mean")).reset_index()
        m = m[(m.t >= m.ss.map(peak)) & (m.Y >= 0.1 * m.ss.map(best))]
        for sites, lab in ((SAHEL, "Sahel4"), (WA, "WA8")):
            for w in ("irr", "r100"):
                z = m[(m.water == w) & m.ss.str.split("_").str[0].isin(sites)]
                if len(z) < 10: continue
                S = pd.get_dummies(z.ss).astype(float).values; ly = np.log(z.Y.values)
                out = []
                for H in HS:
                    X = np.column_stack([S, -np.minimum(z.DD, H), -np.maximum(z.DD - H, 0)])
                    b, *_ = np.linalg.lstsq(X, ly, rcond=None)
                    out.append((float(((ly - X @ b) ** 2).sum()), H, b[-2], b[-1]))
                sse, H, k1, k2 = min(out)
                at = {o[1]: o for o in out}
                print(f"{nm:12} {metric:10} {lab:6} {w:4} n{len(z):3} DDmax {z.DD.max():4.0f} best H {H}: k1 {k1:.4f} k2 {k2:.4f} | "
                      + " ".join(f"H{h}:{at[h][2]:.4f}/{at[h][3]:.4f}" for h in (200, 250, 300)))


# Local rate by band of season degree days
BANDS = [0, 100, 200, 300, 400, 500, 600, 800, 2000]
for tag, nm in (("_p2","Chinese"),("_p2_chico","Chico"),("_p2_fmix","F_MIX3")):
    d = pd.read_csv(ROOT/"runs"/f"sweep_groundnut{tag}_results.csv"); d = d[d.site.isin(WA)].copy()
    d["ss"] = d.site+"_s"+d.season.astype(str); d["y"] = np.where(d.failed==1, 0.0, d.yield_kg)
    best = d[d.water=="irr"].groupby(["ss","t"]).y.mean().groupby("ss").max()
    m = d.groupby(["ss","water","t"]).agg(Y=("y","mean"), DD=("ddA_season","mean")).reset_index().sort_values(["ss","water","t"])
    rows = []
    for (ss,w), g in m.groupby(["ss","water"]):
        g = g.reset_index(drop=True)
        for i in range(len(g)-1):
            a, b = g.iloc[i], g.iloc[i+1]
            if min(a.Y,b.Y) >= 0.1*best[ss] and b.DD-a.DD >= 5:
                rows.append(dict(water=w, dd=(a.DD+b.DD)/2, k=-(np.log(b.Y)-np.log(a.Y))/(b.DD-a.DD)))
    r = pd.DataFrame(rows); r["band"] = pd.cut(r.dd, BANDS, right=False)
    for w in ("irr","r100"):
        t = r[r.water==w].groupby("band", observed=True).k.agg(n="size", med="median")
        print(f"{nm:8} {w:4} " + "  ".join(f"{i.left}-{i.right}: n{v.n} {v.med:.4f}" for i, v in t.iterrows()))
