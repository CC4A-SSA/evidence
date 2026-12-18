# The general rule for hazard loss

*Working note, first written 21 Nov 2026, updated 22 Nov 2026; heat rule replaced 23 Nov 2026 (v2) and put in Lobell's log-yield form 24 Nov 2026 (v2.1). Source `S-CC4A-NOTE1` in `data/sources.csv`. This is a referenced heuristic with low confidence, derived for maize and applied to all crops (heat: cereals only since 9 Dec 2026, decision 0013) until crop-specific deep dives (`data/deep_dive_log.csv`) are done.*

`tables/hazard_loss.csv` holds the yield loss per commodity, hazard and stress level, as a percentage of normal-season yield with no practice. Since decision 0002 (proposed) the loss function is the primary record and the tier losses are derived from it by `build.py`:

- `data/loss_functions.csv`: one function per commodity and hazard (form, metric, central, low and high parameters, basis, evidence). The `general` rows hold the rules below. For drought they apply to every crop until its own row is accepted; for heat they apply to cereals only, and other crops without their own heat row have no heat loss estimate yet, which is a gap, not a zero (decision 0013).
- `data/hazard_loss_rule.csv`: per commodity, the hazard values of seasons in each tier: the band and the point the central value is taken at. Drought bands are derived by `build.py` from the loss bands; the `general` drought rows record them for ky 1.25.
- `data/rule_parameters.csv`: `drought_zero_yield_at`, and the loss band set of decision 0014 (`loss_band_*`).

The six `general` rows are the ones described here; rows for crops appear when their functions are accepted.

Values are rounded to whole percentages.

## Drought

**Loss-defined tiers since 18 Dec 2026** (decision 0014; Pete, 18 Dec 2026: "Drought now, heat later (Recommended)"; Pending expert review). Before that, every crop's drought tiers were season rainfall below 100 %, 80 % and 60 % of its requirement.

FAO yield response to water (E-0001): relative yield loss = ky × relative shortfall in crop water use, with seasonal ky = 1.25 for maize. Taking the shortfall in crop water use as the shortfall in season rainfall against the requirement (`tables/crop_thresholds.csv`), a season with rainfall fraction x loses L = ky × (1 − x).

**Tiers are loss bands.** A season's drought tier is set by the loss it predicts: none under 10 %, moderate 10 % to under 25 %, severe 25 % to under 50 %, extreme 50 % or more. The three loss edges and the band-set name (`B2`) are in `data/rule_parameters.csv` (`loss_band_moderate`, `loss_band_severe`, `loss_band_extreme`, `loss_band_set`).

**Band edges.** `build.py` inverts each crop's `ky_shortfall` function at its central ky: the rainfall fraction at loss edge L is f = 1 − L / ky, rounded to 3 decimals. Moderate runs from f(25 %) to f(10 %), severe from f(50 %) to f(25 %), extreme from 0 to f(50 %). This is done per crop, from each crop's own ky; a crop with no drought function of its own falls back to the `general` function. The drought levels in `crop_thresholds` (mm) are the requirement times f(10 %), f(25 %) and f(50 %). The `general` drought rows in `data/hazard_loss_rule.csv` hold the bands at ky 1.25, and `build.py --check` verifies that they, and any other drought band row, equal the derived edges.

**Unreachable tiers.** If L / ky ≥ 1 for a tier, the crop cannot reach that loss even with no rain. The tier then has no band and no row in `hazard_loss`; the tier above it runs down to 0. The check allows the fewer rows and lists such tiers under `drought_tiers_not_reachable`. No crop has one today: the lowest central ky is 0.70.

For maize and the general rule (ky 1.25):

| Level | Band (fraction of requirement) | Central | Low (wetter edge) | High (band middle) |
|---|---|---|---|---|
| moderate | 0.80–0.92 | 1.25 × (1 − 0.86) = 18 % | 1.25 × 0.08 = 10 % | 35 % |
| severe | 0.60–0.80 | 1.25 × (1 − 0.70) = 38 % | 1.25 × 0.20 = 25 % | 75 % |
| extreme | 0–0.60 | 1.25 × (1 − 0.5) = 62 % (at half the requirement; provisional) | 1.25 × 0.40 = 50 % | 100 % |

For maize these are 460, 400 and 300 mm against Concern Worldwide's requirement of 500 mm; 300 mm is the least Concern says short-season maize withstands (E-0003). Under the old bands the maize losses were 12, 38 and 62 %. The moderate central rose because the band now starts at a 10 % loss; the extreme central is unchanged.

