# 0008 Classifying trial seasons and measuring buffering for the D12 coverage analysis

**Status:** Draft, 30 Nov 2026. Pending expert review. Stream A1 (LTE evidence) wrote this for the orchestrator after Pete gave the go: "LTE session runs D12" (30 Nov 2026). The orchestrator approved the plan and answered its six questions the same day.

The code is in `analysis/d12_coverage/`. It holds no data. The ERA LTE seasons are internal, and their reuse waits for Michel Rwema's agreement, so every output stays in the project's OneDrive (`Technical Development/Adaptation & Production Benefits/LTE evidence/d12/`) and nothing derived from them enters `data/`.

## Context

Method proposal D12 makes the ERA long-term experiments the first test of the buffering estimator. Their paired seasons come from a separate review thread: 23 LTEs, 99 treatment–control comparisons, 500 paired seasons. Each season comes with the trial's own season window and arm yields.

To use them, each season needs a hazard class and tier on Stream B's definitions, not on the review's own rainfall bands. Then `m` can be estimated wherever a trial has both normal and stress seasons. The question for D12 is coverage: which practice × crop × hazard × tier cells the trials can fill.

## Decision

1. **Practices and trials.**
   - Each ERA comparison is mapped by hand to a CC4A `practice_id` (`config.py`, `PRACTICE`).
   - Contrasts between two variants of one practice are labelled `within`. Contrasts of practices outside CC4A (fertiliser, organic inputs, crop intercropping, weeding) are labelled `none`.
   - `within` and `none` comparisons give no `m`. The `none` control arms are used only to check Stream B's drought loss (point 11).
   - Each LTE takes an A1 `trial_id` (`LTE evidence/trial_ids.csv`). Twelve new IDs are provisional.
   - One open (non-ERA) trial is added: ICRISAT Sadoré (point 10).
   - **Amended 18 Dec 2026 (decision 0020):** the four contrasts mapped to C2.1 were all mulch (Mbita, Sadoré, Ibadan 1980 surface mulch against incorporated residue, Gampela). They are now C2.2, and D12 has no C2.1 trial. Gampela's mulch is brought-in shrub branches with no tillage contrast, so it is kept and flagged provisional (`+prov`). No `m` changed in the rerun.
2. **Season window.** The trial's own window from the ERA package (observed or reported dates), not the hazard pipeline's generic window. The dates are season-specific for most trials.
3. **Rainfall.** CHIRPS v3 daily (Funk et al. 2015 describe the CHIRPS method), summed over the window, read through the climate toolkit's direct cloud route.
   - Before 1981, when CHIRPS v3 does not exist, ERA5-Land precipitation (Muñoz-Sabater et al. 2021) is used. This affects 5 seasons at Ibadan.
