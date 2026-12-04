# D12 coverage analysis (stream A1)

Code only. The method is decision [0008](../../docs/decisions/0008-d12-trial-season-coverage.md) (draft, Pending expert review). The inputs are the ERA LTE paired seasons (internal; reuse pending Michel Rwema's agreement). Outputs go to the project OneDrive (`LTE evidence/d12/`), never to this repository.

Run with the climate-toolkit environment:

```
PY=../../../climate-toolkit/.venv/bin/python
$PY s01_seasons.py                                              # practice and trial mapping, site-season windows
PYTHONPATH=../../../climate-toolkit $PY s01b_sadore.py CACHE_DIR      # open Sadore trial (inferred codes, onset rule)
PYTHONPATH=../../../climate-toolkit $PY s02_fetch_climate.py CACHE_DIR   # CHIRPS v3, CHIRTS-ERA5, ERA5-Land
PYTHONPATH=../../../climate-toolkit $PY s02b_fetch_offset_climate.py CACHE_DIR  # 2015-2024 site cells for 0010
../../../cc4a-hazards/.venv/bin/python s03a_offsets_0010.py      # 0010 regression-kriging offset and SE per site
$PY s03_classify.py                                             # drought, heat (+/-1 SE) and hot_dry tiers
$PY s04_estimate.py && $PY s04_estimate.py sens                 # g_norm, m, F1/F3; ERA5-Land sensitivity
$PY s05_coverage.py                                             # coverage map
```

Parameters (tiers, day rule, hot_dry switch, estimator floors) are in `config.py`.

## All-ERA extension (0008 point 12): on hold, moved to sub-stream A3

Not run: the planting and harvest date handling is open (Pete, 3 Dec 2026). The same tiers and estimator, applied to every ERA 2026.1 paired comparison (CC BY 4.0) for the 12 in-scope practices at SSA sites with coordinates and planting dates. Comparisons already in D12 are left out. Outputs go to `LTE evidence/d12_era_all/`. Parameters and the practice-code crosswalk are in `config_era_all.py`.

```
PY=../../../climate-toolkit/.venv/bin/python
$PY e01_era_screen.py                                                  # screen ERA 2026.1, windows, comparison groups
PYTHONPATH=../../../climate-toolkit $PY e02_era_fetch_climate.py CACHE_DIR [WORKER N]  # point and 0.05-degree cell climate
../../../cc4a-hazards/.venv/bin/python e03a_era_offsets.py             # 0010 offsets (s03a unchanged)
$PY e03_era_classify_estimate.py                                       # tiers (s03) and within-group m (s04), unchanged code
$PY e04_era_pooled.py && $PY e04_era_pooled.py all                      # pooled lnRR-on-tier regression (needs scipy)
$PY e05_era_coverage.py                                                # coverage table with ERA comparisons screened and used
```
