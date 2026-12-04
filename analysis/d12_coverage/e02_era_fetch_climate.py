"""All-ERA step 2: daily climate at each point (season years) and at its 0.05 degree cell (2015-2024).

Same sources as D12 steps 2 and 2b: CHIRPS v3 daily RNL and CHIRTS-ERA5 from 1981 (toolkit
fetch_direct, no GEE); ERA5-Land through Earth Engine only for points with a pre-1981 window
(D12's pre-1981 route, flagged). Files are written once and skipped on rerun, so the job resumes.
Split across workers with WORKER/N (point index modulo N). Run with the climate-toolkit venv:

    PYTHONPATH=../../../climate-toolkit $PY e02_era_fetch_climate.py CACHE_DIR [WORKER N]
"""

import datetime as dt
import sys
import time

import pandas as pd

import config_era_all as E
from climate_toolkit.fetch_data.direct_cloud import fetch_direct
from climate_toolkit.fetch_data.fetch_data import fetch_data
from s02b_fetch_offset_climate import cell_centre

EE_PROJECT = "ee-peetmate"
LAST = dt.date(2025, 12, 31)


def retry(fn, tries=4):
    for i in range(tries):
        try:
            return fn()
        except Exception as e:  # transient mirror timeouts
            if i == tries - 1:
                raise
            print("retry after", type(e).__name__, str(e)[:120], flush=True)
            time.sleep(30 * (i + 1))


def point(lat, lon, g, cache):
    out = E.CLIMATE / f"{lat:.4f}_{lon:.4f}.csv"
    if out.exists():
        return "have"
    a = g["window_start"].min().date().replace(month=1, day=1)
    b = min(g["window_end"].max().date().replace(month=12, day=31), LAST)
    frames = []
    if a < dt.date(1981, 1, 1):
        e = retry(lambda: fetch_data("era5_land", location_coord=(lat, lon),
                                     variables=["precipitation", "max_temperature", "min_temperature"],
                                     date_from=a, date_to=b, cache_dir=cache, verbose=False,
                                     ee_project_id=EE_PROJECT))
        frames.append(e.rename(columns={"precipitation": "rain_era5l", "max_temperature": "tmax_era5l",
                                        "min_temperature": "tmin_era5l"}).set_index("date"))
    if b >= dt.date(1981, 1, 1):
        a81 = max(a, dt.date(1981, 1, 1))
        c = retry(lambda: fetch_direct("chirps_v3_daily_rnl", location_coord=(lat, lon), date_from=a81,
                                       date_to=b, cache_dir=cache, verbose=False))
        frames.append(c.rename(columns={"precipitation": "rain_chirps3"}).set_index("date"))
        t = retry(lambda: fetch_direct("chirts_era5", location_coord=(lat, lon), date_from=a81, date_to=b,
                                       cache_dir=cache, verbose=False))
        frames.append(t.rename(columns={"Tmax": "tmax_chirts", "Tmin": "tmin_chirts"}).set_index("date"))
    df = pd.concat([f[~f.index.duplicated()] for f in frames], axis=1).sort_index()
    df.index = pd.to_datetime(df.index)
    df.to_csv(out, index_label="date")
    return f"done {a} {b} {len(df)}"


def cell(lat, lon, cache):
    out = E.CLIMATE_CELLS / f"{lat:.3f}_{lon:.3f}.csv"
    if out.exists():
        return "have"
    a, b = dt.date(2015, 1, 1), dt.date(2024, 12, 31)
    t = retry(lambda: fetch_direct("chirts_era5", location_coord=(lat, lon), date_from=a, date_to=b,
                                   cache_dir=cache, verbose=False)).set_index("date")
    r = retry(lambda: fetch_direct("chirps_v3_daily_rnl", location_coord=(lat, lon), date_from=a, date_to=b,
                                   cache_dir=cache, verbose=False)).set_index("date")
    t.join(r.rename(columns={"precipitation": "rain"}), how="outer").to_csv(out, index_label="date")
    return "done"


def main(cache, worker=0, n=1):
    s = pd.read_csv(E.OUT / "site_seasons.csv", parse_dates=["window_start", "window_end"])
    E.CLIMATE.mkdir(parents=True, exist_ok=True)
    E.CLIMATE_CELLS.mkdir(parents=True, exist_ok=True)
    pts = sorted(s.groupby(["lat", "lon"]).groups.items())
    for i, ((lat, lon), idx) in enumerate(pts):
        if i % n != worker:
            continue
        t0 = time.time()
        try:
            a = point(lat, lon, s.loc[idx], cache)
            b = cell(cell_centre(lat), cell_centre(lon), cache)
            print(i, lat, lon, a, "| cell", b, f"| {time.time() - t0:.0f}s", flush=True)
        except Exception as e:  # keep going; a rerun retries the missing points
            print(i, lat, lon, "FAILED", type(e).__name__, str(e)[:200], flush=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    main(args[0], *(int(v) for v in args[1:3]))
