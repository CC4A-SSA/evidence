# 0009 Heat day rule per tier, and the compound heat-and-drought class

**Status:** Draft, 30 Nov 2026. Pending expert review. Section 5: T2 and E2 adopted 5 Dec 2026, conditional on the cc4a-hazards Kenya-cube check; sorghum landed after the Kenya check, pearl millet released by Pete on 9 Dec 2026 after the Sahel check. The values stay Pending expert review. Drafted by stream B at the orchestrator's request (D12, 30 Nov). It confirms the LTE session's interim rules with two refinements and changes no value in `loss_functions`. Decision 0008 is taken by D12.

## Context

Two rules are open, and the LTE session (D12) runs on interim versions of both:

1. **The heat day rule per tier.** The pipeline's decision 0007 sets one heat window per crop and three temperature thresholds, and proposes that each tier has its own day rule. The numbers are its open point 4. Decision 0001 (point 2) takes the day rule from the pipeline. The LTE interim: moderate when at least 10 % of the window's days are above the moderate threshold; severe and extreme when at least 5 days are above their thresholds.
2. **The compound heat-and-drought class.** Decision 0003 (point 4, last row) gives stream B the job of defining a compound class, so that the practice effect `m` can be tiered on it. The LTE interim: a season is compound when it is at least moderate on both heat and drought, and its tier is the higher of the two.

Two facts frame both rules:

