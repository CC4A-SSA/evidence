# 0007 Livestock drought loss: a broken-line rule on the seasonal NDVI anomaly

**Status:** Draft, 29 Nov 2026. Pending expert review. Drafted by stream B for the orchestrator after the reviewer chose "Draft rule + more evidence" for pilot 4 target B4 (29 Nov). This note proposes values but changes nothing in `loss_functions`. The B4 `--pool` rerun (8 more papers) is under way; its rows may change the values below.

## Context

There is no livestock row in `loss_functions` today. Target A2d (feed under drought) found no usable numbers. Target B4 went to the hazard side instead: how well an observed vegetation signal predicts herd deaths. It registered E-0551 to E-0555 (I-075). Two panels from the Marsabit index-insurance household data (northern Kenya) carry the rule:

| Evidence | Source | Finding |
|---|---|---|
| E-0551 | Kenduiywo et al. 2021 | Mean seasonal herd mortality 13 % of tropical livestock units (TLU); worst sub-location season about 65 % |
| E-0552 | Kenduiywo et al. 2021 | Mortality falls as the NDVI z-score rises, up to about −1; above −1 there is hardly any effect; R² 0.2 to 0.51 |
| E-0553 | Kahiu et al. 2024 | Drought causes 66 % of reported losses, disease 19 % |
| E-0554 | Kahiu et al. 2024 | Mortality hardly responds above a forage-index anomaly of about 0; random-forest R² 0.59 to 0.84 |

The index-based livestock insurance (IBLI) contract in northern Kenya was designed this way: an index of predicted area-average mortality, fitted to household herd-mortality panels against remotely sensed vegetation data (Chantarat et al. 2013). Kenduiywo et al. 2021 say their segmented model is "very similar" to the model of that first contract.

## Proposed rule

Use the `piecewise` form from decision 0005, mirrored: loss is zero above a break in the seasonal NDVI anomaly and rises in a straight line below it.

> excess TLU mortality in a season = b × max(0, break − z), capped at 100 %

- **z** is the season's NDVI z-score for the area: the season's mean NDVI (log-transformed) minus the area's mean across all years, divided by its standard deviation (Kenduiywo et al. 2021, Eq 13).
- **break** = −1.1 (range −0.93 to −1.09 over the four NDVI products).
- **b** = 0.28 per unit of z, that is 28 percentage points of herd (TLU) lost per season for each standard deviation below the break (range 0.22 to 0.30 over the four NDVI products).

