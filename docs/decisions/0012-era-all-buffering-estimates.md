# 0012 Buffering estimates from all ERA paired comparisons in sub-Saharan Africa

**Status:** Draft, 3 Dec 2026. Pending expert review. Written by stream A3, which took over point 12 of decision 0008 from A1. Season dates and date stability follow decision 0011, approved by the orchestrator on 3 Dec 2026. This record covers what happens after the tiers: which seasons enter `m`, the pooled model, double counting, the coverage table and the search-log rows. Code: `analysis/d12_coverage/e01`–`e06` (run order in its README). Outputs are internal, in OneDrive `Technical Development/Adaptation & Production Benefits/d12_era_all/`, until Pete has seen them.

## Decision

All points are Pending expert review.

1. **Data and practices.**
   - ERA release 2026.1 (CC BY 4.0), pinned by md5 (0011, point 1).
   - Practice codes as in A1's crosswalk (`config_era_all.py`, `PRACTICE_CODES`), with one correction: C1.2 has no ERA code. `b15` does not exist in ERA's master codes. SRI appears only as treatment text under `b37` (deficit irrigation) in one SSA study, AG0108 (Tanzania, 2 irrigated seasons), and rice gets no heat tier (cc4a-hazards 0007).
   - Bundles are kept and their share is reported.

2. **No double counting.** ERA comparisons already in D12 (the ERA LTE package, matched on study code and site) are left out. This affects 12 C2.1 rows. Sadoré is not an ERA study.

   **Amended 18 Dec 2026 (decision 0020, Pete: "Apply as proposed (Recommended)").** C2.1 is living cover only. The crosswalk moves ERA mulch codes `b27`, `b27.1`, `b27.2`, `b27.3` from C2.1 to C2.2; C2.1 keeps `b11*` and `b12*` (C2.1a `b11.1`, `b12.1`; C2.1b `b11.2`, `b11.3`, `b12.2`, `b12.3`; `config_era_all.C21_SUB_PRACTICE`, not yet used to split estimates). The C2.1 and C2.2 numbers under Results predate this. A3 reran on 18 Dec 2026; the rerun is recorded under "Rerun on the decision 0020 crosswalk" below and supersedes the 3 Dec numbers for every practice. Green manure bundled with mulch or tillage counts under C2.2 only (Pete, 18 Dec 2026, "C2.2 only, flagged (Recommended)"; decision 0020 point 5).

3. **Which seasons count.** Only date-stable seasons (0011, point 9) carry a hazard class in the main run. Stress classes are drought, heat and hot_dry (decision 0009), at the moderate, severe and extreme tiers. A normal season has stable "none" for drought and heat and no excess rain. The heat ±1 SE offset check from D12 is kept, and cells whose membership moves are flagged (`cell_stability.csv`).

4. **Within-trial `m` (measured).**
   - For ERA comparison groups (study × site × crop × practice × treatment and control description) with at least 3 seasons, the D12 estimator runs unchanged (`s04_estimate`). It needs at least 2 normal seasons and at least 1 stressed season, and an `m` is reported only when the control loses at least 10 %.
   - The cell median uses trials with a control loss of at least 20 %, as in D12.

5. **Pooled.**
   - Every other usable comparison-season (single-season groups; the multi-season groups enter in the `all` sensitivity) goes into a meta-regression of lnRR = ln(treatment / control yield) on tier dummies, with normal seasons as the reference, per practice × crop × hazard.
   - The model is a linear mixed model with a random intercept per ERA study, fitted by REML (`e04_era_pooled.reml_ri`), after Steward et al. (2018). Residual variance is σ²/w, with replicate weights w = Rep/2 (Adams et al. 1997). Intervals use t(G − 1), where G is the number of studies.
     - A1 had planned weighted least squares with study-clustered errors (Cameron & Miller 2015). The random intercept is what the orchestrator's brief asks for. A1's within-study (study fixed effects) specification is kept as a robustness row.
   - **Converting to `m`:** δ = lnRR(stress) − lnRR(normal). At the control loss L_C, L_T = 1 − (1 − L_C)·e^δ and `m` = 1 − L_T / L_C. L_C is Stream B's predicted loss for those seasons (`s04_estimate.predicted_loss`).
   - A tier counts as **pooled** only with at least 3 studies holding a stable season in that tier and at least 3 holding a stable normal season.

