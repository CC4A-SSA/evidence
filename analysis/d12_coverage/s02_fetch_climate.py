"""Step 2: daily point series for each trial site through the climate toolkit.

CHIRPS v3 daily RNL (rain, from 1981) and CHIRTS-ERA5 (Tmax/Tmin; the cloud mirror starts 1981) by the
no-GEE route; ERA5-Land (rain, Tmax, Tmin) through Earth Engine for seasons before
1981 and as the temperature sensitivity. Run with the climate-toolkit venv:

    /Users/pstewarda/Documents/rprojects/climate-toolkit/.venv/bin/python s02_fetch_climate.py CACHE_DIR
"""

import datetime as dt
import sys

import pandas as pd

import config as C
from climate_toolkit.fetch_data.direct_cloud import fetch_direct
from climate_toolkit.fetch_data.fetch_data import fetch_data

EE_PROJECT = "ee-peetmate"


def main(cache):
    s = pd.read_csv(C.OUT / "site_seasons.csv", parse_dates=["window_start", "window_end"])
    C.CLIMATE.mkdir(parents=True, exist_ok=True)
    for (lat, lon), g in s.groupby(["lat", "lon"]):
        name = f"{lat:.4f}_{lon:.4f}"
        out = C.CLIMATE / f"{name}.csv"
        if out.exists():
            print("have", name)
            continue
        a = g["window_start"].min().date().replace(month=1, day=1)
        b = g["window_end"].max().date().replace(month=12, day=31)
        b = min(b, dt.date(2025, 12, 31))
        frames = []
        e = fetch_data("era5_land", location_coord=(lat, lon),
                       variables=["precipitation", "max_temperature", "min_temperature"],
                       date_from=a, date_to=b, cache_dir=cache, verbose=False, ee_project_id=EE_PROJECT)
        frames.append(e.rename(columns={"precipitation": "rain_era5l", "max_temperature": "tmax_era5l",
                                        "min_temperature": "tmin_era5l"}).set_index("date"))
        if b >= dt.date(1981, 1, 1):
            c = fetch_direct("chirps_v3_daily_rnl", location_coord=(lat, lon),
                             date_from=max(a, dt.date(1981, 1, 1)), date_to=b, cache_dir=cache, verbose=False)
            frames.append(c.rename(columns={"precipitation": "rain_chirps3"}).set_index("date"))
        if b >= dt.date(1981, 1, 1):
            t = fetch_direct("chirts_era5", location_coord=(lat, lon),
                             date_from=max(a, dt.date(1981, 1, 1)), date_to=b, cache_dir=cache, verbose=False)
            frames.append(t.rename(columns={"Tmax": "tmax_chirts", "Tmin": "tmin_chirts"}).set_index("date"))
        df = pd.concat([f[~f.index.duplicated()] for f in frames], axis=1).sort_index()
        df.index = pd.to_datetime(df.index)
        df.to_csv(out, index_label="date")
        print("done", name, a, b, len(df), df.notna().sum().to_dict(), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
