# Heat threshold check

Supports decision 0009, section 5: heat thresholds for pearl millet and sorghum, and later for cowpea, pigeon pea and Bambara groundnut. Everything here is Pending expert review.

## Files

- `check.py` tests option A against D12 trial seasons. It holds no data: run it on the D12 folder, `python3 check.py <D12 folder>`. Its results are internal.
- `heat_onset_evidence.csv` lists the evidence on where heat damage starts. It has one row per source and crop, 31 rows, compiled on 5 Dec 2026.
- `sahel_yield_tiers.py` runs pass tests 4 and 5 of the Sahel check: do the tiers order subnational yields? It holds no data. Run `python3 -I sahel_yield_tiers.py <hvstat_africa_data_v1.2.csv> <tier_table.csv>`.
  - Yields come from HarvestStat Africa v1.2 (Lee et al. 2025; Dryad, CC0).
  - The tier table comes from the cc4a-hazards session. Its required columns are listed in the script's header: `fnid`, `crop`, `year`, `tier_old`, `tier_new`, with optional `season_name`, `dd_new` and tiers at ±1 SE.
  - Tested on synthetic data, 5 Dec 2026. The HarvestStat v1.2 column names were checked against the real file the same day.
  - It uses the plain product names only (`Sorghum`; `Millet`). Burkina Faso's `Sorghum (Red)` rows from 2008 appear to be a subset of `Sorghum`, so summing both would double count.
  - It keeps the main rain-fed season only: HarvestStat `Main`, plus Nigeria's `Wet`. Off-season, irrigated and recessional rows are dropped.
  - Burkina Faso lists some unit-years under both `All (PS)` and `Rainfed (PS)` with near-identical figures. The script keeps `All (PS)`.
  - By default it keeps only units lying wholly inside the pipeline's box (`unit_share_in_box` ≥ 0.999). Change this with `--min-share`.
  - It was run on the real files on 5 Dec 2026. The results are internal.

## Columns of `heat_onset_evidence.csv`

| Column | Meaning |
|---|---|
| `row_id` | HO-01 onwards |
| `crop` | Crop, or a named analogue crop |
| `stage` | The growth stage or period the value refers to |
| `temp_statistic` | What temperature the value is on: daily Tmax, a mean, night temperature, degree days. "not stated" if the source does not say |
| `threshold_c`, `threshold_kind` | The threshold or onset in °C, and what kind it is (optimum, damage onset, yield decline onset, lethal, base of a fitted slope, direction only) |
| `optimum_range_c`, `lethal_c` | The optimum range and lethal or absolute maximum, where the source gives them |
| `slope`, `slope_unit` | Yield response per °C, or the source's own form |
| `setting`, `field_or_controlled` | The study design, and whether it is field data, controlled conditions, an expert compilation or a database |
| `region`, `place`, `n`, `years` | Where and how much data |
| `evidence_id` | The register row, where the source is registered |
| `citation`, `doi_or_url`, `locator` | Source and page |
| `read_depth` | Full text, abstract, database row or own analysis |
| `status` | Pending expert review for every row |
| `note` | Caveats |

## What is not here

- **The Concern Worldwide (2017) stage values by figure.** The report allows copying for personal and non-commercial use with acknowledgement. Publishing its transcribed table goes beyond that, so the cc4a-hazards licence register leaves that row open. This file carries only the report's text statements, with pages. The stage values are in the internal note of 5 Dec 2026.
- **D12 numbers.** They are internal. The D12 rows say what was found, without values.
