# 0017 Heat and drought tiers for perennial and multi-year crops

**Status:** Accepted as working defaults, 16 Dec 2026 (Pete's rulings below, typed in the orchestrator session and relayed by it). Amended 16 Dec (coffee heat), 17 Dec 2026 (sugarcane heat tiers, "Same rule (Recommended)") 18 Dec 2026 (sugarcane crop-years above the valid range, "Same as other crops (Recommended)") and 21 Dec 2026 (arabica heat function offered, flagged: "Offer now, flagged"; its valid range then set by a VPD rule: "Adopt VPD rule, flagged (Recommended)"). **Pending expert review.** Proposed the same day by stream B, after Pete asked: "set thresholds - this may require more research on how to set them for a perennial crop and an overal strategy for such crops include coffee, tea, cocoa".

## Rulings (Pete, 16 Dec 2026)

| Option | Pete's words | Meaning |
|---|---|---|
| 1. Lagged losses | "A: one per harvest" | One tier per harvest, from the window that sets it. A lagged second tier only where a carry-over share λ comes from evidence; λ = 0 until then |
| 2. Tier edges | "A: loss-defined" | Each crop's edges are the hazard values at which its own loss function gives 10, 25 and 50 % (decision 0014) |
| 3. Crops with no loss function | "A then C - for compute we might need to start make usre of our servers" | Arabica, robusta, cocoa and tea get percentile hazard tiers now, with the loss "not estimated". Crop-model runs by the crop-model session follow, after its yield check; it scopes running them on the project servers. No proxy slopes (option 3B) for now |
| 4. Tree damage | "Flag beside tier" | A `perennial_damage` flag beside the extreme tier (cocoa, young tea), not inside the yield tier |
| 5. Sugarcane tier edges | "Loss-defined" | Cane edges from its own functions, no separate thresholds |

What this changed in the tables on 16 Dec 2026 (stream B):

- **Sugarcane heat:** the loss-defined edges are written into the row's note: 1,054, 2,877 and 6,931 crop-year degree days at the central k (351, 959 and 2,310 at the high k; none at the low k of 0). The row still has no `hazard_loss` tier rows, because a tier's central loss needs the distribution of cane seasons in each tier. That waits for cc4a-hazards to build the cane windows. `build.py --check` keeps listing it under `loss_functions_without_tier_rows`.
- **Sugarcane drought:** its tiers already come from ky 1.2 through the general drought bands. The loss-defined edges (shortfall 8.3, 20.8 and 41.7 %) are recorded here and replace those bands when decision 0014's loss-defined build is in place.
- **Arabica, robusta, cocoa, tea:** the loss rows stay `deferred_perennial`. Their notes now say the tiers are percentile hazard tiers with the loss not estimated, pending crop-model runs.
- **Nothing else in the tables changes.** The lag rule and the damage flag are pipeline work.

## Context

The tables give each crop a loss function (`data/loss_functions.csv`) and derive tier losses for moderate, severe and extreme seasons (`tables/hazard_loss.csv`). The tiers are meant to mark losses of about 10, 25 and 50 % (decision 0014, loss-defined tiers). That works for annual crops: one season, one harvest, one window.

Perennial and multi-year crops break three of those assumptions:

- **No sowing date.** The window has to be set from the rains, not from a crop calendar. cc4a-hazards has done this: its decision 0014 (perennial windows, second pass, accepted as working defaults on 9 Dec 2026) sets a drought window for every perennial and a heat index only where a source tested one.
- **Few loss functions.** Arabica, robusta, cocoa and tea have none (`deferred_perennial`, heat and drought). Banana and plantain have a drought ky but no heat function. Sugarcane got heat and drought functions on 16 Dec 2026 (decision 0013 amendment), but the pipeline has no cane tier thresholds, so its heat row has no tier rows.
- **Lagged and multi-year losses.** A drought can cut the harvest that follows it, the one after that, or kill trees. A tier that counts only "this season" can miss most of the loss.

This record proposes one strategy for all of them, crop by crop, and the options Pete needs to choose between.

## What the evidence shows

Two literature passes on 16 Dec 2026 (stream B with two research agents; every DOI below checked on Crossref the same day), on top of cc4a-hazards' research note *Hazard windows for perennial and multi-year crops* and the evidence already in `data/evidence_register.csv`.

### Windows

The windows in cc4a-hazards decision 0014 are the best available and are not reopened here. Each is set to cover the stage that sets the next harvest:

| Crop | Drought window (cc4a-hazards 0014) | Heat (cc4a-hazards 0014) |
|---|---|---|
| Arabica coffee | Main-season onset + 200 d (flowering to end of bean filling); second window where both flowerings count | Onset + 240 d (270 d above 1600 m): season mean Tmax above 29.5 °C; crop-year mean Tmin as a continuous index |
| Robusta coffee | Each cycle, onset + 240 d | Same windows: mean T above 28 °C |
| Cocoa | Main dry season of the current crop year (cessation S2 to next onset S1) | Not scored |
| Tea | Kenya: cessation S2 to onset S1 + 30 d; Malawi and southern Tanzania: late dry season and early rains | Not scored (Malawi: heatwave flag only) |
| Banana, plantain | Trailing 12 months | Not scored |
| Sugarcane | Rain-fed: wet season before the crush, or crop year; irrigated share ≥ 0.8: not applied | Irrigated: hot season, days Tmax ≥ 40 °C; rain-fed: not scored |
| Cassava | Annual crop since cc4a-hazards 0024: onset + 30 d to + 240 d | Not scored |

### Loss per unit of hazard

| Crop | Drought | Heat | Confidence |
|---|---|---|---|
| Arabica | No field ky. Ethiopia, 2015/16 El Niño: the 2016 harvest was 17–27 % of 2014's (Morel et al. 2019, E-0558). Uganda and Tanzania model: +2.5 °C with drought cuts 18–32 % (Rahn et al. 2018) | Tanzania: crop-year mean Tmin, about −137 kg/ha per °C, steepest near 16.2 °C (Craparo et al. 2015). Global: season mean VPD above 0.82 kPa and Tmax above 29.2 °C, yield falls fast (Kath et al. 2022) | Low (drought), low–medium (heat) |
| Robusta | No ky. Brazil, 2015/16 (rain 40 % below mean): −37 to −44 % (Venancio et al. 2020, E-0567). Vietnam, mostly irrigated: −6.5 % in drought years (Byrareddy et al. 2021) | South-east Asia, 798 farms: about −14 % per °C of season temperature above an optimum (Kath et al. 2020). Uganda's optimum is warmer, 23–28 °C (cc4a-hazards research note) | Low |
| Cocoa | Brazil 2015/16: potential yield −89 % in the drought, still −83 % nine months later; tree mortality 15 % (Gateau-Rey et al. 2018, E-0563 to E-0566). Sulawesi throughfall exclusion: −10 % over 13 months, −53 % at the first fruiting after (Moser et al. 2010, E-0568). Ghana: under 50 mm in the two driest months gives under 60 % of potential on poor soils (Zuidema et al. 2005 model); drought killed 77–100 % of trees under some shade species (Abdulai et al. 2017). Ghana districts: current-year Nov–Feb rain matters (Albright et al. 2026) | No yield-tested threshold (cc4a-hazards 0014 dropped 32 °C) | Medium for the window, low for the slope |
| Tea | Southern Tanzania: about 2.9 kg/ha made tea lost per mm of soil water deficit (Stephens and Carr 1991, E-0526). Mature tea: annual yield unaffected until the maximum deficit reaches about 400–500 mm, then up to 6.5 kg/ha per mm; young tea 200–250 mm and 22 kg/ha per mm (Nixon et al. 2001). Kenya: Jan–Apr soil moisture and Tmax track national yield (Rigden et al. 2020) | Kenya yields rise with warmth; no heat threshold stands (cc4a-hazards 0014) | Medium (drought, but needs a water balance) |
| Banana, plantain | ky 1.2 in the table. Uganda: −8 to −10 % bunch weight per 100 mm less rain over the 12 months before harvest (van Asten et al. 2011, E-0528); Tanzania, rain-fed against irrigated: −32 % for a highland cultivar (Uwimana et al. 2020, E-0626) | None found for Africa | Medium (drought) |
| Sugarcane | ky 1.2 in the table; Canegro gives 1.10 (E-2015). About 100 kg cane per mm of crop water use (Carr and Knox 2011) | k 0.0001 per degree day above 30 °C over the crop year, irrigated (E-2014) | Low |
| Cassava | ky 1.2 (E-0537). Stage matters and the evidence conflicts: early stress small in Brazil (El-Sharkawy 2007), late-bulking stress severe in the subtropics (Baker 1989) | Deliberate zero in the table (E-0500, E-0516) | Low–medium |

### Lagged and multi-year effects

- **No study splits one drought's loss between harvest t and harvest t + 1** for coffee, cocoa or tea. Both agents looked; neither found one.
- **What is known:**
  - Cocoa: losses run on for at least nine months, and drought can kill trees (Gateau-Rey et al. 2018; Abdulai et al. 2017). Previous-year radiation predicts yield (Asante et al. 2021).
  - Coffee: the 2015/16 drought cut the next harvest (Morel et al. 2019). Coffee also bears biennially, but the effect in a large panel was small and not significant (Xiao et al. 2025, E-0559).
  - Tea: mature tea makes up most of a dry-season loss once the rains return (Nixon et al. 2001), so the loss stays mostly in the same year.
  - Banana: the hand number is fixed at bunch initiation, months before harvest (Turner et al. 2007); the 12-month window already holds that lag (van Asten et al. 2011).
  - Other tree crops: almond yield fell only after two successive dry years (Esparza et al. 2001); oil palm yield depends on rain 8 to 31 months earlier (Oettli et al. 2018).
- **FAO's single seasonal ky is not designed for trees and vines.** FAO 66 gives them a separate chapter, and deficit-irrigation work shows the response depends on stage (Fereres and Soriano 2006). The FAO chapter was not read in full (PDF only).

### Index insurance

No published African index product for coffee, cocoa or tea gives its trigger and exit values, or tests them against yields. Uganda's coffee product uses relative evapotranspiration over the growing season (van Asseldonk et al. 2020, read in part). Vietnamese robusta growers asked for cover in the three months after blossom (Lan et al. 2024). Neither offers a ready tier rule.

## Recommended strategy (Pending expert review)

1. **Windows: use cc4a-hazards 0014 as they stand.** Each window covers the stage that sets one harvest, so most of the "lag" is already inside the window. Coffee's flowering-to-bean-filling window, for example, ends at the harvest it damages.
2. **Tiers are loss-defined, as for the annual crops (decision 0014).** A crop's moderate, severe and extreme edges are the hazard values at which its own loss function gives 10, 25 and 50 %, in its own window. Thresholds come out of the function. They are not chosen separately, so a perennial tier means the same loss as an annual one.
   - **Sugarcane heat (k 0.0001):** edges at 1,054, 2,877 and 6,931 crop-year degree days. Only moderate falls inside the valid range (2,200), and no estate reaches it today (Richard Toll about 850). That is the honest result: the function says cane heat losses are small.
   - **Sugarcane, banana and plantain drought (ky 1.2):** edges at a shortfall of 8.3, 20.8 and 41.7 % of the requirement over the crop's window.
   - **Robusta heat, if Pete accepts a proxy slope (option 3b):** about 14 % per °C above 28 °C, in the log form, gives edges at 0.7, 1.9 and 4.6 °C above 28 °C season mean temperature.
3. **Each harvest gets its own tier; losses are not summed across years.** A drought scored in the window of harvest t sets harvest t's tier. Where the evidence shows a carry-over into harvest t + 1, the crop's row carries a carry-over share (λ), and harvest t + 1 gets a second, lagged tier at λ times the first loss. λ is 0 until a study gives a value. No study does yet, so in practice there is one tier per harvest for now.
4. **Tree death is not a yield tier.** Where drought kills trees (cocoa; young tea), the loss is a stock loss that lasts years. It is flagged (`perennial_damage`) at the extreme tier for cocoa and young tea, and reported beside the tier, not inside it.
5. **Crops with no loss function (arabica, robusta, cocoa, tea) get hazard tiers but no loss estimate yet.** The tier marks how unusual the season is: the 10th, 5th and 2nd percentile of the window's rainfall or water-balance index, against the cell's own 1981–2025 record. The loss is "not estimated", as for the other deferred rows (decision 0013). This lets the pipeline score them now without inventing a loss.
6. **Cassava stays with the annual crops** (cc4a-hazards 0024), with a fixed reference harvest age of 12 months. Yield climbs steeply after 12 months (El-Sharkawy 2007), so a loss measured at a later harvest is not comparable.

## Options for Pete

One decision at a time; the order is the order the pipeline needs them.

1. **Lagged losses.**
   - **A (recommended):** one tier per harvest, from the window that sets it. A lagged second tier only where λ comes from evidence (none yet).
   - **B:** sum the loss over all the harvests a hazard affects and tier the total. This captures multi-year loss, but needs λ now, and no study gives it.
   - **C:** a rolling two-year hazard index (two successive dry seasons). It fits almond, but there is no African tree-crop evidence for it.
2. **How tier edges are set.**
   - **A (recommended):** loss-defined, from the crop's loss function (as decision 0014 does for annual crops).
   - **B:** fixed hazard percentiles for every perennial (10th, 5th, 2nd). Simple, but the tiers then mean different losses for different crops.
3. **Crops with no loss function (arabica, robusta, cocoa, tea).**
   - **A (recommended, interim):** percentile hazard tiers with the loss "not estimated" (point 5 above). Loss functions to follow from B or C.
   - **B:** proxy slopes from event and panel studies, low confidence:
     - Robusta heat: −14 % per °C above 28 °C (Kath et al. 2020, an Asian slope at the Ugandan optimum).
     - Coffee drought: ky about 1 (Brazil 2015/16: −37 to −44 % with rain 40 % below mean).
     - Tea drought: Nixon's breakpoint (400–500 mm deficit), once a water balance exists.
     - Cocoa drought: a dry-season rule from Zuidema et al. (2005).
   - **C:** crop-model runs by the crop-model session, all on the project's weather: CAF2007 or DynACof for arabica, Kouadio's robusta model, CASE2 for cocoa, CUPPA-Tea for tea. These give functions on project weather, as for groundnut and cane, but take weeks.
4. **Tree damage.** Flag it beside the tier (recommended), or leave it out until a loss rule for tree stock exists.
5. **Sugarcane tier thresholds.** Take the loss-defined edges above (recommended: no new thresholds needed). The alternative is a days-above-40 °C count from cc4a-hazards 0014 as the heat tier; that is a hazard count with no loss link.

## Consequences (the recommendation was accepted in full)

- `build.py` gets tier rows for sugarcane heat from its own function once the cane season distribution exists (cc4a-hazards cane windows, then decision 0014's loss-defined build). That removes the "without tier rows" entry of 16 Dec 2026.
- The crop-model session's runs for the four tree crops are queued after its yield check, possibly on the project servers (ruling 3).
- The pipeline needs a percentile tier for crops with no function, a `perennial_damage` flag, and per-harvest bookkeeping for crops with two harvests a year (robusta; arabica where both flowerings count).
- Tea's drought tier waits for a water balance (cc4a-hazards 0014 "Not decided" 3); until then, dry-season rainfall percentiles stand in.
- The four tree crops keep `deferred_perennial` loss rows until option 3B or 3C gives a function. Each such function is a separate ruling.

## Not decided

1. λ for any crop. It needs a study that follows one drought through two harvests.
2. Whether the percentile tiers (option 3A) should use rainfall alone or a water balance where one exists.
3. How to weight two harvests a year into one annual figure (cc4a-hazards 0014 has placeholder weights for Kenya and Uganda).
4. Whether heat enters at all for cocoa, tea, banana and rain-fed cane. Today the evidence says no.

## Amendment, 16 Dec 2026: no coffee heat tiers yet

Pete, 16 Dec 2026 (relayed by the orchestrator): "Wait for models". Arabica and robusta get no heat tiers for now, neither percentile tiers nor tiers from the proxy slope of option 3B. Their interim percentile drought tiers (ruling 3, option A) stay. The crop-model session starts arabica on DynACof, drought first, and will add a direct heat response later as a separately labelled variant, drawing on the coffee temperature evidence already cited here (Craparo et al. 2015; Kath et al. 2022). The heat loss rows stay `deferred_perennial`; a heat function from those runs will be a separate ruling.

## Amendment, 17 Dec 2026: sugarcane heat tiers from its function

Pending expert review.

**Ruling.** The orchestrator asked Pete whether cane should follow the same rule as every other crop: a moderate row from the function, with severe and extreme recorded as "not reached within the valid range". The alternative was no tier rows, which stream B had recommended. His answer, typed on 17 Dec 2026 and relayed by the orchestrator: "Same rule (Recommended)". On the first version of the question he had typed: "We need a system - do we not have a loss function for cane/sugar?"

**Edges.** The function is k = 0.0001 per degree day above 30 °C over the crop year (high k 0.0003, low k 0; E-2014), and loss = 1 − exp(−k × DD). It reaches the decision 0014 edges at:

| Loss edge | Crop-year DD at central k | At high k | Within the valid range (≤ 2,200 DD)? |
|---|---|---|---|
| 10 % (moderate) | 1,053.6 | 351.2 | Yes |
| 25 % (severe) | 2,876.8 | 958.9 | No |
| 50 % (extreme) | 6,931.5 | 2,310.5 | No |

At the valid maximum (2,200 DD, the hottest Canegro run) the central loss is 19.7 %.

**Rows (`data/hazard_loss_rule.csv`):**

- **Moderate:** band from 1,054 DD (the 10 % edge, rounded up) to 2,200 DD (`valid_metric_max`), with the centre at the band's midpoint, 1,627 DD. `hazard_loss` then gives a central loss of 15 %. The low end is 0 %: the low k is 0, read at 1,054. The high end is 48 %: the high k 0.0003 (Numan), read at 2,200.
  - No cane season distribution enters the band: no estate reaches it today. Richard Toll, the hottest, has about 850 DD. In the hazard pipeline's perennials store, weighted by irrigated share, 0.24 % of Sahel crop-years reach 1,054. So the band is the loss-defined interval, not the p25 to p75 of seasons used for the annual crops.
- **Severe and extreme:** rows with empty bands. An empty band marks a tier as not reached within the valid range. `build.py` writes no `hazard_loss` row for it.
  - `build.py --check` accepts the mark only where the function's central loss at `valid_metric_max` stays below the tier's loss edge (decision 0014 point 1). It lists those tiers under `tiers_not_reached_within_valid_range`.
  - A cane crop-year above 2,200 DD is outside the function's range. The pipeline flags it (`heat_beyond_valid_range`); it is not tiered.

This removes sugarcane heat from `loss_functions_without_tier_rows`. It supersedes the first consequence above, which waited for a cane season distribution. The hazard pipeline's perennials stage (cane crop-year DD30) uses the same edges.

The moderate band's upper end and the severe and extreme rows were changed on 18 Dec 2026 (next amendment).

## Amendment, 18 Dec 2026: sugarcane crop-years above the valid range

Pending expert review.

**Ruling.** The rows of 17 Dec left cane crop-years above 2,200 DD without a tier. For every other crop, cc4a-hazards decision 0022 keeps seasons beyond a function's valid range. The orchestrator asked Pete which treatment cane should have: "Same as other crops" or "No tier". His answer, typed on 18 Dec 2026 and relayed by the orchestrator: "Same as other crops (Recommended)".

**What decision 0022 says, applied to cane.** A season outside the range "keeps its loss estimate, at low confidence. It is neither dropped nor clipped to the limit, and the function is not changed beyond the range" (point 5). The pipeline flags it (`beyond_valid_range` = 1, above the maximum) on the row's own metric, crop-year degree days (point 1). Under decision 0014 a tier is a band of predicted loss, so a crop-year is tiered by the loss the function gives it, extrapolated where it lies above 2,200 DD. Severe and extreme are therefore reached beyond the valid range, at 2,876.8 and 6,931.5 DD.

The question card put this as "the highest tier the function reaches, flagged as outside the valid range and low confidence". Read as the highest tier reached *within* the valid range (moderate), that would clip the tier at the limit, which 0022 point 5 rules out. The rows follow 0022.

**Rows (`data/hazard_loss_rule.csv`).** Each band runs from its tier's loss edge at the central k to the next edge, with the central value at the band centre. Low losses are 0 % (low k 0); high losses use the high k 0.0003 at the band's upper end.

| Tier | Band, crop-year DD | Central at | Central loss | Low–high | Within the valid range (≤ 2,200)? |
|---|---|---|---|---|---|
| Moderate | 1,054–2,877 | 1,965.5 | 18 % | 0–58 % | Up to 2,200; the rest (37 % of the band) beyond |
| Severe | 2,877–6,932 | 4,904.5 | 39 % | 0–88 % | No |
| Extreme | 6,932 (edge only) | 6,932 | 50 % | 0–88 % | No |

- The extreme tier has no upper edge, so its band is the edge itself. Its central loss, 50 %, is the least an extreme crop-year loses. Its high loss equals the severe one, because both are read at 6,932.
- Moderate was 1,054–2,200 with the centre at 1,627 (central loss 15 %, high 48 %). It now runs to the severe edge, as moderate does for any crop tiered by loss.
- All three rows keep low confidence, the cane function's own. Under 0022 a season beyond the range is low confidence in any case.
- The empty-band "not reached" mark of 17 Dec, and its `build.py` check, are removed. Every crop again has one `hazard_loss` row per tier.
- No cane crop-year reaches the moderate edge today (Richard Toll about 850 DD; 0.24 % of irrigated-share-weighted Sahel crop-years reach 1,054). Severe needs about 7.9 degree days above 30 °C on every day of the year, so these rows matter only for warming scenarios.

The hazard pipeline already flags these crop-years as above the maximum and keeps their degree days. Its perennials stage tiers them by the same edges, with no tier cut at 2,200.

## Amendment, 21 Dec 2026: arabica heat function offered, flagged

Pending expert review.

**Ruling.** The orchestrator put a card to Pete: "Arabica heat function is built (Kath VPD threshold, TerraClimate level + pipeline change). It holds at 6 of 7 sites up to +2 °C; not Mbimba. Loss at +2 °C: 0.11 (Lyamungu) to 0.39 (Jimma). Offer it to the loss tables now?" The option note he saw: "Goes into the loss tables for 6 sites up to +2 °C, marked 'Pending expert review', lower bound beyond +2 °C, nothing for Mbimba." His answer, 21 Dec 2026: "Offer now, flagged". This supersedes the amendment of 16 Dec 2026 ("Wait for models") for arabica heat only. Robusta heat stays `deferred_perennial`.

**Where it comes from.** The crop-model session built it as the empirical variant Pete chose on 20 Dec 2026 (cc4a-crop-models decision 0002, commit 44d7bab; range updated at 0be3724). It is a field relationship applied at site weather, not a crop model. Kath et al. (2022) fitted a threshold of 0.82 kPa in growing-season mean VPD to national FAO yields. The slopes were read by eye from Fig. 2 of the authors' preprint; the published text was not read. The site VPD level is TerraClimate v1.1 (Abatzoglou et al. 2018), the product the threshold was fitted on, and the change under warming comes from the pipeline (corrected CHIRTS-ERA5 with a NASA POWER dewpoint), at constant relative humidity.

**What was entered.**

- `data/loss_functions.csv`, `coffee_arabica` heat: form `vpd_threshold`, a new form. Relative yield = 1 − 1.1 × (VPD − 0.82) below 0.82 kPa and 1 − 4.6 × (VPD − 0.82) from 0.82 to 0.94 kPa, against the yield at the threshold. VPD above 0.94 kPa, where the paper's data end, is held at 0.94. Low, central and high are equal: the slopes are figure readings with no stated range (good to perhaps ±20 %). Basis own, confidence low, Pending expert review.
- `data/definitions.csv`: the `vpd_threshold` level of `loss_form`. `build.py` evaluates the form in `loss_at`, checks its break and second slope as for `exp_dd_two_slope`, and never falls back to the general heat bands, which are in degree days.
- Evidence E-2016 (Kath et al. 2022, source S-KATH2022) and E-2017 (the crop-model session's application at six sites, source S-CC4A-MDEC0002). Sources S-KATH2022, S-ABATZOGLOU2018 and S-CC4A-MDEC0002, with licence rows for the two published ones.
- The offer rows, copied unchanged: `analysis/arabica_heat/heat_offer_rows.csv`, with a README.

**Sites and losses.** Six sites: Jimma, Awada, Ruiru, Buginyanya, Rubona and Lyamungu. Loss at +1 / +2 °C, against today's mean yield: Jimma 20 / 39 %, Awada 12 / 29 %, Ruiru 6 / 18 %, Buginyanya 8 / 21 %, Rubona 7 / 20 %, Lyamungu 5 / 11 %. Nothing for Mbimba: its baseline is above 0.94 kPa in 83 % of seasons.

**Range.** First ruled as valid up to +2 °C at all six sites, with a lower bound beyond. Replaced the same day by the VPD rule; see the next amendment.

**Caveats.** Empirical, not a crop model. Slopes read from the preprint figure. Threshold fitted on TerraClimate v1.0, level here from v1.1, so Jimma (0.814 kPa) counts as on the threshold. A national, production-weighted curve applied at single points. Uganda and Rwanda are not in the paper; their sites use the calendar year.

**Not done.**

- No heat tiers yet. Coffee has no heat thresholds or tier bands, so the row has no `hazard_loss` rows and `build.py --check` lists it under `loss_functions_without_tier_rows`. Loss-defined tiers (option 2) need the pipeline's VPD per season at each coffee cell, and are a separate ruling.
- Arabica drought is not offered. Its row stays `deferred_perennial`, with the interim percentile drought tiers.

## Amendment, 21 Dec 2026: arabica heat valid range set by a VPD rule

Pending expert review.

**Ruling.** After the function was entered, the orchestrator put a card to Pete: "M's VPD rule ("valid while under a third of seasons exceed 0.94 kPa") matches the judged ranges at 4 sites; Jimma comes out +1.5 °C (one season short of +2), Lyamungu +5 °C, Mbimba out. Mappable once H's AgERA5 VPD exists. Use it as the arabica valid range?" The option note he saw: "One rule that maps across Africa; 'Pending expert review'. Table moves from +2 °C to per-place limits once gridded VPD exists; until then site rows follow the rule." His answer, 21 Dec 2026: "Adopt VPD rule, flagged (Recommended)". This replaces the +2 °C range of the amendment above and settles the crop-model session's +3 °C judgement at four sites.

**The rule**, as the crop-model session words it (cc4a-crop-models decision 0002, commit 0be3724): valid while under a third of growing seasons (this and last season averaged, 1991–2020) have VPD above 0.94 kPa, where the paper's data end; beyond that a lower bound (VPD held at 0.94 kPa). The crop-model session tested five rules fixed before looking; this one (its R1) gives the ranges it had judged by hand at four sites.

**At the six sites:** Jimma +1.5 °C (at +2 °C exactly 10 of 30 seasons pass 0.94 kPa, a third, not under it), Awada +2, Ruiru, Buginyanya and Rubona +3, Lyamungu +5. Mbimba is out under every rule tested.

**What changed.**

- `data/loss_functions.csv`, `coffee_arabica` heat: `valid_basis` states the rule, the ruling and the site limits; the note's range sentence now points to the rule. Form, parameters and `valid_metric_max` (0.94 kPa) are unchanged.
- Evidence E-2017: the finding states the rule and the site limits; the locator and source S-CC4A-MDEC0002 point to commit 0be3724.
- `analysis/arabica_heat/heat_offer_rows.csv`: replaced by the commit 0be3724 copy. Still 48 rows, no Mbimba, losses identical. Against the +2 °C hold, Jimma +2 °C becomes a lower bound, and Lyamungu +3 to +5 °C become valid.

**Later.** Once the pipeline's gridded VPD exists, the same rule gives a limit for each place instead of each site. The VPD it maps should be on the same footing as the delta method used here.

## Amendment, 23 Dec 2026: caveat on the arabica rows at Ruiru and Lyamungu

**Ruling.** Pete, 23 Dec 2026, relayed by the orchestrator. The card asked: "Public arabica rows for Ruiru and Lyamungu: add a caveat now?" The choices were to add a caveat or to pull both sites. He typed **"Yes, add caveat"**. The rows stay. No loss value, flag, confidence or status changes.

**Caveat.** At Ruiru (Kenya) and Lyamungu (Tanzania) the losses in `analysis/arabica_heat/heat_offer_rows.csv` are likely underestimated. The cause and size are under review. Pending expert review. Two public reasons:

1. **Scale.** The function was fitted on national growing-season VPD, built from TerraClimate with coffee mapping data and FAOSTAT national yields. Kath et al. (2022) name MapSPAM in their Data availability statement. E-2016, read from the Supplementary Information, records the weighting by coffee production. The paper's Methods are behind a paywall and were not read.

   Each site series, by contrast, is one TerraClimate grid cell at a research station. A station cell need not match the national coffee-area value the threshold was fitted on. Today's site values are Ruiru 0.703 kPa and Lyamungu 0.528 kPa, both well below the 0.82 kPa threshold. So the rows show little or no loss there until large warming.
2. **Tanzanian yield record.** Craparo et al. (2015) find that night-time temperature (Tmin) was the main climate driver of falling arabica yields in the northern Tanzanian highlands from 1961 to 2012. They report losses of 137 ± 16.87 kg/ha per 1 °C rise in Tmin. The rows give Lyamungu a 5.1 % loss at +1 °C. For that to equal 137 kg/ha, yields would need to be about 2,700 kg/ha. That is several times the national-scale yield of about 640 kg/ha at the threshold in Kath et al. Fig. 2 (E-2016). The Tanzanian record therefore implies much larger losses at Lyamungu than these rows.

**Where the caveat is:**
- the `note` of the 16 Ruiru and Lyamungu rows of `heat_offer_rows.csv`;
- the arabica heat row of `data/loss_functions.csv`;
- `analysis/arabica_heat/README.md`.

## Amendment, 25 Dec 2026: sugarcane hot crop-year share recounted on the onset v4 stores

The sugarcane heat notes cite the share of crop-years at or above the 10 % edge (1,054 degree days) from the Sahel perennials store 426e325e22def2e1. After cc4a-hazards' onset v3 and v4 changes (its decisions 0042 and 0044; v4: Pete, 25 Dec 2026, "Yes, 0.8") it was recounted by stream B on 25 Dec 2026.

- **Method, reproduced first.** Crop-years of `crop_year_degree_days` (sine degree days above 30 °C from season-1 onset over 365 days) at or above 1,053.6, weighted by MapSPAM 2020 sugarcane physical area times `cane_irrigated_share`. This gives 0.24 % on 426e325e22def2e1, the figure in the notes.
- **Sahel:** 0.24 % on 2bb040ce5bb3ea9f (onset v3), 965e99ba27434cd5 (calendar v15) and 8e609d08b62cf673 (onset v4). Unchanged. Hottest crop-year 1,282 degree days.
- **Kenya** (perennials 4e3780992d0b6933, onset v4; also af44825083a87b03): 0.00 %. Hottest crop-year 889 degree days.
- The sugarcane bands are loss-defined from the function and do not depend on the share; no value changed. Notes updated in `data/hazard_loss_rule.csv`.

## References

All DOIs checked on Crossref on 16 Dec 2026; title and first author matched. "Read" is what stream B or its research agents read. Works already in the evidence register are cited by their E-number in the tables above and are not repeated here unless used beyond that.

- Abatzoglou JT, Dobrowski SZ, Parks SA, Hegewisch KC (2018). TerraClimate, a high-resolution global dataset of monthly climate and climatic water balance from 1958–2015. *Scientific Data* 5: 170191. <https://doi.org/10.1038/sdata.2017.191> Checked on Crossref on 21 Dec 2026; licence CC BY 4.0. Used for the 21 Dec amendment (TerraClimate v1.1 data, CC BY 4.0, Zenodo doi:10.5281/zenodo.23961197). Read: via cc4a-crop-models decision 0002.
- Abdulai I, Vaast P, Hoffmann MP, Asare R, Jassogne L, Van Asten P and others (2017, issue 2018). Cocoa agroforestry is less resilient to sub-optimal and extreme climate than cocoa in full sun. *Global Change Biology* 24: 273–286. <https://doi.org/10.1111/gcb.13885> Read: abstract.
- Albright AL, Berkoh-Oforiwaa R, Huybers P (2026). Rainfall extremes drive cocoa yield losses across the tropics. *PNAS* 123: e2606123123. <https://doi.org/10.1073/pnas.2606123123> Read: via cc4a-hazards 0014 (full text there).
- Ali FM (1969). Effects of rainfall on yield of cocoa in Ghana. *Experimental Agriculture* 5: 209–213. <https://doi.org/10.1017/S0014479700004452> Read: abstract.
- Asante PA, Rozendaal DMA, Rahn E, Zuidema PA, Quaye AK, Asare R and others (2021). Unravelling drivers of high variability of on-farm cocoa yields across environmental gradients in Ghana. *Agricultural Systems* 193: 103214. <https://doi.org/10.1016/j.agsy.2021.103214> Read: abstract.
- Baker G, Fukai S, Wilson G (1989). The response of cassava to water deficits at various stages of growth in the subtropics. *Australian Journal of Agricultural Research* 40: 517–528. <https://doi.org/10.1071/AR9890517> Read: abstract.
- Byrareddy V, Kouadio L, Mushtaq S, Kath J, Stone R (2021). Coping with drought: lessons learned from robusta coffee growers in Vietnam. *Climate Services* 22: 100229. <https://doi.org/10.1016/j.cliser.2021.100229> Read: abstract.
- Carr MKV, Knox JW (2011). The water relations and irrigation requirements of sugar cane (*Saccharum officinarum*): a review. *Experimental Agriculture* 47: 1–25. <https://doi.org/10.1017/S0014479710000645> Read: abstract.
- Craparo ACW, Van Asten PJA, Läderach P, Jassogne LTP, Grab SW (2015). *Coffea arabica* yields decline in Tanzania due to climate change: global implications. *Agricultural and Forest Meteorology* 207: 1–10. <https://doi.org/10.1016/j.agrformet.2015.03.005> Read: via cc4a-hazards 0012.
- El-Sharkawy MA (2007). Physiological characteristics of cassava tolerance to prolonged drought in the tropics: implications for breeding cultivars adapted to seasonally dry and semiarid environments. *Brazilian Journal of Plant Physiology* 19: 257–286. <https://doi.org/10.1590/S1677-04202007000400003> Read: full text (HTML, most of it).
- Esparza G, DeJong TM, Weinbaum SA, Klein I (2001). Effects of irrigation deprivation during the harvest period on yield determinants in mature almond trees. *Tree Physiology* 21: 1073–1079. <https://doi.org/10.1093/treephys/21.14.1073> Read: abstract.
- Fereres E, Soriano MA (2006, issue 2007). Deficit irrigation for reducing agricultural water use. *Journal of Experimental Botany* 58: 147–159. <https://doi.org/10.1093/jxb/erl165> Read: abstract.
- Kath J, Byrareddy VM, Craparo A, Nguyen-Huy T, Mushtaq S, Cao L and others (2020). Not so robust: robusta coffee production is highly sensitive to temperature. *Global Change Biology* 26: 3677–3688. <https://doi.org/10.1111/gcb.15097> Read: abstract.
- Kath J, Craparo A, Fong Y, Byrareddy V, Davis AP, King R and others (2022). Vapour pressure deficit determines critical thresholds for global coffee production under climate change. *Nature Food* 3: 871–880. <https://doi.org/10.1038/s43016-022-00614-8> Read: abstract; preprint via cc4a-hazards. Checked again on Crossref on 21 Dec 2026 (authors, title, volume 3, issue 10, pages 871–880). For the 21 Dec amendment: Supplementary Information and the authors' preprint read by the crop-model session (cc4a-crop-models decision 0002); the published main text was not read.
- Lan L, Mushtaq S, Wang Q, Barlis A, Deniau A, Byrareddy VM and others (2024). Are Vietnamese coffee farmers willing to pay for weather index insurance? *International Journal of Disaster Risk Reduction* 100: 104185. <https://doi.org/10.1016/j.ijdrr.2023.104185> Read: abstract.
- Morel AC, Demissie S, Gonfa T, Mehrabi Z, Rifai S, Hirons MA and others (2024). Landscape and management influences on smallholder agroforestry yields show shifts during a climate shock. *Agriculture, Ecosystems & Environment* 366: 108930. <https://doi.org/10.1016/j.agee.2024.108930> Read: abstract.
- Nixon DJ, Burgess PJ, Sanga BNK, Carr MKV (2001). A comparison of the responses of mature and young clonal tea to drought. *Experimental Agriculture* 37: 391–402. <https://doi.org/10.1017/S001447970100309X> Read: abstract.
- Obahoundje S, Tilahun SA, Schmitter P (2026). Climate–yield interactions in West Africa: machine learning insights for cocoa production. *PLOS Climate* 5: e0000970. <https://doi.org/10.1371/journal.pclm.0000970> Read: full text (HTML, most of it). Projects 5–10 % losses in drought years (SPI ≤ −1); conflicts with Albright et al. (2026) on drought against heavy rain.
- Oettli P, Behera SK, Yamagata T (2018). Climate based predictability of oil palm tree yield in Malaysia. *Scientific Reports* 8: 2271. <https://doi.org/10.1038/s41598-018-20298-0> Read: full text (HTML).
- Rahn E, Vaast P, Läderach P, van Asten P, Jassogne L, Ghazoul J (2018). Exploring adaptation strategies of coffee production to climate change using a process-based model. *Ecological Modelling* 371: 76–89. <https://doi.org/10.1016/j.ecolmodel.2018.01.009> Read: abstract.
- Rigden AJ, Ongoma V, Huybers P (2020). Kenyan tea is made with heat and water: how will climate change influence its yield? *Environmental Research Letters* 15: 044003. <https://doi.org/10.1088/1748-9326/ab70be> Read: via cc4a-hazards 0014 (full text there).
- Steduto P, Hsiao TC, Fereres E, Raes D (2012). *Crop yield response to water.* FAO Irrigation and Drainage Paper 66. FAO, Rome. No DOI. Read: the tree-and-vine chapter only through a search summary (PDF not opened).
- Turner DW, Fortescue JA, Thomas DS (2007). Environmental physiology of the bananas (*Musa* spp.). *Brazilian Journal of Plant Physiology* 19: 463–484. <https://doi.org/10.1590/S1677-04202007000400013> Read: full text (HTML, in part).
- van Asseldonk M and others (2020). Adoption and preferences for coffee drought index-based insurance in Uganda. *Studies in Agricultural Economics*. <https://doi.org/10.7896/j.2053> Read: introduction and search summary. DOI title matched on Crossref, which lists no authors; first author from the article page.
- Zuidema PA, Leffelaar PA, Gerritsma W, Mommer L, Anten NPR (2005). A physiological production model for cocoa (*Theobroma cacao*): model presentation, validation and application. *Agricultural Systems* 84: 195–225. <https://doi.org/10.1016/j.agsy.2004.06.015> Read: via cc4a-hazards research note (full text there).
- Evidence register rows cited above: E-0500, E-0516 (cassava heat), E-0526 (Stephens and Carr 1991, tea), E-0528 (van Asten et al. 2011), E-0537 (cassava ky), E-0558 (Morel et al. 2019), E-0559 (Xiao et al. 2025), E-0563 to E-0566 (Gateau-Rey et al. 2018), E-0567 (Venancio et al. 2020), E-0568 (Moser et al. 2010), E-0626 (Uwimana et al. 2020), E-2014, E-2015 (Canegro, crop-model session C17).
