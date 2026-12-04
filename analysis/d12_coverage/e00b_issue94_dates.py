"""All-ERA step 0b: planting and harvest dates from ERA's issue #94 corrected source (decision 0011, point 2).

ERA's audit file is keyed to source-table rows, not to compiled rows. So this reads `Data.Out` from
the corrected source JSON ERA published on 24 Nov 2026 (sha256 pinned) and keeps, per study x site
x measurement year x crop, the planting and harvest ranges when that key has exactly one range.
e01 uses them only for compiled rows that have no date, and flags those rows `recovered_94`.

Untrusted data, read as a table only. Run:  python -I e00b_issue94_dates.py
"""

import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import config_era_all as E  # noqa: E402


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def unique_range(g, a, b):
    r = g[[a, b]].dropna(subset=[a]).drop_duplicates()
    return (r.iloc[0, 0], r.iloc[0, 1]) if len(r) == 1 else (None, None)


def main():
    assert sha256(E.ISSUE94_JSON) == E.ISSUE94_SHA, "issue94 JSON is not the pinned file"
    j = json.load(open(E.ISSUE94_JSON))
    d = pd.DataFrame(j["Data.Out"])[["B.Code", "Site.ID", "Time", "Product", "PD.Plant.Start", "PD.Plant.End",
                                     "PD.Harvest.Start", "PD.Harvest.End"]]
    d = d[~d["B.Code"].isin(E.ISSUE94_HOLD_CODES)]
    rows = []
    for k, g in d.groupby(["B.Code", "Site.ID", "Time", "Product"], dropna=False):
        ps, pe = unique_range(g, "PD.Plant.Start", "PD.Plant.End")
        hs, he = unique_range(g, "PD.Harvest.Start", "PD.Harvest.End")
        if ps is None and hs is None:
            continue
        rows.append(dict(zip(["Code", "Site.ID", "M.Year", "Product"], k),
                         plant_start=ps, plant_end=pe, harvest_start=hs, harvest_end=he))
    out = pd.DataFrame(rows)
    E.OUT.mkdir(parents=True, exist_ok=True)
    out.to_csv(E.ISSUE94_DATES, index=False)
    print("keys with a unique planting or harvest range:", len(out), "| studies:", out["Code"].nunique())


if __name__ == "__main__":
    main()
