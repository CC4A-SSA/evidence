"""Loss-defined tiers against today's heat tiers on the Sahel cell file (decision 0014 draft).

Holds no data. Reads the cc4a-hazards cell file data/reports/sahel_cells.npz (5 Dec 2026, T2
tiers), read only:

    python3 sahel_test.py <cc4a-hazards>/data/reports/sahel_cells.npz

Loss = 1 - exp(-k DD) on the file's degree days (dd_new), k 0.01 central and 0.017 high; tiers
by loss bands; shares of season-years weighted by crop area. Band sets can be replaced with
LDT_BANDS='{"name": [floor, sev, ext], ...}'; each line also reports the share whose tier
differs from B1 (0.5 / 25 / 50 %).
"""

from __future__ import annotations

import json
import os
import sys

import numpy as np

B1 = (0.005, 0.25, 0.50)
BANDS = {"B1 (0/25/50)": B1, "B2 (10/25/50)": (0.10, 0.25, 0.50)}
if os.environ.get("LDT_BANDS"):
    BANDS = {k: tuple(v) for k, v in json.loads(os.environ["LDT_BANDS"]).items()}
K = {"central": 0.01, "high": 0.017}


def tier_of(loss, edges):
    return (loss >= edges[0]).astype(np.int8) + (loss >= edges[1]) + (loss >= edges[2])


def main(path: str) -> None:
    d = np.load(path, allow_pickle=False)
    for crop in ("pearl_millet", "sorghum"):
        lev, dd = d[f"{crop}_level_new"], d[f"{crop}_dd_new"]
        ok = np.isfinite(dd) & (lev >= 0)
        wt = np.broadcast_to(d[f"{crop}_weight"], lev.shape) * ok
        tot = wt.sum()
        def share(t):
            return " / ".join(f"{100 * (wt * (t == k)).sum() / tot:.1f}" for k in range(4))
        print(f"HEAT {crop} (Sahel, T2): today's tiers {share(lev)}")
        ddz = np.where(ok, dd, 0.0)
        for label, k in K.items():
            loss = 1 - np.exp(-k * ddz)
            b1 = tier_of(loss, B1)
            for name, edges in BANDS.items():
                t = tier_of(loss, edges)
                print(f"  k {label} {k}, {name}: {share(t)} | changed {100 * (wt * (t != lev)).sum() / tot:.1f} %"
                      f" | vs B1 {100 * (wt * (t != b1)).sum() / tot:.1f} %")


if __name__ == "__main__":
    main(sys.argv[1])
