# 0014 Severity tiers defined by predicted loss, not by the hazard

**Status:** Draft, 9 Dec 2026. Pending expert review. Direction confirmed by Pete, 9 Dec 2026 (see below); the band option (point 1) and the degree-day basis for Lobell's k (point 9) are still open. Nothing in the tiers, the tables, loss_functions or cc4a-hazards changes, and nothing is rebuilt, until the bands are chosen. Drafted by stream B at the orchestrator's request. It would amend decisions 0001 (tiers), 0002 point 3 (tier losses derived from the function) and 0009 sections 1–2 (heat day rule, compound class). The orchestrator checked Pete's words in the session where he typed them.

**Direction confirmed (Pete, 9 Dec 2026, in the orchestrator session):** severity tiers come from predicted loss, not from per-crop hazard cut-offs. The hybrid of point 8 is not adopted. His words:

> "Does it not make sense to derive the severity using the loss? obviously it will derive from the loss function in turn which depends of the hazard, but it offers a consistent simple way to classify the hazard severity if we have a yield loss function"

His condition, "if we have a yield loss function", is point 5: where a crop has no loss function for a hazard, there is no tier for that hazard, and outputs show "no estimate".

## Context

Pete, 9 Dec 2026:

1. 07:52 UTC, on the maize loss figure: "shouldn't the background shading blocks be horizontal not vertical (e.g. the yield loss defines the hazard severity?"
2. 07:58 UTC: "It is not logival to me surely the loss function should determine the hazard!!!!"

**Today (0001, 0002 point 3, 0009):**
- Tiers are set in hazard space.
  - Drought: season rainfall below 100, 80 or 60 % of the crop's requirement.
  - Heat: counts of days above the crop's three temperatures (moderate at 10 % of window days, at least 3; severe and extreme at 5 days; N1 guard).
- The loss is read off each crop's function afterwards.

**Proposed:** hazard metric per season → crop loss function → predicted loss L → tier by loss band.
- One band set for every crop and both hazards.
- Hot, dry seasons are tiered on the combined loss, 1 − (1 − Ld)(1 − Lh) (0002 point 7).

## The case: the same tier means very different losses today

Central loss per tier in `tables/hazard_loss.csv` (main, 9 Dec 2026):

| Hazard | Tier | Lowest | Median | Highest |
|---|---|---|---|---|
| Drought (39 crops) | moderate | 7 % (groundnut) | 10 % | 12 % (yam) |
| | severe | 21 % (groundnut) | 32 % | 38 % (rice) |
| | extreme | 35 % (groundnut) | 52 % | 62 % (rice) |
| Heat (11 crops with a function) | moderate | 0 % (cassava, rice) | 8 % | 8 % |
| | severe | 0 % (cassava, rice) | 34 % | 34 % |
| | extreme | 0 % (cassava) | 64 % | 64 % |

- Rice is "moderate" and "severe" for heat with zero predicted loss. Its own function (base 30 °C, 0005) predicts nothing at the hazard edges set from its 26 °C moderate threshold.
- The heat spread will widen as crops get their own functions (0013). For example, the groundnut proposal gives 1 / 5 / 12 % against maize's 8 / 34 / 64 %.
- A "severe" season then means a 5 % loss for one crop and a 34 % loss for another. Practice buffering (`m`) is rated per tier, so tiers that mean different losses for different crops mix unlike seasons.

## Decision (proposed; Pending expert review)

### 1. Loss bands

| Tier | Option B1 (recommended) | Option B2 |
|---|---|---|
| none | L < 0.5 % (numerical floor) | L < 10 % |
| moderate | 0.5 % ≤ L < 25 % | 10 % ≤ L < 25 % |
| severe | 25 % ≤ L < 50 % | 25 % ≤ L < 50 % |
| extreme | L ≥ 50 % | L ≥ 50 % |

**Why 25 and 50:**
- For maize drought, today's edges (rain at 100, 80 and 60 % of requirement) sit exactly at 0, 25 and 50 % loss on the central ky line (1.25; Doorenbos and Kassam 1979). B1 keeps maize drought as it is: 0.4 % of Kenya season-years move (below).
- Impact-defined severity has precedent:
  - Agricultural drought is defined by its effect on the crop, not by rainfall alone (Wilhite and Glantz 1985).
  - Index insurance sets its trigger and exit on the loss to be covered (Carter et al. 2017).
  - EU rural-development rules pay out for losses above 30 % of average production (Regulation (EU) No 1305/2013, Art. 37), cut to 20 % in 2017 (Regulation (EU) 2017/2393). Those values sit inside B1's severe band.

