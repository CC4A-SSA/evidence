# 0013 The maize-based heat rule is for cereals only

**Status:** Ruling by Pete, 9 Dec 2026; the marking below is Draft, 9 Dec 2026, Pending expert review. Supersedes the heat bullet of decision 0002, point 4, for every crop outside the cereal group. Drafted by stream B at the orchestrator's request. The orchestrator checked Pete's words in the session where he typed them (9 Dec 2026, 07:26–07:34 UTC). It changes no parameter value; it withdraws the general heat parameters from 23 crops.

## Context

Decision 0002, point 4, let crops without their own heat evidence borrow "Lobell's k at each crop's own threshold". In `data/loss_functions.csv` that is basis `general`, proxy `maize`: k = 0.01 per degree day above the crop's moderate threshold (0.017 in a drought season), from African maize trials (Lobell et al. 2011; E-0006, E-0007). On main at a46a00c, 29 crops carried it: 6 cereals and 23 others.

Pete ruled on 9 Dec 2026:

1. "We cannot use a general rule based on maize for yield-loss function for other crops this would be incorrect."
2. "it adjust the yield loss to that of maize, we could use this for cereals perhaps, but not very different crops"
3. "unless we really cannot find another information.....perhaps we could use crop model to simulate yield losses"

The evidence agrees that heat response is crop-specific, in threshold, slope and shape:

- In US county yields, the temperature above which yields fall differs by crop: 29 °C for maize, 30 °C for soybean and 32 °C for cotton (Schlenker and Roberts 2009, abstract).
- In the same African country panel, the low-fertiliser slope per degree day above 30 °C is −0.00130 for groundnut against −0.000234 (not significant) for maize (Schlenker and Lobell 2010, supplement Table A3; crop scan F-0001, F-0004).
- Groundnut seed yield in controlled environments falls steeply above about 32/22 °C: −14 % at 36/26 °C, −59 % at 40/30 °C, −90 % at 44/34 °C (Vara Prasad et al. 2003, abstract; F-0083). That is a different curve from maize's.
- Global sensitivity to mean warming is −7.4 % per °C for maize and −3.1 % per °C (not significant) for soybean (Zhao et al. 2017; F-0009, F-0080).

## Decision

### Pete's ruling

1. **The `general` heat rule applies to cereals only.** It may stand in for a cereal without its own row: barley, small millet, other cereals, pearl millet, sorghum and wheat (commodity group `cereal` in `data/commodities.csv`). Maize keeps its own row. Rice keeps its own row (decision 0005).
2. **It may not be used for any other crop.** That covers 23 crops: common bean, chickpea, cowpea, groundnut, lentil, other pulses, pigeon pea, soybean; other oil crops, rapeseed, sesame, sunflower; cotton, other fibre crops; sugar beet, sugarcane; onion, tomato, vegetables; potato, sweet potato; tobacco; rest of crops.
3. **Order of fallback for those 23:** the crop's own evidence first; then, if none, a parameter from a close crop (not maize, unless the crop is a cereal); then, only if neither exists, a crop model run in a separate session.

### How the 23 rows are marked while open (Pending expert review)

4. **Form `deferred_evidence`** (new level of `loss_form` in `data/definitions.csv`): no loss is computed, as for perennials, but for a different reason. The crop needs a heat function, has none that may be used, and is waiting for its own evidence, a proxy or a crop model.
5. **Basis `deferred`** (existing level: no parameters yet). `proxy_commodity` is empty. `param_central`, `param_low` and `param_high` are empty. `evidence_ids` is empty, because no evidence stands behind a parameter. `confidence` stays `low`, `status` stays `Pending expert review`.
6. **The note keeps the leads** each row already had (for example chickpea F-0062, potato F-0119), and starts with "No heat function: the maize-based general rule is not used for this crop (decision 0013)."
7. **`build.py`** skips `deferred_evidence` rows when it derives `tables/hazard_loss`, exactly as it skips `deferred_perennial`. So the 23 crops have no heat rows in `tables/hazard_loss` until they get a function. Drought rows are unchanged.
8. **The `general` row stays.** `build.py --check` needs the general heat rows, and the 6 cereals still use it. Its note, and the notes of the three general heat bands in `data/hazard_loss_rule.csv`, now say "applied to cereals" instead of "applied to all crops".

### What `build.py --check` should enforce (proposal for the orchestrator; Pending expert review)

9. A `loss_functions` heat row with basis `general` must be for commodity `general` or for a crop in commodity group `cereal`.
10. A row with form `deferred_evidence` must have basis `deferred`, empty parameters and an empty `proxy_commodity`.
11. A heat row with basis `proxy` must name `proxy_commodity`. That crop must either have a heat row with basis `own`, or lie outside the commodity list, with its source given in the note (as the drought rows do for pea, safflower and sweet potato). A proxy of a proxy hides where the number came from. Not yet in `build.py`.
12. The existing check "no rows derived" must skip `deferred_evidence`, as it skips `deferred_perennial`. That skip came with this record, because without it the build fails. Points 9 and 10 were added to `build.py` by the orchestrator on 9 Dec 2026 (b8e0b15); point 11 waits for the first heat proxy row.

## Consequences

- **Avoided-loss runs (decision 0004)** get no heat loss for the 23 crops until they are filled. That is a known gap, not a zero: anything that reads `tables/hazard_loss` must treat a missing (commodity, heat) pair as "no estimate". Outputs for those crops should say heat loss is not included.
- The gap is temporary. Stream B searches for crop-specific evidence for the 23 (orchestrator ask C, 9 Dec 2026) and sorts them into: usable own evidence, a defensible proxy from a close crop, or nothing. Only the last group goes to a crop model.
- **First search, 9 Dec 2026 (abstract screen, Pending expert review):** 14 of the 23 have crop-specific leads that could give a function (groundnut, soybean, chickpea, common bean, lentil, other pulses, rapeseed, cotton, sunflower, potato, sweet potato, tomato; onion and sugar beet thin). 6 could take a proxy from a close crop (cowpea and sesame from groundnut, other oil crops from rapeseed, vegetables from tomato, other fibre crops from cotton, tobacco from potato or tomato). 3 have nothing usable: pigeon pea and sugarcane (crop-model candidates), and rest of crops (needs a rule, not a model). Note and shortlist: OneDrive `Crop loss response evidence/2026-12-09 - RESULT - heat evidence for the 23 non-cereals.md`. No parameter is set until each crop's key paper is read in full and Pete agrees.
- Drought is not affected. Decision 0002's drought transfers (pea for lentil and chickpea, and so on) borrow a crop's own ky, not maize's.
- Cassava, other roots and yam keep their deliberate zero (`none`); it rests on cassava evidence, not on maize.

## Cereals that already have better evidence (proposal, not applied)

The 24 Nov crop scan graded three cereals A for heat with African data the table does not use yet. Sorghum k is open with Pete. Pearl millet's base moved to 36 °C on 9 Dec 2026 with k 0.01 as a lower bound (decision 0009 section 5, released by Pete). Nothing here changes either.