| z | Excess mortality (central) | Total read off the fitted line (excess plus 11.7 % at the break) |
|---|---|---|
| −1.0 or above | 0 | about 11-12 % |
| −1.5 | 11.6 % | 23 % |
| −2.0 | 25.7 % | 37 % |
| −2.4 (the fitted line's left end) | 36.9 % | 49 % |

**Above the break.** The fitted line still slopes slightly there (about −0.02 per z), and mortality at the break is 11-12 %. That level matches the 13 % mean (E-0551). It is normal-season mortality, mostly disease and other causes (E-0553), and it belongs in the baseline (decision 0004), not in the drought loss. The rule counts only the excess below the break.

## How the slope was read (E-0552)

The paper prints no coefficients for its segmented model, so the line was read off Fig 3 with `scripts/read_kenduiywo_fig3.py`:

1. Fig 3 is an embedded 2220 × 2492 pixel JPEG (300 ppi) on PDF page 14. It was extracted unchanged with `pdfimages`.
2. In each panel the script finds the plot frame and detects the tick marks. The y axis has seven ticks from 0 to 0.6, 134 pixels per 0.1 of mortality. The x axis has six ticks, about 80 pixels per unit of z.
3. It takes the red pixels of the segmented-regression line (`sm`) and their median row in each pixel column, converts them to data units, and fits a two-segment broken line, searching for the break in steps of 0.01 z.
4. The fit to the drawn line has an RMSE of 0.001 or less in mortality for every panel, so reading error is small next to the model's own spread.
5. No standard errors are printed, so the statistical uncertainty of b is unknown. The low and high above are the spread across NDVI products, not a confidence interval.

| Panel (axis title) | Break (z) | Mortality at break | Slope below break (per z) | Slope above |
|---|---|---|---|---|
| LMD, log MODIS NDVI (central) | −1.09 | 0.117 | −0.282 | −0.019 |
| MD, MODIS NDVI | −0.96 | 0.112 | −0.303 | −0.017 |
| LNO, log NOAA NDVI | −1.09 | 0.118 | −0.222 | −0.016 |
| NO, NOAA NDVI | −0.93 | 0.111 | −0.239 | −0.013 |
| RN, rainfall (not used) | −0.98 | 0.105 | −0.338 | −0.010 |
| LRN, log rainfall (not used) | −1.01 | 0.107 | −0.178 | −0.011 |

- The central value is LMD because the paper rates segmented regression on log MODIS NDVI its best model, on both R² (0.47) and its insurance-benefit measure (0.5) (Fig 6 and text p. 13).
- The panels are labelled here by their axis titles. The caption lists the panels in a different order.
- Rainfall panels are shown for comparison only. B4 asked for a vegetation signal.

## Limits

- **One place.** Marsabit, 15 sub-locations, 2008-2015. Whether the break and slope transfer to other rangelands (the Sahel, southern Africa, mixed farms) is untested.
- **Pooled species.** Mortality is in TLU (cattle, camels, sheep and goats), so the slope is for a mixed pastoral herd, not for one species (I-075).
- **The break depends on the index.** Kahiu et al. 2024 (E-0554) put the break near 0 for a cumulative forage index (NDVI or leaf area). That is not a different finding but a different index scale. The break must be read with the index it was fitted on.
- **Noise.** High mortality also occurs in good seasons (disease), and R² is at most about 0.5.
- **Cross-check on the same data (Miller et al. 2020; E-0556, E-0557).**
  - Miller et al. use the same Marsabit household data (2010-2015) and a cumulative-NDVI z-score. They find r = −0.45 between the index and seasonal mortality.
  - Mean mortality is 11 % in seasons with no insurance payout (index above the 20th percentile) and 30 % in seasons with a full payout (index at or below the 1st percentile).
  - The 11 % matches this rule's normal-season level.
  - The 30 % is below the rule's line at z = −2.3 (about 47 % total). That z takes the 1st percentile as −2.3 under a normal approximation; the paper gives no z for it.
  - So the central slope may run high in the worst seasons. Because the data are the same, this is a check on the reading, not independent evidence.
- **All causes.** Household-reported deaths include every cause. The excess below the break is read as drought, which E-0553 (66 % drought) supports but does not prove for each season.

## Deaths are an asset loss

A dead animal is lost capital, not one season's output. A herd takes years to rebuild, and the household loses milk, offtake and draught power until it does. Crop loss rules assume the plant is replaced next season (decision 0006, section 3).

This is the same question as 0006 option 3c: keep tree and animal deaths in a separate asset-loss record, apart from seasonal yield loss. Then a practice that keeps animals alive (fodder banks, destocking and restocking, index insurance payouts) can be credited over the rebuilding years, not one season. The choice between 3b, 3c and 3d in 0006 should be made for perennials and livestock together.

Seasonal flow losses under drought (milk, body condition such as E-0555, prices) are not in this rule. They would be a second livestock row if evidence is found.

## What changes if accepted

- **`loss_functions`:**
  - a livestock drought row: `piecewise`, break −1.1, b 0.28 (0.22 to 0.30), basis `own`, evidence E-0551 to E-0554, confidence low.
  - The commodity needs a decision (I-075): a pooled `livestock` commodity, or the same row for `cattle`, `sheep_goats` and `camels` with the pooled panel as proxy.
- **`definitions.csv`:** the `piecewise` definition (decision 0005) is written for heat, rising above the break. It would need to allow a falling signal, rising below the break.
- **`metric_base_c`:** the column name assumes °C. A z-score break would need a general name, such as `metric_base`, or its own column.
- **In `cc4a-hazards`:** a seasonal NDVI anomaly per pixel, as defined above. That is a new hazard input for the pipeline's own session.
- **build.py:** an evaluator for the mirrored `piecewise` form (orchestrator).

## Questions for review

1. Accept the broken-line form with break −1.1 and b 0.28, or wait for the B4 rerun?
2. One pooled livestock commodity, or species rows on the pooled proxy?
3. Asset loss: decide 0006 option 3c for livestock now, or with the perennials?
4. Ask for the household data or coefficients behind the index-insurance contract (Chantarat et al. 2013) to get a slope with standard errors? Any data request needs Pete's go.

## References

- Chantarat S, Mude AG, Barrett CB, Carter MR (2013). Designing index-based livestock insurance for managing asset risk in northern Kenya. *Journal of Risk and Insurance* 80(1): 205-237. <https://doi.org/10.1111/j.1539-6975.2012.01463.x> (Crossref-checked 29 Nov 2026; publisher version closed. A repository copy exists, <https://hdl.handle.net/10568/17235>; it was not read for this draft, and no values come from it.)
- Kahiu N, Anchang J, Alulu V, Fava FP, Jensen N, Hanan NP (2024). Leveraging browse and grazing forage estimates to optimize index-based livestock insurance. *Scientific Reports* 14: 14834. <https://doi.org/10.1038/s41598-024-62893-4>
- Kenduiywo BK, Carter MR, Ghosh A, Hijmans RJ (2021). Evaluating the quality of remote sensing products for agricultural index insurance. *PLOS ONE* 16(10): e0258215. <https://doi.org/10.1371/journal.pone.0258215>
- Miller SE, Adams EC, Markert KN, Ndungu L, Ellenburg WL, Anderson ER, et al. (2020). Assessment of a spatially and temporally consistent MODIS derived NDVI product for application in index-based drought insurance. *Remote Sensing* 12(18): 3031. <https://doi.org/10.3390/rs12183031>