**Why B1 over B2:** B1 keeps "none" as no loss, as drought is today. B2's 10 % floor moves seasons with small losses from moderate to none. That is 7 % of Kenya maize drought season-years, and it changes what "moderate" means.

**What the bands imply in hazard terms (central parameters):**

| Crop | Drought: rain fraction at 25 / 50 % loss | Heat: degree days at 25 / 50 % loss |
|---|---|---|
| maize, cowpea (ky about 1.25) | 0.80 / 0.60 (as today) | k 0.01: 29 / 69 DD |
| common bean (ky 1.15) | 0.78 / 0.57 | no function (0013) |
| sorghum (ky 0.9) | 0.72 / 0.44 | k 0.01 at 32.5 °C: 29 / 69 DD |
| groundnut, pearl millet, pigeon pea (ky 0.7) | 0.64 / 0.29 | groundnut proposal k 0.0013: 221 / 533 DD |
| rice | (its ky) | k 0.003: 96 / 231 DD |
| any crop at the drought high ky 2.5 | 0.90 / 0.80 | — |

### 2. Test on the Kenya cube and the Sahel run

**Method:**
- Data: cc4a-hazards dekad and onset stores, read only.
- Window: from each year's rainfall onset, first season.
- Weights: crop area in MapSPAM 2020.
- Script: `analysis/loss_defined_tiers/kenya_test.py`.
- Sahel: the cc4a-hazards cell file of 5 Dec (`sahel_cells.npz`), T2 tiers, k 0.01.
- Shares of season-years changing tier, central parameters, with the high parameter as sensitivity.

| Crop, hazard | Today's tiers (none / mod / sev / ext, %) | Changed, B1 central | B1 high | B2 central |
|---|---|---|---|---|
| Maize drought, Kenya | 64.7 / 15.4 / 11.0 / 8.9 | **0.4 %** | 18.3 % (ky 2.5) | 6.7 % |
| Sorghum drought, Kenya | 74.8 / 11.0 / 6.5 / 7.7 | 7.1 % | 11.5 % | 13.6 % |
| Common bean drought, Kenya | 79.9 / 9.3 / 6.6 / 4.2 | 1.7 % | 11.0 % | 5.8 % |
| Cowpea drought, Kenya | 20.3 / 17.2 / 24.4 / 38.1 | 0.8 % | 34.1 % | 6.5 % |
| Groundnut drought, Kenya | 95.4 / 3.1 / 0.9 / 0.5 | 1.4 % | 2.0 % | 3.8 % |
| Maize heat, Kenya | 75.0 / 21.5 / 3.5 / 0.0 | **20.4 %** | 26.9 % (k 0.017) | 16.7 % |
| Sorghum heat, Kenya (32.5 / 34.75 / 37 °C) | 93.8 / 5.2 / 0.9 / 0.1 | 7.2 % | 10.2 % | 3.7 % |
| Pearl millet heat, Sahel (T2) | 65.3 / 32.1 / 2.7 / 0.0 | **30.8 %** | 42.8 % | 22.5 % |
| Sorghum heat, Sahel (T2) | 20.8 / 33.8 / 33.4 / 12.0 | **38.9 %** | 62.8 % | 35.2 % |

**Reading:**
- **Drought barely moves** at central parameters, because ky is linear and today's edges already sit near 0 / 25 / 50 % for ky about 1.2. Low-ky crops move most (sorghum 7 %): their losses at 60–80 % rainfall are smaller, so they drop a tier.
- **Heat moves a lot** where heat is common (20–39 %; Kenya sorghum, rarely hot at 32.5 °C, 7 %).
  - The day-count rule and degree days disagree. A season can have many days just above the moderate temperature (moderate by count, small loss) or a few very hot days (low count, large degree days).
  - Under loss bands, maize in Kenya gets an extreme heat tier in 4.4 % of season-years, where today it has none. Sahel pearl millet gets 4.2 %.
- **The high parameters move many more seasons.** A season's tier depends on the parameter, so parameter uncertainty becomes tier uncertainty (point 5).
- **Combined (maize, Kenya):** in 3.0 % of season-years the combined loss reaches a higher tier than either hazard alone (B1). That is the coincidence bump that 0009 section 2 declined. Here it comes from the product rule, not from an added rule, so nothing is counted twice: the tier only labels L.

### 3. Heat mechanics: what happens to today's heat rules