6. **Sensitivities**, each in its own folder:
   - `sens_central`: every season at its central window, with no date filter.
   - `sens_reported_range`: date stability over the full reported planting range, with no onset narrowing.
   - `sens_no94`: the main run without seasons that use issue #94 recovered dates.

7. **Coverage table** (practice × commodity × hazard):
   - **Status:** measured, pooled, seasons_only or none.
   - **Counts:** ERA rows, comparisons and studies screened, usable and used; stress seasons at the central window and how many of them are date-stable; trial `m` medians; pooled δ and implied `m`.

8. **Search-log rows** (decision 0010 schema, source `era`). One row per applicable practice × commodity group × hazard (drought, heat), with hot_dry counted under both.
   - `n_found` = `n_screened` = ERA comparisons screened.
   - `n_included` = studies entering a measured or pooled estimate.
   - **Outcome:** evidence if measured; partial if only pooled (a stress contrast between sites) or if stress seasons are classified but cannot be estimated; searched_no_evidence otherwise.
   - These outcomes are provisional until rows enter the evidence register, which the orchestrator decides.
   - ERA crops with no CC4A commodity row (for example coffee, cocoa, sugar cane, cotton, teff) are grouped for the log only (`e06_era_search_log.EXTRA_GROUP`). They are screened but not used, because they have no Stream B thresholds.
   - Practices with nothing to screen get a row with the reason: C4.1 has no ERA code; C1.2 as in point 1; G1.1, G1.2 and G2.1 are livestock records without field season dates, or pen trials.

## Results

Full run on 3 Dec 2026. All numbers are Pending expert review. Outputs are in `d12_era_all/` (main run) and its `sens_*` subfolders.

**Climate.** All 255 points were fetched with no failures (CHIRPS v3, CHIRTS-ERA5), plus 243 cells for 2015–2024. Every point has a 0010 Tmax offset by regression-kriging: median +0.45 °C (range −1.36 to +3.77), SE 0.20–0.52 °C.

**Seasons (1,018 site-seasons; 335 with reported harvest, 683 imputed).**
- 736 (72 %) are date-stable over the 9 windows, and 327 were narrowed by onset. Without narrowing (full reported range), 649 are stable.
- Drought tier stable: 833. Heat tier stable: 892.
- Hazard class at the central window (stable count in brackets):

  | Class | Central | Stable |
  |---|---|---|
  | normal | 296 | 235 |
  | heat | 436 | 325 |
  | hot_dry | 123 | 73 |
  | drought | 93 | 56 |
  | excess | 68 | 46 |

- The heat tier moves under the ±1 SE offset in 188 seasons (119 of them date-stable). Those cells are flagged in `cell_stability.csv`.
- 33 site-seasons use issue #94 dates, 2 use est_pday planting and 11 use the default cycle length.

**Within-trial `m` (main run).** 17 trial × tier rows are estimable, from 7 practice × trial combinations at 6 ERA sites (6 studies). All are maize, and all are heat or hot_dry:
- C2.2 (conservation agriculture) heat: 4 trials, cell median `m` 0.37. Trials range 0.21–0.54 (Zimuto, Balaka, Lemu, Manwende).
- C2.2 hot_dry: 2 trials, median 0.48. Zimuto gives 0.48 for "any" but −0.31 for "extreme". Chikato gives 5.07, because its treatment yielded more in the stress season than in normal seasons.
- C3.2 heat: 1 trial (IITA Mbalmayo), 0.38.
- C2.1 heat: 1 trial (Balaka), −1.67. It has no cell median because its control loss is under 20 %.
- No drought `m` is estimable in the main run. The drought-stressed groups lack 2 date-stable normal seasons.
- `m` > 1 and `m` < 0 are reported as computed (D12 estimator). Pending expert review.

**Attribution caveat (heat).** In heat-moderate seasons the controls lost 13–42 % against their own normal seasons. Stream B predicts 1–5 % for those seasons, so most of the observed loss is probably not heat. Because the predicted moderate-heat loss is below 10 %, no pooled `m` is implied for heat-moderate tiers (`m_implied` empty).

