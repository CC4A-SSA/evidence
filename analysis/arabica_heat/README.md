# Arabica heat: offer rows from the crop-model session

Pending expert review.

## Provenance

- `heat_offer_rows.csv` is a byte-for-byte copy of `runs/arabica/heat_offer_rows.csv` in the repository cc4a-crop-models, commit 44d7bab (20 Dec 2026). SHA-256 c13a191737d8b36c524544e0d4442b592cd0c95b7c2219358926a837bf391b47.
- It was written by `scripts/arabica_heat_empirical.py` in that repository. The method and the ruling are in its `docs/decisions/0002-arabica-empirical-heat.md`.
- The file is kept as fetched, so it has LF line endings, not the CRLF of this repository's other CSV files. Do not edit it here.
- In the tables it feeds the `coffee_arabica` heat row of `data/loss_functions.csv` (evidence E-2016 and E-2017; sources S-KATH2022 and S-CC4A-MDEC0002). See decision 0017, amendment of 21 Dec 2026.

## What the rows are

48 rows: six sites (Jimma, Awada, Ruiru, Buginyanya, Rubona, Lyamungu) times warming of +0.5, +1, +1.5, +2, +3, +4, +5 and +6 °C. No row for Mbimba: its baseline VPD is above 0.94 kPa in 83 % of seasons, outside the paper's data.

| Column | Meaning |
|---|---|
| commodity, hazard | arabica coffee; heat through growing-season mean VPD |
| site, country | Site and its country |
| season | Kath et al. growing season (`Kath S2`, from their Table S2), or the calendar year in Uganda and Rwanda, which the paper does not cover |
| dT | Uniform warming, °C, at constant relative humidity |
| loss | 1 − mean yield at dT / mean yield today, 1991–2020, this and last season weighted equally. A fraction, not a percent |
| range_flag | `valid` or `lower bound`, as the crop-model session judged it (see below) |
| valid_to_dT | Warming the crop-model session judged valid at the site, °C |
| vpd_baseline_kpa | Site growing-season mean VPD today, TerraClimate v1.1, 1991–2020 |
| vpd_at_dT_kpa | The same after warming, by the delta method |
| share_seasons_over_094 | Share of seasons with VPD above 0.94 kPa, where the paper's data end |
| basis, confidence, status, note | Empirical field relationship at site weather; low; Pending expert review; the caveats |

The function: relative yield = 1 − 1.1 × (VPD − 0.82) below 0.82 kPa, and 1 − 4.6 × (VPD − 0.82) from 0.82 to 0.94 kPa, against the yield at the threshold. VPD above 0.94 kPa is held at 0.94, so the loss is a lower bound there.

## Ruled range and the file's range_flag

- **Ruled range (Pete, 21 Dec 2026, "Offer now, flagged"):** valid up to +2 °C at all six sites. Beyond +2 °C the loss is a lower bound.
- **The file's `range_flag`** marks +3 °C `valid` at four sites: Ruiru, Buginyanya, Rubona and Lyamungu (under a third of seasons pass 0.94 kPa there). That is the crop-model session's judgement and is not ruled. The file is kept as it is; the loss table states the ruled range.

## Inputs, licences and attribution

- **Kath et al. (2022)**, *Nature Food* 3: 871–880, doi:10.1038/s43016-022-00614-8. The threshold. The slope was read by eye from Fig. 2 of the authors' preprint. The preprint is a restricted copy of unknown licence; it is not in this repository and is not cited as a source. The published main text was not read.
- **TerraClimate v1.1**, CC BY 4.0. Cite Abatzoglou et al. (2018), *Scientific Data* 5: 170191, doi:10.1038/sdata.2017.191, and the v1.1 record (doi:10.5281/zenodo.23961197). The files also ask to acknowledge CHELSA, CRU TS and ERA5. Kath et al. used v1.0, so a site within a few hundredths of 0.82 kPa counts as on the threshold (Jimma, 0.814).
- **Pipeline temperatures:** corrected CHIRTS-ERA5 Tmax and Tmin (cc4a-hazards offsets).
- **Dewpoint:** NASA POWER, under the rule that POWER fills variables the pipeline lacks.
