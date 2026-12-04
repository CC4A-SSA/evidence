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

## All-ERA extension (0008 point 12; season dates: decision 0011) — stream A3

The same tiers and estimator, applied to every ERA 2026.1 paired comparison (CC BY 4.0; the release parquet pinned by md5) for the 12 in-scope practices at SSA sites. Season dates follow decision 0011: ERA's recorded planting and harvest ranges, issue #94 recovered dates (flagged), ERA's nearby fill and season-length rules, CHIRPS onset narrowing, and a 3 × 3 window grid so a season counts only if its class is date-stable. Comparisons already in D12 are left out. Outputs go to `Adaptation & Production Benefits/d12_era_all/` (next to LTE evidence); sensitivities in its `sens_central/`, `sens_reported_range/` and `sens_no94/` subfolders. Parameters and the practice-code crosswalk are in `config_era_all.py`.

```
PY=../../../climate-toolkit/.venv/bin/python
python -I e00_date_profile.py                                          # date profile quoted in 0011 (prints only)
python -I e00b_issue94_dates.py                                        # issue #94 dates from ERA's corrected source
python -I e01_era_screen.py                                            # screen, season dates and flags, comparison groups
PYTHONPATH=../../../climate-toolkit $PY -u e02_era_fetch_climate.py CACHE_DIR [WORKER N]  # climate for the needed years (log to local disk, not OneDrive)
../../../cc4a-hazards/.venv/bin/python e03a_era_offsets.py             # 0010 offsets (s03a unchanged)
python -I e03_era_classify_estimate.py                                 # 9-window tiers, date stability, s04 m (main + sensitivities)
for r in "" sens_central sens_reported_range sens_no94; do python -I e04_era_pooled.py single $r; python -I e04_era_pooled.py all $r; done  # REML, study random intercept
python -I e05_era_coverage.py [run]                                    # coverage table (main or a sensitivity folder)
python -I e06_era_search_log.py                                        # search_log rows for the ERA source (decision 0010 schema)
```