**Pooled (main run, single-season comparisons, study random effect).** 16 practice × crop × hazard × tier rows meet the minimum of ≥3 stress and ≥3 normal studies. Most δ intervals include 0. Two lie wholly below 0, meaning the practice did relatively worse under stress:
- C2.2 maize hot_dry: δ −0.56 [−1.04, −0.09], 6 vs 20 studies, implied `m` −0.46.
- C3.2 maize drought: δ −0.88 [−1.75, −0.01], 3 vs 4 studies, implied `m` −0.41.
- Other rows:
  - C2.1 maize drought: δ −0.00 [−0.18, 0.18], 5 vs 28 studies.
  - C2.2 maize heat: δ −0.09 [−0.27, 0.10], 16 vs 20 studies.
  - C3.2 maize heat: δ 0.32 [−0.30, 0.94].
- The `all` scope (multi-season groups added) gives the same signs. C3.2 maize drought stays below 0 (δ −0.61 [−1.01, −0.22], 7 vs 12 studies). C2.2 maize hot_dry moves to −0.06 [−0.25, 0.14].
- Within-study rows (A1's specification) all include 0.

**Coverage (main run, 183 practice × commodity × hazard rows).**

| Hazard | measured | pooled | seasons_only | none |
|---|---|---|---|---|
| drought | 0 | 3 | 8 | 172 |
| heat | 3 | 0 | 24 | 156 |
| hot_dry | 1 | 1 | 11 | 170 |

- Measured: C2.1, C2.2 and C3.2 maize heat; C2.2 maize hot_dry.
- Pooled: C2.1, C3.2 maize drought; C2.2 rice drought; C2.1 maize hot_dry.
- Rice: Stream B predicts total loss in drought-tier seasons (L_C = 1.0), so rice-drought `m` is 0 by construction. This goes to Stream B.

**Sensitivities.**
- `sens_no94`: same estimable set and medians as the main run. Pooled δ changes by 0.01 or less.
- `sens_reported_range`: same within-trial set. Pooled C2.2 maize hot_dry −0.62 [−1.14, −0.09]. C2.1 hot_dry and C2.2 rice drought drop below the study minimum.
- `sens_central` (no date filter): 37 estimable trial × tier rows from 14 sites. It adds drought: C2.1 maize (Embu, `m` 2.09), C2.1 sorghum (Kachwekano, 0.17) and C3.3 maize (Mafiga, 0.12). It also adds C2.2 heat trials (7, median 0.40) and hot_dry trials (5, median 0.07). These come only from seasons that are not date-stable, so they stay out of the main estimate.

**Search log.** `search_log_era.csv` has 126 rows (63 cells × 2 hazards):
- drought: 1 evidence, 11 partial, 51 searched_no_evidence.
- heat: 3 evidence, 8 partial, 52 searched_no_evidence.
- C2.2 cereal drought is "evidence" only through hot_dry, which counts under both hazards (decision 0010).
- Livestock products with no CC4A group (poultry, pig, fish and others) are screened but sit in no cell.

**Gaps for Stream B.** No drought threshold for cowpea or potato. No heat threshold for taro, banana or sesame. Rice drought L_C = 1.0 and the moderate-heat predictions (above) need a look.

### Rerun on the decision 0020 crosswalk (18 Dec 2026)

Pending expert review. This rerun is steps e01, e03 and e04 (single and all; main, `sens_central`, `sens_reported_range` and `sens_no94`), e05 (main) and e06 (rerun on 19 Dec 2026). Nothing was fetched: e02 and e03a were not rerun. The 3 Dec outputs are kept in `d12_era_all/_before_0020_2026-12-18/`.

**What changed in the inputs.** Two things changed, not one.

1. **The 0020 crosswalk.**
   - Mulch codes `b27*` moved from C2.1 to C2.2.
   - Green manure in a bundle with mulch or tillage counts under C2.2 only. About 104 rows, 54 groups and 10 studies are affected (A1's count). Their `practice_note` says so.
2. **The thresholds pin.** Step 3 reads `data/crop_thresholds_inputs.csv` at cc4a-evidence `main`. That was `0344cc4` on 3 Dec and `a4936bd` on 18 Dec. In between, the sorghum heat tiers (32.5 / 34.75 / 37 °C) and the pearl millet heat tiers (36 / 39.5 / 43 °C, decision 0009, section 5) were released on 9 Dec. This moved 75 heat tiers, all sorghum (44) or pearl millet (31). 69 went to a lower tier (36 moderate to none), 5 became unclassified and 1 went from unclassified to none.
   - Normal seasons: 235 to 267 (date-stable).
   - Date-stable seasons: 736 to 732.
   - Maize and every other crop are unchanged.

**What did not change.** These tiers are still the 0009 cut-offs: drought by rain ratio, heat by day counts. They are not the 0014 loss bands. Re-tiering ERA on 0014 is a separate step and has not been done.

**Comparisons (group × season rows / groups / studies).**
- C2.1: 2,233 / 1,084 / 128 before, 747 / 387 / 41 after.
- C2.2: 2,485 / 1,266 / 117 before, 3,971 / 1,963 / 186 after.

**Within-trial `m`, main run: unchanged.** There are still 17 rows from 7 practice × trial combinations. Balaka C2.1 heat (−1.67) stays in C2.1, because its contrast is green manure.

**`sens_central`.**
- Embu maize drought (`m` 2.09) and Kachwekano sorghum drought (0.17) move from C2.1 to C2.2.
- Bulindi C2.1 heat (−1.13) is gone.
- Bulindi C2.2 heat goes from 0.09 to −0.04.
- 35 estimable rows, down from 37.

**Pooled, main run, single-season, maize.** 22 rows meet the study minimum, up from 16.

| Practice × hazard (any tier) | 3 Dec: δ [95 % CI], studies stress vs normal | 18 Dec: δ [95 % CI], studies stress vs normal |
|---|---|---|
| C2.1 drought | −0.00 [−0.18, 0.18], 5 vs 28 | no cell (no stress study) |
| C2.1 hot_dry | −0.07 [−0.65, 0.51], 3 vs 28 | no cell |
| C2.1 heat | 0.05 [−0.10, 0.21], 15 vs 28 | 0.13 [−0.17, 0.43], 5 vs 15 |
| C2.2 drought | −0.16 [−0.78, 0.45], 2 vs 20, not pooled | −0.05 [−0.31, 0.20], 6 vs 33 |
| C2.2 heat | −0.09 [−0.27, 0.10], 16 vs 20 | −0.07 [−0.21, 0.07], 24 vs 33 |
| C2.2 hot_dry | −0.56 [−1.04, −0.09], 6 vs 20 | −0.43 [−0.79, −0.07], 8 vs 33 |

- C2.2 maize hot_dry is still the only maize row whose interval lies wholly below 0. Its implied `m` is −0.27.
- In the `all` scope, C2.2 maize drought moves from −0.21 to −0.06, and the C2.1 maize drought cell is gone.

**Coverage (main run).** There are 168 practice × commodity × hazard rows, down from 183. The cause is `data/applicability.csv` at main: C2.1 is not applicable to fruit and perennial tree crops (0020).

| Hazard | measured | pooled | seasons_only | none |
|---|---|---|---|---|
| drought | 0 | 3 | 9 | 156 |
| heat | 3 | 2 | 18 | 145 |
| hot_dry | 1 | 1 | 9 | 157 |

- Measured: C2.1, C2.2 and C3.2 maize heat; C2.2 maize hot_dry. These are as before.
- Pooled:
  - C2.2 maize drought;
  - C2.2 rice drought;
  - C3.2 maize drought;
  - C2.2 pearl millet heat;
  - C2.2 sorghum heat;
  - C2.2 sorghum hot_dry.
- C2.1 maize drought and C2.1 maize hot_dry are no longer pooled.

**Search log (e06, rerun 19 Dec 2026).** `search_log_era.csv` has 124 rows (62 cells × 2 hazards), down from 126; the C2.1 applicability change removed one cell.
- drought: 1 evidence, 9 partial, 52 searched_no_evidence (was 1 / 11 / 51).
- heat: 3 evidence, 7 partial, 52 searched_no_evidence (was 3 / 8 / 52).

**Not yet done at that point.** The C2.1 split and the green-manure column were added on 19 Dec 2026, and the estimates moved to the 0014 classes on 20 Dec 2026; see the next sections.

### C2.1 split and green-manure flag (19 Dec 2026)

Pending expert review. Pete, 18 Dec 2026: "Split and re-estimate (Recommended)" and "Add with the split (Recommended)". The sub-practice names follow the register (A1, 19 Dec 2026). Steps e01, e03 and e04 (single and all; main, `sens_central`, `sens_reported_range`, `sens_no94`), e05 and e06 were rerun. Nothing was fetched. The 18 Dec outputs are kept in `d12_era_all/_before_c21split_2026-12-19/`.

**What was added.**
- `sub_practice` (e01): C2.1a for off-season rotation (`b11.1`, `b12.1`); C2.1b for in-season relay or undersown cover (`b11.2`, `b11.3`, `b12.2`, `b12.3`); "both" when a C2.1 row has codes from each; "unclear" for a C2.1 code outside the register map. It is blank on non-C2.1 rows.
- `gm_bundle` (e01): a C2.2 row that also carries a C2.1 code (green manure counted under C2.2, decision 0020). The `practice_note` text is now derived from this flag. It flags the same 148 comparison rows as the old note rule.
- In e03 and e04, C2.1 rows with sub-practice C2.1a or C2.1b are copied once more under that id. The C2.1 rows themselves stay, so C2.1 totals are unchanged.
- e04 adds `gm_bundle_share`: the share of rows in the cell flagged `gm_bundle`, with the same denominator as `bundle_share`.

**Rows by sub-practice.** C2.1a: 350 comparison rows, 251 groups, 26 studies. C2.1b: 397 rows, 136 groups, 17 studies. No row is "both" or "unclear".

**Nothing else moved.** All 116 earlier pooled rows (single), the trial estimates, the coverage table (504 rows) and the search log (124 rows) are identical to 18 Dec. e05 and e06 select on exact practice ids, so C2.1a and C2.1b do not enter coverage or the search log.

**Within-trial `m`.** The one C2.1 trial estimate (Balaka maize heat, `m` −1.67, main and `sens_central`) is C2.1b.

**Pooled, main run, maize heat (any tier).** Only maize heat meets the study minimum for either sub-practice.

| Cell | single: δ [95 % CI], studies stress vs normal | all: δ [95 % CI], studies stress vs normal |
|---|---|---|
| C2.1 (both) | 0.13 [−0.17, 0.43], 5 vs 15 | 0.07 [−0.11, 0.24], 9 vs 19 |
| C2.1a | 0.19 [−0.36, 0.74], 3 vs 9 | 0.14 [−0.13, 0.41], 5 vs 11 |
| C2.1b | 0.10 [−0.38, 0.58], 2 vs 6, not pooled | 0.02 [−0.23, 0.26], 4 vs 9 |

- No interval excludes 0. The split does not show a difference between the two sub-practices.
- Sorghum and pearl millet cells exist for C2.1a and C2.1b but have one or two studies each and are not pooled.

**Green-manure share of the pooled C2.2 cells (any tier, single / all).**
- Maize drought 0.08 / 0.08.
- Maize heat 0.06 / 0.05.
- Maize hot_dry 0.09 / 0.07.
- Rice, sorghum and pearl millet cells: 0.

### On the 0014 classes (20 Dec 2026)

Pending expert review. Pete, 19 Dec 2026, relayed by the orchestrator: **"Move to 0014 classes (Recommended)"**. The option read: one class system across the project, matching how decision 0019 defines a normal season, with the 0014 predicted loss as the control loss; published estimates change, and A3 records the before and after here.

**What changed in the method.** Two things, and nothing else.
1. **Season class and tier.** Each season now takes its decision 0014 loss tier from decision 0022 (`e03_0014_era_classify.py`): drought, heat, hot_dry, excess or normal by the crop's own predicted loss, instead of the 0009 rain-ratio and day-count cut-offs. Date stability is the same rule as before (decision 0011): a season that is not stable in all 9 windows is unclassified. The 0009 tiers are kept in `d12_era_all/0009/` for comparison only.
2. **L_C for the implied `m`.** L_C is the mean 0014 predicted loss of the cell's stress seasons at their central window: Ld for drought, Lh for heat, L for hot_dry, as in D12's 0014 estimator (`s04_estimate_0014.lpred`). Before, it was a generic ky 1.25 and k 0.01 applied to the 0009 rain ratio and degree days. The control-arm check now uses each season's Ld.

**Not changed:** the comparisons, the pairing and lnRR, the D12 within-trial estimator, the REML pooling, the 3-study minimum, the C2.1a/b split and the `gm_bundle` flag. δ and its interval do not depend on L_C. All four runs were redone: main, `sens_central`, `sens_no94`, and `sens_reported_range`, which now uses a 0014 run with no onset narrowing (`0014/season_classes_0014_reported_range.csv`; 604 date-stable seasons). Nothing was fetched. The 19 Dec outputs are kept in `d12_era_all/_before_0014_2026-12-20/`. The rerun gives the same δ, intervals, pooled flags, trial `m`, coverage and search log as the 19 Dec proposal; only `m_implied` moves slightly, because the proposal used L for every hazard (for example, C2.2 maize drought L_C 0.460 becomes 0.455).

**Heat not assessed.** Ten crops have no heat loss function (banana, cassava, common bean, cowpea, potato, sesame, soybean, sweet potato, taro, yam). Their 177 seasons are classed on drought only and carry `heat_assessed` = "no" (Pete, 19 Dec 2026: "Drought only, marked"). For these crops a "normal" season is not shown to be heat-free, and no heat cell can be estimated. Cowpea and potato also have no rain requirement, so most of their seasons are unclassified.

**Seasons entering the estimates (C and G practices, multi-season paired rows).** Normal / heat / drought / hot_dry / excess / unclassified: 616 / 906 / 118 / 335 / 113 / 879 before, 1,139 / 543 / 128 / 345 / 17 / 795 after. Studies with a normal season: single scope 84 to 130, all scope 119 to 175. The normal baseline grows and heat shrinks: most 0009 heat seasons predict less than 10 % loss under the crops' heat functions.

**Within-trial `m`, main run.** Still 19 rows; which trials enter changes.
- New, C2.2 maize drought: Zimuto 0.37, Chikato 5.07 (L_C 0.12, below the 0.20 pooling floor), Melkassa 0.16. Zimuto and Chikato were hot_dry under 0009.
- C2.2 maize heat: Zimuto 0.30 becomes 0.08; Pumbuto (0.87) and Malula (−0.06) enter; Lemu (0.21) and Manwende (0.54) leave; Balaka is unchanged at 0.52.
- C2.2 maize hot_dry: no trial left (it had Zimuto and Chikato).
- C3.2 maize heat: Mbalmayo (0.38) leaves.
- C2.1 and C2.1b maize heat: Balaka is unchanged at −1.67.

**Published values that change (pooled δ, any tier, main run).** δ [95 % CI], studies stress vs normal, before → after.

| Cell | single scope | all scope |
|---|---|---|
| C2.2 maize hot_dry | −0.43 [−0.79, −0.07], 8 vs 33 → −0.02 [−0.39, 0.35], 7 vs 43 | −0.04 → −0.00 |
| C2.2 maize drought | −0.05 [−0.31, 0.20], 6 vs 33 → −0.13 [−0.35, 0.09], 7 vs 43 | −0.06 → −0.00 |
| C2.2 maize heat | −0.07 [−0.21, 0.07], 24 vs 33 → −0.06 [−0.26, 0.13], 15 vs 43 | −0.04 → −0.01 |
| C2.2 pearl millet heat | 0.15 [−0.53, 0.83], 3 vs 7 → −0.05 [−0.49, 0.38], 6 vs 11 | −0.25 [−0.70, 0.19] → −0.03 [−0.44, 0.39] |
| C2.2 sorghum hot_dry | −0.14 [−0.80, 0.53], 5 vs 6 → −0.36 [−0.87, 0.16], 4 vs 8 | −0.12 [−0.67, 0.43] → −0.34 [−0.75, 0.07] |
| C3.2 maize drought | −0.88 [−1.75, −0.01], 3 vs 4 → −0.88 [−1.49, −0.27], 3 vs 7 | −0.61 [−1.00, −0.22] → −0.66 [−1.02, −0.31] |
| C2.1 maize heat | 0.13 [−0.17, 0.43], 5 vs 15 → not pooled (2 stress studies) | 0.07 [−0.11, 0.24], 9 vs 19 → −0.02 [−0.23, 0.19], 6 vs 21 |
| C2.1a maize heat | 0.19 [−0.36, 0.74], 3 vs 9 → not pooled (2 stress studies) | 0.14 [−0.13, 0.41] → −0.10 [−0.37, 0.17] |
| C2.1b maize heat | not pooled | 0.02 [−0.23, 0.26] → not pooled |
| C2.2 rice drought | −0.09 [−0.82, 0.64], 4 vs 4 → not pooled (2 stress studies) | −0.06 [−0.63, 0.51] → not pooled |
| C2.2 sorghum heat | −0.01 [−0.45, 0.42], 4 vs 6 → no stress season, cell gone | −0.03 [−0.22, 0.16] → cell gone |
| C3.2 maize heat | 0.32 [−0.30, 0.94], 5 vs 4 → not pooled (1 stress study) | 0.19 [−0.14, 0.51], 11 vs 12 → 0.19 [−0.14, 0.52], 6 vs 13 |
| C3.2 maize hot_dry | not pooled | −0.32 [−0.82, 0.18] → −0.41 [−0.90, 0.09] |
| C2.2 sorghum drought | | −0.09, not pooled → 0.23 [−0.06, 0.52], 3 vs 12 |

In plain terms:
- **C2.2 maize hot_dry loses its interval.** It was the only maize cell whose interval lay below 0 (implied `m` −0.27). It is now −0.02 with an interval across 0 (implied `m` −0.01). The two trials that gave it a within-trial `m` now count as drought.
- **C3.2 maize drought is now the only cell whose interval excludes 0**, in both scopes (implied `m` −0.41, single scope).
- **Sign changes:** C2.1 maize heat (all scope, 0.07 to −0.02), C2.1a maize heat (all scope, 0.14 to −0.10), C2.2 pearl millet heat (single scope, 0.15 to −0.05), C2.2 sorghum drought (all scope, newly pooled at 0.23). None of these intervals excludes 0, before or after.
- **No longer pooled:** C2.1 and C2.1a maize heat (single scope), C2.1b maize heat (all scope), C2.2 rice drought, C3.2 maize heat (single scope); C2.2 sorghum heat has no stress season left. No cell gains an interval that excludes 0.
- Implied `m` on the 0014 L_C, single scope: C2.2 maize drought −0.15 (L_C 0.46), heat −0.11 (0.37), hot_dry −0.01 (0.79); C2.2 pearl millet heat −0.19 (0.22); C2.2 sorghum hot_dry −0.03 (0.90).

**`sens_reported_range` (no onset narrowing).** The same picture. C3.2 maize drought stays below 0 (single −0.82 [−1.44, −0.20]; all −0.62 [−1.03, −0.22]). C2.2 sorghum hot_dry in the all scope is −0.43 [−0.84, −0.03], 4 vs 9 studies, just below 0; it spans 0 in the main run, so it is not a main result.

**Coverage (e05, main run).** 33 of the 504 practice × commodity × hazard rows change status.

| Hazard | measured | pooled | seasons_only | none |
|---|---|---|---|---|
| drought | 1 | 1 | 12 | 154 |
| heat | 2 | 1 | 6 | 159 |
| hot_dry | 0 | 2 | 6 | 160 |

- C2.2 maize drought: pooled → measured. C2.2 maize hot_dry: measured → pooled. C3.2 maize heat: measured → seasons only. C2.2 rice drought: pooled → seasons only. C2.2 sorghum heat: pooled → none.
- 21 rows go from seasons only to none. 14 of them are heat or hot_dry cells of crops whose heat is now not assessed (cowpea, soybean, yam, potato, common bean). 7 go from none to seasons only.

**Search log (e06, the published rows).** The `SL-A3-ERA-2026.1` rows in `data/search_log.csv` were still the 3 Dec run; they are replaced by the 20 Dec run (124 rows, date 2026-12-20, query text citing decisions 0014 and 0022). The C2.1 fruit rows (2) are gone because C2.1 no longer applies to fruit (0020).
- Across both hazards: 4 evidence, 19 partial, 103 searched_no_evidence (3 Dec) → 3 / 13 / 108.
- Of that, the 0014 move alone: drought 1 / 9 / 52 → 1 / 8 / 53; heat 3 / 7 / 52 → 2 / 5 / 55. The rest is the 0020 crosswalk (see above).
- 10 cells change outcome against the 3 Dec rows. C3.2 cereal heat goes from evidence to partial (Mbalmayo leaves). C1.1 rice heat goes from searched_no_evidence to partial. Eight C2.1, C2.3 and C3.1 cells go from partial to searched_no_evidence.

No `hazard_mitigation`, `yield_benefit` or `evidence_register` row cites these estimates, so no other table changes.

### New heat rows for soybean, lentil and common bean (23 Dec 2026)

Pending expert review. This is the orchestrator's heat gap-fill dispatch of 23 Dec 2026. Stream B added heat loss rows at main `dbb3bfe` (decision 0013 amendment of 23 Dec 2026):
- soybean: `exp_dd`, base 30 °C, whole cycle;
- lentil: `exp_dd`, base 32 °C, 0.5–0.9 of the cycle;
- common bean: `piecewise` on the window mean of the daily mean temperature, base 23 °C, whole cycle.

`e03_0014_era_classify.py` now evaluates `piecewise` as `build.py` does: Lh = p (T − 23), clipped 0–1. For bean, T is the mean of (Tmin + Tmax) / 2 over the cycle, using the same 0010 and 0027 corrections. The 0014 re-class, s04, e04 to e06 were rerun. Nothing was fetched. The 20 Dec outputs are kept in `d12_era_all/_before_heatgap_2026-12-23/`.

**What changed**
- **Seasons.** Only soybean and common bean seasons move; ERA has no usable lentil season. 14 seasons change class or tier:
  - soybean: normal → heat 3, drought → hot_dry 2, normal → unclassified 5 (no longer date-stable);
  - common bean: normal → unclassified 4.
  - Date-stable seasons: 706 → 697. Seasons with `heat_assessed` = no: 177 → 111.
- **Estimates.** No other cell moves; all other pooled rows and trial m are identical.
  - **C2.2 soybean heat is new.**
    - Single scope (main): 1 study with a heat season vs 5 normal, so it is not pooled. δ −0.52 [−1.57, 0.54].
    - All scope: 3 vs 6 studies, pooled. δ −0.47 [−0.93, −0.01], implied m −1.18 (L_C 0.24).
    - Holds in `sens_central` and `sens_no94`. In `sens_reported_range` it drops to 2 studies and the interval spans 0.
  - C2.2 soybean hot_dry: 2 vs 6 studies, not pooled. The C2.2 soybean drought cell is gone, because its 2 drought seasons are now hot_dry.
  - Common bean: no heat-stress season, so no estimate in any C or G cell.
- **Not used as a value.** The rule for a main result is the single scope (see Results). C2.2 soybean heat meets the minimum only in the `all` sensitivity, and there it rests on 3 studies at one site group (IITA Ibadan, two trials). No `hazard_mitigation` row is added.
- **Coverage.** 3 of 504 rows change status: C2.2 soybean drought, seasons only → none; heat and hot_dry, none → seasons only.
- **Search log.** Outcomes are unchanged (heat 2 / 5 / 55). The notes of two rows change: C2.2 legume heat now has 45 stress seasons at the central window, 32 date-stable; C2.3 legume heat has 10, none date-stable. All 124 `SL-A3-ERA-2026.1` rows carry the run date 2026-12-23.

## References

Crossref-checked on 3 Dec 2026 (Adams 1997 and Cameron & Miller 2015 rechecked; A1 first checked them for 0008).

- Adams DC, Gurevitch J, Rosenberg MS (1997). Resampling tests for meta-analysis of ecological data. *Ecology* 78(4): 1277-1283. <https://doi.org/10.1890/0012-9658(1997)078[1277:RTFMAO]2.0.CO;2>
- Cameron AC, Miller DL (2015). A practitioner's guide to cluster-robust inference. *Journal of Human Resources* 50(2): 317-372. <https://doi.org/10.3368/jhr.50.2.317>
- Hedges LV, Gurevitch J, Curtis PS (1999). The meta-analysis of response ratios in experimental ecology. *Ecology* 80(4): 1150-1156. <https://doi.org/10.1890/0012-9658(1999)080[1150:TMAORR]2.0.CO;2>
- Steward PR, Dougill AJ, Thierfelder C, Pittelkow CM, Stringer LC, Kudzala M, Shackelford GE (2018). The adaptive capacity of maize-based conservation agriculture systems to climate stress in tropical and subtropical environments: a meta-regression of yields. *Agriculture, Ecosystems & Environment* 251: 194-202. <https://doi.org/10.1016/j.agee.2017.09.019>