- **The tier does not set the heat loss.** Heat loss comes from degree days over the window: L = 1 − exp(−k × degree days above the crop's base), with k per crop (decisions 0001 as amended on 24 Nov, and 0005). The day rule only decides which seasons count at each tier. That matters for tiering `m` and for the per-tier summaries in `hazard_loss`.
- **Compound loss is already in `L`.** Decision 0002 (point 7): when the season is also in a drought tier, heat uses the drought-season slope (k = 0.017 against 0.01 for maize; Lobell et al. 2011, E-0006), and the losses combine as 1 − (1 − Ld)(1 − Lh).

## Decision (proposed)

### 1. Day rule per tier

| Tier | A season reaches it when |
|---|---|
| Moderate | days with Tmax above `heat_moderate_c` in the window ≥ 10 % of the window's days, rounded up, and at least 3 days |
| Severe | at least 5 days above `heat_severe_c` in the window |
| Extreme | at least 5 days above `heat_extreme_c` in the window |

A season takes the highest tier it reaches.

The interim rule is confirmed. There are two refinements:

- **"Rounded up, at least 3 days."** The interim rule did not say how to round. The floor of 3 stops two hot days from making a short window moderate. Reproductive windows of 30 to 73 days (pipeline 0007) need 3 to 8 days. Whole-season windows need 9 or more: yam at 85 days needs 9, and a 300-day cassava season needs 30.
- **Severe uses the same count as extreme.** Severe and extreme then differ only in temperature.

**Why a share for moderate and a count for the top tiers.**

- *Moderate is chronic exposure.* Yield losses track degree days over the season above a crop's threshold, not single days (Schlenker and Roberts 2009; Lobell et al. 2011). A share of the window scales with window length, so short reproductive windows and whole-season windows are treated alike.
- *Severe and extreme are acute exposure.* A few hot days at flowering cause losses the crop cannot recover from (Zinn et al. 2010). One hour at anthesis above about 33.7 °C causes spikelet sterility in rice (Jagadish et al. 2007). Five days is the count Gourdji et al. (2013) used for exposure to critical temperatures in the reproductive period. They also found that trends in that exposure correspond only weakly with trends in mean season temperature (r = 0.19), so it is a separate signal from the moderate share.
- *Five rather than fewer.* The pipeline has daily air Tmax over a window placed only roughly in the season (pipeline 0007, open point 3). A count of 1 or 2 days would mostly pick up timing error. Five is conservative: it understates acute events, which is the safer error for a credit baseline.

**What would change it.** These are for the pipeline session, on the Kenya cube:

- if moderate is reached in nearly every season for a crop, it is a constant, not a hazard (as for rice, pipeline 0007 open point 1);
- if severe or extreme never occurs in a crop's area;
- if the count of 5 against 3 changes tier frequencies by more than about a third.

The share and the counts are judgements, not fitted values. No study found so far fits a day count per tier against yield.

### 2. Compound heat-and-drought class

- **Class.** A season is `hot_dry` when it reaches at least the moderate heat tier and at least the moderate drought tier in the same crop season. Heat is counted in the crop's heat window and drought over the season, as each is defined now.
- **Tier.** A `hot_dry` season takes the higher of its heat tier and its drought tier. This is the LTE interim, confirmed. There is no tier bump for coincidence.
- **A flag, not a fourth tier.** `hot_dry` is recorded beside the tier as a class label. Then `m` can be tiered on it (decision 0003, point 4): `m` for a hot-dry severe season can differ from `m` for a drought-only severe season. Until a source reports `m` for compound seasons, those cells go down the D6 gap ladder, as 0003 already says.
- **Loss is unchanged.** The drought-season heat slope and the product rule of decision 0002 (point 7) apply.

**Why no tier bump.**

- The extra loss in a hot, dry season already enters `L` through the steeper heat slope. Raising the tier as well would count the interaction twice, against decision 0003's home rule.
- The evidence for an interaction is real but uneven across crops:
  - Across the top producing countries, 1961-2014, heat was more damaging in dry than in normal conditions for maize and wheat. Combined heat and drought cut maize, soybean and wheat yields by 11.6, 12.4 and 9.2 % (Matiu et al. 2017).
  - The global effects for rice were not significant (Matiu et al. 2017).
  - In US soybean, hot-dry summers (temperature above the 95th percentile, soil moisture below the 5th) cut yields with 4 times the sensitivity to hot conditions alone and 3 times that to dry conditions alone (Hamed et al. 2021).
  - Canopy temperature can exceed 2 m air temperature by up to 7 °C, depending on soil moisture (Siebert et al. 2014). So a station Tmax understates heat at the crop in dry seasons, one reason the heat slope is steeper there.
- **Factorial trials bracket the product rule rather than exceed it.**
  - West African maize landraces under managed stress, two years: yield fell 46 % under drought, 55 % under heat and 66 % under both. The authors call this hypo-additive (Nelimor et al. 2019). The product rule would give 76 %, so it overstates this case.
  - A meta-analysis of 141 heat × drought factorials in wheat, field and controlled environments, found 22 % and 27 % losses alone and 49 % together, so no interaction on average (Chisaka et al. 2026). The product rule gives 43 %, a slight understatement.
  - The same meta-analysis found that moderate stresses combined worse than expected, while severe ones combined less.
  - **Reading.** Observed-yield panels show heat hurting more in dry seasons; severe factorial stress shows less than the product. Neither supports raising the tier as well. The product rule with a steeper heat slope is a middle position. It may overstate the most severe seasons, which is what B7 should check crop by crop.

### 3. The interaction term in `loss_functions` (design note for build.py)

The orchestrator asked whether a compound loss form or an interaction term fits the build.py forms. An interaction term fits, as a per-crop heat slope for drought seasons. No new form is needed.

**The problem today.** On heat rows, `param_high` does two jobs: it is the upper uncertainty bound, and it is the slope used in a drought season (0.017). For maize these happen to be the same number. For crops with their own heat value (rice, k 0.003 with a high of 0.0054 from the spread of field estimates; E-0540 to E-0542), they are not the same thing.

**Proposal.**

- Add a column `param_drought` on heat rows: the heat slope in a season that is also at a drought tier.
  - Maize: 0.017 (E-0006).
  - Crops with no evidence: `param_central` × 1.7, Lobell's ratio, with `basis` `proxy` and `proxy_commodity` maize.
- `param_high` goes back to being only an uncertainty bound.
- build.py uses `param_drought` in place of k for `hot_dry` seasons. It keeps the product rule.

**What target B7 tests.**

- **The ratio.** Is the drought-season heat slope over the normal one about 1.7 for crops other than maize? B7 asks for heat slopes fitted separately in dry and wet seasons (or irrigated and rainfed), regression interaction terms, and factorial yields (control, heat only, drought only, both).
- **Is the product rule enough?** With factorial yields, stream B can compute whether the combined loss exceeds 1 − (1 − Ld)(1 − Lh) beyond what the steeper slope gives.
  - If it does, the remainder needs a second term. That would be a multiplier on the combined loss, or a drought ky raised in hot seasons, for the crops where it holds.
  - That choice waits for B7's numbers.

### 4. Checks before the tiers go into tables

Added 30 Nov 2026, after the D12 trial-season analysis (stream A1, draft decision 0008). The trial data are internal, so the numbers are kept in the internal notes, not here.

- **Drought.**
  - In a field check on long-term maize trial control arms, the rain-ratio tiers ranked severe and extreme seasons below normal ones. But losses were well below the ky prediction, and moderate seasons showed no loss.
  - The likely causes are in the metric:
    - ky relates yield to evapotranspiration, not rainfall;
    - the requirement is fixed rather than scaled to site crop ET;
    - the window total ignores stored soil water and how the rain is spread;
    - the rainfall product matters in mountain terrain.
  - **Proposed check, before drought tiers enter tables:** on the same seasons, compare the rain ratio, a rain ratio over site crop ET, and a simple water balance (ETa/ETc). The pass rule is that losses rise with tier and the fitted slope's interval covers the ky in use. If no metric passes, the fitted slope becomes a supply-based ky (`basis` `own`), as for cassava (E-0539).
  - Until then, the moderate drought tier carries a note that its loss was not distinguishable from zero in field checks.
  - **Result of the check (2 Dec 2026; approved by Pete the same day; numbers in the internal note).** Code: `analysis/drought_tier_check/check.py`.
    - *Data:* rainfed maize control arms at nine sub-Saharan long-term trials.
    - *Metrics compared:*
      - (a) the rain ratio as now;
      - (b) rain over crop ET: FAO-56 maize Kc curve (Allen et al. 1998) × Hargreaves ET0 (Hargreaves and Samani 1985);
      - (c) an FAO-56 single-Kc water balance, with available water from SoilGrids 2.0 (Poggio et al. 2021; Turek et al. 2023).
    - *Fit:* ky with an arm-specific potential yield; bootstrap over trials; refit leaving out one trial at a time.
    - *All three* order the losses, and all three intervals cover ky 1.25.
    - *None is robust:* one trial carries the slope in every metric, and without it the fitted ky falls to well under half.
    - *The water balance is the best metric.* It is the only one in which the moderate tier shows a loss, the only one whose ordering survives dropping the dominant trial, and the closest fit to losses. Its fitted ky is consistent with 1.25. It is also what ky is defined on: relative ET (Doorenbos and Kassam 1979).
    - **Proposed (Pending expert review):**
      - No supply-based ky: on the rain ratio it would rest on one trial.
      - Maize ky stays 1.25.
      - The drought tier metric moves to ETa/ETc once the pipeline has a water balance (decision 0003, point 4). Its cut-offs are recalibrated for ETa/ETc, because the 0001 cut-offs put many near-normal seasons in moderate under a water balance. It is retested on a wider trial set, aiming for at least 30 trial-seasons per tier.
      - Until then, the rain-ratio tiers stay, with two caveats: the moderate loss is not distinguishable from zero, and severe and extreme losses ran below the ky prediction in field checks.
- **Heat.**
  - The same analysis shows that the heat class of a season changes with the temperature source by more than the correction's stated uncertainty. Seasons near a threshold flip.
  - **Proposed:** compute tiers at the corrected level ±1 standard error of the correction (cc4a-hazards decision 0010), and carry a `tier_stable` flag per cell and crop. Per-tier summaries in `hazard_loss` use stable cells only.
  - This is flagged to the pipeline's session for 0010.

### 5. Heat thresholds for adapted crops at hot sites

Added 2 Dec 2026, after D12 (stream A1, draft decision 0008, point 10). Proposed, Pending expert review. **No threshold changes until B6 (pearl millet and small-cereal heat) and B10 (sorghum heat) are QC'd.** The threshold table belongs to cc4a-hazards. This section proposes a change; it does not make one.

**Problem.**
- The moderate threshold is the top of a stage's optimum range in the Concern table (cc4a-hazards 0007: the lowest optimum upper end in the window), applied to daily maximum temperature.
- For pearl millet (29 °C) and sorghum (28 °C), it sits below the normal rainy-season maximum of the Sudan-Sahel and the humid lowlands.
- So at hot sites every season is tiered, and the tier sorts places rather than seasons. The cc4a-hazards Kenya heat check found the same.
  - In D12, a long-term pearl millet trial at Sadoré, Niger (open data, Bado et al. 2019; D12's codes provisional) is heat-tiered in every season. Every window day exceeds 29 °C.
  - Five other trial sites have a heat tier that never changes.
- The same threshold is the base of the heat-loss degree days in `loss_functions` (`exp_dd`, k 0.01). So it also predicts a large heat loss in every season at such sites, with nothing in the yields to say the loss is real.

**Field evidence on where damage starts:**
- Pearl millet seed set falls from a daily maximum of 42 °C at flowering (Gupta et al. 2015; field).
- Sorghum yields in field trials start to decline at about 33 °C (Tack et al. 2017).
- At Sadoré, control yield falls with the number of window days at 36 °C or more (the current severe threshold). It does not fall with days above 29 °C, which are constant. This holds with the time trend removed and across temperature sources (internal note, 2 Dec).
- Yield sensitivity to high temperature differs by region: warmer US states show little sensitivity (Butler and Huybers 2015).

**Options:**

- **A. Keep absolute thresholds, but anchor moderate on damage onset (proposed).**
  - For pearl millet and sorghum:
    - moderate becomes the current severe threshold (pearl millet 36 °C; sorghum 32.5 °C, close to Tack's 33 °C);
    - severe moves to the midpoint between the new moderate and extreme (pearl millet 39.5 °C, sorghum 34.75 °C);
    - extreme stays at the Concern ceiling (43 °C, 37 °C).
  - The `exp_dd` base moves with moderate.
  - This keeps the 24 Nov ruling that crop limits are absolute temperatures (cc4a-hazards Kenya heat check).
  - Other crops whose moderate threshold sits at the end of their optimum get the same review as B6b and B9 come in. Cowpea (28 °C), pigeon pea (26 °C) and Bambara groundnut (25 °C) are likely candidates. The window thresholds are 4.5 °C below EcoCrop's on average (0007).
- **B. Site-relative moderate (reopens the 24 Nov ruling; for Pete).**
  - A day counts as moderate only above both the absolute threshold and the site's own 90th percentile of window Tmax (1991-2020). This is the percentile form used for heatwaves (Perkins and Alexander 2013).
  - It allows for local adaptation (Butler and Huybers 2015).
  - Against it:
    - it cannot see a hot place getting hotter at its own pace;
    - pollen and seed-set limits are absolute;
    - it needs a climatology per cell.
  - Extreme would stay absolute either way.
- **C. Keep thresholds, and mark constant tiers as not informative.** This is D12's switched-off rule. It removes the symptom in trial analyses but leaves the hazard layer and the loss unchanged. Use it for D12's `m` estimates only.

**Test before adopting A (or B):**
- Recompute D12's tiers with the new thresholds, and count the site × crop cells whose tier never changes.
- At Sadoré, check that the new moderate days still track yield.
- Compare the `exp_dd` loss at the new base with the B6 and B10 field slopes.

**Result of the test (4 Dec 2026, after B10 QC; numbers in the internal note). Proposed, Pending expert review.**
- *Code:* `analysis/heat_threshold_check/check.py`, run read-only on D12's pearl millet and sorghum seasons: Sadoré (pearl millet), Gampéla and Akola (sorghum). No other D12 crop is affected. With the current thresholds, it reproduces D12's heat tiers in every season.
- *Constant tiers:*
  - Option A gives Sadoré seasons with no heat tier, and gives Akola tiers that vary. Both hold at ±1 SE of the Tmax offset.
  - Gampéla stays severe in all five of its seasons; five seasons cannot show whether that is a constant.
- *Sadoré:* days above the new moderate threshold (36 °C) track control yield at least as well as any other exposure tested, with or without the time trend. Few seasons reach the new severe threshold (39.5 °C).
- *`exp_dd`:* the base and k are coupled.
  - At the current base, k 0.01 matches Sadoré's season-to-season yield slope. But it puts a large heat loss on every season, with no heat-free season to support that level.
  - Moving the base to the new moderate while keeping k 0.01 removes the level problem, but also most of the slope. The predicted loss per °C falls well below Sadoré's own slope and the SSA national slopes (E-0577, E-0578). It ends up closer to the flat Indian district slopes (E-0639, E-0666, E-0667).
  - The k that Sadoré's yields imply at the new base is several times 0.01, with a wide interval, from one site.
- **Proposed:**
  - Adopt option A's tier thresholds for pearl millet and sorghum, after the pipeline's Kenya-cube check.
  - Do not move the `exp_dd` base on its own. Keep the current base and k until a k can be fitted at the new base on more than one site, or move both together, with k set from field slopes.
  - Which anchor `exp_dd` should use, a season slope or damage onset, is open for Pete.

**Evidence and rule options (5 Dec 2026). Proposed, Pending expert review.** T2 and E2 were adopted the same day; see the adoption note at the end of this section.

The reviewer's 4 Dec answer asked to compile the evidence first, compare the proposed tiers with the Concern report, and only then draft the rules.

*Evidence table:* `analysis/heat_threshold_check/heat_onset_evidence.csv`.
- 31 rows, one per source and crop, for pearl millet, sorghum, cowpea, pigeon pea and Bambara groundnut, plus three maize and soybean analogues.
- Each row gives the stage, the temperature statistic, the threshold or onset, the slope, field or controlled setting, region, n, and the evidence id or page.
- Concern's stage values by figure, and the D12 numbers, are in the internal note of 5 Dec. The report's reuse terms do not cover publishing its transcribed table (cc4a-hazards licence register).

*What the evidence says on where heat damage starts:*
- **Sorghum:** two independent US field sources agree.
  - Yields decline above 33 °C in Kansas trials of 408 hybrids, about −10 % per °C (Tack et al. 2017; abstract).
  - County yields decline gradually above 32.5 °C phase-mean Tmax in grain fill (Hoffman et al. 2020; E-0588).
  - A chamber study used 32/22 °C as its no-stress control and found damage at 40/30 °C (Prasad et al. 2008).
- **Pearl millet:**
  - Seed set falls from a daily maximum of 42 °C at flowering (Gupta et al. 2015).
  - At Sadoré, yield tracks days above 36 °C (D12, one site).
  - Concern's text gives an optimal average temperature of 25-30 °C, and 30-35 °C for West Africa (Concern Worldwide 2017, p. 12).
- **Season slopes disagree by region:**
  - SSA national panels give −10 to −15 % per °C of mean temperature (E-0577, E-0578).
  - Indian districts give near 0 to −2 % (E-0639, E-0640, E-0666, E-0667).
  - Across SSA, millet and sorghum yields track moisture more than temperature (Wang et al. 2026).
- **Cowpea, pigeon pea, Bambara groundnut:** no field heat-onset source is held. Cowpea has one controlled study, and its damage comes from warm nights (Ahmed et al. 1992).

*Proposed tiers against the Concern report:*
- **Pearl millet, moderate 36 °C.**
  - Against the stage figure, it sits 5 °C above the flowering optimum and 7 °C above the grain-fill optimum, and 7 °C below the lethal 43 °C.
  - Against Concern's West Africa statement (30-35 °C, an average temperature), it does not sit above the optimum. Converted to a daily mean with Sadoré's diurnal range, a 36 °C maximum falls inside that range, near its low end.
  - Severe at 39.5 °C lands near the top of the West African optimum read the same way.
  - So, by Concern's own West African numbers, option A is strict rather than lenient. A tier that flags every Sadoré season, as the current one does, contradicts the report's text.
- **Sorghum, moderate 32.5 °C.**
  - It sits 2.5 °C above the anthesis optimum and 4.5 °C below the anthesis lethal limit (37 °C).
  - Read as a daily mean at Gampéla and Akola, it falls inside Concern's reproductive optimum ("up to 28-30 °C", p. 16).
  - It matches the field onsets (32.5 and 33 °C).
- **Extreme thresholds** stay at Concern's lethal limits: 43 °C for pearl millet, within 1 °C of Gupta's 42 °C, and 37 °C for sorghum.
- **The current moderate thresholds come from the late stage of each window:** grain filling for pearl millet, blooming and soft dough for sorghum. Reading those values as daily means does not fix the constant tiers. In D12, every season at all three sites still crosses them. Concern's flowering optimum for pearl millet, read as a mean, does work: it behaves like option A's 36 °C Tmax (internal note).

*Rule 1, tier thresholds (pearl millet and sorghum):*
- **T1. Keep as now** (lowest optimum top in the window, on daily Tmax). Fails the constant-tier test (4 Dec).
- **T2. Option A** (moderate 36 and 32.5 °C; severe at the midpoint; extreme at Concern's lethal limit).
  - Passes the D12 tests.
  - For sorghum it sits at the field onset.
  - For pearl millet it sits at Sadoré's yield onset and inside Concern's West African optimum read as a mean.
  - Against: it is built per crop, not from one general rule, and pearl millet's onset rests on one site.
- **T3. General conversion:** moderate = Concern's optimum top read as a daily mean, plus half the diurnal range.
  - Taking the flowering stage, it reproduces option A for pearl millet. Taking the window's lowest top, it reproduces option A for sorghum, but not for pearl millet.
  - Against: the choice of stage differs by crop. The pipeline has daily Tmax only (pipeline 0007, Limits). The diurnal range differs by site and season, and is smaller in the humid zone, so one fixed conversion would be wrong somewhere.
- **T4. Site-relative moderate (option B above).** Reopens the 24 Nov ruling.
- **Recommended: T2** for pearl millet and sorghum, after the pipeline's Kenya-cube check.
  - It is where independent field evidence and Concern's own text put the end of the optimum.
  - Of the options that keep thresholds absolute, it is the only one that passes the tier tests.
  - T3 is the candidate general rule for later crops. It is not adopted, because it needs a mean-temperature or diurnal-range input the pipeline does not have.

*Rule 2, `exp_dd` base and k:*
- **E1. Keep the old base (29, 28 °C) and k 0.01.**
  - At Sadoré, k matches the season slope.
  - But it puts a large heat loss on every season at the hot sites. That loss enters the baseline that avoided-loss estimates are taken from, and no evidence supports it: Concern's text calls Sadoré's window temperatures optimal for West Africa.
- **E2. Move the base with moderate, keep k 0.01.**
  - Losses at hot sites become small, and so does the loss per °C.
  - The loss per °C is below SSA national slopes and Tack's −10 % per °C, and at or above the Indian district slopes.
  - It is the lower bound.
- **E3. Move the base and fit k from field data.**
  - Sadoré alone gives a k several times 0.01 at 36 °C, with a wide interval.
  - Sorghum would need Tack's fitted form, and the full text is on the chase list.
- **E4. A per-crop form with its own base (decision 0005, option B).** For example, Tack's loss per °C above 33 °C for sorghum, once read.
- **Recommended: E2 as the interim, labelled a lower bound, then E3 when there are at least two sites per crop.**
  - This changes the 4 Dec interim proposal, which was to keep the old base.
  - Reason: E1's error is in the loss level, which sets the baseline for avoided-loss estimates. Overstating that baseline would overstate avoided loss. E2's error is a flatter slope. It is the conservative direction for a crediting baseline. For warming projections it is the optimistic direction.
  - The same coupling rule as decision 0005 holds: a k is applied only at the base it was fitted to, or flagged as a loan.

*Rule 3, cowpea, pigeon pea, Bambara groundnut:*
- No change now. Their moderate thresholds (28, 26, 25 °C) are also optimum tops read against Tmax, 5-12 °C below EcoCrop's (pipeline 0007).
- No field onset is held for any of them.
- First step: run the constant-tier count on cells where these crops are grown (the Kenya cube, or a D12 extension), and look for field onsets. B6b found none for cowpea or pigeon pea; Bambara groundnut was not in its scope.
- Cowpea's damage from warm nights needs a Tmin rule, which the pipeline cannot yet compute.

**Adopted by Pete 5 Dec 2026, conditional on the Kenya-cube check.** The reviewer's words: "Adopt T2 + E2 (Recommended)". The values stay Pending expert review.
- **Tiers (T2), daily Tmax:**
  - pearl millet: moderate 36, severe 39.5, extreme 43 °C;
  - sorghum: moderate 32.5, severe 34.75, extreme 37 °C.
  - They take effect after the cc4a-hazards Kenya-cube check passes. The threshold table stays with the pipeline's session, and `crop_thresholds_inputs.csv` with the orchestrator.
- **`exp_dd` (E2):**
  - The base moves with moderate: 36 °C for pearl millet and 32.5 °C for sorghum.
  - k stays at 0.01, labelled a lower bound, until it can be fitted on at least two sites per crop.
  - The `loss_functions` change was split by crop (see the status note at the end of this section).
- **Cowpea, pigeon pea and Bambara groundnut:** unchanged.

**Kenya-cube check of T2 and the nesting problem (5 Dec 2026). Proposed, Pending expert review.**

*What the check found* (cc4a-hazards report `data/reports/heat_tier_change_pmil_sorg.txt`, read only):
- **Inputs:** Kenya, 1981-2025, corrected CHIRTS-ERA5, MapSPAM 2020 area, March and October sowings.
- **Pearl millet:** under the new tiers, no tier is reached on its Kenyan area in any season. Its window maxima are below 36 °C, so Kenya cannot test it. The old extreme (43 °C) was never reached either.
- **Sorghum:** a tier is reached in 1.2 % (March) and 4.8 % (October) of season-years on crop area. Most cells never change tier because they are never hot, which is a different thing from the old always-tiered cells.
- **Nesting:** sorghum's severe or extreme is reached more often than moderate. Under the October sowing on crop area, 3.1 % against 1.7 % of season-years.
- **Which day rule it used:** moderate at **50 %** of window days above the threshold. Section 1 of this record proposes **10 %, rounded up, at least 3 days**, which D12 already uses.

*Why the tiers invert:*
- Severe and extreme count 5 days above their thresholds. Moderate counts a share of the window.
- At 50 %, a 60-day sorghum window needs 30 days above 32.5 °C for moderate, but only 5 days above 34.75 °C for severe. A short hot spell then reaches severe while missing moderate. T2 makes this more likely, because it puts moderate and severe only 2.25 °C apart.
- At 10 %, the same window needs 6 days above 32.5 °C. A season can then be severe without being moderate only if exactly 5 days pass 32.5 °C and all 5 also pass 34.75 °C. Every day above 34.75 °C is also above 32.5 °C, so 5 severe days already give 5 of the 6 moderate days.
- For windows of 50 days or fewer, the 10 % rule needs at most 5 days, so severe implies moderate.
- In D12 (35 seasons, T2 thresholds), the 10 % rule gives no inverted season. The 50 % rule gives one, at Akola.

*(a) Options for nesting:*
- **N1. Severe and extreme also require moderate.**
  - Nested by construction.
  - Against: under the 50 % share it would delete most acute events, which are the flowering heat that damages seed set (pipeline 0007; Prasad et al. 2008; Gupta et al. 2015). Under the 10 % share it almost never binds.
- **N2. The same rule type for every tier.** For example, at least 5 days above each threshold.
  - Nested by construction, since 5 days above a higher threshold are also 5 days above a lower one.
  - Against: moderate stops measuring chronic exposure. For a whole-season window (yam, cassava), 5 days is a trivial bar. This drops the reasoning of section 1.
- **N3. Two separate signals: a chronic label (the moderate share) and an event label (5-day counts), not one ladder.**
  - It is honest about the two kinds of damage.
  - Gourdji et al. (2013) found trends in exposure to hot days in the reproductive period correspond only weakly with mean season temperature, so the two signals do differ.
  - Against: `hazard_loss`, the tiering of `m` (decision 0003) and the compound class all expect one ordinal tier. It would rebuild three tables.
- **Recommended: the section 1 rule as written (10 %, rounded up, at least 3 days), plus N1 as a guard.**
  - The inversion comes from the 50 % share, not from the idea of mixed rules.
  - At 10 %, N1 binds only in the edge case above, so it keeps the acute events and makes nesting hold by construction.
  - N3 stays the fallback if the guarded rule still mis-orders loss on the Kenya cube.
- **Requested rerun (pipeline session):** sorghum on the Kenya cube with the 10 % share and the guard. Report:
  - the share of season-years per tier on crop area;
  - the share of seasons the guard demotes;
  - the mean degree days above moderate per tier, which should rise from none to extreme.

*(b) Does this change T2?* No.
- T2's thresholds rest on the field onsets and Concern's text (above), not on the day rule.
- The inversion is a day-rule effect that T2's narrow gap exposes.
- That sorghum is rarely heat-tiered on its Kenyan area fits the evidence: its maxima are mostly below the onset, and across SSA its yields track moisture more than heat (Wang et al. 2026; E-0671).
- Pearl millet is untested, not failed: Kenya has no pearl millet season above 36 °C. T2 for pearl millet stays conditional on the Sahel check below.
- The E2 `loss_functions` change stays held. For sorghum it can follow the 10 % rerun. For pearl millet it waits for the Sahel check.

*(c) Sahel check for pearl millet (and sorghum), proposed:*
- **Tiers: the pipeline session (cc4a-hazards).**
  - A cube for Niger, Burkina Faso and Mali (Senegal and Chad if cheap).
  - Data: corrected CHIRTS-ERA5 Tmax and Tmin with the 0010 offsets ±1 SE, MapSPAM 2020 `pmil` and `sorg` area.
  - Sowing: pipeline 0011 season starts, not fixed dekads, because Sahel sowing follows the first rains.
  - Window and day rule: 0007 windows; section 1 day rule with the N1 guard; T2 against the old tiers.
- **Yields against tiers: stream B.**
  - Subnational millet and sorghum yields from HarvestStat Africa v1.0, the compilation Wang et al. (2026) used. Licence to be checked before use.
  - FAOSTAT national yields as a cross-check.
  - Test: detrended yield anomaly by tier.
- **Trial seasons: stream A1 (D12).**
  - Sadoré (22 seasons) is already done.
  - Add any other Sahel pearl millet or sorghum control arms in the ERA long-term trials, and Gampéla with more seasons if they exist.
- **Pass rules:**
  - (1) every T2 tier occurs on crop area;
  - (2) the share of crop area whose tier never changes is well below the old tiers', and stable at ±1 SE;
  - (3) under 5 % of tiered season-years are severe or extreme without moderate (0 with the guard);
  - (4) mean detrended yield falls from none to moderate to severe at the subnational scale;
  - (5) mean degree days above moderate rise by tier.
- **If pearl millet fails (1) or (4):** go back to the evidence table. The next candidate is moderate at 39.5 °C, the top of Concern's West African optimum read as a mean, with severe moving up.

**Status, 5 Dec 2026.**
- **Sorghum: in effect.**
  - The pipeline's Kenya rerun at the section 1 rule (10 %, rounded up, at least 3 days) with the N1 guard passed.
    - The guard demoted no season.
    - No season was severe or extreme without moderate on crop area.
    - Mean degree days above moderate rose with tier.
  - T2 tiers (32.5 / 34.75 / 37 °C) are in `crop_thresholds_inputs.csv`.
  - The E2 base (32.5 °C, k 0.01 as a lower bound) is in `loss_functions` (branch `stream/hazard-e2-sorghum`, merged).
  - Sorghum's `hazard_loss` values did not change; only the note did, because the tier bands are in degree days.
- **Pearl millet: held.**
  - Tiers stay at 29 / 36 / 43 °C until the Sahel check passes.
  - The E2 change waits on branch `stream/hazard-e2-pearl-millet`.
  - The Sahel check is approved:
    - the pipeline builds the tier cube and an admin-unit × year tier table;
    - stream B runs pass test 4 against HarvestStat Africa v1.2 yields (CC0, Dryad), and test 5 if the table carries degree days;
    - the pipeline reports tests 1-3, and test 5 on the cube.
- **Day rule:** the Kenya rerun supports the section 1 rule with the N1 guard for the pipeline. It is still Pending expert review for other crops.

**Sahel check results and verdict (5 Dec 2026). Pending expert review.**

*Inputs:*
- The pipeline's Sahel tier cube and its admin-unit × year tier table: 352 HarvestStat units, 1982–2024, of which 302 lie wholly inside the box (17.6°W–24°E, 7.4–17°N).
- HarvestStat Africa v1.2 yields (CC0), main rain-fed season only. Off-season, irrigated and recessional rows are dropped, and Burkina Faso's All/Rainfed duplicates are removed.
- Log yield is detrended linearly within each unit; a unit needs at least 15 years.
- Means are unweighted over unit-years. The 95 % intervals come from bootstrapping over units.
- Code: `analysis/heat_threshold_check/sahel_yield_tiers.py`.
- Tests 1, 2, 3 and 5 on the cube are the pipeline's. Test 4, the split of test 2 by tier, and the yield fits are stream B's.

*Test 1, every T2 tier occurs on crop area:*
- **Sorghum: pass.**
- **Pearl millet: pass, with a note.** Extreme (43 °C) never occurs in the Sahel. It did not occur under the old tiers either, and T2 leaves extreme unchanged. So it is a property of the 43 °C class, not of T2: the class is kept as a rare tier.

*Test 2, constant tiers:*
- As written, **pearl millet fails**: 21.3 % of crop area is constant under the old tiers and 22.6 % under T2. **Sorghum passes**: 3.8 % → 2.1 %.
- Split by tier, the result reverses. Shares are of crop area, per unit over all its years, wholly inside units:

| | Old: constant in a damage tier | Old: constant "none" | T2: constant in a damage tier | T2: constant "none" |
|---|---|---|---|---|
| Pearl millet | 23.8 % (moderate 22.1, severe 1.7) | 0 | **0** | 30.7 % |
| Sorghum | 5.0 % (mostly severe) | 0 | 0.3 % (extreme) | 3.2 % |

- At ±1 SE, T2 pearl millet keeps 0 % constant in a damage tier, against 21.9-33.3 % constant "none".
- Under the old tiers, a quarter of pearl millet area took a heat loss every year. Under T2 no unit does. The new constants are cooler units where pearl millet rarely has 3 or more window days above 36 °C, for example Nigeria and the southern edge of the box.
- Test 2 was meant to catch tiers that never vary because they sit in a damage class (the Kenya and D12 problem). A cool unit that never reaches moderate is the expected result, and yields there show no heat signal: pooled "none" is +1.0 %.
- **Reading: the rule is worded too bluntly, not T2 wrong.** Proposed rewording: "the share of crop area constant in a damage tier (moderate or above) is well below the old tiers', and stable at ±1 SE." On that wording, **both crops pass**.

*Test 3, severe or extreme without moderate:* 0 everywhere; the guard demoted nothing. **Pass.**

*Test 4, mean detrended yield anomaly by tier, pooled, wholly inside units:*

| | none | moderate | severe | extreme | Result |
|---|---|---|---|---|---|
| Pearl millet, old | — | +1.1 % | −4.0 % | — | — |
| **Pearl millet, T2** | +1.0 % | −1.7 % | **−16.9 %** (−23.2 to −11.7) | — | **pass** |
| Pearl millet, T2 +1 SE (cooler) | +0.8 % | −1.7 % | −22.4 % | — | pass |
| Pearl millet, T2 −1 SE (warmer) | +1.0 % | −1.2 % | −13.5 % | — | pass |
| Sorghum, old | — | +0.7 % | +0.4 % | −7.4 % | — |
| **Sorghum, T2** | +1.5 % | +1.0 % | −0.5 % | −7.2 % | **pass, weak** |
| Sorghum, T2 +1 SE | +2.0 % | +1.2 % | −2.1 % | −7.1 % | pass |
| Sorghum, T2 −1 SE | +0.6 % | +0.6 % | +1.1 % | −6.9 % | fail (flat) |

- The old pearl millet "moderate" (29 °C) has a positive mean anomaly, so it did not mark damage.
- By country, pearl millet T2 passes in Niger (+2.7 / −2.8 / −17.1 %), Chad, Senegal and Burkina Faso, the four largest producers in the box. Senegal fails at −1 SE.
- Pearl millet fails in Mali: moderate is +4.7 % on 47 unit-years, but severe is still lowest.
- Benin, Ghana and Togo pearl millet yields barely vary and look imputed. They are not informative.
- Sorghum fails the full order in most countries. Its signal is in extreme.
- All 352 units give the same pooled result.

*Test 5, degree days rise by tier:* pass for both crops, on the cube and on the unit table.

*Niger sorghum (severe or worse in 93 % of season-years, extreme in 39 %):*
- By tier, Niger sorghum yields are moderate +5.7 %, severe −0.2 %, extreme −9.3 % (−11.9 to −6.6). The order holds at ±1 SE.
- Within units, yield falls steadily with degree days above 32.5 °C:

| Degree days | 0-50 | 50-100 | 100-150 | 150-200 | 200-300 | >300 |
|---|---|---|---|---|---|---|
| Mean anomaly | +5.1 % | +3.8 % | −1.9 % | −7.6 % | −18.1 % | −80.7 % (n 20) |

- The extreme share falls by decade, from 47 % in the 1980s to 31 % in the 2010s.
- Severe is the normal Niger season, and those seasons yield about average. Extreme marks the bad years. The heat exposure does carry a signal in Niger.
- What the anomalies cannot show is the level. Whether an average Niger season loses yield to heat, against a cooler counterfactual, is outside a detrended test.

*Finding on E2 (k), new:*
- Fitting ln(yield) anomaly on degree days above the T2 moderate threshold gives k of about 0.002 for both crops:
  - pearl millet: 0.0018 pooled, 0.0019-0.0027 in the four main countries;
  - sorghum: 0.0007 pooled, 0.0017 in Niger.
- Admin-unit means, modal tiers and yield-reporting error bias this toward zero, so 0.002 is a floor, not an estimate.
- With k 0.01, the mean heat loss at mean degree days is:
  - pearl millet: 13 % pooled, 22 % in Niger;
  - sorghum, at the 32.5 °C base now in effect: 52 % pooled and 72 % in Niger.
- For sorghum this brings back the level problem that E2 was meant to remove, with no field fit at the new base behind k 0.01. For pearl millet the Sadoré fit sits well above 0.01, so 0.01 still lies between the two fits.

*Verdict:*
- **Pearl millet T2: pass. Do not fall back to moderate at 39.5 °C.**
  - Tests 1, 3, 4 and 5 pass. Test 2 passes on the damage-tier reading.
  - The fallback was triggered only by a failure of test 1 or 4.
  - Moving moderate to 39.5 °C would fold today's −1.7 % moderate tier into "none" and drop the tier that separates −17 % years.
- **Pearl millet E2:** the held branch can land with the T2 inputs, once accepted.
- **Sorghum T2: stays.** Below extreme it is weak: none, moderate and severe sit within about 2 points of each other.
- **Open, for a separate decision:** sorghum's k 0.01 at the 32.5 °C base gives 52-72 % mean Sahel heat losses. Either k needs a field fit, or the base needs to sit higher for `exp_dd` than for the tiers.
- **Limits:**
  - Hot Sahel years are often dry years. None of these tests separates heat from drought; a rerun holding the drought tier fixed would.
  - Means are unweighted.
  - Main season only.

**Pearl millet released, 9 Dec 2026.** Pete chose "Release tiers" on the orchestrator's card for 36 / 39.5 / 43 °C. What he was shown:

- The yield test passes: mean yield anomaly none +1.0 %, moderate −1.7 %, severe −16.9 %; the order holds at ±1 SE and fails only in Mali.
- Two side tests fail: extreme (43 °C) is never reached on pearl millet area, and the share of crop area with a constant tier goes from 21.3 % to 22.6 %.
- Heat and drought cannot be separated in this test.

The verdict above ("pass, do not fall back") stands. Landed on stream/hazard:

- `data/crop_thresholds_inputs.csv`: pearl millet heat_moderate_c / severe / extreme 29 / 36 / 43 → 36 / 39.5 / 43 °C.
- `data/loss_functions.csv` (E2, from the held branch `stream/hazard-e2-pearl-millet`, redone on current main): `exp_dd`, metric_base_c 36, k 0.01 as a lower bound. Pearl millet is a cereal, so basis `general` stays under decision 0013.

Not released: sorghum's k at the 32.5 °C base (52-72 % mean Sahel heat loss) stays open with Pete.

## What changes if accepted

- **cc4a-hazards (pipeline session):** the day rule in section 1, and a `hot_dry` flag per crop and season. It closes pipeline 0007 open point 4, subject to the Kenya-cube checks.
- **`definitions.csv` (orchestrator):** the `hot_dry` class, and the day rule as text.
- **`dictionary.csv` and build.py (orchestrator):** the `param_drought` column, and its use in place of `param_high` in `hot_dry` seasons. Until it exists, build.py keeps using `param_high`, so nothing changes for maize.
- **`loss_functions` (stream B):** `param_drought` filled for every heat row (section 3), once the column exists.
- **LTE session (D12):** the interim rules stand, with "rounded up, at least 3 days" added to moderate.

## Amendment, 18 Dec 2026: drought tiers defined by loss (decision 0014)

Pete ruled on 18 Dec 2026: "Drought now, heat later (Recommended)". In section 2, the drought tier a season needs to be `hot_dry` is now the loss-defined tier: at least moderate drought means a predicted drought loss of 10 % or more (decision 0014). Section 1 (the heat day rule) and the heat side of section 2 are unchanged. Pending expert review.

## Open

- The 10 % share and the 5-day counts: Pending expert review, and the Kenya-cube checks.
- Whether drought tiers need their own timing rule, for example drought in the heat window only, once the pipeline has a water balance (decision 0003, point 4, drought timing).
- Per-crop `param_drought` values from B7.

## References

All DOIs looked up on Crossref on 30 Nov 2026 and matched. Each paper is cited for what its abstract states, read the same day, except Lobell et al. 2011, which is cited through E-0006 (full text read 24 Nov 2026, decision 0001 amendment).

- Abera K, Gayler S, Piepho H-P, Streck T (2025). Spatiotemporal climatic signals in cereal yield variability and trends in Ethiopia. *Scientific Reports* 15: 37159. <https://doi.org/10.1038/s41598-025-23452-7> (Crossref, 5 Dec 2026; through E-0579)
- Ahmed FE, Hall AE, DeMason DA (1992). Heat injury during floral development in cowpea (*Vigna unguiculata*, Fabaceae). *American Journal of Botany* 79(7): 784-791. <https://doi.org/10.1002/j.1537-2197.1992.tb13655.x> (Crossref and abstract, 5 Dec 2026)
- Allen RG, Pereira LS, Raes D, Smith M (1998). *Crop evapotranspiration: guidelines for computing crop water requirements.* FAO Irrigation and Drainage Paper 56. FAO, Rome. <https://www.fao.org/4/x0490e/x0490e00.htm> (no DOI)
- Bado V, Fatondji D, Sanoussi Manzo ML, Gangashetty P (2019). Data on long-term effects of tillage, phosphorus fertilization and crop rotation on pearl millet–cowpea productivity in the West-African Sahel. ICRISAT Dataverse. <https://doi.org/10.21421/D2/AVKD0T> (DataCite; as used in D12)
- Blanc E (2012). The impact of climate change on crop yields in Sub-Saharan Africa. *American Journal of Climate Change* 1(1): 1-13. <https://doi.org/10.4236/ajcc.2012.11001> (Crossref, 5 Dec 2026; through E-0577, E-0578)
- Butler EE, Huybers P (2015). Variations in the sensitivity of US maize yield to extreme temperatures by region and growth phase. *Environmental Research Letters* 10(3): 034009. <https://doi.org/10.1088/1748-9326/10/3/034009> (Crossref and abstract, 2 Dec 2026)
- Chisaka A, Hammond JP, Nakagawa S, Bishop J (2026). Interactive effects of heat and drought on wheat yield change from synergistic to antagonistic as their severity increases. *Agricultural and Forest Meteorology* 385: 111189. <https://doi.org/10.1016/j.agrformet.2026.111189>
- Concern Worldwide (2017). *Crop weather and climate vulnerability profiles.* Dublin: Concern Worldwide. <https://admin.concern.net/sites/default/files/media/migrated/crop_weather_and_climate_vulnerability_profiles_.pdf> (no DOI; text read 5 Dec 2026, pp. 12, 16, 29, 37, 44)
- Davis KF, Chhatre A, Rao ND, Singh D, DeFries R (2019). Sensitivity of grain yields to historical climate variability in India. *Environmental Research Letters* 14(6): 064013. <https://doi.org/10.1088/1748-9326/ab22db> (Crossref, 5 Dec 2026; through E-0639, E-0640)
- Doorenbos J, Kassam AH (1979). *Yield response to water.* FAO Irrigation and Drainage Paper 33. FAO, Rome. (no DOI)
- Gourdji SM, Sibley AM, Lobell DB (2013). Global crop exposure to critical high temperatures in the reproductive period: historical trends and future projections. *Environmental Research Letters* 8(2): 024041. <https://doi.org/10.1088/1748-9326/8/2/024041>
- Gupta S, Rai K, Singh P, Ameta V, Gupta SK, Jayalekha A, et al. (2015). Seed set variability under high temperatures during flowering period in pearl millet (*Pennisetum glaucum* L. (R.) Br.). *Field Crops Research* 171: 41-53. <https://doi.org/10.1016/j.fcr.2014.11.005> (Crossref, 2 Dec 2026; finding as summarised in cc4a-hazards decision 0007)
- Hamed R, Van Loon AF, Aerts J, Coumou D (2021). Impacts of compound hot–dry extremes on US soybean yields. *Earth System Dynamics* 12(4): 1371-1391. <https://doi.org/10.5194/esd-12-1371-2021>
- Hargreaves GH, Samani ZA (1985). Reference crop evapotranspiration from temperature. *Applied Engineering in Agriculture* 1(2): 96-99. <https://doi.org/10.13031/2013.26773> (Crossref, 2 Dec 2026)
- Hoffman AL, Kemanian AR, Forest CE (2020). The response of maize, sorghum, and soybean yield to growing-phase climate revealed with machine learning. *Environmental Research Letters* 15(9): 094013. <https://doi.org/10.1088/1748-9326/ab7b22> (Crossref and abstract, 5 Dec 2026; through E-0588)
- Jagadish SVK, Craufurd PQ, Wheeler TR (2007). High temperature stress and spikelet fertility in rice (*Oryza sativa* L.). *Journal of Experimental Botany* 58(7): 1627-1635. <https://doi.org/10.1093/jxb/erm003> (as summarised in cc4a-hazards decision 0007, abstract read 21 Nov 2026)
- Kumar S, Chand K (2012). Assessing impact of climatic variability on crop yields in Rajasthan. *Annals of Arid Zone* 51(3-4): 211-217. <https://doi.org/10.56093/aaz.v51i3-4.62886> (Crossref, 5 Dec 2026, which dates the online record 2016; through E-0666, E-0667)
- Lobell DB, Bänziger M, Magorokosho C, Vivek B (2011). Nonlinear heat effects on African maize as evidenced by historical yield trials. *Nature Climate Change* 1(1): 42-45. <https://doi.org/10.1038/nclimate1043>
- Matiu M, Ankerst DP, Menzel A (2017). Interactions between temperature and drought in global and regional crop yield variability during 1961-2014. *PLOS ONE* 12(5): e0178339. <https://doi.org/10.1371/journal.pone.0178339>
- Nelimor C, Badu-Apraku B, Tetteh AY, N'guetta ASP (2019). Assessment of genetic diversity for drought, heat and combined drought and heat stress tolerance in early maturing maize landraces. *Plants* 8(11): 518. <https://doi.org/10.3390/plants8110518>
- Osman MAA, Onono JO, Olaka LA, Elhag MM, Abdel-Rahman EM (2021). Climate variability and change affect crops yield under rainfed conditions: a case study in Gedaref State, Sudan. *Agronomy* 11(9): 1680. <https://doi.org/10.3390/agronomy11091680> (Crossref, 5 Dec 2026; through E-0643, E-0644)
- Perkins SE, Alexander LV (2013). On the measurement of heat waves. *Journal of Climate* 26(13): 4500-4517. <https://doi.org/10.1175/JCLI-D-12-00383.1> (Crossref, 2 Dec 2026; cited for the percentile definition of a hot day)
- Poggio L, de Sousa LM, Batjes NH, Heuvelink GBM, Kempen B, Ribeiro E, et al. (2021). SoilGrids 2.0: producing soil information for the globe with quantified spatial uncertainty. *SOIL* 7(1): 217-240. <https://doi.org/10.5194/soil-7-217-2021> (Crossref, 2 Dec 2026)
- Prasad PVV, Pisipati SR, Mutava RN, Tuinstra MR (2008). Sensitivity of grain sorghum to high temperature stress during reproductive development. *Crop Science* 48(5): 1911-1917. <https://doi.org/10.2135/cropsci2008.01.0036> (Crossref and abstract, 5 Dec 2026)
- Schlenker W, Roberts MJ (2009). Nonlinear temperature effects indicate severe damages to U.S. crop yields under climate change. *PNAS* 106(37): 15594-15598. <https://doi.org/10.1073/pnas.0906865106> (as summarised in cc4a-hazards decision 0007)
- Siebert S, Ewert F, Eyshi Rezaei E, Kage H, Graß R (2014). Impact of heat stress on crop yield: on the importance of considering canopy temperature. *Environmental Research Letters* 9(4): 044012. <https://doi.org/10.1088/1748-9326/9/4/044012>
- Tack J, Lingenfelser J, Jagadish SVK (2017). Disaggregating sorghum yield reductions under warming scenarios exposes narrow genetic diversity in US breeding programs. *PNAS* 114(35): 9296-9301. <https://doi.org/10.1073/pnas.1706383114> (Crossref and OpenAlex abstract, 1 Dec 2026)
- Turek ME, Poggio L, Batjes NH, Armindo RA, de Jong van Lier Q, de Sousa L, et al. (2023). Global mapping of volumetric water retention at 100, 330 and 15 000 cm suction using the WoSIS database. *International Soil and Water Conservation Research* 11(2): 225-239. <https://doi.org/10.1016/j.iswcr.2022.08.001> (Crossref, 2 Dec 2026)
- Wang C, Faye B, Rosenstock T, Webber H (2026). Agrometeorological hazards associated with crop yield variability and severe losses in Sub-Saharan Africa. *Environmental Research Letters* 21(4): 044004. <https://doi.org/10.1088/1748-9326/ae3dff> (Crossref, 5 Dec 2026; full text, Section 3.1, read 5 Dec 2026)
- Zinn KE, Tunc-Ozdemir M, Harper JF (2010). Temperature stress and plant sexual reproduction: uncovering the weakest links. *Journal of Experimental Botany* 61(7): 1959-1968. <https://doi.org/10.1093/jxb/erq053> (as summarised in cc4a-hazards decision 0007)
