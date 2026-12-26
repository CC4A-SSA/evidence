# 0030 Bambara groundnut is covered by the other-pulses rows

**Status:** Accepted, 26 Dec 2026, by Pete's ruling below. Pending expert review. Stream B wrote this for the orchestrator's dispatch of 26 Dec 2026. The number 0027 is taken on a local branch that is not merged, so numbers on main run 0026, 0028, 0029, 0030.

## Ruling

Pete, 26 Dec 2026, typed to the orchestrator and relayed to stream B. The question "Cover bambara groundnut with the other-pulses rows, since MapSPAM has no bambara map?" got **"Yes, other pulses"**.

Before he answered, the orchestrator told him:
- `bambara_groundnut` has its own row in `data/commodities.csv` but no loss rows.
- MapSPAM 2020 has no bambara groundnut map; its area sits in "other pulses" (`opul`).
- `other_pulses` has a drought row by proxy from cowpea (ky 1.24) and a deferred heat row.
- The two bambara drought studies (E-0630, E-0650) stay in the evidence register.

## Decision

Bambara groundnut takes the `other_pulses` loss rows, the way taro and cocoyam sit in `other_roots` (decision 0029). No bambara loss rows are added and no new evidence was searched for.

What changed (no loss values change):
1. **`data/commodities.csv`**: the `other_pulses` name now reads "other pulses (bambara groundnut, mung bean and other pulses without a map of their own; MapSPAM opul)". It said "other pulses (MapSPAM opul)". The other_roots name already names taro and cocoyam in the same way.
2. **`data/loss_functions.csv`**: the `other_pulses` drought and heat notes end with a sentence saying the rows cover bambara groundnut, with Pete's words and this decision. The drought note already named "Mung bean and Bambara" as the crops behind its values.
3. **Kept**: the `bambara_groundnut` commodity row. The evidence register (E-0630 Mabhaudhi et al. 2013, rain shelter, South Africa; E-0650 Abejide et al. 2024, Nigeria) and `data/crop_thresholds_inputs.csv` (Concern 2017 pp. 44–46; EcoCrop *Vigna subterranea*) key on it, and taro keeps its own commodity row beside `other_roots` in the same way. Removing it would orphan those rows.

## What it does not cover

- `other_pulses` heat stays deferred (no heat function; decision 0013). Bambara's Concern pod-development range (21–25 °C) and heat thresholds (25 / 28.5 / 32 °C in `data/crop_thresholds_inputs.csv`) are not used by any loss row.
- The drought proxy (cowpea ky 1.24; low = groundnut 0.70) is unchanged. Whether the two bambara studies should move the value is not reopened here.
- Crop counts: the number of commodities with loss rows does not change; `bambara_groundnut` remains a commodity without loss rows of its own, now documented as covered by `other_pulses`.

## References

No new references. Sources already in `data/sources.csv`: S-MABHAUDHI2013 (E-0630), S-ABEJIDE2024 (E-0650); Concern Worldwide (2017) and FAO EcoCrop as used across this repository; MapSPAM 2020 (Adaptation Atlas release).
