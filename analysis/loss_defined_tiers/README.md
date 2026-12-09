# Loss-defined tiers test

Supports decision 0014 (draft). Pending expert review.

- `kenya_test.py` compares today's hazard-defined tiers with tiers set by predicted loss (bands B1 0/25/50 % and B2 10/25/50 %) on the cc4a-hazards Kenya cube, and runs the Lobell degree-day check for maize. It holds no data and reads the cc4a-hazards stores read-only through that package:

      cd <cc4a-hazards>
      CC4A_HAZARDS_DATA=<cc4a-hazards>/data .venv/bin/python <this folder>/kenya_test.py runs/kenya.yaml <spam2020V1r2_SSA_A_TA.csv> <out.txt>

- Parameters are copied from `data/loss_functions.csv` and `tables/crop_thresholds.csv` as of 9 Dec 2026 (constants at the top of the script).
- The Sahel figures in 0014 come from the cc4a-hazards cell file `data/reports/sahel_cells.npz` (5 Dec 2026, T2 tiers): loss = 1 - exp(-0.01 x dd_new), tiered by the same bands, weighted by crop area.
- Run on 9 Dec 2026. Output is not committed.
