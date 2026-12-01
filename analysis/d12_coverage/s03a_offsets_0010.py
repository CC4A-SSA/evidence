"""Step 3a: Tmax level offset at each SSA trial site by cc4a-hazards decision 0010 (proposed).

Uses the pipeline's own code read-only: OffsetModel (ridge regression on thirteen cell
values, then kriging of its errors with a Matern covariance and a noise term), fitted on
the pinned station table, as the tmax_offset stage does. A site's cell values are worked
out with the same code (CellValues, relief_values, Coast) from 2015-2024 CHIRTS-ERA5 and
CHIRPS v3 at the 0.05 degree cell centre (step 2b) and the ETOPO 2022 relief model.

Writes OUT/site_tmax_offsets_0010.csv with offset, se (the cell's correction) and
se_station. India sites are outside the station table's area and stay uncorrected (0).
Run with the cc4a-hazards venv:

    /Users/pstewarda/Documents/rprojects/cc4a-hazards/.venv/bin/python s03a_offsets_0010.py
"""

import csv
import hashlib

import numpy as np
import pandas as pd

import config as C
from cc4a_hazards import relief
from cc4a_hazards.tmax_offset import (ROUGH_DEG, CellValues, Coast, OffsetModel, feature_matrix,
                                      relief_values, station_matrix)

RES = 0.05
SHA = "eca0938de0e7bd77e31ad6f1ba13fef7a6e4a53f099879dcbafd21ca9aa938f4"  # runs/kenya.yaml pin


def cell_centre(v):
    return round(float(np.floor(v / RES) * RES + RES / 2), 3)


def main():
    digest = hashlib.sha256(C.STATIONS.read_bytes()).hexdigest()
    assert digest == SHA, f"station table {digest} is not the pinned {SHA}"
    stations = list(csv.DictReader(C.STATIONS.open(encoding="utf-8")))
    model = OffsetModel().fit(station_matrix(stations), np.array([float(r["bias"]) for r in stations]))

    s = pd.read_csv(C.OUT / "site_seasons.csv")
    pts = s.groupby(["lat", "lon"])["region"].first().reset_index()
    pts["cell_lat"] = pts["lat"].map(cell_centre)
    pts["cell_lon"] = pts["lon"].map(cell_centre)
    ssa = pts[pts["region"] == "SSA"].copy()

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
        pad = ROUGH_DEG + 2 * relief.STEP
        h, zl, zo = relief.fetch(r.cell_lat - pad, r.cell_lat + pad, r.cell_lon - pad, r.cell_lon + pad, 1)
        rv = relief_values(h, zl, zo, np.array([r.cell_lat]), np.array([r.cell_lon]), RES)
        vals["cell_height_m"].append(float(rv["cell_height_m"][0]))
        vals["roughness_m"].append(float(rv["roughness_m"][0]))
    cells = {k: np.array(v) for k, v in vals.items()}
    lats, lons = ssa["cell_lat"].to_numpy(float), ssa["cell_lon"].to_numpy(float)
    cells["coast_km"] = Coast().distance_km(lats, lons)
    cells["lat"], cells["lon"] = lats, lons
    cells["height_diff_m"] = np.zeros(len(ssa))
    off, se, se_st = model.predict(feature_matrix(cells))
    for k in ("tmax_mean", "cell_height_m", "roughness_m", "coast_km"):
        ssa[k] = np.round(cells[k], 2)
    ssa["tmax_offset_c"], ssa["se_c"], ssa["se_station_c"] = off.round(2), se.round(2), se_st.round(2)
    ssa["method"] = "0010 regression-kriging"
    ind = pts[pts["region"] != "SSA"].copy()
    ind["tmax_offset_c"], ind["se_c"], ind["se_station_c"] = 0.0, np.nan, np.nan
    ind["method"] = "uncorrected: outside the station table's area (no station within 500 km)"
    out = pd.concat([ssa, ind], ignore_index=True)
    out.to_csv(C.OUT / "site_tmax_offsets_0010.csv", index=False)
    print(model.summary())
    print(out[["lat", "lon", "tmax_offset_c", "se_c", "method"]].to_string(index=False))


if __name__ == "__main__":
    main()
