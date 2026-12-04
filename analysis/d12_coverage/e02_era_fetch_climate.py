"""All-ERA step 2: daily climate at each point for the years its season windows need, and at its
0.05 degree cell (2015-2024, for the 0010 offsets).

Sources as D12: CHIRPS v3 daily RNL and CHIRTS-ERA5 through the climate toolkit's fetch_direct (no GEE),
called with date objects (the toolkit's fetch_data string-date bug does not apply). Pre-1981 seasons are
not tiered (decision 0011, point 3), so there is no ERA5-Land route.

Scope (decision 0011, point 10): per point, the union of every season's widest window, from
Plant.Start - 5 days (onset search) to the latest possible window end (e01 fetch_start/fetch_end). The
toolkit caches whole years, so each contiguous run of needed years is one request. Years between seasons
that no window touches are not fetched.

Resumable: a point file that already holds rain and Tmax for every needed day is skipped; otherwise the
missing year runs are fetched and merged into it. Split across workers with WORKER N (point index mod N).

    PY=../../../climate-toolkit/.venv/bin/python
    PYTHONPATH=../../../climate-toolkit $PY e02_era_fetch_climate.py CACHE_DIR [WORKER N]
"""

import datetime as dt
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import config_era_all as E  # noqa: E402
from climate_toolkit.fetch_data.direct_cloud import fetch_direct  # noqa: E402
from s02b_fetch_offset_climate import cell_centre  # noqa: E402

FIRST, LAST = dt.date(1981, 1, 1), dt.date(2025, 12, 31)
NEED = ["rain_chirps3", "tmax_chirts", "tmin_chirts"]


def retry(fn, tries=4):
    for i in range(tries):
        try:
            return fn()
        except Exception as e:  # transient mirror timeouts
            if i == tries - 1:
                raise
            print("retry after", type(e).__name__, str(e)[:120], flush=True)
            time.sleep(30 * (i + 1))


def needed_days(g):
    days = set()
    for a, b in zip(g["fetch_start"], g["fetch_end"]):
        a, b = max(a.date(), FIRST), min(b.date(), LAST)
        if a <= b:
            days.update(pd.date_range(a, b, freq="D").date)
    return days


def year_runs(years):
    runs, cur = [], []
    for y in sorted(years):
        if cur and y != cur[-1] + 1:
            runs.append((cur[0], cur[-1]))
            cur = []
        cur.append(y)
    if cur:
        runs.append((cur[0], cur[-1]))
    return runs


def fetch_years(lat, lon, y0, y1, cache):
    a, b = dt.date(y0, 1, 1), min(dt.date(y1, 12, 31), LAST)
    c = retry(lambda: fetch_direct("chirps_v3_daily_rnl", location_coord=(lat, lon), date_from=a, date_to=b,
                                   cache_dir=cache, verbose=False))
    t = retry(lambda: fetch_direct("chirts_era5", location_coord=(lat, lon), date_from=a, date_to=b,
                                   cache_dir=cache, verbose=False))
    df = pd.concat([c.rename(columns={"precipitation": "rain_chirps3"}).set_index("date"),
                    t.rename(columns={"Tmax": "tmax_chirts", "Tmin": "tmin_chirts"}).set_index("date")], axis=1)
    df.index = pd.to_datetime(df.index)
    return df[~df.index.duplicated()]


def point(lat, lon, g, cache):
    out = E.CLIMATE / f"{lat:.4f}_{lon:.4f}.csv"
    days = needed_days(g)
    have = pd.DataFrame()
    if out.exists():
        have = pd.read_csv(out, parse_dates=["date"]).set_index("date")
        ok = have.dropna(subset=[c for c in NEED if c in have.columns]) if set(NEED) <= set(have.columns) else have.iloc[:0]
        missing = days - set(ok.index.date)
    else:
        missing = days
    if not missing:
        return "have"
    runs = year_runs({d.year for d in missing})
    frames = [fetch_years(lat, lon, y0, y1, cache) for y0, y1 in runs]
    df = pd.concat([have[[c for c in have.columns if c in NEED]]] + frames) if len(have) else pd.concat(frames)
    df = df[~df.index.duplicated(keep="last")].sort_index()
    tmp = out.with_suffix(".tmp")
    df.to_csv(tmp, index_label="date")
    tmp.replace(out)  # atomic: an interrupted write never leaves a half file
    return f"fetched {runs} ({len(missing)} days missing before)"


def cell(lat, lon, cache):
    out = E.CLIMATE_CELLS / f"{lat:.3f}_{lon:.3f}.csv"
    if out.exists():
        return "have"
    a, b = dt.date(2015, 1, 1), dt.date(2024, 12, 31)
    t = retry(lambda: fetch_direct("chirts_era5", location_coord=(lat, lon), date_from=a, date_to=b,
                                   cache_dir=cache, verbose=False)).set_index("date")
    r = retry(lambda: fetch_direct("chirps_v3_daily_rnl", location_coord=(lat, lon), date_from=a, date_to=b,
                                   cache_dir=cache, verbose=False)).set_index("date")
    tmp = out.with_suffix(".tmp")
    t.join(r.rename(columns={"precipitation": "rain"}), how="outer").to_csv(tmp, index_label="date")
    tmp.replace(out)
    return "fetched"


def main(cache, worker=0, n=1):
    s = pd.read_csv(E.OUT / "site_seasons.csv", parse_dates=["fetch_start", "fetch_end"])
    E.CLIMATE.mkdir(parents=True, exist_ok=True)
    E.CLIMATE_CELLS.mkdir(parents=True, exist_ok=True)
    pts = sorted(s.groupby(["lat", "lon"]).groups.items())
    print(f"worker {worker}/{n}: {sum(1 for i in range(len(pts)) if i % n == worker)} of {len(pts)} points", flush=True)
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
    print(f"worker {worker} finished", flush=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    main(args[0], *(int(v) for v in args[1:3]))