- **Central**: ky × (1 − `central_at`). For moderate and severe, `central_at` is the band centre. For extreme it is half the requirement (`drought_extreme_central_at`, 0.5) where that lies inside the crop's extreme band (ky ≥ 1), and the band centre otherwise (Pete, 18 Dec 2026, "Half the need, as before (Recommended)"). Extreme seasons are expected to cluster near the band's edge, not near zero rain. **Provisional:** to be revisited when the pipeline gives the observed spread of extreme seasons. A side effect: crops just below ky 1 get a higher extreme central than crops just above it (citrus, ky 0.95: 72 %; barley, ky 1.05: 52 %).
- **Low**: low ky × (1 − `band_high`), the loss at the wetter edge of the band.
- **High**: the loss at the middle of the band if yield fell in a straight line from the requirement to zero at 60 % of it (`drought_zero_yield_at`). Below 60 % the high is 100 %.
  The same high applies to every crop, whatever its own ky (decision 0002, amendment of 25 Nov 2026): a crop's published ky does not bound its uncertainty, because ky varies within a crop as much as between crops (E-0535), and a seasonal deficit that falls at flowering and yield formation gives maize ky 2.3 (E-0536).
- Every drought row of `hazard_loss` carries `band_set` B2.

Weak points: rainfall shortfall is not the same as shortfall in crop water use (runoff, soil storage, distribution within the season); one seasonal ky hides the much higher sensitivity at flowering; the edges use the central ky only, so a crop with a wide ky range (for example cassava, 0.85 to 1.2) has edges that move with it; sorghum and millets lack a value in the FAO table.

## Heat

Accepted 23 Nov 2026 (decision record `docs/decisions/0001-stress-tiers-and-heat-loss.md`, source `S-CC4A-DEC0001`). This replaces v1, which turned hot days per month into degree days with an assumed 0.5 degree days per hot day.

**Stress levels** are those of the hazard pipeline (`cc4a-hazards` decisions 0006 and 0007): daily maximum temperature in the crop's heat window above three thresholds per crop (`heat_moderate_c`, `heat_severe_c`, `heat_extreme_c` in `tables/crop_thresholds.csv`). Moderate is the lowest optimum upper end among the window's stages, extreme the lowest ceiling, severe the midpoint. For maize: 30, 33 and 36 °C. The window is flowering to the end of seed filling for seed crops and the whole season for roots and tubers. How many days above a threshold make a season count is still open in the pipeline (0007, open point 4).

