# 0016: Graded harm ratings for a practice that makes a hazard loss worse

- Status: **Accepted in principle (Pete, 10 Dec 2026). The sizes of the levels are Pending expert review.**
- Related: 0002 (yearly loss functions; point 7, heat and drought together), 0009 (compound class), 0012 (ERA buffering estimates), 0015 (temperature offset to heat buffering, draft).
- Basis: the joint proposal of streams A2 and B, OneDrive `Technical Development/Adaptation & Production Benefits/Heat buffering evidence/A2-B-harm-scale-joint-2026-12-10.md` (merging `A2-harm-scale-half-2026-12-10.md` and `B-harm-scale-half-2026-12-10.md`).

## Problem

`hazard_mitigation.mitigation_potential` ran from none (0 %) to total (100 %). It could not say that a practice adds to a hazard's loss. Harm was recorded only in notes, so a model read it as no effect.

Cases on record:

| Case | What the evidence shows |
|---|---|
| C1.1 rice, heat | AWD or drainage overlapping flowering or grain filling raises the heat loss (E-1080, E-1103, E-1112, E-1113, E-1182). Moderate drying or drying before the heat does not (E-1081, E-1183 to E-1189) |
| ERA re-bin, Balaka 2010 (0012) | Mulch at moderate heat, m = −1.67, from one site and one season |
| E-1180 | Wheat canopy warmer under mulch at grain filling (synthesis, abstract) |

## Ruling

The orchestrator asked Pete: "Allow graded harm ratings for a practice that makes a hazard loss worse?" The choices were "Yes, graded harm" and "Keep notes only". His answer (orchestrator session, 10 Dec 2026, his words checked there):

> "Yes, graded harm"

## What changes

1. **Three harm levels** in `data/definitions.csv`, variable `mitigation_potential`:

   | Level | Order | Converts to | Meaning |
   |---|---|---|---|
   | harm_low | −1 | −25 % | Adds up to about a quarter to the hazard's loss |
   | harm_medium | −2 | −50 % | Adds about half |
   | harm_high | −3 | −75 % | Adds about three quarters; the floor of the scale |

2. **Two numeric columns** in `hazard_mitigation`, after `mitigation_potential`:
   - `m_value`: the share of the loss prevented (below 0 = harm).
   - `delta_t_c`: the change in the temperature the crop feels, °C, positive = warmer, for a practice that acts on exposure.
   - A field with/without m takes precedence. Only where none exists may m be derived from ΔT through the crop's loss function (0015 rule, either sign); the note says which.
3. **Arithmetic:** loss with the practice = loss × (1 − m), kept between 0 and 100 %.
   - m is not taken below −0.75 unless at least two independent sites support more. m is a ratio and is unstable where the baseline loss is small: Balaka's −1.67, and on the positive side Chikato's +5.07 (0012).
4. **Hot and dry seasons:** each hazard's own m acts first, each loss capped at 100 %, then the product rule of 0002 point 7 combines them. An m for hot_dry seasons replaces the heat-only m. A ΔT enters before the loss function. Written out in `docs/hazard_loss_rule.md`.
5. **Build checks** (`build.py`, `harm_checks`):
   - a harm level needs at least one evidence row with a with/without comparison under the hazard: supports `hazard_mitigation`, same hazard, same or empty practice, `season_basis` `stress_seasons` or `split_by_condition`, and not `expert_judgement`;
   - a harm level needs a note naming the condition, written "Condition: …";
   - a filled `m_value` below 0 must bin to the stated level (bins: harm_low −0.125 to −0.375, harm_medium −0.375 to −0.625, harm_high below −0.625; above −0.125 is none); on a harm row a filled `m_value` must be below 0 and a filled `delta_t_c` above 0;
   - `m_value` below −0.75 needs at least two independent sites among the comparison evidence. Sites are counted by `trial_id`, or by source where `trial_id` is empty;
   - no harm level may convert below −75 %.
6. **Direction known, size not:** the row stays at none, with the harm in the note, as before.

## Not changed

- No row moves to a harm level in this record.
- **C1.1 rice heat stays at none**, with its note. Streams A2 and B agreed (10 Dec 2026) that the evidence splits by drying depth and timing. harm_low would fit only "AWD with a dry phase at flowering in a hot, dry season", as a condition on the practice level, if C1.1's moderate (safe, −15 kPa) definition separates the two cases.
- **Balaka 2010 stays as it is** (one site, one season).
- `hazard_loss` values do not change.

## Alternative not chosen

A separate `harm` column (yes / no / unclear) plus `harm_m`, with `mitigation_potential` left at none.
- Existing rows would be untouched.
- But harm would be easy to miss in a summary table, two columns would partly say the same thing, and the model would ignore harm by default.

A single "worse" level (<0 %) was also considered (A2's first option). It was replaced by graded levels because "<0 %" is not a number, so the percentage conversion would break.

## Open

- **The level sizes (−25 / −50 / −75 %) and the −0.75 floor are judgements, Pending expert review.** They mirror the positive scale.
- Whether the build should derive m from `delta_t_c` itself. Today it needs daily temperatures the build does not hold, so a derived m is entered in `m_value`, with the note saying so.