| Item | Proposal |
|---|---|
| `heat_moderate_c` | Kept as the degree-day base where it equals the function's `metric_base_c` (as for maize, pearl millet, groundnut). Otherwise the function's own base rules |
| `heat_severe_c`, `heat_extreme_c` | Kept as descriptors (days above them reported beside the tier), not used to set the tier |
| 10 % day rule and N1 guard (0009 section 1) | Dropped for tiering. Kept in the descriptor output and the QC tests (for example, constant-tier share) |
| Compound class `hot_dry` (0009 section 2) | Derived: a season is `hot_dry` when Ld and Lh are both at least the moderate floor. Its tier comes from the combined loss, not from "the higher of the two tiers". The flag stays, so `m` can still be rated on it |

### 4. Parameter dependence: rebuild and versioning

- A tier becomes a function of three things: the hazard metric, the loss-function parameters and the band set. Changing any of them moves seasons between tiers (for example, maize heat at k 0.017 moves 27 % against 20 %).
- **Rule (proposed):**
  - Every tier output carries the `loss_functions` version (the cc4a-evidence commit hash of `data/loss_functions.csv`) and the band-set name.
  - Tiers are rebuilt whenever either changes, never edited by hand.
  - `m` estimates record which tier version they were binned on and are re-binned when it changes.
- Sensitivity runs tier with the low and high parameters as well. The tier probability can then be reported with a range.

### 5. Crops with no function

Confirmed by Pete's condition, "if we have a yield loss function" (9 Dec 2026).

- The 23 non-cereals of decision 0013, and the perennials, have **no heat tier** under this rule until they get a function. Their outputs show "heat: no estimate", not "none".
- Drought tiers are unaffected for every crop with a ky. Perennials whose drought row is deferred have no drought tier either.
- Today those crops still get hazard tiers with no valid loss behind them. The proposal makes the gap visible rather than creating it.

### 6. Trials and buffering (flag for Streams A, A1/A3 and A2)

- D12 (0008) and the all-ERA extension (0012) class trial seasons by hazard tier, and pool `m` = 1 − L_T / L_C per tier. L_C is already stream B's predicted loss (0012, point 3).
- Under loss tiers, each trial season is reclassed by its control's predicted loss. The yield contrast (lnRR, δ) does not change; only the bin it falls in does.
- `m` per tier stays comparable across crops only after reclassing. Old and new pooled `m` should not be mixed.
- Trial seasons of crops with no heat function lose their heat tier.
- Streams A and A2 own those rows. This record changes none of them; it asks them to re-bin once Pete decides.

### 7. Pipeline (cc4a-hazards; read only for stream B, so these are requests)

1. Compute, per cell, crop and season, the hazard metrics the functions use: season rainfall fraction, and degree days above each function's base in its window (see point 9 on the degree-day definition).
2. Read the parameters from cc4a-evidence `data/loss_functions.csv` at a pinned commit, and the band set from a new parameter.
3. Apply each crop's function to get Ld, Lh and the combined L, then the tier by band. The probability stage then gives the probability of each loss tier per cell, not of each hazard tier.
4. Keep the day counts against the three temperatures as descriptor outputs (point 3).
5. Write the `loss_functions` commit and the band set into each output's provenance.

### 8. The alternative: hazard tiers with per-crop cut-offs calibrated to common losses (hybrid)

Not adopted: Pete confirmed loss-defined tiers on 9 Dec 2026. Kept here as the record of what was weighed.

**What it is:**
- Keep tiers in hazard space, but set each crop's cut-offs so that the central loss at each edge is 0, 25 and 50 %.
- For drought that is the rain fractions in the table above.
- For heat it would be degree-day cut-offs per crop, since day counts cannot be calibrated exactly.

**What each costs:**

