"""Step 2b: 2015-2024 daily CHIRTS-ERA5 Tmax/Tmin and CHIRPS v3 at each SSA site's 0.05 degree
cell centre: the years and sources cc4a-hazards decision 0010 describes a cell with.

India sites are skipped: the 0010 station table covers Africa only, so they stay uncorrected.
Run with the climate-toolkit venv (see README).
"""

import datetime as dt
import sys
import time

import numpy as np
import pandas as pd

import config as C
from climate_toolkit.fetch_data.direct_cloud import fetch_direct

RES = 0.05


def cell_centre(v):
    return round(float(np.floor(v / RES) * RES + RES / 2), 3)


def retry(fn, tries=4):
    for i in range(tries):
        try:
            return fn()
        except Exception as e:  # transient mirror timeouts
            if i == tries - 1:
                raise
            print("retry after", type(e).__name__, flush=True)
            time.sleep(30 * (i + 1))


def main(cache):
    s = pd.read_csv(C.OUT / "site_seasons.csv")
    s = s[s["region"] == "SSA"]
    cells = sorted({(cell_centre(a), cell_centre(b)) for a, b in zip(s["lat"], s["lon"])})
    out_dir = C.OUT / "climate_2015_2024"
    out_dir.mkdir(parents=True, exist_ok=True)
    for lat, lon in cells:
        out = out_dir / f"{lat:.3f}_{lon:.3f}.csv"
        if out.exists():
            continue
        a, b = dt.date(2015, 1, 1), dt.date(2024, 12, 31)
        t = retry(lambda: fetch_direct("chirts_era5", location_coord=(lat, lon), date_from=a, date_to=b,
                                       cache_dir=cache, verbose=False)).set_index("date")
        r = retry(lambda: fetch_direct("chirps_v3_daily_rnl", location_coord=(lat, lon), date_from=a,
                                       date_to=b, cache_dir=cache, verbose=False)).set_index("date")
        df = t.join(r.rename(columns={"precipitation": "rain"}), how="outer")
        df.to_csv(out, index_label="date")
        print("done", lat, lon, len(df), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
