"""All-ERA step 3a: 0010 Tmax offsets at every all-ERA point, with D12 step 3a unchanged.

Points the shared config at config_era_all.OUT (cell climate in OUT/climate_2015_2024 from
e02) and runs s03a_offsets_0010.main() on the points whose point and cell climate both exist
(points whose fetch failed are listed and left out). Run with the cc4a-hazards venv:

    /Users/pstewarda/Documents/rprojects/cc4a-hazards/.venv/bin/python e03a_era_offsets.py
"""

import pandas as pd

import config as C
import config_era_all as E

C.OUT = E.OUT

import s03a_offsets_0010  # noqa: E402
from s03a_offsets_0010 import cell_centre  # noqa: E402


def main():
    full = E.OUT / "site_seasons.csv"
    keep = pd.read_csv(full)
    pts = {p.stem for p in E.CLIMATE.glob("*.csv")}
    cells = {p.stem for p in E.CLIMATE_CELLS.glob("*.csv")}
    ok = [(f"{a:.4f}_{b:.4f}" in pts) and (f"{cell_centre(a):.3f}_{cell_centre(b):.3f}" in cells)
          for a, b in zip(keep["lat"], keep["lon"])]
    miss = keep.loc[[not v for v in ok], ["lat", "lon"]].drop_duplicates()
    print("points without climate (left out):", len(miss), miss.to_dict("records"))
    try:
        keep[ok].to_csv(full, index=False)
        s03a_offsets_0010.main()
    finally:
        keep.to_csv(full, index=False)


if __name__ == "__main__":
    main()
