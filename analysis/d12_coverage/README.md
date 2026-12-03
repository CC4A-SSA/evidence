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
