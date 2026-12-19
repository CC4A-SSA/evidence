# 0019 The normal-year yield benefit is a normal-season effect; the two benefits are joined on the MapSPAM grid

**Status:** Draft, 18 Dec 2026. Drafted by sub-session [J] for the orchestrator; filed in this repository by stream C on Pete's ruling of 18 Dec 2026 ("File as Draft (Recommended)"). Three rulings by Pete, given on question cards in the orchestrator session on 18 Dec 2026:

- Basis of the normal-year yield benefit in version 1: **"Normal seasons only (Recommended)"**.
- Grid for joining the two benefits: **"MapSPAM grid, GAUL 2024 (Recommended)"**.
- What to map for a practice that has only pooled evidence: **"Pooled layer, labelled (Recommended)"**. That option read: show the pooled gain, clearly labelled as pooled, and never add avoided loss on top of it. Recorded as Decision point 7.

On 18 Dec 2026 Pete also ruled that the yield-benefit table carries a `basis` column ("Add it (Recommended)", Decision point 3), on the aggregation of hazard results ("Area-weighted mean (Recommended)", Decision point 8) and on cells that straddle an admin boundary ("Split by coverage (Recommended)", Decision point 9). He also ruled that C2.1 is living cover only and that mulch stays in C2.2 ("Two living sub-practices (Recommended)"); stream A1 makes that change in the tables, and the bundle rule in point 4 reads accordingly. Pete also accepted decision 0014 ("Accept and update table (Recommended)"), which settles Open point 5; stream B updates the 0014 record and its table.

Everything else below is proposed and **Pending expert review**. The `basis` column is built; nothing else is. Open point 7 is still open; 1 to 5 are settled, and 6 is ruled in outline (draft decision 0021 holds the details). It builds on evidence decisions 0004 (normal-season baseline), 0008 and 0012 (season classes for trials), 0014 (loss-defined tiers), hazard-pipeline decision 0005 (working grid), and the split in `cc4adapt/code/common/adaptation_split.R`.

## Context

Two teams estimate two benefits of the same practice on the same land.

- The geospatial team estimates the **production benefit in a normal year**: the yield gain a practice gives when there is no climate stress.
- The adaptation module estimates the **avoided loss**: hazard frequency × crop loss × the share of that loss the practice prevents (`m`).

The 18 Dec review of the geospatial work found that the two were not on one definition:

1. The first full production estimate (cover crops, early December) used the effect pooled over all trial seasons as its main run. A strict normal-season run gave about half the pooled effect. That strict run used its own season labels: Atlas day-count thresholds for dry, hot and waterlogged seasons, on CHIRPS and NASA POWER. Few of the trial seasons passed. The figures are interim and not released, so they are not quoted here.
2. The production formula credited the gain in full every year.
3. Outputs were on the 5 arc-minute MapSPAM grid with GAUL 2024 admin-2 units. The hazard pipeline works at 0.05°.

## Decision

### 1. Basis: normal seasons only (ruled)

The yield benefit `p` in the production layer is the practice's effect in **normal seasons**, as decision 0004 already defines it: `A = B(1 + p)`, with `B` the control's normal-season yield.

### 2. What a normal season is (proposed: the existing definition, used by everyone)

A normal season is one that:

- reaches no drought or heat tier, that is, predicted loss under 10 % for each (decision 0014, accepted by Pete on 18 Dec 2026);
- is not flagged as excess rain (decision 0008, point 3);
- has a date-stable class (decision 0012, point 3);

on the hazard pipeline's climate data: CHIRPS v3 rainfall (Funk et al. 2015 describe the method) and station-corrected CHIRTS-ERA5 temperature, over the pipeline's season windows.

No other season labels are used to estimate `p`. In particular, Atlas day-count thresholds and waterlogging classes are not used.

### 3. The yield benefit table carries its basis (ruled; method proposal D7)