| Crop | Evidence | What it is | Fit to `exp_dd` |
|---|---|---|---|
| Sorghum | Schlenker and Lobell 2010, supplement Table A3 (F-0002, F-0007) | Change in log yield per degree day above 30 °C, country FAO yields 1961–2002: −0.00170 in low-fertiliser countries (p < 0.01), −0.00624 in South Africa and Zimbabwe (p < 0.05) | Same form as Lobell 2011, but country yields and season-long degree days. The low-fertiliser slope is about one sixth of k = 0.01 |
| Millet (pearl and finger together, as FAO reports them) | Same table (F-0003) | −0.00116 low-fertiliser (p < 0.01); no high-fertiliser estimate, because millet is not grown in South Africa and Zimbabwe (SI section 2.2) | As for sorghum |
| Wheat | Shew et al. 2020 (F-0014) | −12.5 % yield per extra 24 hours above 30 °C, 71 dryland cultivars at 17 sites in South Africa, 1998–2014 | Exposure hours, not degree days; needs hourly exposure from the pipeline, or a conversion |

Proposal (Pending expert review): the Schlenker and Lobell low-fertiliser slopes become the low parameter, or a low-input variant, for sorghum and millet. That answers decision 0002's open question on low-input farms for these two crops. Wheat gets its own row once the pipeline can count hours above 30 °C. None of this is applied.

## Amendment, 9 Dec 2026: rest of crops stays uncovered (Pete)

**Ruling (Pete, orchestrator session, 9 Dec 2026):** the heat rule for `rest_of_crops` is left uncovered for now. His answer to "'rest of crops' group has no heat rule. What should it get? Leave uncovered (recommended: shows 'heat: no estimate') / Area-weighted mean of crops that have a function / Drop group as out of scope":

> "leave uncovered, we will need a solution though perhaps a way to modify an existing loss function or using a crop model to estimate it."

- `rest_of_crops` heat stays `deferred_evidence`, and outputs show "heat: no estimate" (decision 0014 point 5).
  - **Confirmed: no data change needed.** The row in `data/loss_functions.csv` is already `deferred_evidence`, basis `deferred`, with empty parameters.
- **Considered and not adopted:**
  - an area-weighted mean of the crops that have a function;
  - dropping the group as out of scope.
- **A solution is still required**, by one of the two routes Pete named:
  - (A) modify an existing loss function;
  - (B) estimate one with a crop model.
- Both are scoped, as a proposal only, in OneDrive `Crop loss response evidence/2026-12-09 - PROPOSAL - rest of crops heat, two routes.md` (Pending expert review). That note also says how far the routes reach for the other 22 deferred non-cereals; their status does not change here.

## Amendment, 9 Dec 2026: pigeon pea takes sorghum's heat function by proxy (Pete)

**Ruling (Pete, orchestrator session, 9 Dec 2026):** "Sorghum proxy". This was his answer to: "pigeon pea heat loss. Evidence says cereal-sized (about 12 % per °C, like sorghum). Sorghum proxy (recommended; marked proxy, low confidence) / Leave uncovered until crop model or better evidence".

- `pigeon_pea` heat moves from `deferred_evidence` to sorghum's heat function. Same form (`exp_dd`), base 32.5 °C and parameters (k 0.01, 0.01, 0.017), with basis `proxy`, proxy commodity sorghum, evidence E-2010, confidence low, Pending expert review.
- It inherits whatever is later decided for sorghum.
- **Sorghum heat basis, ruled 9 Dec 2026 (Pete, orchestrator session):** "ok keep flowring window, but i has to be approxmiate and wide not very precise". Sorghum is not moved to whole-season degree days; it keeps a flowering window, defined widely and approximately. Interim, Pending expert review. Rate, base and degree-day construction are still open. The window proposed by stream B is 0.5–0.9 of the calendar cycle in whole dekads (decision 0014 point 9, sorghum sub-point). Until Pete picks a definition, the sorghum and pigeon pea rows stay on today's metric. Pigeon pea follows sorghum, including the window. Its own flowering timing (late, often cool-season in East Africa) is not modelled.
- **An evidence-based exception to point 2 ("the maize rule is for cereals only").** Sorghum's heat row itself borrows the maize rate (basis `general`, proxy maize). So pigeon pea now carries the maize rate, at sorghum's base, through a proxy.
- **Evidence:** Birthal et al. 2014 (E-2010), India, 200 districts, kharif 1969–2005, log yield on season-mean daily Tmax. Pigeon pea −0.117 per +1 °C (SE 0.019) against sorghum −0.123 (SE 0.023) in the same table: a cereal-sized loss of about 12 % per °C.
- **Limits:**
  - one study, in India, not SSA;
  - season-mean Tmax over fixed months, not degree days, no heat window;
  - sorghum's own rate is open (k 0.01 is a lower bound at 32.5 °C);
  - the degree-day basis for sorghum is not ruled (0014 point 9).
  - Pigeon pea's own `heat_moderate_c` is 26 °C (Concern, flowering range), not 32.5 °C. The proxy counts degree days from sorghum's base, so fewer days count than from pigeon pea's own threshold.
  - Its late, often cool-season flowering in East Africa (result note) is not reflected.
