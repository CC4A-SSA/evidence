# Arabica heat: offer rows from the crop-model session

Pending expert review.

## Provenance

- `heat_offer_rows.csv` is a byte-for-byte copy of `runs/arabica/heat_offer_rows.csv` in the repository cc4a-crop-models, commit 0be3724 (21 Dec 2026). SHA-256 e5907381af600aefbbcb01d8d6545de79e1559d552f9ce563491a6a89b07851c. It replaces the copy from commit 44d7bab: the losses are unchanged, `valid_to_dT` now follows the VPD rule, three `range_flag` values change, and the rule heads every row's `note`.
- It was written by `scripts/arabica_heat_empirical.py` in that repository. The method and the ruling are in its `docs/decisions/0002-arabica-empirical-heat.md`.
- The file is kept as fetched, so it has LF line endings, not the CRLF of this repository's other CSV files. Do not edit it here. One exception: on 23 Dec 2026 a dated caveat was appended to the `note` of the Ruiru and Lyamungu rows (16 rows), with the csv module (decision 0017, amendment of that date). Nothing else changed.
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

## Valid range: the VPD rule

- **Rule (Pete, 21 Dec 2026, "Adopt VPD rule, flagged (Recommended)"):** valid while under a third of growing seasons (this and last season averaged, 1991–2020) have VPD above 0.94 kPa, where the Kath et al. 2022 data end. Beyond that the loss is a lower bound (VPD held at 0.94 kPa). Pending expert review.
- **At the six sites:** Jimma +1.5 °C, Awada +2, Ruiru, Buginyanya and Rubona +3, Lyamungu +5. The file's `valid_to_dT` and `range_flag` follow the rule.
- **History:** the first ruling the same day ("Offer now, flagged") held the range at +2 °C at all six sites. The rule replaces it. Against that hold, Jimma +2 °C becomes a lower bound and Lyamungu +3 to +5 °C become valid.
- **Later:** once gridded VPD exists (the hazard pipeline's AgERA5 VPD), the same rule gives a limit for each place. Until then the site rows follow it.

## Inputs, licences and attribution

- **Kath et al. (2022)**, *Nature Food* 3: 871–880, doi:10.1038/s43016-022-00614-8. The threshold. The slope was read by eye from Fig. 2 of the authors' preprint. The preprint is a restricted copy of unknown licence; it is not in this repository and is not cited as a source. The published main text was not read.
- **TerraClimate v1.1**, CC BY 4.0. Cite Abatzoglou et al. (2018), *Scientific Data* 5: 170191, doi:10.1038/sdata.2017.191, and the v1.1 record (doi:10.5281/zenodo.23961197). The files also ask to acknowledge CHELSA, CRU TS and ERA5. Kath et al. used v1.0, so a site within a few hundredths of 0.82 kPa counts as on the threshold (Jimma, 0.814).
- **Pipeline temperatures:** corrected CHIRTS-ERA5 Tmax and Tmin (cc4a-hazards offsets).
- **Dewpoint:** NASA POWER, under the rule that POWER fills variables the pipeline lacks.

## Caveat: Ruiru and Lyamungu (23 Dec 2026)

Pete, 23 Dec 2026: "Yes, add caveat". The rows stay, with no number changed. The losses at Ruiru (Kenya) and Lyamungu (Tanzania) are likely underestimated, for two reasons:

- **Scale.** The function was fitted on national growing-season VPD built with coffee mapping data. Kath et al. 2022 name MapSPAM in their Data availability statement, and E-2016 records the production weighting. Each site series, by contrast, is one TerraClimate grid cell at a research station. A station cell need not match the national coffee-area value the threshold was fitted on. Today's site values are Ruiru 0.703 kPa and Lyamungu 0.528 kPa, both well below the 0.82 kPa threshold.
- **Tanzanian yield record.** Craparo et al. (2015) report yield losses of 137 ± 16.87 kg/ha per 1 °C rise in night-time temperature in the northern Tanzanian highlands (1961–2012). For the 5.1 % loss these rows give at Lyamungu at +1 °C to match that, yields would need to be about 2,700 kg/ha. That is several times the national-scale yield of about 640 kg/ha at the threshold in Kath et al. Fig. 2 (E-2016).

The cause and size of the gap are under review. Pending expert review.