Pete ruled on 18 Dec 2026, on the question "Decision 0019 proposes that the yield-benefit table carries a 'basis' column, saying for each row whether the gain is pooled (all seasons) or normal-season. Add it?", "Add it (Recommended)". `yield_benefit` gets a `basis` column: `normal_season`, `pooled` (the source pools all seasons) or `not_stated` (the source does not say which seasons it covers). All seven current rows are `pooled`. A `normal_season` row feeds the production layer as the normal-season effect `p`. A `pooled` or `not_stated` row feeds it only as a labelled pooled layer, under Decision point 7. The column is added. Of the seven current rows, four cite evidence stated as all-season and are `pooled`; three cite evidence whose season basis is not stated (C1.1 rice, G1.1 cattle, C4.1 general) and are `not_stated`. None cites normal-season evidence, so none is `normal_season` today. Pete's answer on the three rows, on the question "How should those 3 be labelled?": "Add 'not stated' (Recommended)". `build.py` rejects a `normal_season` row that cites no normal-season evidence, a `pooled` row that cites no all-season evidence, and a `not_stated` row that cites evidence stated as all seasons.

### 4. No double counting (proposed; the F3 split, already in code)

Per cell and crop, per year on average:

- expected production benefit = `(A − B) × (1 − E[L])`, where `A − B = p × B_norm`;
- expected avoided loss = sum over tiers of `P × A × L × m`.

Three rules follow:

1. A normal-season gain is **not** credited in full every year. It is multiplied by `(1 − E[L])`. Crediting it in full and adding the avoided loss over-counts by `(A − B) × E[L]`.
2. Avoided loss is **never** added to a pooled effect. A pooled effect already contains whatever advantage the practice has in stress seasons.
3. Where two practices describe one bundle (C2.1 with C2.2, register row 8), the benefit is counted once.

### 5. Baseline (restates decision 0004)

`B_norm = B_mean ÷ (1 − E[L])`, MapSPAM 2020 rainfed yield rescaled once per cell and crop. Production layers store the effect and the baseline as separate bands, so the baseline can be changed without re-running the evidence step.

### 6. Join grid and admin units (ruled)

- Both benefits are delivered on the **MapSPAM 2020 grid: 5 arc-minutes, EPSG:4326**.
- The hazard pipeline keeps computing at 0.05° (hazard decision 0005). It aggregates its **results** up to 5 arc-minutes: tier probabilities and `E[L]` per cell, crop and season. Climate inputs are never averaged first. The aggregation is an **area-weighted mean** with overlap-area weights (ruled, 18 Dec 2026; see Decision point 8).
- Admin summaries use **GAUL 2024**, admin-0 to admin-2. A cell that straddles a boundary is **split by coverage** (ruled, 18 Dec 2026; see Decision point 9).
- TNC's 1 km eligibility rasters are reduced to the share of each 5 arc-minute cell that is eligible.
- Both benefits are computed on the same hectares: the avoided-loss layer takes the production layer's final area mask.

### 7. Practices with only pooled evidence: a pooled layer, labelled (ruled)

Today every row in `yield_benefit` is a pooled effect, with all seasons mixed, not a normal-season one. Until a normal-season estimate exists for a practice:

- the production layer shows the **pooled gain, clearly labelled as pooled** (a `not_stated` row is mapped the same way, labelled as not stated);
- **no avoided loss is added on top of it** (Decision point 4, rule 2): a pooled effect already contains whatever advantage the practice has in stress seasons.

Whether the `(1 − E[L])` factor of point 4 should also be applied to a pooled gain is not decided: see Open point 7. No rule is written for it here.

### 8. Moving hazard results onto the MapSPAM grid: area-weighted mean (ruled)

Question put to Pete on 18 Dec 2026: "How should hazard results (tier probabilities, expected loss) be moved onto the MapSPAM grid?" Pete: "Area-weighted mean (Recommended)". Each 5 arc-minute cell takes the mean of the 0.05° results that overlap it, weighted by overlap area. The hazard pipeline session records the detail in its own exposure decision.

### 9. Cells that straddle an admin boundary: split by coverage (ruled)

