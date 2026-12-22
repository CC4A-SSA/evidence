# 0024 Irrigated arm as the no-drought reference for m

**Status:** Draft, 23 Dec 2026. Pending expert review. Stream A2 wrote this during the gap-fill dispatch of the orchestrator (23 Dec 2026), for the C4.1 cereal × drought row of `data/hazard_mitigation.csv`. Not yet ruled by Pete.

## Context

m is the share of a hazard's yield loss that a practice prevents: m = 1 − L_T / L_C, where L_T and L_C are the losses with and without the practice (decision 0015). Decision 0015 takes each loss from a hazard season against a normal season at the same site.

Some trials have no clean normal season but do have a fully irrigated arm in the drought season itself. The one C4.1 trial with drought-season data (Oppong Danso et al. 2025, Ghana, maize, glacial rock flour) is one of them. Its seasons differ in more than rainfall: the rock-flour gain grew over time as control yields fell, and P fertiliser was added in some seasons only. So a contrast between seasons mixes drought with time since application. Within one season, the drip-irrigated arm received ET-replacement irrigation every 3–4 days.

## Decision

1. **Reference.** Where a trial has an arm irrigated to meet crop water demand in the same season, at the same site and under the same practice level, that arm's yield is the no-drought reference: L = 1 − Y_rainfed / Y_irrigated, for the practice and the control alike. This follows the yield-gap convention: irrigated yield is the yield without water limitation, and rainfed yield is water-limited (van Ittersum et al. 2013).
2. **Only seasons with a loss.** The contrast is used only in seasons where irrigation raised the control yield. In Oppong Danso et al. it did so only in season 3D. In seasons 2I and 5I the rainfed control was not below the irrigated one, so those seasons give no m.
3. **Several doses.** Where a trial gives m for more than one dose, the row's `m_value` is the lower m, and the note gives the others. For C4.1 that is m = 0.66 at 10 t/ha; the 50 t/ha dose gives 0.74.
4. **Level.** The stress level stays the one the register gives from season rainfall (decision 0014 reading, provisional until the hazard pipeline places the season). The observed control loss is recorded in the note when it would fall in another band.

## Computation (C4.1 cereal × drought)

Season 3D (296 mm), Table 3 means, t/ha, irrigated → rainfed:

| Arm | Irrigated | Rainfed | L | m |
|---|---|---|---|---|
| Control | 3.00 | 1.86 | 0.38 | |
| GRF 10 t/ha | 4.18 | 3.64 | 0.13 | 0.66 |
| GRF 50 t/ha | 4.53 | 4.09 | 0.10 | 0.74 |

## Limits

- **Irrigation does more than remove drought.** It can change nutrient uptake and how well the rock weathers, so L may not be the drought loss alone.
- **One season at one site**, so confidence stays low.

## References (Crossref-checked 23 Dec 2026)

- Oppong Danso E, Dietzen C, Arthur E et al. (2025) Enduring increases in maize yield are a co-benefit of enhanced weathering of Greenlandic glacial rock flour in Ghana. Nutrient Cycling in Agroecosystems 131:761–772. https://doi.org/10.1007/s10705-025-10442-4
- van Ittersum MK, Cassman KG, Grassini P et al. (2013) Yield gap analysis with local to global relevance—A review. Field Crops Research 143:4–17. https://doi.org/10.1016/j.fcr.2012.09.009
