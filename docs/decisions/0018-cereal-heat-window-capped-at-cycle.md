# 0018: Cereal heat degree days from sowing to 150 days, cut at maturity

**Status:** Accepted as a working default, 16 Dec 2026 (Pete's rulings, typed 21:58 and 23:20 UTC on 16 Dec and relayed by the orchestrator; written up 17 Dec). Pending expert review. Written by stream B. The pipeline side is cc4a-hazards decision 0031.

## Rulings (Pete, 16 Dec 2026)

| Question | Pete's words | Effect |
|---|---|---|
| Maize heat window: a fixed 150 days from sowing, or cut at maturity? | "Cap at cycle" | Maize heat degree days are summed from sowing to 150 days after sowing, or to maturity where the calendar cycle is shorter: min(150 days, cycle). |
| The general cereal rows (wheat, barley, small millets, other cereals) | "Extend to cereals" | Same window; the general heat bands are recomputed on it. |

## Context

- Decision 0001 (amended 24 Nov 2026) took maize's heat loss from Lobell et al. (2011): loss = 1 − exp(−k × degree days above 30 °C), k = 0.01 (0.017 under drought). On 9 Dec 2026 Pete put maize on the Lobell basis: sine degree days over the season.
- The maize row, its bands and the pipeline's seasons stage still counted degree days over the calendar's heat window, a part of the season (stream A1 found the mismatch on 16 Dec 2026). The general cereal rows did the same.
- A fixed 150 days fits Lobell's trials but not Sahel maize. Stream A2's preview with 150 days gave a 55.5 % mean loss in the Sahel (Kenya 6.6 %), because the window ran about 60 days past a crop of roughly 90 days. Calendar v7 puts Sahel maize at 100 days (median; 10–90 % 95–107) and Kenya maize at 120 days (91–167).

## What Lobell et al. (2011) did

- Methods, equation 2: degree days are summed over the hours "between sowing and maturity", from hourly temperatures interpolated between daily Tmin and Tmax with a sine curve.
- Only a few trial sites reported maturity dates. The mean length to maturity at those sites was 150 days, so 150 days was used for every trial. The main text describes the season as "from sowing to 150 days after sowing for each trial".
- The trials span about 0–120 degree days above 30 °C (SI Fig. S1).

The cap therefore follows Lobell's definition, sowing to maturity. The fixed 150 days was their stand-in for missing maturity dates. Their k was fitted on crops that matured in about 150 days; Sahel maize matures in about 100.

Schlenker and Roberts (2009) counted degree days over fixed calendar months for US maize. That is the other common choice; it does not fit the calendar-driven seasons used here.

## Decision

1. **Schema.** `loss_functions` gets `window_start_days` and `window_length_days`: whole days after sowing, start ≥ 0, 0 < length ≤ 365. The pair is filled together or not at all, and never with the fraction pair (`window_start_frac`, `window_end_frac`). A day window is always cut at maturity: the days counted run from the start to the earlier of start + length and the end of the calendar cycle. `build.py` checks these rules. The pipeline's seasons stage (v4, cc4a-hazards decision 0031) reads the same columns and applies the same checks (agreed with the hazards pipeline session, 16 Dec 2026).
2. **Rows.** Maize, wheat, barley, small millet, other cereals and the general row: window 0 / 150 days, cut at the cycle. Maize counts above 30 °C (`metric_base_c`); the others count above each crop's `heat_moderate_c`. Rates are unchanged: k = 0.01, with 0.017 at the high end.
3. **Maize valid range.** Up to 120 degree days, the range of Lobell's trials. Above that the rate is extrapolated, and the pipeline flags it (`valid_metric_max`).
4. **Bands.** Maize gets its own heat bands on the capped window. The general heat bands take the same values, because the general rule is maize's.
   - Data: calendar v7, Sahel cube 867ec06078cb50f8, calendar 15aaaa53f19caaea, 1981–2025, weighted by maize area (MapSPAM 2020).
   - Tiers are today's T2 tiers (30 / 33 / 36 °C, decision 0009), counted in the same window ("Own window, all", 15 Dec 2026).
   - Each band is the p25, median and p75 of the window's degree days among season-years in the tier.
   - The window is counted as the seasons stage counts it: from the calendar's usual sowing date to sowing + min(150, cycle days), in days after 1 January (365-day years). A dekad counts when its midpoint falls inside the window. Bands and pipeline therefore use the same dekads.

| Tier | Old bands (24 Nov 2026; heat window, Kenya cube) | New bands (capped window, Sahel) | Loss: old → new, % (central, low–high) |
|---|---|---|---|
| Moderate | 5.1 / 8.6 / 13.3 | 5.2 / 9.0 / 13.1 | 8 (5–20) → 9 (5–20) |
| Severe | 21.4 / 42.1 / 62.3 | 28.9 / 40.3 / 53.1 | 34 (19–65) → 33 (25–59) |
| Extreme | 70.1 / 100.9 / 180 | 69.7 / 84.9 / 106.9 | 64 (50–95) → 57 (50–84) |

Tier shares in the Sahel: none 1.4 %, moderate 8.9 %, severe 57.5 %, extreme 32.2 % of crop-area-years.

Kenya (3.1 Mha; cube b1a8c8663cc28490, calendar 0d8698cd7f05a252) for comparison:

| Tier | Share of crop-area-years | Bands |
|---|---|---|
| None | 60.0 % | |
| Moderate | 26.1 % | 2.2 / 4.2 / 7.7 |
| Severe | 13.3 % | 19.2 / 28.0 / 41.1 |
| Extreme | 0.6 % | 71.2 / 86.3 / 112.4 |

Code: `analysis/loss_defined_tiers/season_dd_bands.py` with `days=0,150` and tier window `cycle`.

## Consequences

- Mean heat loss over all Sahel maize crop-area-years at k = 0.01 is 39 % with the cap, against A2's 55.5 % with a fixed 150 days. Kenya is 5 %.
- Sahel maize is hot by Lobell's measure: the median season has 49 degree days above 30 °C. 10 % of crop-area-years exceed 100, and 1 % exceed 165, beyond the trials' range of about 120.
- Rates and the high-end k are unchanged. The extreme tier loss falls from 64 % to 57 %, because the old extreme band reached 180 degree days.
- Wheat, barley, small millets and other cereals have no heat thresholds or calendar of their own. They read the general bands, now maize's on the capped window.
- Cassava, other roots and yam (form `none`, deliberate zero loss) also read the general bands. Only the metric columns of their `hazard_loss` rows move; their loss stays 0.
- No non-cereal row uses the maize rate; decision 0013's build check still blocks that.

## Not decided

1. Whether Lobell's k, fitted on crops of about 150 days, should be scaled for short-cycle maize, whose window is shorter, so the same daily heat gives fewer degree days. Today it is not scaled.
2. Whether the Sahel's hot tail, above 120 degree days, needs its own rate (as groundnut's second slope) or a cap. Crop-model runs could test this.
3. Wheat and barley calendars: their bands are maize's until they have their own.

## References

Crossref-checked on 17 Dec 2026.

- Baskerville GL, Emin P (1969). Rapid estimation of heat accumulation from maximum and minimum temperatures. *Ecology* 50(3): 514–517. <https://doi.org/10.2307/1933912>
- Lobell DB, Bänziger M, Magorokosho C, Vivek B (2011). Nonlinear heat effects on African maize as evidenced by historical yield trials. *Nature Climate Change* 1(1): 42–45. <https://doi.org/10.1038/nclimate1043>. Methods (equation 2) and main text re-read 17 Dec 2026 for the window definition.
- Schlenker W, Roberts MJ (2009). Nonlinear temperature effects indicate severe damages to U.S. crop yields under climate change. *Proceedings of the National Academy of Sciences* 106(37): 15594–15598. <https://doi.org/10.1073/pnas.0906865106>