| | Loss-defined (Pete's direction) | Hybrid |
|---|---|---|
| Same tier means the same loss across crops | Yes, by construction | Yes at central parameters; drifts when parameters change until cut-offs are recalibrated |
| Hot, dry seasons | Tiered on the combined loss | Needs a separate rule (today: higher of two tiers) |
| Pipeline change | Larger: functions inside the pipeline | Smaller: per-crop cut-off table |
| Parameter change | Tiers rebuild automatically | Cut-offs must be recalibrated by hand, or tiers silently drift |
| Crops with no function | No tier | Also no tier, since there is nothing to calibrate against |
| Explaining a tier to a user | "Predicted loss of 25–50 %" | "Rain below X % of requirement", a physical threshold users know |

In plain words: for one hazard and fixed parameters the two give the same tiers. The hybrid is cheaper to build and easier to explain physically. The loss-defined route handles hot, dry seasons and parameter updates without extra rules, and is what Pete asked for.

### 9. Separate check: is Lobell's k applied on the right degree days?

**Lobell et al. 2011 (E-0006):**
- GDD30+ is summed over hours from sowing to 150 days after sowing.
- Each hour's temperature is interpolated between daily Tmin and Tmax on a sine curve (Methods, equation 2).
- k = 0.01 (0.017 under drought) is per degree day on that basis.

**Today:**
- 0001 and 0002 apply k to degree days in the maize heat window only (tasselling to kernel development).
- In the cc4a-hazards degree days, each day counts as Tmax minus the base.
- The interim general bands assume a 12 °C daily range.

**Kenya cube, maize:** crop-area-weighted mean per season-year, first season, from onset.

| Degree days above 30 °C | Heat window (today) | Onset to +150 days (Lobell's season) |
|---|---|---|
| Daily Tmax minus 30 (pipeline) | 10.3 | 39.2 |
| Sine day, 12 °C range (Lobell's construction) | 1.6 | 6.9 |
| Mean loss at k 0.01 | 7.2 % (today: Tmax, window) | 5.6 % (Lobell's basis) |

**Reading:**
- The two departures from Lobell's basis pull in opposite directions:
  - Tmax degree days are about 6 times the sine-day degree days. Applying k to them overstates.
  - The heat window holds about a quarter of the season's hot degree days. That understates.
- Net, today's practice gives a mean maize heat loss 1.3 times Lobell's basis in Kenya (7.2 against 5.6 %). So the restricted window does **not** understate loss against the calibration. Today's use overstates it modestly, because of the Tmax construction.
- The two errors cancel only on average. Season by season, a short hot spell at flowering weighs more under today's metric.

**Proposed fix (Pending expert review):** compute maize degree days as Lobell did: a sine day between Tmin and Tmax, summed from sowing to maturity (or 150 days).
- The pipeline has Tmax only, so Tmin needs a source or an assumed daily range. The 12 °C now assumed is an interim value, and the range changes the result strongly.
- The window and stage weighting can come back later as a stage-specific k (Lobell's Supplementary Fig. S3 finds the strongest sensitivity around silking).
- **Interim alternative:** keep today's metric and scale k by the Kenya ratio (k 0.01 × 5.6 / 7.2 gives about 0.008 effective). That is a crude fix, and it is Kenya-specific.
- The 30 °C base is not changed. Pete has not ruled on it.

## Open

- Band option B1 or B2 (point 1).
- ~~Loss-defined or hybrid tiers (point 8).~~ Settled 9 Dec 2026: loss-defined (Pete).
- The degree-day definition for Lobell's k (point 9), and the daily range or Tmin source.
- Whether the 0009 QC tests (constant-tier share, yield ordering) are re-run on loss tiers before adoption. Recommended: the Sahel HarvestStat test (0009 section 5) can be repeated with loss tiers at no extra data cost.

## References

- Carter M, de Janvry A, Sadoulet E, Sarris A (2017). Index insurance for developing country agriculture: a reassessment. *Annual Review of Resource Economics* 9: 421-438. <https://doi.org/10.1146/annurev-resource-100516-053352>
- Doorenbos J, Kassam AH (1979). Yield response to water. FAO Irrigation and Drainage Paper 33. FAO, Rome.
- European Union (2013). Regulation (EU) No 1305/2013 on support for rural development by the European Agricultural Fund for Rural Development, Article 37. *Official Journal of the European Union* L 347: 487. EUR-Lex CELEX 32013R1305.
- European Union (2017). Regulation (EU) 2017/2393 (the Omnibus Regulation), amending Regulation (EU) No 1305/2013 among others. *Official Journal of the European Union* L 350: 15. EUR-Lex CELEX 32017R2393.
- Lobell DB, Bänziger M, Magorokosho C, Vivek B (2011). Nonlinear heat effects on African maize as evidenced by historical yield trials. *Nature Climate Change* 1(1): 42-45. <https://doi.org/10.1038/nclimate1043>
- Wilhite DA, Glantz MH (1985). Understanding the drought phenomenon: the role of definitions. *Water International* 10(3): 111-120. <https://doi.org/10.1080/02508068508686328>

DOIs checked against Crossref on 9 Dec 2026. The EU regulations have no DOI; they are cited by CELEX number. Lobell's degree-day construction is read from the Methods of the paper (copy in the team library).