Question put to Pete on 18 Dec 2026: "A grid cell that straddles a boundary (GAUL 2024) has to be assigned somehow. Which rule?" Pete: "Split by coverage (Recommended)". A straddling cell is shared between the admin units it overlaps, in proportion to coverage, not given whole to one unit.

## What this means for the cover-crop numbers

- Neither interim figure is the version 1 value. The larger one is pooled. The smaller one is a normal-season estimate, but on labels the project does not use, and on a small share of the seasons.
- The effect has to be re-fitted with the pipeline's classes. Stream A3 has already classed the ERA site-seasons in sub-Saharan Africa (decision 0012), so this is a join, not a new climate run.
- The size of the change cannot be predicted from the two existing numbers. Under the pipeline's definition, waterlogging does not make a season abnormal, so many more seasons should count as normal than passed the strict run.
- If the re-fitted effect came out near the strict run's, the region-wide production total would roughly halve before the `(1 − E[L])` factor, and fall further after it. This is an illustration only, ignoring the yield cap.
- A note on reading the gap. If `m` is zero, a pooled effect equals the normal-season effect. The geospatial team's interim test found no detectable change in the effect under hazard, yet the strict run roughly halves the effect. So the gap probably reflects which seasons were kept, not buffering. Pending expert review.

## Why

1. **Consistency.** `p`, `m` and `L` are all defined against a season without stress (decision 0004). The loss functions measure loss against unstressed yield (Lobell et al. 2011 for heat; Doorenbos and Kassam 1979 for drought).
2. **Pooled effects hide the adaptation signal.** In maize conservation agriculture, relative yield performance improves as drought and heat stress increase (Steward et al. 2018, a meta-regression for the tropics and sub-tropics). A pooled effect for such a practice mixes its normal-season effect with its stress-season advantage, in proportions set by the weather of the trial years.
3. **One classifier.** Three sets of labels for the same trial seasons give three answers. The pipeline's classes are the ones the hazard frequencies use, so `p`, `m` and `P` describe the same seasons.
4. **Grid.** The baseline `B` is MapSPAM, published at 5 arc-minutes (Yu et al. 2020 for the method; IFPRI 2024 for the 2020 release). Hazard frequencies computed at 0.05° and then aggregated keep the detail where it matters (counting hot days on averaged temperature is not the same as averaging counts; hazard decision 0005).

## Consequences

| Who | What changes |
|---|---|
| Stream C | Add `basis` to `yield_benefit`, the dictionary, definitions and the build check; mark current rows `pooled` or `not_stated` (done with this ruling). No C2.1 row yet |
| Geospatial team | Re-fit effects on the pipeline's season classes; carry `basis` in every layer; label any pooled or not-stated layer as such and add no avoided loss to it; store effect and baseline separately; drop the separate hazard labelling |
| Stream A3 | Hand over the ERA site-season classes (internal) |
| Hazard pipeline | Deliver tier probabilities and `E[L]` aggregated to 5 arc-minutes; build the admin stage on GAUL 2024 |
| Adaptation module | Take the production layer's area mask; apply the `(1 − E[L])` factor in the join |

## Open

