# 0012 Buffering estimates from all ERA paired comparisons in sub-Saharan Africa

**Status:** Draft, 3 Dec 2026. Pending expert review. Written by stream A3, which took over point 12 of decision 0008 from A1. Season dates and date stability follow decision 0011, approved by the orchestrator on 3 Dec 2026. This record covers what happens after the tiers: which seasons enter `m`, the pooled model, double counting, the coverage table and the search-log rows. Code: `analysis/d12_coverage/e01`–`e06` (run order in its README). Outputs are internal, in OneDrive `Technical Development/Adaptation & Production Benefits/d12_era_all/`, until Pete has seen them.

## Decision

All points are Pending expert review.

1. **Data and practices.**
   - ERA release 2026.1 (CC BY 4.0), pinned by md5 (0011, point 1).
   - Practice codes as in A1's crosswalk (`config_era_all.py`, `PRACTICE_CODES`), with one correction: C1.2 has no ERA code. `b15` does not exist in ERA's master codes. SRI appears only as treatment text under `b37` (deficit irrigation) in one SSA study, AG0108 (Tanzania, 2 irrigated seasons), and rice gets no heat tier (cc4a-hazards 0007).
   - Bundles are kept and their share is reported.

2. **No double counting.** ERA comparisons already in D12 (the ERA LTE package, matched on study code and site) are left out. This affects 12 C2.1 rows. Sadoré is not an ERA study.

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

To be filled after the full run on 3 Dec 2026.

## References

Crossref-checked on 3 Dec 2026 (Adams 1997 and Cameron & Miller 2015 rechecked; A1 first checked them for 0008).

- Adams DC, Gurevitch J, Rosenberg MS (1997). Resampling tests for meta-analysis of ecological data. *Ecology* 78(4): 1277-1283. <https://doi.org/10.1890/0012-9658(1997)078[1277:RTFMAO]2.0.CO;2>
- Cameron AC, Miller DL (2015). A practitioner's guide to cluster-robust inference. *Journal of Human Resources* 50(2): 317-372. <https://doi.org/10.3368/jhr.50.2.317>
- Hedges LV, Gurevitch J, Curtis PS (1999). The meta-analysis of response ratios in experimental ecology. *Ecology* 80(4): 1150-1156. <https://doi.org/10.1890/0012-9658(1999)080[1150:TMAORR]2.0.CO;2>
- Steward PR, Dougill AJ, Thierfelder C, Pittelkow CM, Stringer LC, Kudzala M, Shackelford GE (2018). The adaptive capacity of maize-based conservation agriculture systems to climate stress in tropical and subtropical environments: a meta-regression of yields. *Agriculture, Ecosystems & Environment* 251: 194-202. <https://doi.org/10.1016/j.agee.2017.09.019>
