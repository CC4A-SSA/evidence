# 0022 All ERA site-seasons re-classed by predicted loss (decision 0014)

**Status:** Draft, 19 Dec 2026; estimates moved onto these classes 20 Dec 2026; rerun with the soybean, lentil and common bean heat rows 23 Dec 2026. Pending expert review. Stream A3 wrote this for the orchestrator. Internal.

Two rulings by Pete, relayed by the orchestrator:

- 19 Dec 2026, on the re-class: **"Re-class on 0014 first (Recommended)"**. The option read: re-class all 1,018 site-seasons by predicted loss, then share. Pete's earlier ruling on heat, also relayed: "Drought now, heat later".
- 19 Dec 2026, on heat for the ten crops with no heat loss function: **"Drought only, marked (Recommended)"**. The option read: as A3 ran it, those ten crops are classed on drought alone, and their seasons carry a "heat not assessed" mark so that a "normal" label is not read as heat-free. This stays consistent with decision 0014, and no old labels return. This closes the heat point (Open point 1).

## Context

Decision 0011 gave each ERA site-season a hazard class and tier, and decision 0012 used those classes for the all-ERA buffering estimates. The tiers came from the decision 0009 cut-offs: drought by rain ratio (1.0 / 0.8 / 0.6 of the crop's requirement) and heat by day counts above crop thresholds. Decision 0014 replaces cut-offs with predicted loss for the D12 trials (`analysis/d12_coverage/s03_classify_0014.py`). Decision 0019 joins evidence on 0014 tiers. So the all-ERA classes did not match the tiers the rest of the pipeline uses, and they were not shared.

## Decision

A new step, `analysis/d12_coverage/e03_0014_era_classify.py`, classes every ERA site-season on 0014. It writes `d12_era_all/0014/season_classes_0014.csv`. It does not change the 0009 classes. Since 20 Dec 2026 the estimates (decision 0012) run on these classes (Open point 3).

1. **Dates (decision 0011, unchanged).** CHIRPS onset narrows a planting range that is at least 20 days wide. A 3 × 3 grid of planting dates and window ends follows. A season is date-stable only if its class and tier are the same in all 9 windows; in the main columns (`class`, `tier`), an unstable season is "unclassified".
2. **Drought loss.** Ld = ky (1 − rain / requirement), clipped to 0–1. ky is the crop's `ky_shortfall` central value and the requirement is `ccw_rain_low_mm`, both at cc4a-evidence `main` (`ac65a86`). Rain is CHIRPS v3 over the window (Funk et al. 2015). Irrigated trials get Ld = 0. The ky shortfall form is FAO's yield response to water (Doorenbos and Kassam 1979; Steduto et al. 2009). Cowpea and potato have no rain requirement at main, so their seasons are "unclassified" unless irrigated.
3. **Heat loss.** Each crop's own heat row at main:
   - `exp_dd`: Lh = 1 − exp(−k DD);
   - `exp_dd_two_slope` (groundnut): Lh = 1 − exp(−(k1 min(DD, 300) + k2 max(DD − 300, 0)));
   - `none` or `deferred_*`: no heat estimate. The season is classed on drought alone and carries `heat_assessed` = "no" (Pete, 19 Dec 2026: "Drought only, marked"). Seasons of crops with a heat row carry "yes".

   DD is single-sine degree days (Baskerville and Emin 1969) above the row's base, from CHIRTS-ERA5 (Verdin et al. 2020; Climate Hazards Center 2025). Tmax is corrected by its 0010 offset and Tmin by its 0027 offset. The degree-day basis for maize follows Lobell et al. (2011), and the nonlinear heat response follows Schlenker and Roberts (2009).

   The heat window is the row's own:
   - maize: sowing to min(150 days, cycle) (decision 0018);
   - sorghum and pigeon pea: 0.5–0.9 of the trial's cycle;
   - pearl millet and groundnut: 0–1 of the trial's cycle;
   - rice: 95 days after sowing for 55 days (0007).

   Fractions are taken in whole dekads, as in D12 step 3 (0014). The cycle is the trial's own window, because ERA points are not calendar cells.
4. **Tmin offsets.** D12 step 3b (`s03b_tmin_offsets_0027.py`, cc4a-hazards 0027 regression-kriging) was run on the 255 all-ERA sites. It used the local 2015–2024 climate cells and the 0010 relief values. Nothing was fetched. The offsets are written to `d12_era_all/site_tmin_offsets_0027.csv`: median 2.0 °C, range 0.2 to 5.2 °C.
5. **Class and tier.** L = 1 − (1 − Ld)(1 − Lh), with bands B2: none < 10 %, moderate < 25 %, severe < 50 %, extreme from 50 %. The class follows the D12 0014 rule:
   - hot_dry when both components reach 10 %;
   - drought or heat when only one does;
   - otherwise the larger component (`class_by_larger`).

   A heat-class season with rain above `ccw_rain_high_mm` is "excess". A season with L below 10 % is "normal".
6. **Checks kept as columns.**
   - Both offsets moved by ±1 SE at the central window (`flips_1se`).
   - A drought-only class at the central window (`class_drought_only`).
   - Degree days above the row's valid range (`dd_above_valid_max`: maize above 120, groundnut above 600).
   - Taro uses the `other_roots` row (`loss_row_proxy`).

## Results (19 Dec 2026)

Pending expert review. There are 1,018 site-seasons, 706 of them date-stable.

| 0014 class | Seasons |
|---|---|
| normal | 489 |
| heat | 87 (50 moderate, 25 severe, 12 extreme) |
| drought | 64 (8 moderate, 23 severe, 33 extreme) |
| hot_dry | 57 (7 severe, 50 extreme) |
| excess | 9 |
| unclassified | 312 (262 date-unstable, 50 with no rain or no rain requirement) |

**Change from the 0009 classes.** 396 of the 1,018 site-seasons change class, and 437 change class or tier. Of the 617 seasons classified under both, 192 change class and 233 change class or tier. The main moves:
- **Heat to normal: 123.** In 95 of these the crop's heat row predicts less than 10 % loss. The other 28 are crops with no heat estimate (soybean 18, yam 5, potato 4, common bean 1).
- **Heat to unclassified: 100.** 62 are not date-stable under 0014. 38 are cowpea, which has no rain requirement and no heat row.
- **Excess to normal: 37.** Under 0014, "excess" applies only to a heat-class season.
- **Unclassified to normal: 66.**
- **Hot_dry to drought: 14.**
- **Maize:** 197 of 620 seasons change class.

**Other checks.**
- Class set by the larger component: 3 seasons.
- Class or tier flips when the offsets move by ±1 SE: 134 seasons.
- Maize degree days above 120: 5 seasons.
- Drought-only class differs from the main class in 153 date-stable seasons. All 87 heat seasons and the 9 excess seasons become normal, and the 57 hot_dry seasons become drought.

## Open

1. **Heat for the all-ERA run: closed 19 Dec 2026.** Six crops have a heat estimate: maize, sorghum, pearl millet, pigeon pea, rice and groundnut. The other ten (banana, cassava, common bean, cowpea, potato, sesame, soybean, sweet potato, taro, yam) are classed on drought only. Pete ruled "Drought only, marked (Recommended)", so their 177 seasons carry `heat_assessed` = "no". The other options were:
   - keeping the 0009 day-count heat tier for these crops;
   - drought only for every crop (`class_drought_only` stays as a sensitivity column; 153 date-stable seasons would change).

   Of the 177 seasons, 93 are normal, 12 drought and 72 unclassified. Heat for these crops waits on their own heat functions.

   **23 Dec 2026:** Stream B added heat rows for soybean (`exp_dd`), lentil (`exp_dd`) and common bean (`piecewise`, window mean temperature) at main `dbb3bfe`. The re-class was rerun at that commit. Soybean and common bean seasons now carry `heat_assessed` = "yes"; ERA has no usable lentil season. Seasons with `heat_assessed` = "no" drop from 177 to 111, and date-stable seasons from 706 to 697. 14 seasons change class or tier, all soybean or common bean. The effect on the estimates is in decision 0012, section "New heat rows for soybean, lentil and common bean". Cowpea, cassava, potato, sweet potato, sugar cane and banana still have no heat function (decision 0013).
2. **Cowpea and potato** have no `ccw_rain_low_mm` at main, so 50 cowpea seasons are unclassified. In the 0009 run they had a heat class from day counts.
3. **Estimates: closed 20 Dec 2026.** Pete ruled "Move to 0014 classes (Recommended)" (19 Dec 2026, relayed by the orchestrator). The within-trial `m` and e04 to e06 now run on these classes, with the 0014 predicted loss as L_C. Decision 0012, section "On the 0014 classes", records what changed. The 0009 tiers are kept in `d12_era_all/0009/` for the `class_0009` comparison only. A second 0014 run without onset narrowing (`0014/season_classes_0014_reported_range.csv`, 604 date-stable seasons) backs the reported-range sensitivity.
4. **No Sahel flag.** The D12 Sahel-box flag for maize heat (0018) needs calendar cells, and ERA points have none. It is not applied here.
5. **±1 SE flips.** 134 seasons (13 %) change class or tier when the offsets move by ±1 SE. This is the same order as D12.

## References

Every DOI below was checked against Crossref on 19 Dec 2026 (title, first author, year, journal). The papers were not read in full for this record.

- Baskerville GL, Emin P (1969). Rapid estimation of heat accumulation from maximum and minimum temperatures. *Ecology* 50: 514-517. <https://doi.org/10.2307/1933912>
- Climate Hazards Center (2025). CHIRTS-ERA5. UC Santa Barbara. <https://doi.org/10.15780/G2F08J> (DataCite; cited as in decision 0014)
- Doorenbos J, Kassam AH (1979). Yield response to water. FAO Irrigation and Drainage Paper 33. FAO, Rome. (no DOI)
- Funk C, Peterson P, Landsfeld M et al. (2015). The climate hazards infrared precipitation with stations—a new environmental record for monitoring extremes. *Scientific Data* 2: 150066. <https://doi.org/10.1038/sdata.2015.66>
- Lobell DB, Bänziger M, Magorokosho C, Vivek B (2011). Nonlinear heat effects on African maize as evidenced by historical yield trials. *Nature Climate Change* 1: 42-45. <https://doi.org/10.1038/nclimate1043>
- Schlenker W, Roberts MJ (2009). Nonlinear temperature effects indicate severe damages to U.S. crop yields under climate change. *PNAS* 106: 15594-15598. <https://doi.org/10.1073/pnas.0906865106>
- Steduto P, Hsiao TC, Raes D, Fereres E (2009). AquaCrop—the FAO crop model to simulate yield response to water: I. Concepts and underlying principles. *Agronomy Journal* 101: 426-437. <https://doi.org/10.2134/agronj2008.0139s>
- Verdin A, Funk C, Peterson P et al. (2020). Development and validation of the CHIRTS-daily quasi-global high-resolution daily temperature data set. *Scientific Data* 7: 303. <https://doi.org/10.1038/s41597-020-00643-7>