- **Build rule (proposal for the orchestrator):** `build.py` derives tier losses for a function whose base differs from the crop's `heat_moderate_c` only from the crop's own bands, which pigeon pea does not have. Proposed: a `proxy` row may count from its proxy crop's base, using the bands that crop uses.
- **Crop model tried, not used (11 Dec 2026).** The crop-model session's pigeon pea wide sweep (scoping note C14, OneDrive `Crop model heat loss/`) fails a plausibility check. The model sets almost no pods once the mean temperature after flowering passes about 28 °C, so it gives near-zero yield at West African sites where pigeon pea is grown. Its pod-set rule is borrowed from groundnut with no pigeon pea source, and the cultivar coefficients have no source. It gives heat k at base 32.5 °C of 0.026 (Kpatinga) and 0.008 (ICPL 88039), against the sorghum proxy's 0.01 at the time of the run (0.025 on sorghum's ruled 0.5–0.9 window since 10 Dec), and drought ky 1.64 against the table's 0.70. Low confidence under Pete's model-row rule; no model row offered. The proxy rows stay.
- **Remaining deferred non-cereal heat rows: 22** (of the 23 in point 2).

## Amendment, 10 Dec 2026: groundnut, sugarcane, rest of crops, and sorghum's rate (Pete)

Pete's answers to stream B's questions B1 to B5, relayed by the orchestrator on 10 Dec 2026, which checked his words in the session where he typed them.

- **Groundnut heat (B1):** "Wait for model run". No groundnut heat row: it stays `deferred_evidence` ("heat: no estimate") until the crop-model session's groundnut run can be set beside the Senegal number (Sembene et al. 2025, E-0691). The candidate row at base 35 °C (`analysis/heat_loss_functions/groundnut.md`) stays proposed, not adopted. No data change.
- **Sugarcane heat:** "Wait for sweep". No sugarcane heat row, not even `none`, until the crop-model session's wide temperature sweep has run at more hot sites on pipeline weather. The earlier runs on NASA POWER weather are void (Pete: one climate dataset for all models, `docs/common_climate_data.md`). No data change.
- **Rest of crops, composition (B3):** the Yu et al. 2020 supplement (CC BY 4.0, saved by the orchestrator on Pete's yes) defines SPAM2010 crop 42 as all other individual crops: spices, tree nuts, other sugar crops, mate and rubber, in 26 FAO item codes. The SPAM 2020 V1r2 file on disk has the same 42 class codes and no rubber class.
  - **Rubber sits inside `rest_a`.** The `rubber` commodity has no MapSPAM class of its own. Any area-weighted output must count that area once, under `rest_of_crops` or under `rubber`, never both. Both rows' notes now say so. Today both heat rows are deferred, so no number is counted twice yet.
  - **Mainly perennial trees and spices**, so decision 0006's perennial route fits better than an annual degree-day function. This supports option 2 of the two-routes proposal.
  - **The FAO item names are not yet confirmed.** FAO's commodity definition pages return 404; the FAOSTAT item list is a file download, which needs Pete's yes. The names in the orchestrator's `SOURCE.md` are unconfirmed, and so is the share of each item.
  - The standing ruling is unchanged: `rest_of_crops` heat stays uncovered until a solution is agreed.
- **Sorghum window, count and rate (B4, B5); pigeon pea follows:** "Yes, 0.5 to 0.9" and "Curve, scaled rate".
  - Heat is counted as sine degree days (hourly curve between daily Tmin and Tmax, as for maize) above 32.5 °C, from 0.5 to 0.9 of the crop cycle in whole dekads.
  - k 0.025 (low 0.025, high 0.0425 under drought).
  - **0.025 is a rescaling by stream B and the orchestrator, not a published rate:** the maize trial rate (0.01, whole season) divided by the window's 0.4 share of the cycle.
  - Interim, low confidence, Pending expert review. No sorghum heat function has yet ordered observed yields (decision 0014, point 9). Placement caveat: a one-dekad shift changes 20–40 % of Sahel tiers.
  - `pigeon_pea` heat (proxy sorghum) takes the same window, construction and rate.
  - Both rows were changed in `data/loss_functions.csv` on 10 Dec 2026.

## Amendment, 11 Dec 2026: groundnut heat row entered (Pete)

Pete's answer to stream B's groundnut proposal (`Crop loss response evidence/2026-12-10 - PROPOSAL - groundnut heat row after the model sweep.md`, second pass of 11 Dec 2026), typed in the orchestrator session and relayed by it on 11 Dec 2026: "Accept as proposed". This answers the 10 Dec ruling "Wait for model run".

- **Row:** `exp_dd`, sine degree days above 30 °C (groundnut's `heat_moderate_c`) summed over the season, from the calendar's sowing date over the calendar cycle (128 days in both cubes). k 0.0013, low 0.0004, high 0.0022: the field rate and ±2 SE (Schlenker and Lobell 2010, low-fertiliser SSA countries; E-0689). Basis `own`.
- **The crop model is support, not a parameter.** CROPGRO-Peanut at eight West African sites on pipeline weather gives 0.0012–0.0013 (90-day cultivar) and 0.0018–0.0020 (120-day cultivar), all inside the field interval. It is entered as evidence row E-2011 (`simulation`; source S-CC4A-C12, the crop-model scoping note, section C12) and is never pooled with the field rate (Pete's model-row rule, 10 Dec 2026). The 120-day cultivar fits the window better and sits about 1.5 SE above the field central, so the central may understate for long-cycle groundnut; the high covers that case.
- **Confidence medium within the range of validity, low beyond it.** Range of validity: losses up to about 20 % (about 170 season degree days at the central k), the long-cycle limit, until the pipeline has maturity classes. Beyond it the fixed form understates the model's loss. Seasons beyond it are to be flagged as outside the range, not extrapolated; the pipeline has no such flag yet.
- **Own tier bands** in `data/hazard_loss_rule.csv`, built as for sorghum (decision 0014 point 9): Sahel season-years grouped by today's T2 tier (groundnut thresholds 30 / 36.5 / 43 °C, calendar heat window days 40–120 after sowing). Moderate 42.9 / 73.1 / 110.1, severe 185.1 / 216.9 / 252.4, extreme 406.4 / 410.4 / 417.4 degree days (p25 / median / p75); tier losses at the central k 9 / 25 / 41 %. 85 % of severe and all extreme season-years lie beyond the range of validity, so those bands carry low confidence; the extreme band rests on under 0.05 % of crop-area-years. Script: `analysis/loss_defined_tiers/groundnut_season_bands.py`.
- **Level:** Sahel (8.6 Mha) mean loss 14.3 % at the central k (22.4 % at the high), 29.5 % of crop-area-years above 170 season degree days; Kenya 1.2 %, none above 170.
- Sembene et al. 2025 (E-0691, base 35 °C) stays context and sets no parameter. Groundnut drought is unchanged (ky 0.70).
- **Remaining deferred non-cereal heat rows: 21** (of the 23 in point 2).
- *Superseded in part, 13 and 15 Dec 2026:* seasons beyond the range are calculated at low confidence and flagged by the pipeline (Pete approved the flag design, 13 Dec); the range is now 600 with a second slope (below).

## Amendment, 15 Dec 2026: groundnut second slope; pearl millet on the calendar; tiers in each row's own window (Pete)

Pete's rulings, typed in the orchestrator session and relayed by it on 15 Dec 2026. Pending expert review. The groundnut refit below: "Accept refit".

**Groundnut: "Both now".** The crop-model session (scoping note, Part C, section C16, 14 Dec 2026) found that above about 200 to 300 degree days the model's loss per degree day is 3½ to 5 times the field rate, in three cultivars; a higher limit with the same slope does not fit.
- **Form `exp_dd_two_slope`** (new, `build.py`): loss = 1 − exp(−(k1 × min(DD, H) + k2 × max(DD − H, 0))). New columns `metric_break`, `param2_central`, `param2_low`, `param2_high` in `data/loss_functions.csv`, empty for every other form; `build.py --check` requires them on this form only, k2 ordered low ≤ central ≤ high and at least k1, and the break inside the valid range.
- **Metric kept, values refitted.** C16 fitted on degree days in the pipeline's heat window (break 200–300, k2 0.0047–0.0068). The groundnut row counts degree days over the season, so stream B refitted the same runs on the model's season degree days (sowing to 120 days; `analysis/heat_loss_functions/groundnut_two_slope_season.py`, which reproduces C16 on the window metric). Best break 175–400 (median 325); at 300, k2 0.0030–0.0036 irrigated and 0.0032–0.0044 at full rain. Applying C16's window rates to season degree days would overstate the second slope.
- **Row:** break 300 season degree days; k1 unchanged (field rate 0.0013, 0.0004–0.0022; E-0689); k2 0.0034 (0.0030–0.0044), from the model (E-2012, `simulation`, source S-CC4A-C16). Confidence medium below the break, low to medium above it; the row field stays medium and the tier bands above the break already carry low.
- **Range of validity 600** season degree days (was about 170): above it the model's local rate (0.0042–0.0048 at 600–800) passes the high k2.
- **Effect:** in the Sahel 2.9 % of crop-area-years lie above the break; mean loss 14.5 % (14.3 % with one slope). With the tiers recounted over the row's own window (below), tier losses at the central k go from 9 / 25 / 41 % to 7 / 21 / 53 % (ranges 2–22 → 1–16, 7–43 → 5–40, 15–60 → 36–69 %); the extreme change is the second slope, the others the recount.
- **Open:** a Sahel-fitted cultivar (the crop-model session is checking the DSSAT cultivar file and may refit); whether the severe band's low confidence, set on 11 Dec for being beyond 170, should rise now that the form covers it.

**Pearl millet: "Use calendar".** The heat row counts sine degree days above 36 °C from the calendar's sowing date over the calendar cycle (calendar v5: Sahel median 114 days, 10–90 % 90–149), as for the other crops, replacing onset plus the fixed 110-day stopgap of 10 Dec 2026. Window 0–1 (14 Dec 2026). k unchanged (0.01; general basis).
- **Own tier bands** (the general bands count degree days in the heat window and no longer fit): Sahel season-years (10.6 Mha) grouped by today's T2 tier (36 / 39.5 / 43 °C) counted over the same cycle, as Pete ruled for sorghum on 13 Dec ("A: loss window"). Moderate 2.8 / 4.8 / 7.5, severe 12.6 / 15.9 / 21.1, extreme 43.3 / 76.2 / 95.0 (under 0.05 % of crop-area-years; placeholder). Tier losses 5 / 15 / 53 % (were 8 / 34 / 64 % on the general bands). Counted in the heat window instead: 2.2 / 4.5 / 7.9, 16.2 / 21.8 / 34.1, 41.9 / 52.7 / 94.5. Kenya (0.04 Mha) has no season above 36 °C. Script: `analysis/loss_defined_tiers/season_dd_bands.py`.
- **Level:** Sahel mean loss 4.3 % at k 0.01 (7.0 % at the high); the 9.3 % of 10 Dec was from onset on an earlier calendar.

**Tier counting: "Own window, all".** Every crop's heat tiers are counted in its own loss window (generalising the sorghum ruling of 13 Dec, "A: loss window").
- **Groundnut recounted** over its own window, sowing to the calendar cycle (it was the calendar's heat window, days 40–120 after sowing). Sahel bands (p25 / median / p75 season degree days): moderate 31.2 / 52.2 / 76.8, severe 137.5 / 183.0 / 229.1, extreme 406.3 / 410.3 / 417.5; shares 47.8 / 51.4 / under 0.05 % (were 65.3 / 31.6 %). Kenya: moderate median 7.7, severe 0.1 %. Band confidence unchanged (moderate medium, severe and extreme low). Script: `analysis/loss_defined_tiers/season_dd_bands.py`, tier window `cycle`.
- **Checked, 15 Dec 2026:** sorghum (0.5–0.9) and pearl millet (whole cycle) already count tiers in their own windows. Maize, wheat, barley, small millets, other cereals and rice count both the loss and the tiers in the crop's heat window (the general bands, and rice's own, are heat-window bands). **Pigeon pea is the exception:** it takes sorghum's bands by proxy (amendment of 9 Dec), so its tiers are counted in sorghum's 0.5–0.9 window, at sorghum's thresholds (32.5 / 34.75 / 37 °C) and on sorghum area, not in pigeon pea's own cycle at its own thresholds (26 / 33 / 40 °C). Not changed; for Pete.

## Amendment, 15 Dec 2026 (later): pigeon pea own heat bands (Pete)

Pete, typed in the orchestrator session and relayed by it on 15 Dec 2026: "Own bands". Pending expert review.
- Pigeon pea's heat tiers are counted over its own window, 0.5–0.9 of its calendar cycle (calendar v5: 120 days in every cell, dekads 6–10), at its own thresholds 26 / 33 / 40 °C (Concern 2017), on pigeon pea area. Only Kenya has pigeon pea area in the two cubes (0.16 Mha); the Sahel has none in MapSPAM.
- The loss rate stays sorghum's by proxy (k 0.025, base 32.5 °C; amendment of 9 Dec), so tiers count from 26 °C and the loss from 32.5 °C.
- Kenya bands (sine degree days above 32.5 °C, p25 / median / p75): moderate 0 / 0 / 0 (72.9 % of crop-area-years; moderate seasons almost never reach 32.5 °C), severe 1.3 / 2.4 / 4.8 (7.1 %). No season reached the extreme tier, so the extreme band stays sorghum's (26.0 / 31.2 / 39.2) as a labelled placeholder.
- Tier losses: moderate 8 → 0 %, severe 26 → 6 % (ranges 4–18 → 0–0, 20–51 → 3–18 %), extreme unchanged (54 %, placeholder). Kenya mean loss 0.7 %.
- Script: `analysis/loss_defined_tiers/season_dd_bands.py` with `window=0.5,0.9`; it reproduces sorghum's committed bands exactly with the same window and sorghum's inputs.

## Rerun, 15 Dec 2026: calendar v6

Not a new ruling: the rows above rerun on cc4a-hazards calendar v6 (decision 0028 there, Pete's "Köppen–Geiger" for the fixed-days crops' cycle lengths) and the dekad cubes it was built on (Sahel calendar `0519e1f96838ea71`, cube `5fda335376743538`; Kenya calendar `e7e782b95639aee4`, cube `ba7fe56c8b29d0b8`). The new cubes' degree days are about 5 % lower than v5's; hot-day counts, and so tier shares, are unchanged except where the cycle moved.
- **Groundnut:** cycle 128 → 106 days (median). Sahel bands 26.6 / 45.0 / 65.4, 103.1 / 134.8 / 171.0, 320.1 / 325.6 / 332.9; shares 52.8 / 46.4 %. Tier losses 7 / 21 / 53 → 6 / 16 / 39 % (with the refit below). Mean loss 14.5 → 10.9 %; 0.9 % of crop-area-years above the 300 break (was 2.9 %).
- **Groundnut two-slope refitted on the v6 cycle** (Pete, 16 Dec 2026: "Recheck, then push"). The crop-model session's C18 reran groundnut on the new Tmin offset and calendar v6 and put the break at 170–200 *window* degree days (k2 about 0.006 irrigated, 0.007 rainfed). The row counts *season* degree days, so stream B refitted C18's runs on season degree days from the model's sowing over the v6 cycle in whole dekads (110 days at all eight sites; `analysis/heat_loss_functions/groundnut_two_slope_v6.py`, which reproduces C18's window fits). Best break 150–375 (median about 310): **break 300 kept.** At 300, k2 0.0032–0.0063 over twelve fits, median 0.0039; the top value rests on few levels above the break, so **k2 0.0039 (0.0032–0.0051)** (was 0.0034, 0.0030–0.0044). k1 −0.0006 to 0.0024; the field rate 0.0013 is kept. **Valid maximum stays 600**: the local rate reaches the high k2 at 600–800 (0.0042–0.0054). Evidence E-2013 (source S-CC4A-C18). Only the extreme tier moves (38 → 39 %, range 16–55 → 17–56 %); Sahel mean loss 10.9 % (17.5 % at the high).
- **Sorghum** 8 / 26 / 54 → 7 / 25 / 52 %; **pearl millet** 5 / 15 / 53 → 4 / 14 / 51 %; **pigeon pea** severe 6 % (unchanged), extreme placeholder 54 → 52 % (follows sorghum). Cycles unchanged; only the cube moved them.
- **Calendar v7, 16 Dec 2026** (cc4a-hazards: CC4A warmth bands for the fixed-days crops' cycles, Pete "Switch to warmth"; first keys Sahel calendar `d2197560c0e2c0b2`, Kenya `11b42d58af077b33`, same cubes as v6; re-keyed the same day to Sahel calendar `15aaaa53f19caaea` with cube `867ec06078cb50f8`, Kenya `0d8698cd7f05a252` with `b1a8c8663cc28490`, which add base 0 and give cells outside the country mask their own warmth band: the 30, 32.5 and 36 °C degree days and hot-day counts are unchanged, and only groundnut's moderate p25 moves, 26.4 → 26.3). Groundnut's Sahel cycle falls from 106 to 98 days: bands 26.3 / 44.3 / 64.1, 93.6 / 120.0 / 150.4, 289.1 / 295.5 / 304.6 (shares 56.2 / 43.0 %); tier losses 6 / 16 / 39 → 6 / 14 / 32 %; mean loss 10.9 → 9.8 %; 0.5 % of crop-area-years above the 300 break. The extreme band now straddles the break. Sorghum, pearl millet and pigeon pea: same cycles, same results.
- **Groundnut two-slope rechecked on the v7 cycle** (16 Dec 2026, a check on the 16 Dec ruling): same script on the crop-model session's v7 re-collection (C18 part 3), season degree days over 100 days. Best break 125–325 (median 275), so 300 is kept. At 300, k2 0.0035–0.0080 (median 0.0044; the top value is the sparse F_MIX3 Sahel fit again), so **k2 0.0044 (0.0035–0.0060)**, was 0.0039 (0.0032–0.0051). Valid maximum 600 holds (local rate 0.0042–0.0056 at 500–600). Tier losses unchanged (the extreme band's median lies below the break); Sahel mean loss 9.8 %.

## Amendment, 16 Dec 2026: sugarcane heat row from the crop model (Pete)

Pete, typed in the orchestrator session and relayed by it on 16 Dec 2026: "Add them" (the crop-model session's proposed rows, scoping note C17 part 7, after the 15 Dec "Wait and rerun" was met: all seven cane sites on corrected Tmax and Tmin). Pending expert review.
- **Heat:** `exp_dd`, sine degree days above 30 °C over the crop year (12 months from planting or ratooning), window 0–1. k 0.0001 (low 0, the zero-loss reading; high 0.0003, Numan); basis `own` (the crop's own model runs; Pete's 10 Dec rule allows model rows); confidence low. Yield is cane tonnage. Canegro at seven SSA sites: irrigated k 0.00011; the first 2 °C of warming costs at most 2.6 % at six of seven sites; Numan loses 2–3 % per °C from the start, unexplained. Valid to 2,200 crop-year degree days (the hottest run used, Richard Toll +6 °C). Evidence E-2014 (source S-CC4A-C17). Replaces `deferred_evidence`. **Remaining deferred non-cereal heat rows: 20.**
- **No tier rows yet.** The pipeline has no sugarcane calendar or tier thresholds, so there are no bands to group seasons. `build.py` now lets a heat function whose crop has no tier thresholds stand without `hazard_loss` rows and lists it in the check summary (`loss_functions_without_tier_rows`) instead of failing; a crop with thresholds but no bands still fails. The pipeline can apply the function to crop-year degree days directly.
- **Heat with drought:** the rainfed rate is about four times the irrigated one (k about 0.0005), and the product rule understates the combined loss by up to 0.10 at +6 °C. Not applied: the table has no drought-season heat slope for cane.
- **Drought:** ky 1.2 kept; Canegro gives 1.10 (sites 1.06–1.35; E-2015).

## Amendment, 23 Dec 2026: soybean and lentil heat rows (gap fill)

Stream B, at the orchestrator's gap-fill dispatch of 23 Dec 2026. **Not a ruling by Pete.** Both rows are Pending expert review, confidence low, and wait for his word through the orchestrator. They replace `deferred_evidence` placeholders.

**Soybean heat** (`exp_dd`, base 30 °C, whole cycle; evidence E-2018, E-0694, E-0695, E-0583, E-0586).
- k central 0.0058 per degree day, from Schlenker and Roberts (2009). This is US county yields 1950–2005, with sine-type exposure summed March–August. The value was read from Fig. 1B; the coefficient table is in the SI, which was not read.
- Low 0.004: the figure reading less about 0.002, the half-width of the polynomial model's band.
- High 0.01: 1.7 × central, the drought multiplier of the maize rule. African soybean is rain-fed, and hot-dry seasons cut soybean more than heat alone (E-0593, E-0587).
- Cross-checks:
  - Schauberger et al. (2017): about −1.4 % per day above 30 °C, the same order at 2–3 degree days per hot day;
  - Zhao et al. (2026): a data-driven threshold of 33.7 ± 3.9 °C;
  - US warming plots, +2.7 to +3.5 °C season-long: −19 to −31 %.
- **Method choice: base 30 °C, not soybean's 28 °C moderate threshold.** The slope belongs to its own base.
- **Method choice: loss-defined heat tiers.** Soybean has heat thresholds but no season bands at base 30 °C, so its tiers are loss-defined (decision 0014), as for sugarcane heat. The edges are 18.2, 49.6 and 119.5 degree days, at 10, 25 and 50 % loss. Three `hazard_loss_rule` rows were added.
- No valid range: the sample's largest degree-day sums are not in the main text.

**Lentil heat** (`exp_dd`, base 32 °C, window 0.5–0.9 of the cycle; evidence E-0696, E-0697, E-2005).
- **Method choice: conversion from degree-hours.** Delahunty et al. (2018) found 0.13 % per degree-hour above 32 °C (genotypes 0.10–0.16), with heat at early pod filling. In the log form at the largest dose (347 degree-hours, 45 % loss), this gives k = 0.0017 per degree-hour. Sine degree days integrate hourly temperatures, so one degree day is 24 degree-hours, and k = 0.041 per degree day (low 0.030, high 0.056).
- **Method choice: window.** 0.5–0.9 of the cycle, as for sorghum and pigeon pea, to hold flowering and pod filling, where the heat was applied.
- Valid to 14.5 degree days, the largest dose tested.
- Caveat: these were short pulses in pots, so the rate may overstate season-long heat. At a constant 38/28 °C it reaches, within about a week, the 46 % that Bhandari et al. (2020) found for sustained 38/28 °C from flowering.
- Lentil has no heat thresholds in `crop_thresholds`, so it gets no tier rows (listed in the check summary).

**Cells not filled, and why** (same dispatch):
- **Cocoa drought.** The evidence (E-0560, E-0563–E-0566, E-0568) spans a ky-like ratio of about 0.13 to 1.7. Brazil's national yield fell 31 % on 53 % less rain (about 0.6). Two problems prevent filling it:
  - decision 0017 (Pete, 16 Dec 2026) sets perennial drought to percentile tiers, with the loss not estimated, until crop-model runs;
  - the perennial drought metric (lagged soil-water deficit) is not defined in the pipeline.
  A proposed row is in stream B's note for the orchestrator.
- **Arabica coffee drought.** The crop-model session's sweep is in progress (cc4a-crop-models decision 0001, update of 21 Dec 2026), and Pete kept arabica drought out of the 21 Dec offer.
- **Robusta coffee drought.** One data point (Venancio et al., E-0567): a mostly irrigated area, in a season that was also the hottest. Not enough for a slope.
- **Potato heat.** The only slope (E-0620, −14.8 % per °C) is on seasonal mean temperature above 16.5 °C, from Swiss Alpine trials; the reason is restated in the later amendment of the same day. The other two rows are 14-day or polyhouse heating trials.

## Amendment, 23 Dec 2026 (later): heat functions for the A3 crops (gap fill)

Pete gave a standing go on 23 Dec 2026, relayed by the orchestrator. His pick, "Yes, standing go", answered the card "Give all streams a standing go to commit gap-fill work locally, never pushing?". The orchestrator then asked for heat functions, where the evidence allows, for common bean, cowpea, cassava, potato, sweet potato, sugarcane and banana. Their heat mitigation cells (stream A3) wait on a loss function. The go covers committing locally. It is not a ruling on these values, which stay Pending expert review.

**Common bean heat, entered** (form `piecewise`, evidence E-0693, E-0585).
- Metric: the mean of daily mean temperature over the whole cycle. Loss is 0.111 × (T − 23 °C), from 0 to 100 %.
  - Central: Boote et al. (2005), from the abstract. In season-long chambers, dry bean yielded most at a 23 °C mean and nothing at 32 °C. A straight line between them gives 11.1 % per °C.
  - Low 0.053 and high 0.123: Vargas et al. (2021). Irrigated field trials in Colombia, with Andean lines of the type grown in East Africa, lost 37 % at a site 3–7 °C hotter.
  - Valid to 32 °C.
- **Method choice: a season-mean form, not degree days.** The evidence is on mean temperature. The 23 °C break counted in hourly sine degree days would charge losses to cool highland seasons whose mean is below 23 °C.
  - `piecewise` was already defined in decision 0005; `build.py` now evaluates it.
  - The pipeline must compute bean window mean temperature, which it does not yet do.
- **Method choice: loss-defined tiers** (decision 0014). The edges are 23.9, 25.25 and 27.5 °C, at 10, 25 and 50 % loss.
- The 23 °C break is the chamber optimum, not bean's 26 °C moderate threshold in `crop_thresholds`.

**Already have a heat function** (no change):
- **Cassava:** form `none`, a deliberate zero, basis own (E-0500, E-0516). In Africa the evidence shows no heat loss at present temperatures. A3 should read it as "loss zero, so nothing to mitigate", not as a missing function.
- **Sugarcane:** `exp_dd` from the crop-model runs (Pete, 16 Dec 2026). Loss-defined tiers since 17–18 Dec.

**Not entered, and why:**
- **Cowpea.** The only cowpea-specific heat row is E-2009, Nigerian state yields with mixed signs and no usable size. A proxy from another legume would be a proxy rule, which needs Pete's yes (Open, below).
- **Sweet potato.** E-2002 gives only an optimum, 22.4–23.1 °C mean over the first 60 days; the curve coefficients were not seen. E-0623, from Zambia, confounds heat with half the rain and low soil P. Neither gives a slope.
- **Potato.** The only slope is −14.8 % per °C of seasonal mean above 16.5 °C (E-0620), from Swiss Alpine variety trials. That break lies inside the optimum range of the Concern Worldwide guide (15.5–19 °C), so it would charge losses to seasons the crop guide calls optimal, and there is no tropical or African slope. The other two rows (E-0621, E-0624) are short heating trials. This corrects the reason given in the amendment above: the issue is the Alpine threshold, not the mean of SSA potato zones.
- **Banana.** It is `deferred_perennial`, and the register has no banana heat row.

## Open

- Whether "cereals perhaps" (point 2 of the ruling) is a firm yes for the 6 cereals or a provisional one. This record treats it as provisional: they keep the general rule until their own rows are reviewed.
- The proxy rules for the 23 (which close crop, and how close is close enough). Stream B proposes them after the search; each needs Pete's yes.
- The crop model set-up (which model, which crops, what output becomes `k`): a separate session, only for crops with nothing usable.

## Amendment, 24 Dec 2026: model rows for cotton, cowpea, tomato and potato

Pete, 24 Dec 2026, "Yes, labelled". The `deferred_evidence` heat rows of cotton, cowpea, tomato and potato are replaced by `piecewise` rows fitted on crop-model runs. Each is labelled "model only, not field-checked" and is Pending expert review.

- The leads of the old rows are kept in the new notes.
- The refusal of 23 Dec 2026 for cowpea and potato stands for field evidence: none was found that supports a slope. The new rows rest on the models alone.
- The method, the sniff test and the conflicts are in decision 0028.
- Later the same day cowpea went back to its `deferred_evidence` placeholder until a threshold-shaped refit (Pete, "Yes, hold and refit"; decision 0028).
- Later still, the threshold refit replaced that placeholder: `piecewise` above 31.35 °C season mean, 0.36 per °C, against the 26–30 °C plateau yield, labelled model only (Pete, "Yes, option A"; decision 0028, E-2025).

## Amendment, 24 Dec 2026: heat tier bands rechecked on the onset v3 stores

cc4a-hazards changed its onset rule to keep the two wettest rises (onset v3, its decision 0042, commit 3f705e1; Pete, 24 Dec 2026, "Yes, adopt wettest"). The orchestrator relayed this under Pete's standing go of 23 Dec 2026. The heat tier bands that cite hazard stores were recomputed with the same method and script (`analysis/loss_defined_tiers/season_dd_bands.py`). Only the calendar store changed.

| Region | Calendar before | Calendar now (v14) | Onset now | Dekad cube (unchanged) |
|---|---|---|---|---|
| Sahel | 15aaaa53f19caaea (v7) | c6ed314959cde62d | 31f6c03219c81e89 | 867ec06078cb50f8 |
| Kenya | 0d8698cd7f05a252 (v7) | b7898465a80665fb | 08b92412fa87b5b5 | b1a8c8663cc28490 |

**Rows rechecked.** These are the general and maize heat rows (days 0–150, decision 0018), and the sorghum, pigeon pea, groundnut and pearl millet heat rows. Each was run on both regions, against both the old and the new calendar.

**Result.**
- The old calendars reproduce the bands in `data/hazard_loss_rule.csv` exactly.
- The new calendars give the same p25, median, p75 and tier shares in every tier and region, to 0.1 degree day and 0.1 %. The largest shift is 0.0. No tier changes order.

**Why nothing moves.**
- In the Sahel, no calendar cell changed.
- In Kenya, sowing changed in 13 season-1 cells and 102 season-2 cells. The bands read season 1 only.
- Maize cycle days changed in 242 Kenyan cells (the 240-day cap, cc4a-hazards decision 0039). The maize window is capped at 150 days anyway, so the bands do not change.
- Calendar v14 also carries the rice, yam and maize changes of cc4a-hazards decisions 0033–0041. None touches these rows' season-1 sowing or windows at the 0.1 precision used.

**Text.** Each of the 18 rows' notes now says it was rechecked on the new keys. The old keys stay as the record of the first computation, so the text and the values agree.

**Not rechecked here.** The sugarcane heat bands are loss-defined from the function, not from a store. Its note cites the Sahel perennials store 426e325e22def2e1 only for the share of crop-years at or above 1,054 degree days (0.24 %), and that share was not recounted on perennials 2bb040ce5bb3ea9f. The soybean and common bean bands are also loss-defined and cite no store.

## Amendment, 24 Dec 2026 (later): pigeon pea bands on calendar v15 (240 days, season 2)

cc4a-hazards gave pigeon pea a literature length of 240 days from sowing everywhere and sows it in season 2 only (the short rains, October) in two-season cells (calendar v15, its decision 0043, local commit 80a3740; Pete, 24 Dec 2026, "Yes, 240 days" and "Yes, season 2"). Only pigeon pea changed. The orchestrator relayed the recompute under Pete's standing go of 23 Dec 2026.

| Region | Calendar | Seasons | Perennials | Dekad cube (unchanged) |
|---|---|---|---|---|
| Kenya | 4cfeefae91fbf0c3 | 170f69ce5ff3cd5d | af44825083a87b03 | b1a8c8663cc28490 |
| Sahel | f71a23f6612680ac | b66d87edb65a5c10 | 965e99ba27434cd5 | no pigeon pea area (MapSPAM 2020) |

**Method unchanged, one reading fix.** Same script (`season_dd_bands.py`), window 0.5–0.9 of the cycle, tiers counted in that window at 26 / 33 / 40 °C, sine degree days above 32.5 °C. The script read every cell's sowing and cycle from season 1. Calendar v15 leaves season 1 without a date where pigeon pea is sown in season 2, so those cells (2,141 cells, 110.6 kha of the 161.6 kha) would have dropped out. A new option, `season=crop`, takes each cell's sowing and cycle from the season in which the calendar gives the crop a cycle (season 1 where it has one, else season 2). On the v14 calendar it reproduces the earlier pigeon pea bands exactly. Other crops are run without it and are unchanged.

| Kenya pigeon pea | v14 (120 d, season 1) | v15 (240 d, season 2 in two-season cells) |
|---|---|---|
| Window after sowing | dekads 6–10, 50 days | dekads 12–21, 100 days |
| Window in the year (share of area) | mostly May–July (opens May 69 %) | February–May (opens February 71 %, March 20 %, April 8 %) |
| Tier shares, none / moderate / severe / extreme | 20.0 / 72.9 / 7.1 % / none | 8.0 / 66.4 / 25.6 % / none |
| Moderate band (p25 / median / p75, degree days) | 0 / 0 / 0 | 0 / 0 / 0 |
| Severe band | 1.2 / 2.3 / 4.6 | 1.6 / 3.5 / 8.3 |
| Extreme band | placeholder 24.4 / 29.3 / 36.8 (sorghum) | unchanged placeholder; still no extreme season-year |

**Reality check.** No band changes order: moderate stays at zero, severe rises but stays far below the extreme placeholder. The severe tier loss in `tables/hazard_loss.csv` goes from 6 % (3–18 %) to 8 % (4–30 %; central and low at k 0.025, high at k 0.0425 on p75), still below the other crops' severe heat tiers (14 to 39 % central). A severe season needs at least 5 days at or above 33 °C in the window; one season in four reaching that in February to May on the eastern Kenya lowlands, where most of the area is, is plausible, since February and March are the hottest months there. Part of the rise comes from the window being twice as long (5 hot days are easier to reach in 100 days than in 50).

**Flag, Pending expert review (method not changed). Resolved 26 Dec 2026 by decision 0031:** the window is now 0.7–1.0 of the cycle, set from flowering and pod-filling literature (Pete, 26 Dec 2026, "Yes, from literature"); Kenya severe band 1.6 / 3.6 / 8.3 → 1.1 / 2.0 / 3.9, severe share 25.9 → 6.0 %. Original flag: the 0.5–0.9 fraction was set for sorghum and carried to pigeon pea on a 120-day cycle (amendments of 9 and 15 Dec 2026), to hold flowering and pod filling. On a 240-day crop sown in October it now sits in a different part of the year: the hot end of the dry season (February) into the long rains (March–May), 100 days instead of 50. Whether 0.5–0.9 still holds the heat-sensitive stages of a long-duration type in Kenya is not checked; near the equator its flowering follows temperature, so it moves with altitude (cc4a-hazards 0043, citing Omanga et al. 1996 and Silim et al. 2007). The sorghum proxy rate is applied per degree day over the longer window. The crop also stands through the long rains beside the long-rains maize, which the calendar does not model (0043 flag).

## Amendment, 25 Dec 2026: heat tier bands rechecked on the onset v4 stores

cc4a-hazards lowered the two-season cut-off from 1.0 to 0.8 across Africa (onset v4, its decision 0044, commit 5a9aaaa; Pete, 25 Dec 2026, "Yes, 0.8"). The orchestrator relayed the recheck under Pete's standing go of 23 Dec 2026. Old stores are kept. Every heat band that cites a hazard store was recomputed with the same method and script (`season_dd_bands.py`; pigeon pea with `season=crop`), both regions, against calendar v15 and the new calendars. Calendar v15 reproduces the table exactly.

| Region | Calendar before (v15) | Calendar now | Onset now | Zones, seasons, perennials now | Dekad cube (unchanged) |
|---|---|---|---|---|---|
| Sahel | f71a23f6612680ac | bb4c82de1e9f3d7a | 17e49f78acf7ea07 | 3ff92a2215dc43f1, 74b6da4c30a5483d, 8e609d08b62cf673 | 867ec06078cb50f8 |
| Kenya | 4cfeefae91fbf0c3 | a7462efe177a07eb | d72cf974170c3cdc | 3a716d3636e9510b, 6d9aa721e3c5266d, 4e3780992d0b6933 | b1a8c8663cc28490 |

**Every shift (p25 / median / p75 of degree days; shares of crop-area-years).** Rows in the table use the Sahel bands, except pigeon pea (Kenya).

| Crop, region | Tier | Before | Now |
|---|---|---|---|
| Maize and general, Sahel (in the table) | severe | 28.9 / 40.3 / 53.1 | 29.0 / 40.4 / 53.3 |
| | extreme | 69.7 / 84.9 / 106.9 | 69.8 / 84.9 / 106.9 |
| | moderate, shares | unchanged | unchanged (1.4 / 8.9 / 57.5 / 32.2 %) |
| Maize, Kenya (not in the table) | moderate | 2.2 / 4.2 / 7.7 | 2.2 / 4.2 / 7.5 |
| | severe | 19.2 / 28.0 / 41.1 | 18.0 / 26.6 / 39.3 |
| | extreme | 71.2 / 86.3 / 112.4 | 70.5 / 86.0 / 112.4 |
| | shares none / moderate / severe / extreme | 60.0 / 26.1 / 13.3 / 0.6 % | 60.6 / 26.6 / 12.2 / 0.6 % |
| Pigeon pea, Kenya (in the table) | severe | 1.6 / 3.5 / 8.3 | 1.6 / 3.6 / 8.3 |
| | shares none / moderate / severe | 8.0 / 66.4 / 25.6 % | 7.8 / 66.3 / 25.9 % |
| | season 2 area | 110.6 kha, 2,141 cells | 132.5 kha, 2,677 cells |
| Sorghum, Kenya (not in the table) | shares none / moderate / severe | 93.3 / 6.3 / 0.4 % | 94.6 / 5.2 / 0.3 % |
| | moderate | 0.4 / 0.9 / 2.0 | 0.4 / 0.8 / 1.9 |
| | severe | 8.1 / 11.0 / 15.0 | 9.7 / 12.7 / 17.4 |
| | extreme median | 30.6 | 30.4 |
| Groundnut, Kenya (not in the table) | moderate p75; severe p25 | 13.8; 89.9 | 13.7; 90.3 |
| | shares none / moderate | 24.5 / 75.4 % | 24.6 / 75.3 % |
| Pearl millet, Kenya (not in the table) | moderate median | 0.8 | 0.9 |
| Sorghum, groundnut, pearl millet, Sahel (in the table) | all | | identical |

**Effect on the tables.** The general bands carry to the other cereals and to the zero-loss roots: severe tier loss 33 % (25–59 %) becomes 33 % (25–60 %); extreme unchanged at 57 % (50–84 %). Pigeon pea's severe tier loss goes from 8 % to 9 % (4–30 %).

**Reality check.** No band changes order. The largest shift in a table value is 0.2 degree days. The Kenya maize severe band falls by about 1.5 degree days because 291 kha of Kenya-run maize gains a second season and season 1's sowing moves; the Kenya bands are not used in the table. The Sahel maize change comes from 144 cells near 7.4° N (52 kha of maize) that gain a second season.

**Flags carried, not fixed (cc4a-hazards 0044).** Season 2 in the cells that gain it is short by the rainfall rule (median 63 days in Ghana, 55 in Côte d'Ivoire), shorter than a maize cycle. DR Congo, Uganda and Ethiopia gain a July season 2 that ASAP does not show. Western Cape gains a winter season 2 (19 kha). The bands read season 1 (pigeon pea: the season the calendar gives it), so season 2's length does not enter them; season 1's sowing does.

**Sugarcane share** (decision 0017 amendment of the same date): recounted, 0.24 % unchanged in the Sahel; 0.00 % on the Kenya store.

## References

- Lobell DB, Bänziger M, Magorokosho C, Vivek B (2011). Nonlinear heat effects on African maize as evidenced by historical yield trials. *Nature Climate Change* 1(1): 42-45. <https://doi.org/10.1038/nclimate1043>
- Yu Q, You L, Wood-Sichra U, Ru Y, Joglekar AKB, Fritz S, Xiong W, Lu M, Wu W, Yang P (2020). A cultivated planet in 2010, Part 2: the global gridded agricultural-production maps. *Earth System Science Data* 12(4): 3545-3572. <https://doi.org/10.5194/essd-12-3545-2020> (supplement read via the orchestrator's record)
- Boote KJ, Prasad V, Allen LH, Singh P, Jones JW (2018). Modeling sensitivity of grain yield to elevated temperature in the DSSAT crop models for peanut, soybean, dry bean, chickpea, sorghum, and millet. *European Journal of Agronomy* 100: 99-109. <https://doi.org/10.1016/j.eja.2017.09.002>
- Naab JB, Singh P, Boote KJ, Jones JW, Marfo KO (2004). Using the CROPGRO-Peanut model to quantify yield gaps of peanut in the Guinean Savanna Zone of Ghana. *Agronomy Journal* 96(5): 1231-1242. <https://doi.org/10.2134/agronj2004.1231>
- Schlenker W, Lobell DB (2010). Robust negative impacts of climate change on African agriculture. *Environmental Research Letters* 5(1): 014010. <https://doi.org/10.1088/1748-9326/5/1/014010>
- Schlenker W, Roberts MJ (2009). Nonlinear temperature effects indicate severe damages to U.S. crop yields under climate change. *Proceedings of the National Academy of Sciences* 106(37): 15594-15598. <https://doi.org/10.1073/pnas.0906865106>
- Shew AM, Tack JB, Nalley LL, Chaminuka P (2020). Yield reduction under climate warming varies among wheat cultivars in South Africa. *Nature Communications* 11: 4408. <https://doi.org/10.1038/s41467-020-18317-8>
- Vara Prasad PV, Boote KJ, Allen LH, Thomas JMG (2003). Super-optimal temperatures are detrimental to peanut (*Arachis hypogaea* L.) reproductive processes and yield at both ambient and elevated carbon dioxide. *Global Change Biology* 9(12): 1775-1787. <https://doi.org/10.1046/j.1365-2486.2003.00708.x>
- Zhao C, Liu B, Piao S, Wang X, Lobell DB, Huang Y, et al. (2017). Temperature increase reduces global yields of major crops in four independent estimates. *Proceedings of the National Academy of Sciences* 114(35): 9326-9331. <https://doi.org/10.1073/pnas.1701762114>

- Bhandari K, Sita K, Sehgal A, Bhardwaj A, Gaur P, Kumar S, et al. (2020). Differential heat sensitivity of two cool-season legumes, chickpea and lentil, at the reproductive stage, is associated with responses in pollen function, photosynthetic ability and oxidative damage. *Journal of Agronomy and Crop Science* 206: 734-758. <https://doi.org/10.1111/jac.12433> (23 Dec amendment)
- Delahunty A, Nuttall J, Nicolas M, Brand J (2018). Response of lentil to high temperature under variable water supply and carbon dioxide enrichment. *Crop & Pasture Science* 69: 1103-1112. <https://doi.org/10.1071/CP18004> (23 Dec amendment)
- Schauberger B, Archontoulis S, Arneth A, Balkovic J, Ciais P, Deryng D, et al. (2017). Consistent negative response of US crops to high temperatures in observations and crop models. *Nature Communications* 8: 13931. <https://doi.org/10.1038/ncomms13931> (23 Dec amendment)
- Zhao Q, Wang C, Wang X, Rezaei EE, Müller C, Wang E, et al. (2026). Temperature thresholds of extreme heat-induced yield loss in maize and soybean reveal geographic heterogeneity across the Northern Hemisphere. *Nature Food* 7: 194-205. <https://doi.org/10.1038/s43016-026-01298-0> (23 Dec amendment; matched on title and authors, content read via the register abstract only)
- Boote KJ, Allen LH, Prasad PVV, Baker JT, Gesch RW, Snyder AM, et al. (2005). Elevated temperature and CO2 impacts on pollination, reproductive growth, and yield of several globally important crops. *Journal of Agricultural Meteorology* 60(5): 469-474. <https://doi.org/10.2480/agrmet.469> (23 Dec amendment, later; abstract only)
- Vargas Y, Mayor-Duran VM, Buendia HF, Ruiz-Guzman H, Raatz B (2021). Physiological and genetic characterization of heat stress effects in a common bean RIL population. *PLOS ONE* 16(4): e0249859. <https://doi.org/10.1371/journal.pone.0249859> (23 Dec amendment, later)
All DOIs checked against Crossref on 9 Dec 2026 (Yu et al. 2020 on 10 Dec 2026; the six added on 23 Dec 2026 on that date). The crop scan F-numbers refer to `crop_response_evidence.csv` in OneDrive `Technical Development/Adaptation & Production Benefits/Crop loss response evidence/`.

## Amendment, 26 Dec 2026: pigeon pea heat window from literature (decision 0031)

Pete, 26 Dec 2026, "Yes, from literature". The pigeon pea heat window moves from 0.5–0.9 (sorghum's) to 0.7–1.0 of the crop cycle, flowering to maturity, from field phenology of long-duration landraces in Malawi and Ethiopia and pod-filling times from Nigeria (E-2029, E-2030, E-2031). Rate and base are unchanged (sorghum proxy). Recomputed on the onset v4 stores (Kenya calendar a7462efe177a07eb, cube b1a8c8663cc28490; the Sahel store has no pigeon pea area): severe band 1.6 / 3.6 / 8.3 → 1.1 / 2.0 / 3.9 degree days; shares none / moderate / severe 7.8 / 66.3 / 25.9 → 19.6 / 74.4 / 6.0 %; severe tier loss 9 → 5 %; moderate stays zero and the extreme placeholder is unchanged. Full evidence table, bounds, sensitivity and caveats (day length, one duration class) in decision 0031. Pending expert review.