1. **Practices with only pooled evidence** (today: every row in `yield_benefit`). Ruled by Pete on 18 Dec 2026: a pooled layer, labelled, with no avoided loss added; see Decision point 7. One part is left open: whether `(1 − E[L])` applies to a pooled gain (Open point 7).
2. **How 0.05° results are aggregated to 5 arc-minutes. Ruled on 18 Dec 2026:** area-weighted mean (Decision point 8). The grids do not nest (one coarse cell spans 1.67 fine cells), which is why overlap areas are the weights.
3. **Hazard decision 0005 mentioned a "0.05° MapSPAM 2020 grid". Resolved on 18 Dec 2026.** MapSPAM 2020 is on a 5 arc-minute grid. The hazard pipeline confirmed this and corrected its decision 0005 (cc4a-hazards, commit `fc84e56`). No action left here.
4. **Admin assignment. Ruled on 18 Dec 2026:** split by coverage (Decision point 9).
5. **Decision 0014 accepted on 18 Dec 2026** (Pete: "Accept and update table (Recommended)"). The 10 % floor that defines "normal" is now fixed with its bands; if the bands are changed later, the floor moves with them. Stream B makes the change to the 0014 record and its table; this record only follows it.
6. **Cells where the gain exceeds attainable yield.** Pete ruled on 18 Dec 2026: central run uncapped, cells flagged, a cap only as a sensitivity run ("Uncapped, flag, test cap (Recommended)"), and on 19 Dec 2026 that the flag is the 95th percentile of rainfed MapSPAM yield per crop and zone for every crop, with Gerber attainable yield only as the sensitivity cap for its ten crops ("Zone 95th for all crops (Recommended)"). GAEZ v4 (CC BY-NC-SA) is not used. Sources, test results and open points are in draft decision 0021, Pending expert review.
7. **Does `(1 − E[L])` apply to a pooled gain?** The factor of point 4 is written for a normal-season gain. A pooled effect mixes normal and stress seasons, so applying the factor to it may or may not be right. Put to Pete on 18 Dec 2026; he asked for more research, with the adaptation streams. Not ruled; the adaptation streams are researching it. Pending expert review.

## References

- Doorenbos J, Kassam AH (1979). Yield response to water. FAO Irrigation and Drainage Paper 33. FAO, Rome. (No DOI. Not re-read here; cited as in decision 0004.)
- Funk C, Peterson P, Landsfeld M, Pedreros D, Verdin J, Shukla S, Husak G, Rowland J, Harrison L, Hoell A, Michaelsen J (2015). The climate hazards infrared precipitation with stations: a new environmental record for monitoring extremes. *Scientific Data* 2: 150066. <https://doi.org/10.1038/sdata.2015.66>
- IFPRI (2024). Global Spatially-Disaggregated Crop Production Statistics Data for 2020 Version 2.0. Harvard Dataverse. <https://doi.org/10.7910/DVN/SWPENT> (DataCite DOI; checked for decision 0004 on 25 Nov 2026, not re-checked here.)
- Lobell DB, Bänziger M, Magorokosho C, Vivek B (2011). Nonlinear heat effects on African maize as evidenced by historical yield trials. *Nature Climate Change* 1: 42–45. <https://doi.org/10.1038/nclimate1043>
- Steward PR, Dougill AJ, Thierfelder C, Pittelkow CM, Stringer LC, Kudzala M, Shackelford GE (2018). The adaptive capacity of maize-based conservation agriculture systems to climate stress in tropical and subtropical environments: a meta-regression of yields. *Agriculture, Ecosystems & Environment* 251: 194–202. <https://doi.org/10.1016/j.agee.2017.09.019>
- Yu Q, You L, Wood-Sichra U, Ru Y, Joglekar AKB, Fritz S, Xiong W, Lu M, Wu W, Yang P (2020). A cultivated planet in 2010 – Part 2: the global gridded agricultural-production maps. *Earth System Science Data* 12: 3545–3572. <https://doi.org/10.5194/essd-12-3545-2020>

**How the references were checked (18 Dec 2026).** The DOIs of Funk et al., Lobell et al., Steward et al. and Yu et al. resolve on Crossref with the authors, year, journal and pages above. Abstracts read: Funk et al. and Yu et al. (Crossref), Steward et al. (OpenAlex). Lobell et al. has no abstract on Crossref; it is cited only for what decision 0004 already records from the paper. No full text was read for this record. Two papers that would support point 2 further, Corbeels et al. 2020 and Pittelkow et al. 2015, were left out because no abstract could be read.

Internal sources: the 18 Dec team integration review (`J-2026-12-18-team-integration-review.md`); the geospatial team's interim cover-crop progress report of early December 2026 (not released, so not quoted); evidence decisions 0004, 0008, 0012, 0014; hazard decision 0005; `cc4adapt/code/common/adaptation_split.R`.
