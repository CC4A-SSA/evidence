# 0015: Turning a practice's temperature reduction into heat buffering

- Status: **Draft, Pending expert review** (stream A2, 9 Dec 2026). Nothing here is applied. Stream B owns `loss_functions` and `hazard_loss`; this draft edits neither.
- Related: 0002 (yearly loss functions), 0005 (heat slope and base temperature), 0009 (heat-day rule and compound class), 0010 (cell search standard), 0013 (no maize heat rule for non-cereals), 0014 (loss-defined severity tiers, draft).

## Problem

For heat, few studies compare yields with and without a practice in both a hot and a normal season at the same site. Those are the studies that give m = 1 − L_T/L_C directly. Step 1 of the 9 Dec heat job found such a pair only in one pot study, for AWD rice (m = 0.19, E-1081).

Many more studies measure how much a practice lowers the temperature the crop or animal experiences:

| Practice | Temperature reduction | Evidence |
|---|---|---|
| Parkland trees | Air temperature at wheat floral height up to 6 °C lower | E-1010 |
| Parkland trees | Maximum air temperature 1–2.5 °C lower | E-1011 |
| Grevillea over maize | Meristem temperature up to 6 °C lower | E-1098 |
| Cocoa agroforestry | Mean daily Tmax 2.3 °C lower | E-0116 |

Pete's rule of 25 Nov allows mechanism evidence where a cell has no yield evidence in any stream, and most heat cells now qualify. We need a rule for turning such a reduction into avoided loss without inventing a yield effect.

## Proposal

**1. Route.** The crop's own heat loss function converts the reduction.

- Where `loss_functions` has an `exp_dd` row, loss is L = 1 − exp(−k × DD), with DD the degree days above `metric_base_c` (or `heat_moderate_c`) summed over the heat window (0005).
- A practice that lowers the relevant temperature by ΔT gives DD_T = Σ max(0, T − ΔT − base).
- The mechanism-based m is then m = 1 − L(DD_T) / L(DD_C), computed season by season from the same temperature series the hazard pipeline already uses.
- This follows the degree-day logic of Schlenker and Roberts (2009) and Lobell et al. (2011). It treats the practice as a local shift of the temperature those slopes were fitted on.

**2. m falls as the season gets hotter.** It is not a constant. In the worked example below, maize has k = 0.01 and base 30 °C, the heat window has 10 days at a constant Tmax, and DD is computed from daily values. A2 computed these numbers to illustrate the rule; they are not results.

| Tmax in window | ΔT = 1 °C | ΔT = 2 °C | ΔT = 6 °C |
|---|---|---|---|
| 33 °C (moderate) | m = 0.30 | m = 0.63 | m = 1.00 |
| 36 °C | m = 0.13 | m = 0.27 | m = 1.00 |
| 38 °C | m = 0.09 | m = 0.18 | m = 0.67 |

For rice (k = 0.003, base 30 °C) at 36 °C, m is 0.15 with ΔT = 1 °C and 0.31 with ΔT = 2 °C.

- A fixed tier label for m (low, medium, high) therefore hides most of the effect.
- The pipeline should compute m per season, or at least per stress tier (0009), rather than take a single m from the table.
- If draft 0014 is adopted and tiers are set by predicted loss, this route fits it directly: compute the control and practice losses for each season, then average m within each loss band.

**3. Which temperature counts.** This is the main source of error.

- The `exp_dd` slopes were fitted on weather-station or gridded **air** temperature, not canopy or organ temperature.
- Canopy and organ temperatures depart from air temperature, especially when the crop is well watered and transpiring (Siebert et al. 2017). A canopy or panicle change is therefore not the same as an air change.

Proposed order of preference for ΔT:

1. **Air temperature at crop height**, under the practice against the open field, at the daily maximum, on hot days within the crop's heat window.
2. **Meristem or panicle temperature**, flagged `organ_temperature`. For maize and rice these drive the damage, but the slopes were not fitted on them.
3. **Mean or seasonal air-temperature differences**, flagged `mean_offset`. These are likely to understate the reduction on the hottest days.

Bayala et al. (2014, E-1011) report larger differences on hotter, drier days, so a mean offset is conservative.

What does not count:

- Soil temperature applies only to emergence and seedling heat, which no current loss function covers.
- Body temperature and THI for livestock are not part of this route (point 6).

**4. Net effect stays separate.** Shade that cools also cuts light, and trees compete for water.

- m from ΔT is the avoided *heat* loss only.
- The practice's effect in normal seasons, which may be negative, stays in `yield_benefit` (p).
- The two must not be combined in this table, or the shade penalty would be counted twice or lost.

**5. Where the route works today.** It works only for crops with an `exp_dd` heat row:

- **Accepted:** rice (own row), and the general cereal rule.
- **Pending expert review:** maize, wheat, barley, sorghum, pearl millet, small millet and other cereals.

Where it does not work yet:

- **23 non-cereal heat functions** (beans, groundnut, soybean, vegetables, potato and others) are `deferred_evidence` under 0013, so ΔT cannot be converted for them.
- **Cocoa, coffee, tea and the other perennials** are `deferred_perennial` (0006), so the C3.3 shade offsets cannot be converted either. The cocoa Tmax offset in E-0116 stays mechanism-only.
- **Cassava, yams and other roots** have no heat function.

**6. Livestock is out of scope.** No livestock heat loss function exists in `loss_functions`.

