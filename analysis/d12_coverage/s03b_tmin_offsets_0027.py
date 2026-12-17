"""Step 3b: Tmin level offset at each SSA trial site by cc4a-hazards decision 0027.

As step 3a (s03a_offsets_0010.py), but for the daily minimum: the pipeline's own OffsetModel
(ridge regression on thirteen cell values, then kriging of its errors), fitted on the minimum's
own station table (CLIMAT stations, `station_tmin_offsets_2015_2024.csv`, pinned by SHA-256 as
the runs' `tmin_correction`), with the shortest kriging range allowed set to 150 km
(`TMIN_MIN_RANGE_KM`). The site's cell values are worked out exactly as in step 3a, from
2015-2024 CHIRTS-ERA5 and CHIRPS v3 at the 0.05 degree cell centre (step 2b) and the ETOPO 2022
relief model.

No download: the site cells' relief values (cell height, roughness) and distance to the sea are
the ones step 3a worked out from ETOPO 2022 for the same 0.05 degree cells, read from
OUT/site_tmax_offsets_0010.csv (rounded to 0.01 there). The pipeline's relief reader is blocked,
so a missing value stops the run instead of reading NOAA.

Writes OUT/site_tmin_offsets_0027.csv with offset, se (the cell's correction) and se_station.
Corrected minimum = CHIRTS-ERA5 minimum - offset. India sites are outside the station table's
area and stay uncorrected (0). Run with the cc4a-hazards venv:

    /Users/pstewarda/Documents/rprojects/cc4a-hazards/.venv/bin/python s03b_tmin_offsets_0027.py
"""

import csv
import hashlib
import os
from pathlib import Path

HAZARDS = Path("/Users/pstewarda/Documents/rprojects/cc4a-hazards")
os.environ.setdefault("CC4A_HAZARDS_DATA", str(HAZARDS / "data"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import config as C  # noqa: E402
from cc4a_hazards import relief  # noqa: E402
from cc4a_hazards.tmax_offset import (TMIN_MIN_RANGE_KM, CellValues, OffsetModel,  # noqa: E402
                                      feature_matrix, station_matrix)

RES = 0.05
TABLE = HAZARDS / "data" / "inputs" / "station_tmin_offsets_2015_2024.csv"
SHA = "63ab21120a335c56a4ef2e7ade2f78846da7c79af99cf21871bfcc91dfff591a"  # runs/kenya.yaml, sahel.yaml tmin_correction


def _no_download(*args, **kwargs):
    raise RuntimeError("relief tile not in the cache: stopping rather than downloading (no download approved)")


relief._get = _no_download  # never read NOAA


def cell_centre(v):
    return round(float(np.floor(v / RES) * RES + RES / 2), 3)


def main():
    digest = hashlib.sha256(TABLE.read_bytes()).hexdigest()
    assert digest == SHA, f"Tmin station table {digest} is not the pinned {SHA}"
    stations = list(csv.DictReader(TABLE.open(encoding="utf-8")))
    model = OffsetModel(min_range_km=TMIN_MIN_RANGE_KM).fit(
        station_matrix(stations), np.array([float(r["bias"]) for r in stations]))
    s = pd.read_csv(C.OUT / "site_seasons.csv")
    pts = s.groupby(["lat", "lon"])["region"].first().reset_index()
    pts["cell_lat"] = pts["lat"].map(cell_centre)
    pts["cell_lon"] = pts["lon"].map(cell_centre)
    ssa = pts[pts["region"] == "SSA"].copy()
    rel = (pd.read_csv(C.OUT / "site_tmax_offsets_0010.csv").dropna(subset=["cell_lat"])
           .drop_duplicates(["cell_lat", "cell_lon"]).set_index(["cell_lat", "cell_lon"]))  # sites sharing a cell

    vals = {k: [] for k in ("tmax_mean", "tmax_range", "tmax_sd", "tmin_mean", "dtr_mean", "rain_mm",
                            "rain_days", "cell_height_m", "roughness_m")}
    for r in ssa.itertuples():
        d = pd.read_csv(C.OUT / "climate_2015_2024" / f"{r.cell_lat:.3f}_{r.cell_lon:.3f}.csv",
                        parse_dates=["date"])
        cv = CellValues((1,))
        cv.add(d["Tmax"].to_numpy()[:, None], d["Tmin"].to_numpy()[:, None], d["rain"].to_numpy()[:, None],
               d["date"].dt.month.to_numpy() - 1)
        for k, v in cv.values().items():
            vals[k].append(float(v[0]))
        rr = rel.loc[(r.cell_lat, r.cell_lon)]
        vals["cell_height_m"].append(float(rr["cell_height_m"]))
        vals["roughness_m"].append(float(rr["roughness_m"]))
    cells = {k: np.array(v) for k, v in vals.items()}
    lats, lons = ssa["cell_lat"].to_numpy(float), ssa["cell_lon"].to_numpy(float)
    cells["coast_km"] = np.array([float(rel.loc[(a, b), "coast_km"]) for a, b in zip(lats, lons)])
    cells["lat"], cells["lon"] = lats, lons
    cells["height_diff_m"] = np.zeros(len(ssa))
    off, se, se_st = model.predict(feature_matrix(cells))
    for k in ("tmin_mean", "dtr_mean", "cell_height_m", "coast_km"):
        ssa[k] = np.round(cells[k], 2)
    ssa["tmin_offset_c"], ssa["se_c"], ssa["se_station_c"] = off.round(2), se.round(2), se_st.round(2)
    ssa["method"] = "0027 regression-kriging (min range 150 km)"
    ssa["station_table_sha256"] = SHA
    ind = pts[pts["region"] != "SSA"].copy()
    ind["tmin_offset_c"], ind["se_c"], ind["se_station_c"] = 0.0, np.nan, np.nan
    ind["method"] = "uncorrected: outside the station table's area"
    out = pd.concat([ssa, ind], ignore_index=True)
    out.to_csv(C.OUT / "site_tmin_offsets_0027.csv", index=False)
    print(model.summary())
    print(out[["lat", "lon", "tmin_offset_c", "se_c", "coast_km", "method"]].to_string(index=False))


if __name__ == "__main__":
    main()