4. **Temperature.** CHIRTS-ERA5 daily Tmax and Tmin (Verdin et al. 2020).
   - Tmax is level-corrected by cc4a-hazards decision 0010 (proposed). Its own code is run read-only: `OffsetModel`, a ridge regression on thirteen cell values followed by kriging of the errors with a Matérn covariance and a noise term. It is fitted on the pinned station table, as the `tmax_offset` stage does.
     - Each site's cell values come from the same code, from 2015–2024 CHIRTS-ERA5 and CHIRPS v3 at the 0.05° cell and from ETOPO 2022.
     - At the five Kenyan sites the offsets match the pipeline's Kenya offset map within 0.11 °C.
     - The first run used inverse distance weighting of station offsets (Shepard 1968). That let one station 2 km away set Embu at +5.2 °C, against 0010's +3.6. It was replaced at Stream B's request; its offsets are kept for comparison.
   - **Stability:** heat tiers are also computed at the offset ±1 SE of the cell's correction. A coverage cell whose seasons change between the three is marked unstable.
   - India sites are outside the station table's area (no station within 500 km). They stay uncorrected and carry `tmax_uncorrected_no_station`.
   - Before 1981 (the cloud mirror's start), ERA5-Land Tmax and Tmin are used uncorrected. Those seasons carry `climate_flag = era5land_pre1981`, and their heat-based classes are reported apart as not comparable (orchestrator, 30 Nov 2026).
   - Sensitivity: the whole classification repeated with ERA5-Land temperature.
5. **Drought tier.** Window rainfall divided by the crop's Concern requirement (`ccw_rain_low_mm`), with the tiers of decision 0001 (below 1.0, 0.8 and 0.6).
   - Rainfall above the requirement's upper end (`ccw_rain_high_mm`) is flagged `excess`: neither normal nor drought.
   - Mbita (supplemental irrigation on all arms) gets no drought tier.
6. **Heat tier.**
   - Daily Tmax in the crop's heat window, placed by cc4a-hazards decision 0007 from the trial's sowing date. Midpoints of 0007's ranges are used; for maize, days 52 to 108 after sowing.
   - Day rule of evidence-repo decision 0009 (draft): moderate = at least 10 % of window days (rounded up) and at least 3 days above `heat_moderate_c`; severe = at least 5 days above `heat_severe_c`; extreme = at least 5 days above `heat_extreme_c` (after Gourdji et al. 2013); a season takes the highest tier reached.
   - Degree days above `heat_moderate_c` are counted by the single-sine method (Baskerville and Emin 1969), as in decision 0001.
   - Rice and cassava get no heat tier. Rice's thresholds are unusable (cc4a-hazards 0007, open point 1). Cassava's whole-year window is above 27 °C on almost every day at Ibadan, so the tier would be a constant, not a hazard.
7. **Hazard classes are exclusive.**
   - Drought only, heat only, or `hot_dry`: at least moderate on both, with the higher tier (0009 draft).
   - A normal season reaches no tier and is not excess (decision 0004).
8. **Estimator**, per comparison and per class × tier, with Ā and B̄ the mean treatment and control yields:
   - `g_norm` (decision 0004's `p`) = Ā_normal ÷ B̄_normal − 1
   - L_C = 1 − B̄_stress ÷ B̄_normal
   - L_T = 1 − Ā_stress ÷ Ā_normal
   - `m` = 1 − L_T ÷ L_C (method proposal D2)
   - Conditions:
     - at least 2 normal and 1 stress season are needed;
     - `m` is not computed when L_C < 0.10;
     - the 95 % interval is a percentile bootstrap over seasons (Efron 1979, 2,000 draws).
   - Comparisons are pooled to one value per `trial_id` by the median, because they share controls and plots. A cell's median `m` uses only trials with L_C ≥ 0.20. Below that the ratio is unstable; such trials are listed but left out.
   - Cells with fewer than 3 trials are descriptive.
9. **Constant heat tier (rule written, switched off).** If a site × crop reaches the same heat tier (moderate or above) in every season, under a given temperature variant, the heat tier carries no contrast. The rule then sets it to `unclassified`, flags it `heat_not_informative`, and classifies drought alone (orchestrator, 2 Dec 2026; `config.HEAT_CONSTANT_NOT_INFORMATIVE`).
   - The rule is off. At Sadoré the tier is not constant: 7 seasons are moderate and 15 severe.
   - Switched on, it would change five ERA sites whose tier is constant: Embu, Ibadan (LTE0124), Gampéla, Kouvé and Akola. That needs its own decision.
   - Pearl millet's `heat_moderate_c` (29 °C) is below Sadoré's season Tmax, so every window day exceeds it. Stream B's pearl millet heat search (B6) is asked to look at this threshold.
10. **Open trial: ICRISAT Sadoré long-term millet trial (provisional).** Plot data are from Bado et al. (2019), CC BY 4.0, downloaded 2 Dec 2026 with Pete's approval. The design is from Bado et al. (2022).
    - **Contrast:** millet residue mulch (CR1) against none (CR0). It is a split-plot from 1989 inside each cropping system and N level, so 10 system codes × 2 N levels give 20 comparisons, pooled to `TR-SADORE-1986`. Yields are means of the four replicates. The practice was C2.1 (soil cover), as the Mbita mulch contrasts were; since 18 Dec 2026 it is C2.2 (decision 0020: mulch is C2.2, C2.1 is living cover only).
    - **Inferred codes, Pending expert review.** The dataset does not document its codes. `Croprotation` is taken as the residue split (code 2 = CR1; plot means 622 vs 458 kg/ha) and `NApplication` 2 as N1 (613 vs 467 kg/ha). The owners are asked to confirm (`LTE evidence/data_requests/R03`). Every Sadoré row and coverage cell is marked provisional (`+prov`).
    - **Sowing date (onset rule):** no dates are recorded. Bado et al. (2022) say millet was sown after 20 mm of rain at the start of the season. Sowing is placed on the first day from 1 May on which 3-day CHIRPS v3 rain reaches 20 mm, which is the accumulation part of Sivakumar's (1988) onset definition for the Sahel. Sivakumar's 30-day dry-spell condition is not applied, because the trial sowed on the rain event. False starts and re-sowing are not known.
    - **Season window:** sowing + 90 days. Bado et al. (2022) describe a rainy season of about 90 days. Pending expert review.
    - **Pearl millet heat window:** the cc4a-hazards 0007 reproductive window, at the midpoints of its ranges: start day 63 (range 44–82), 52 days long (range 30–73). It is clipped at the season window's end, which leaves days 63–89.
11. **Formulations and checks.**
   - Avoided loss per stress season is reported under F3 (A·L·m) and F1 (L(B − (1 − m)A)) of the adaptation-factor brief. Both are computed at the observed L_C and at Stream B's predicted L: ky 1.25 for drought; k 0.01 for heat; k 0.017 with the product rule for `hot_dry`.
   - Observed control loss in drought-only seasons is compared with B's ky prediction.
   - Direction is compared with Steward et al. (2018).
12. **All-ERA extension (3 Dec 2026, Pete via the orchestrator). Status: on hold, moved to sub-stream A3.** Not run. Pete asked how planting and harvest date uncertainty will be handled: the single midpoint window below is not enough, so the window rule is open and A3 decides it before any climate fetch. Not yet done: a check whether ERA codes DSR or SRI under another name (C1.2), and the release manifest checksums. D12 is extended from the ERA LTE subset to every ERA paired treatment–control comparison for the 12 in-scope practices. Every choice below is Pending expert review. Code: `analysis/d12_coverage/e01`–`e05`, `config_era_all.py`. Outputs: `LTE evidence/d12_era_all/`.
    - **Data:** ERA compiled release `version=2026.1` (published 2 Jul 2026; agronomy 199,096 rows, livestock 6,535 rows), licence CC BY 4.0 (era-data `catalog/manifest.json` and `CITATION.cff`; era-program ADR-0005). The local copies match the release's rows and columns and are pinned by sha256; the release manifest's own checksums were not fetched. The internal reviewed release (SR463) is not used: it is marked internal opt-in, not scientifically accepted.
    - **Screen:** Sub-Saharan Africa (World Bank region); crop yield (agronomy) or productivity (livestock) outcomes; an in-scope practice code among the treatment's codes that the control lacks (ERA `plist`).
    - **Practice mapping:** era-aom leaf codes, taken from the systematic-review vocabulary (`CC4A_Systematic_review/catalogues/vocab_practices.csv`, read-only):
      - C1.1: `b13`;
      - C1.2: `b15` (DSR has no leaf);
      - C2.1: green manure or cover crop `b11*`/`b12*` without a tillage code (until 18 Dec 2026 also mulch `b27*`; decision 0020);
      - C2.2: `b38`/`b39`, with or without mulch; mulch `b27*` without a tillage code (decision 0020);
      - C2.3: `b28`;
      - C3.1: `a8`, `a8.1`, `a1`;
      - C3.2: `a3`, `a4`, `a4.1`, `a14`;
      - C3.3: `a12`;
      - C4.1: none (`b32` liming is not ERW);
      - G1.1: forage and feed codes `d11`, `d12`, `d17.1–3`, `d18.1–3`, `d20`, `d22.1–3`;
      - G1.2: `d16`, `d19`;
      - G2.1: `a11`, `a22`.
      Comparisons where the practice comes bundled with other codes are kept, and the bundle is recorded.
    - **Usable:** the commodity has Stream B thresholds; coordinates; a planting date; both arm means. Comparisons from study × site pairs already in the ERA LTE package are left out, so that no comparison is counted twice. Livestock records have no field season dates and are pen or feeding trials, so they are screened but none is used.
    - **Season window:** from the planting midpoint (`Plant.Start`/`Plant.End`) to the harvest midpoint when that gives 40–400 days. Otherwise, planting plus the crop's median planting-to-harvest days among SSA ERA yield rows that report both (120 days when fewer than 10 rows do). Windows before 1981 follow point 3 and point 4 (ERA5-Land, flagged).
    - **Tiers:** points 3–7 unchanged, run with the D12 code (`s03`, `s03a`). Heat windows are added for the extra crops at the midpoints of cc4a-hazards 0007's ranges, rounded up: common bean days 38 + 48; cowpea 40 + 35; groundnut 45 + 83; soybean 45 + 78; bambara groundnut 53 + 80; sunflower 75 + 55; potato and yam the whole season. Sweet potato, pigeon pea, taro, banana and sesame get no heat tier: 0007 gives no window or no severe threshold for them.
    - **Within-comparison `m`:** comparison groups (study × site × treatment and control descriptions × commodity) with at least 3 seasons go through point 8 unchanged. `trial_id` is the ERA study code plus site.
    - **Pooled (single-season comparisons):** for each practice × commodity × hazard, a regression of lnRR, ln(treatment ÷ control yield), on tier dummies, with normal seasons as the reference.
      - This is the meta-regression approach of Steward et al. (2018).
      - Weights are replicate-based, Rep ÷ 2, the equal-replicate case of Adams et al. (1997).
      - Standard errors are cluster-robust by study (CR1), with t(G − 1) intervals (Cameron and Miller 2015).
      - Seasons with uncorrected pre-1981 temperature are left out of the heat-based classes.
      - δ = lnRR(stress tier) − lnRR(normal). At a control loss L_C the treatment loss is L_T = 1 − (1 − L_C)·e^δ, so the implied `m` = 1 − L_T ÷ L_C. L_C is Stream B's predicted loss for those seasons, as for `L_pred_streamB` in point 11.
      - A tier counts as pooled only when at least 3 studies hold a season in that tier and at least 3 hold a normal season.
      - Sensitivities: all comparisons, including the multi-season ones; and study fixed effects, where only studies with both a normal and a stress season inform δ.
    - **Coverage** per practice × commodity × hazard: measured, pooled, seasons only, or none. Each cell gives the ERA rows and comparisons screened, usable and used, for the per-cell search record.

13. **Single-season `m` above 1 held out (17 Dec 2026, Pete via the orchestrator).** The D12 re-tier on decision 0014, with maize released, gives two maize `m` above 1. In each, the treated plots lost nothing, or gained, against their normal in the one stress season.
    - **The two values:**
      - C2.1 × maize × heat moderate, Mbita (`TR-MBITA-2005`), C2.2 since 18 Dec 2026 (decision 0020): `m` 1.43, from one stress season (2005), L_C 0.26.
      - C2.2 × maize × drought severe, Zimuto (`TR-ZIMUTO-2004`): `m` 1.79, from one stress season (2013), L_C 0.26.
    - **Question put to Pete** (17 Dec 2026): keep them out of the tables until more seasons support them, or enter them flagged "Pending expert review"?
    - **Ruling:** Pete, 17 Dec 2026: "Keep out but log the decision".
    - **Reason:** each rests on one stress season from one trial. Mbita's heat class also rests on the +6.6 °C Tmin offset at the lake shore (cc4a-hazards 0027), which the coast term cannot see: at +1 SE, and on ERA5-Land, its 2005 season drops to none.
    - **What it does:** both values stay in the D12 outputs as analysis results, flagged `m_held_out` with the reason (`s04_estimate_0014.HELD_OUT_M`; every tier, including "any", and every sensitivity run). They give no `m` to the coverage map or to any evidence table: the trial counts as seasons only in its cell, listed under `m_held_out` ("m held out" on the map).
    - **Release condition:** more stress seasons supporting the cell. Step 4 says when a run meets it; the release itself is Pending expert review. Under the Tmax-only correction and the high-parameter run, Mbita already has 2 stress seasons, with `m` 1.80, still above 1, so it stays held.

## Why

- The trial's own window and Stream B's tiers make the seasons comparable with the pixel tables, which use the same thresholds.
- The pre-1981 and India flags keep the comparable part separate, without discarding data.
- Pooling by trial stops one trial with many comparisons (Kabete: 9 residue contrasts on one set of plots) counting as many.
- The L_C floor keeps out estimates where the control barely lost yield and `m` is a ratio of two small numbers.

## Consequences

The second run, 30 Nov 2026, with the 0010 offsets, gives measured `m` in four cells, all C2.2 × maize:
- drought moderate (Kabete);
- heat moderate (Monze);
- `hot_dry` moderate (Monze);
- `hot_dry` severe (Monze, plus Zimuto, whose `m` is unreliable at L_C 0.12).

All four are descriptive. Only `hot_dry` severe keeps the same seasons at ±1 SE of the offset.

**Sadoré (2 Dec 2026, provisional, inferred codes)** adds no measured cell.
- **Drought:** no season reaches a tier. Window rain is 325–540 mm against the 250 mm Concern requirement, a ratio of 1.30–2.16.
- **Heat:** every season reaches at least moderate (7 moderate, 15 severe), so there is no normal season and `m` is not estimable. The cells are "seasons only" and unstable at ±1 SE (2003, 2012).
- **Rain and yield:** window rain does not track control yield (r = −0.18), so a drought contrast relative to the site is not informative either.
- **Residue mulch:** it raised yield by about 41 % on average, steadily across seasons. The results and the caveats are in `LTE evidence/d12/README.md`. Three findings matter beyond this record:
- The hazard class of a season depends on the temperature source and on its correction.
- F1 and F3 can differ in sign.
- At three trials, Stream B's drought rule predicts losses the controls did not show.

## Open

- Stream B: the heat day rule and the `hot_dry` class are drafts (0009). Point 11's drought-loss mismatch needs a look. The pearl millet heat thresholds and Concern requirement appear low for Sadoré (point 10).
- Sadoré: owners to confirm the codes (R03). The onset-based window and the 90-day cycle are Pending expert review.
- Pete: the temperature correction (cc4a-hazards 0010) is proposed, not accepted. Whether 0010 should apply outside the station table's area (the India sites) is its open point 2.
- Michel Rwema: agreement before any reuse of the ERA seasons.
- Point 13: release of the two held-out maize `m` (Mbita, Zimuto) when more seasons support their cells. Pending expert review.
- Decision 0020 (18 Dec 2026): whether brought-in mulch without a tillage contrast (Gampela) counts as C2.2. Pending expert review.
- The mapping in point 1, and the treatment of residue-input and reduced-harrowing contrasts as C2.2, are judgements: Pending expert review.

## References

Crossref-checked on 30 Nov 2026; Bado 2022 and Sivakumar 1988 on 2 Dec 2026; Adams 1997, Cameron and Miller 2015 and Steward 2018 (again) on 3 Dec 2026; the Bado 2019 dataset DOI resolved through DataCite on 2 Dec 2026. The ERA release has no DOI yet.

- Adams DC, Gurevitch J, Rosenberg MS (1997). Resampling tests for meta-analysis of ecological data. *Ecology* 78(4): 1277-1283. <https://doi.org/10.1890/0012-9658(1997)078[1277:RTFMAO]2.0.CO;2>
- Bado V, Fatondji D, Sanoussi Manzo ML, Gangashetty P (2019). Data on long-term effects of tillage, phosphorus fertilization and crop rotation on pearl millet–cowpea productivity in the West-African Sahel. ICRISAT Dataverse. <https://doi.org/10.21421/D2/AVKD0T> (DataCite)
- Bado BV, Bationo A, Whitbread A, Tabo R, Sanoussi Manzo ML (2022). Improving the productivity of millet based cropping systems in the West African Sahel: experiences from a long-term experiment in Niger. *Agriculture, Ecosystems & Environment* 335: 107992. <https://doi.org/10.1016/j.agee.2022.107992>
- Baskerville GL, Emin P (1969). Rapid estimation of heat accumulation from maximum and minimum temperatures. *Ecology* 50(3): 514-517. <https://doi.org/10.2307/1933912>
- Cameron AC, Miller DL (2015). A practitioner's guide to cluster-robust inference. *Journal of Human Resources* 50(2): 317-372. <https://doi.org/10.3368/jhr.50.2.317>
- Efron B (1979). Bootstrap methods: another look at the jackknife. *The Annals of Statistics* 7(1): 1-26. <https://doi.org/10.1214/aos/1176344552>
- ERA (2026). ERA compiled agricultural-outcome evidence (agronomy and livestock), release `version=2026.1`, 2 Jul 2026. CC BY 4.0. <https://digital-atlas.s3.amazonaws.com/era/data/releases/>
- Funk C, Peterson P, Landsfeld M, et al. (2015). The climate hazards infrared precipitation with stations: a new environmental record for monitoring extremes. *Scientific Data* 2: 150066. <https://doi.org/10.1038/sdata.2015.66>
- Gourdji SM, Sibley AM, Lobell DB (2013). Global crop exposure to critical high temperatures in the reproductive period: historical trends and future projections. *Environmental Research Letters* 8(2): 024041. <https://doi.org/10.1088/1748-9326/8/2/024041>
- Muñoz-Sabater J, Dutra E, Agustí-Panareda A, et al. (2021). ERA5-Land: a state-of-the-art global reanalysis dataset for land applications. *Earth System Science Data* 13(9): 4349-4383. <https://doi.org/10.5194/essd-13-4349-2021>
- Shepard D (1968). A two-dimensional interpolation function for irregularly-spaced data. *Proceedings of the 1968 23rd ACM National Conference*: 517-524. <https://doi.org/10.1145/800186.810616>
- Sivakumar MVK (1988). Predicting rainy season potential from the onset of rains in Southern Sahelian and Sudanian climatic zones of West Africa. *Agricultural and Forest Meteorology* 42(4): 295-305. <https://doi.org/10.1016/0168-1923(88)90039-1>
- Steward PR, Dougill AJ, Thierfelder C, et al. (2018). The adaptive capacity of maize-based conservation agriculture systems to climate stress in tropical and subtropical environments: a meta-regression of yields. *Agriculture, Ecosystems & Environment* 251: 194-202. <https://doi.org/10.1016/j.agee.2017.09.019>
- Verdin A, Funk C, Peterson P, et al. (2020). Development and validation of the CHIRTS-daily quasi-global high-resolution daily temperature data set. *Scientific Data* 7: 303. <https://doi.org/10.1038/s41597-020-00643-7>
