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

## Loss-defined tiers (decision 0014), 17 Dec 2026

Re-tier of the same D12 seasons on draft 0014 (Pending expert review): each season's class and tier
come from the loss its crop's own `loss_functions` rows predict, at cc4a-evidence `8a18186` (pinned
in `s03_classify_0014.py`), with the B2 bands 10 / 25 / 50 %. Rulings (Pete, via the orchestrator):
"Approve", "Larger component", "Cap at cycle" (16 Dec). Outputs go to `LTE evidence/d12/0014/`;
the 0009 outputs stay where they are and are not mixed with these.

Maize was held until stream B's capped-window commit (da8aae5) was merged and the seasons v4 stores
rebuilt; it was released on 17 Dec 2026 (pin `8a18186`). Its heat counts from sowing to min(150 days,
cycle). Sahel maize heat stays in use, flagged "Pending expert review" (decision 0018; Pete, 17 Dec
2026, "Keep, flag"): maize seasons in the Sahel calendar run's box (Ibadan) and any season above the
maize row's 120 DD valid range are flagged `maize_heat_pending_review` and shown "+prov" on the map.
The outputs of the first run (maize held) are kept in
`LTE evidence/d12/0014_run1_maize_held/`.

Two single-season maize m above 1 (C2.2 heat moderate at Mbita, 1.43, C2.1 until decision 0020; C2.2 drought severe at Zimuto,
1.79) are kept out of the tables (Pete, 17 Dec 2026, "Keep out but log the decision"; decision 0008
point 13). They stay in the step 4 outputs, flagged `m_held_out` with the reason, and the map shows
"m held out". Release when more seasons support the cell; Pending expert review.

```
HZ=../../../cc4a-hazards/.venv/bin/python
PY=../../../climate-toolkit/.venv/bin/python
$HZ s03b_tmin_offsets_0027.py      # 0027 Tmin offset and SE per site (relief values from step 3a; no download)
$HZ s03c_calendar_v7.py            # calendar v7 sowing day and cycle at sites in the Kenya and Sahel runs
$PY s03_classify_0014.py           # Ld, Lh, L, class and tier per season; variants (offsets +/-1 SE, Tmax-only, ERA5-Land, high/low parameters, cycle)
$PY s04_estimate_0014.py           # m, F1/F3 on the 0014 classes (estimator of step 4), cell stability
$PY s05_coverage_0014.py           # coverage map, 0009 -> 0014 transition of seasons and cells
```

## C2.1 is living cover (decision 0020), 18 Dec 2026

The four D12 contrasts mapped to C2.1 were all mulch: Mbita, Sadore, Ibadan 1980 and Gampela. They are
now C2.2 (`config.py`, `PRACTICE` and `SADORE`), and D12 has no C2.1 trial. Gampela (brought-in shrub
branch mulch, no tillage contrast) is in `PROVISIONAL_TRIALS` ("+prov"). The Mbita `HELD_OUT_M` key moved
to C2.2. In the all-ERA crosswalk, mulch `b27*` moved from C2.1 to C2.2 (`config_era_all.py`).

Rerun on 18 Dec 2026: `s01` (paired seasons), then the 0009 chain (`s04_estimate.py`, `s04_estimate.py
sens`, `s05_coverage.py`) and the 0014 chain (`s04_estimate_0014.py`, `s05_coverage_0014.py`). `s03` does
not depend on the practice and was not rerun. `s01b` was not rerun because its CHIRPS cache is gone and a
rerun would fetch: its 440 Sadore rows were carried over from the previous `paired_seasons.csv` with the
practice changed to C2.2. Only `practice_id` and `practice_note` differ from the previous run, and no `m`
changed.

`s04_estimate.py` and `s05_coverage.py` now take an output folder; run on the 0009 inputs they give
byte-identical outputs to before (checked 17 Dec 2026).

## All-ERA extension (0008 point 12; season dates: decision 0011) — stream A3

The same tiers and estimator, applied to every ERA 2026.1 paired comparison (CC BY 4.0; the release parquet pinned by md5) for the 12 in-scope practices at SSA sites. Season dates follow decision 0011: ERA's recorded planting and harvest ranges, issue #94 recovered dates (flagged), ERA's nearby fill and season-length rules, CHIRPS onset narrowing, and a 3 × 3 window grid so a season counts only if its class is date-stable. Comparisons already in D12 are left out. Outputs go to `Adaptation & Production Benefits/d12_era_all/` (next to LTE evidence); sensitivities in its `sens_central/`, `sens_reported_range/` and `sens_no94/` subfolders. Since 20 Dec 2026 the classes are the decision 0014 loss tiers (decision 0022; Pete: "Move to 0014 classes (Recommended)"), with the 0014 predicted loss as L_C; the 0009 tiers are kept in `0009/` for comparison. Parameters and the practice-code crosswalk are in `config_era_all.py`.

```
PY=../../../climate-toolkit/.venv/bin/python
python -I e00_date_profile.py                                          # date profile quoted in 0011 (prints only)
python -I e00b_issue94_dates.py                                        # issue #94 dates from ERA's corrected source
python -I e01_era_screen.py                                            # screen, season dates and flags, comparison groups
PYTHONPATH=../../../climate-toolkit $PY -u e02_era_fetch_climate.py CACHE_DIR [WORKER N]  # climate for the needed years (log to local disk, not OneDrive)
../../../cc4a-hazards/.venv/bin/python e03a_era_offsets.py             # 0010 offsets (s03a unchanged)
python -I e03_era_classify_estimate.py                                 # 0009 9-window tiers into 0009/ (comparison only since 20 Dec 2026)
../../../cc4a-hazards/.venv/bin/python -c "import sys; sys.path.insert(0, '.'); import config as C, config_era_all as E; C.OUT = E.OUT; import s03b_tmin_offsets_0027 as S; S.main()"  # 0027 Tmin offsets for the ERA sites (no download)
python -I e03_0014_era_classify.py                                     # 0014 classes (decision 0022) and s04 m on them (main + sensitivities)
for r in "" sens_central sens_reported_range sens_no94; do python -I e04_era_pooled.py single $r; python -I e04_era_pooled.py all $r; done  # REML, study random intercept
python -I e05_era_coverage.py [run]                                    # coverage table (main or a sensitivity folder)
python -I e06_era_search_log.py                                        # search_log rows for the ERA source (decision 0010 schema)
```
