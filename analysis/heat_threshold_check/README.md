# Heat threshold check

Supports decision 0009, section 5: heat thresholds for pearl millet and sorghum, and later for cowpea, pigeon pea and Bambara groundnut. Everything here is Pending expert review.

## Files

- `check.py` tests option A against D12 trial seasons. It holds no data: run it on the D12 folder, `python3 check.py <D12 folder>`. Its results are internal.
- `heat_onset_evidence.csv` lists the evidence on where heat damage starts. It has one row per source and crop, 31 rows, compiled on 5 Dec 2026.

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