- A THI-based route for animals would follow the same logic as point 1: lower THI under shade, applied through a THI-to-output loss function.
- That needs stream B to adopt a livestock heat function first. Until then, G2.1 heat stays on direct animal-output evidence (step 1: low, direction only).

**7. The rule covers the air or canopy temperature effect only. Soil-cover practices get no model-based heat m.**

- The crop models in reach drive heat damage from the weather file's air temperature: DSSAT, APSIM, ORYZA and AquaCrop. In those models, mulch, residue, tillage, biochar and rice water management act only through soil water.
- A model m for those practices in hot years would therefore be drought buffering, and would double count next to the drought m. The source for this is the crop-model heat-loss scoping note of 9 Dec 2026, Part B, in OneDrive: `Adaptation & Production Benefits/Crop model heat loss/2026-12-09 crop-model heat loss scoping.md`.
- One published APSIM study for southern Africa illustrates the limit (Rusinamhodzi et al. 2025, E-1158). No-till with mulch did not offset the warming loss to maize. That shows only that the soil-water route does not offset losses that come through temperature. The model cannot cool the canopy, so the study says nothing about whether mulch or residue cools the crop. It must not turn a C2.1 or C2.2 heat cell into "cannot buffer".
- Shade is the exception. Some models compute the temperature under trees: DynACof for coffee canopy temperature, Hi-sAFe for agroforestry. Even so, the recommended route for C3.1, C3.2, C3.3 and G2.1 is this rule: take the measured cooling under trees, convert it to fewer degree days, and apply the project's own loss function.
- Soil-cover practices (C2.1, C2.2, C2.3) keep only direct field evidence, such as canopy cooling measured under the practice. Their soil-temperature effects are excluded (point 3).

**8. Direction can be negative.** If a practice raises the relevant temperature, DD_T > DD_C and m < 0. Examples:

- AWD drying during flowering raises canopy and panicle temperature (E-1080, E-1103).
- Residue in a hot, wet season can raise soil temperature.

A negative m is reported as harm, not truncated to zero.

## Proposed data (not created)

A small table for stream A2 to fill, with each row linked to evidence_register rows:

`heat_offset(practice_id, commodity_group, temperature_kind, dT_central, dT_low, dT_high, condition, evidence_ids, confidence, note)`

- `temperature_kind` is one of `air_crop_height`, `organ_temperature` or `mean_offset`.
- `condition` records when the offset was measured, for example "hot days, anthesis to grain filling".
- `build.py` (orchestrator) or the hazard pipeline would compute m per season from it, only for commodities whose heat function has `form = exp_dd`.
- A `hazard_mitigation` row that rests on this route would say so in its note, and its confidence would be at most low.

## Open questions for expert review

1. Is a local air-temperature offset an acceptable stand-in for the climate shift the slopes were fitted on? Under trees, humidity, wind and radiation change too.
2. Should organ temperatures (meristem, panicle) count at all, given point 3?
3. When only a mean offset is printed, should it be scaled up for hot days, or used as printed?
4. How should a mechanism-based m be marked against a yield-based m in tables Pete shows to others?

## References (Crossref-checked 9 Dec 2026)

- Bayala J, Sanou J, Teklehaimanot Z, Kalinganire A, Ouedraogo S (2014) Parklands for buffering climate risk and sustaining agricultural production in the Sahel of West Africa. Current Opinion in Environmental Sustainability 6:28-34. https://doi.org/10.1016/j.cosust.2013.10.004 (E-1011)
- Dong X, Zhang T, Yang X, Li T, Li X (2023) Rice yield benefits from historical climate warming to be negated by extreme heat in Northeast China. International Journal of Biometeorology 67:835-846. https://doi.org/10.1007/s00484-023-02458-8 (E-0540)
- Lobell DB, Bänziger M, Magorokosho C, Vivek B (2011) Nonlinear heat effects on African maize as evidenced by historical yield trials. Nature Climate Change 1:42-45. https://doi.org/10.1038/nclimate1043 (E-0006)
- Niether W, Jacobi J, Blaser WJ, Andres C, Armengot L (2020) Cocoa agroforestry systems versus monocultures: a multi-dimensional meta-analysis. Environmental Research Letters 15:104085. https://doi.org/10.1088/1748-9326/abb053 (E-0116)
- Rusinamhodzi L, Berre D, Thierfelder C, Ridaura SL, Corbeels M (2025) Modelling the climate change adaptation potential of no-tillage maize systems in southern Africa. Mitigation and Adaptation Strategies for Global Change 30(5):36. https://doi.org/10.1007/s11027-025-10223-y (E-1158; abstract read)
- Schlenker W, Roberts MJ (2009) Nonlinear temperature effects indicate severe damages to U.S. crop yields under climate change. Proceedings of the National Academy of Sciences 106:15594-15598. https://doi.org/10.1073/pnas.0906865106
- Sida TS, Baudron F, Kim H, Giller KE (2018) Climate-smart agroforestry: Faidherbia albida trees buffer wheat against climatic extremes in the Central Rift Valley of Ethiopia. Agricultural and Forest Meteorology 248:339-347. https://doi.org/10.1016/j.agrformet.2017.10.013 (E-1010)
- Siebert S, Webber H, Zhao G, Ewert F (2017) Heat stress is overestimated in climate impact studies for irrigated agriculture. Environmental Research Letters 12:054023. https://doi.org/10.1088/1748-9326/aa702f