**Loss rule.** Lobell et al. 2011 (E-0006): each degree day above 30 °C reduced African maize yield by 1 % under optimal rain-fed conditions and by 1.7 % under drought. Their model is fitted to log yield (coefficients −0.01 and −0.017), so the exact loss is 1 − exp(−0.01 × degree days); "1 % per degree day" holds only for small numbers. Here loss = 1 − exp(−0.01 × degree days above the crop's moderate threshold, summed over the heat window). For maize the moderate threshold is Lobell's own 30 °C base; for other crops the same rule is applied at their own threshold, by analogy. Schlenker and Roberts (2009, E-0122) found the same shape, a steep fall above a threshold that differs by crop.

Degree days count only the part of each day spent above the threshold, from the daily minimum and maximum with a sine curve; Lobell et al. 2011 did the same, hourly, from sowing to 150 days after sowing (Methods, equation 2). Counted from the daily maximum alone they are 4 to 5 times higher. Lobell's season is longer than the heat window, so applying the season response to window degree days is lenient. The trials spanned about 0-120 degree days above 30 °C (SI Fig. S1).

**Degree days per level** come from `data/hazard_loss_rule.csv` (`band_low` = 25th percentile, `band_high` = 75th, `central_at` = median, of seasons at that level). Until the pipeline counts degree days, they come from the Kenya cube with an assumed daily range of 12 °C, maize, two sowing dates, with and without a 3 °C warm-offset correction (E-0123): smallest 25th percentile, median of the medians, largest 75th percentile.

Sugarcane has no season distribution in its tiers, so its heat bands are the loss-defined intervals of its own function: from each tier's loss edge (10 / 25 / 50 %, decision 0014) to the next, at the central k, with the central value at the band centre; the extreme band is its edge alone (decision 0017 amendments of 17 and 18 Dec 2026). Severe and extreme, and moderate above 2,200 degree days, lie beyond the function's valid range. As for every other crop (cc4a-hazards decision 0022), seasons there keep the loss the function gives, are tiered by it, flagged as above the maximum and held at low confidence.

- **Central**: 1 − exp(−0.01 × `central_at`).
- **Low**: 1 − exp(−0.01 × `band_low`).
- **High**: 1 − exp(−0.017 × `band_high`) (`heat_loss_pct_per_dd_drought`).

| Level | Degree days: p25 / median / p75 | Central | Low | High |
|---|---|---|---|---|
| moderate | 5.1 / 8.6 / 13.3 | 8 % | 5 % | 20 % |
| severe | 21.4 / 42.1 / 62.3 | 34 % | 19 % | 65 % |
| extreme | 70.1 / 100.9 / 180 | 64 % | 50 % | 95 % |

**Cross-check.** 15 days of daytime heating to about 33-40 °C cut harvestable kernels by 51.8 % just before silking and 74.5 % during silking (Rattalino Edreira et al. 2011, E-0124). The extreme central, 64 %, lies inside that range. Version 2 (23 Nov) used 1 % × degree days and capped the extreme at 75 %; the log form follows the source and needs no cap.

Weak points: the rule is from maize and applied to all crops; Lobell's trials were well fertilised and the authors note that nitrogen stress mutes the response to heat, so low-input farms may lose less; the degree days are from Kenya only, with no crop mask, fixed sowing dates, an assumed daily range and day rules that are not agreed. Taro, banana and sesame have no heat thresholds until the pipeline's table covers them; cassava, sweet potato and sunflower have only a moderate threshold.

## Practices: loss with a practice, and practices that make a loss worse

Decision 0016 (Pete, 10 Dec 2026). The tier losses above are without a practice. A practice changes them through `hazard_mitigation`:

- **Loss with the practice** = loss × (1 − m), kept between 0 and 100 %. m is the share of the loss the practice prevents: the level's percentage in `tables/definitions.csv` (low 25 %, medium 50 %, high 75 %, total 100 %), or `m_value` where one is given.
- **Harm levels** give m below 0: harm_low −25 %, harm_medium −50 %, harm_high −75 %. The loss with the practice is then larger than without, but never above 100 %. m is not taken below −0.75 unless at least two independent sites support more.
- **Which m:** a field with/without estimate takes precedence. Only where none exists may m come from a temperature change (`delta_t_c`, °C, positive = warmer) through the crop's own loss function, m = 1 − L(T + ΔT) / L(T) tier by tier (the decision 0015 rule, used with either sign).
- **Hot and dry seasons** (decision 0002 point 7; decision 0009 section 2):
  - heat uses the drought-season slope when the season is also in a drought tier;
  - each hazard's own m acts first: heat loss′ = heat loss × (1 − m_heat), drought loss′ = drought loss × (1 − m_drought), each capped at 100 %;
  - then the hazards combine: combined loss = 1 − (1 − drought loss′) × (1 − heat loss′);
  - an m estimated for hot_dry seasons replaces the heat-only m; it is not added to it;
  - a temperature change enters before the loss function, so the drought-season heat slope applies to it with no extra term.
- `build.py` has the arithmetic as `practice_loss()`. The tier losses in `hazard_loss` are unchanged by practices.

## Sources

- Doorenbos J, Kassam AH (1979) Yield response to water. FAO Irrigation and Drainage Paper 33 (`S-FAO33`); seasonal ky as tabulated in FAO Water Reports 22 (`S-FAO-WR22`).
- Lobell DB et al. (2011) Nonlinear heat effects on African maize as evidenced by historical yield trials. Nature Climate Change 1:42-45 (`S-LOBELL2011`).
- Schlenker W, Roberts MJ (2009) Nonlinear temperature effects indicate severe damages to U.S. crop yields under climate change. PNAS 106:15594-15598 (`S-SCHLENKER2009`).
- Rattalino Edreira JI et al. (2011) Heat stress effects around flowering on kernel set of temperate and tropical maize hybrids. Field Crops Research 123:62-73 (`S-RATTALINO2011`).
- Baskerville GL, Emin P (1969) Rapid estimation of heat accumulation from maximum and minimum temperatures. Ecology 50:514-517 (`S-BASKERVILLE1969`).
- Concern Worldwide (2017) Crop Weather and Climate Vulnerability Profiles (`S-CCW2017`).
- FAO (1983) Guidelines: land evaluation for rainfed agriculture. Soils Bulletin 52 (`S-FAO-SB52`); used only to note that suitability classes map loosely to relative yield.
