# Loss-defined tiers test

Supports decision 0014 (draft). Pending expert review.

- `kenya_test.py` compares today's hazard-defined tiers with tiers set by predicted loss (bands B1 0/25/50 % and B2 10/25/50 %) on the cc4a-hazards Kenya cube, and runs the Lobell degree-day check for maize. It holds no data and reads the cc4a-hazards stores read-only through that package:

      cd <cc4a-hazards>
      CC4A_HAZARDS_DATA=<cc4a-hazards>/data .venv/bin/python <this folder>/kenya_test.py runs/kenya.yaml <spam2020V1r2_SSA_A_TA.csv> <out.txt>

- Parameters are copied from `data/loss_functions.csv` and `tables/crop_thresholds.csv` as of 9 Dec 2026 (constants at the top of the script).
- `sahel_test.py` does the same for heat on the cc4a-hazards cell file `data/reports/sahel_cells.npz` (5 Dec 2026, T2 tiers): loss = 1 - exp(-k x dd_new), k 0.01 and 0.017, tiered by the same bands, weighted by crop area. Run with any Python that has numpy: `python3 -I sahel_test.py <cc4a-hazards>/data/reports/sahel_cells.npz`.
- Both scripts take other band sets through the environment variable `LDT_BANDS`, a JSON object of name to [floor, severe edge, extreme edge], e.g. `LDT_BANDS='{"10/30/50": [0.10, 0.30, 0.50]}'`. Each line then also reports the share of season-years whose tier differs from B1. Used for the band-edge literature check in 0014 section 1a.
- Run on 9 Dec 2026. Output is not committed.
- `kenya_test.py` also takes `LDT_RANGE_C` (default 12), the assumed daily range for the sine-day Lobell check.
- `era_range_check.py` checks that assumption at the decision-0012 ERA trial sites, which hold CHIRTS-ERA5 Tmin: `python3 -I era_range_check.py <OneDrive .../d12_era_all>`. Read only; a site-level check, not a cube result (0014 point 9).
- `kenya_test.py` also prints a stage-weighted sensitivity for maize (sine degree days in the two dekads around silking x 0.07, Lobell et al. 2011 SI Fig. S3; labelled sensitivity only). `LDT_DEKAD_DIR` pins a finished dekad store, e.g. `data/kenya/dekads/a2f7d18a9accfe61` (the 9 Dec runs), when the package's current settings point at one not yet built.
- `LDT_ONSET` sets window placement in `kenya_test.py`: `each` (each year's onset; default, now the sensitivity case), `median` (median of the years' onset dekads per cell; the cc4a-hazards proposal for the usual onset) or `mean_start` (the onset store's climatological first-season start). Fixed placements put a window in every year. Pete ruled for the usual onset on 9 Dec 2026 (cc4a-hazards 0016; 0014 point 9).
- `kenya_test.py` prints a REAL DD block when the dekad store has `degree_days` (cc4a-hazards dekads v3): pipeline sine degree days, daily range, Lobell's Tmax-28 °C check and the stage sensitivity. It imports cc4a-hazards code, including changes not yet committed there; its main figures are reproduced by `flowering_weights.py`.
- `flowering_weights.py` tests flowering weights on a normalised season (W0 whole season; W1 Pete's s 0.4-0.7; W2 softer; W3 Lobell's silking stage; T today's metric) on 150-day and calendar cycles, for three window placements, and runs the HarvestStat Kenya maize yield test. It reads the cc4a-hazards stores only and imports no pipeline code: `python3 -I flowering_weights.py <dekads.zarr> <calendar.zarr> <onset.zarr> <SPAM CSV> <hvstat CSV> <hvstat GPKG> <out.txt>` (any Python with numpy and zarr). 0014 point 9.
