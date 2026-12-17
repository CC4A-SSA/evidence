"""Step 3c: cc4a-hazards calendar v7 at each trial site (usual sowing day and cycle length).

Reads the pipeline's calendar stores read-only (Kenya 0d8698cd7f05a252, Sahel 15aaaa53f19caaea,
calendar stage version 7) at the 0.05 degree cell nearest each site that lies inside a run's box.
Sites outside both boxes get no calendar values. First season only (the D12 trials are one season
per year). Writes OUT/site_calendar_v7.csv: one row per site x crop.

Used by step 3 (0014) where a loss_functions row counts over the calendar's cycle: pearl millet
(main, Pete 15 Dec 2026 "Use calendar") and sorghum (sensitivity). Run with the cc4a-hazards venv:

    /Users/pstewarda/Documents/rprojects/cc4a-hazards/.venv/bin/python s03c_calendar_v7.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

import config as C

HAZARDS = Path("/Users/pstewarda/Documents/rprojects/cc4a-hazards/data")
CALENDARS = {"kenya": "0d8698cd7f05a252", "sahel": "15aaaa53f19caaea"}


def main():
    s = pd.read_csv(C.OUT / "site_seasons.csv")
    sites = s.groupby(["lat", "lon", "crop"]).size().reset_index()[["lat", "lon", "crop"]]
    rows = []
    for run, key in CALENDARS.items():
        root = HAZARDS / run / "calendar" / key
        prov = json.loads((root / "provenance.json").read_text())
        assert prov["stage"] == "calendar" and prov["stage_version"] == 7, prov["stage_version"]
        assert prov["stage_key"].startswith(key), prov["stage_key"]
        ds = xr.open_zarr(root / "calendar.zarr")
        names = ds["crop"].attrs["flag_meanings"].split()
        lat0, lat1 = float(ds.lat.min()), float(ds.lat.max())
        lon0, lon1 = float(ds.lon.min()), float(ds.lon.max())
        for r in sites.itertuples():
            if not (lat0 - 0.025 <= r.lat <= lat1 + 0.025 and lon0 - 0.025 <= r.lon <= lon1 + 0.025):
                continue
            c = ds.sel(lat=r.lat, lon=r.lon, method="nearest")
            sow = float(c["sowing"].isel(season=0))
            cyc = (float(c["cycle_days"].isel(crop=names.index(r.crop), season=0))
                   if r.crop in names else np.nan)
            rows.append({"lat": r.lat, "lon": r.lon, "crop": r.crop, "calendar_run": run, "calendar_key": key,
                         "cell_lat": round(float(c.lat), 3), "cell_lon": round(float(c.lon), 3),
                         "sowing_doy": sow, "cycle_days": cyc,
                         "calendar_git_commit": prov.get("git_commit", ""),
                         "calendar_git_dirty": prov.get("git_dirty", "")})
    out = pd.DataFrame(rows)
    out.to_csv(C.OUT / "site_calendar_v7.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
