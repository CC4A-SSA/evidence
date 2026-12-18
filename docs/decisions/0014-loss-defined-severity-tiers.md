# 0014 Severity tiers defined by predicted loss, not by the hazard

**Status:** Accepted, 18 Dec 2026. Pete was asked, in the orchestrator session: "Decision 0014 (loss-defined hazard tiers: 10 / 25 / 50 % loss) is still marked Draft, and the public definitions table still shows the old threshold tiers. Accept 0014 now?" His answer, typed on 18 Dec 2026 and relayed by the orchestrator: "Accept and update table (Recommended)". The stress-level rows of `data/definitions.csv` now give the loss-defined tiers. Pending expert review. The items under "Before 0014 leaves Draft" that are not struck through stay open after acceptance; drought tiers are loss-defined for every crop since 18 Dec 2026 (Pete, "Drought now, heat later (Recommended)"); heat tier losses, except sugarcane's (decision 0017), are still taken at the hazard-threshold bands of decision 0001 until the pipeline delivers degree days. History: Draft, 9 Dec 2026. Direction confirmed by Pete, 9 Dec 2026 (see below). Bands decided by Pete, 9 Dec 2026: 10 / 25 / 50 % (point 1). Maize degree-day basis decided by Pete, 9 Dec 2026: Lobell's basis (point 9). Sorghum heat keeps a wide, approximate flowering window, not whole season (Pete, 9 Dec 2026). Window 0.5–0.9 of the crop cycle, sine degree days above 32.5 °C, rescaled rate k 0.025 (Pete, 10 Dec 2026; interim, low confidence; point 9). Pearl millet heat counted over the crop's own cycle (Pete, 10 Dec 2026; point 9). Still open before this record leaves Draft: see "Before 0014 leaves Draft". Nothing in the tiers or cc4a-hazards has changed yet. In loss_functions only the sorghum, pigeon pea and pearl millet heat rows changed (10 Dec 2026), with sorghum and pigeon pea tier bands of their own in hazard_loss_rule; the rebuild order is in point 10. Drafted by stream B at the orchestrator's request. It would amend decisions 0001 (tiers), 0002 point 3 (tier losses derived from the function) and 0009 sections 1–2 (heat day rule, compound class). The orchestrator checked Pete's words in the session where he typed them.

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

## Decision (direction and bands decided by Pete, 9 Dec 2026; the rest proposed; Pending expert review)

### 1. Loss bands

**Decided (Pete, 9 Dec 2026, in the orchestrator session; Pending expert review):** loss bands **10 / 25 / 50 %**. Pete's answer to "Which loss bands? 10 / 25 / 50 % (recommended) or 10 / 30 / 50 %", given after the verdict table of 1a: "10 / 25 / 50".

| Tier | Predicted loss L |
|---|---|
| none | L < 10 % |
| moderate | 10 % ≤ L < 25 % |
| severe | 25 % ≤ L < 50 % |
| extreme | L ≥ 50 % |

- **"None" means "predicted loss under 10 %", not "no loss".** A season can carry a small predicted loss and still be tiered none.
- **Considered and not adopted:**
  - 0.5 / 25 / 50 (B1, the first proposal);
  - 10 / 30 / 50 (the compensation-law level for "severe");
  - 5 / 25 / 50 (the GEOGLAM global floor);
  - 10 / 30 / 80 (Chinese disaster-statistics levels).
  - Their tier changes against B1 are in 1a.

**The evidence behind each choice, and where there is none (Pending expert review; full table and references in 1a):**

| Choice | Evidence for (named sources) | Strength | What has no source |
|---|---|---|---|
| Floor at 10 % | GEOGLAM Crop Monitor for Early Warning: first loss class ("poor") starts 10 % below the 5-year average. Lesk et al. 2016: national cereal loss about 9–10 % in drought and heat years. Ray et al. 2015: year-to-year yield SD 13–22 %, so 10 % is about half an SD. Weaker: USDA area add-on cover pays from 10 % loss; India PMFBY's highest indemnity level starts at 10 % shortfall (insurer page only) | Supported | Exactly 10 % rather than 5 %: GEOGLAM's global scheme starts at 5 %, Kim et al. 2019 put the average drought event at 3–8 %. The choice of 10 % within 5–10 % is ours |
| Edge at 25 % | GEOGLAM (both schemes): "failure" at 25 % or more below average. Mann et al. 2019 (Ethiopia): "substantial" loss at 25 % or more. Indirect: FAO ky turns WRSI 80 into 25 % maize loss | Supported | Choosing exactly 25 % over 30 % is a project choice inside the range the sources span. Aid rules cluster at 30 % (old EU rule, EU state aid, US disaster designation, Chinese "damaged area"); the EU now uses 20 % |
| Edge at 50 % | US aid for uninsured crops (7 CFR 1437) and catastrophic insurance (7 CFR 402.4) pay above 50 % loss. Indirect: the WRSI failure line (below 50) read through ky gives about 62 % maize loss | Weak | **50 % is mostly a project convention.** No crop-class or early-warning scheme found has a class above 25 %. The only direct support is US compensation rules |
| One band set for all crops and both hazards | GEOGLAM, the EU and US rules, and Leng and Hall 2019 all apply one set of classes to every crop | Supported (by absence of any crop- or hazard-specific scheme) | No source tests whether one set suits both drought and heat. The literature's alternative is crop-relative floors in SD or percentile units (Vogel et al. 2021, Kamali et al. 2022), not adopted |

**No source defines loss the way we do.** Our L is the loss from one hazard against the crop's unstressed expected yield. GEOGLAM compares with the last 5 years' average yield, which already contains the average stress. Compensation rules use average or approved yield and losses from all causes. So the **levels transfer, but their meanings do not exactly**.

**Limits of the evidence:**
- **Read as abstract only:** Lesk et al. 2016, Mann et al. 2019, Mulungu et al. 2026, Tian and Boken 2005. Kim et al. 2019's per-crop figures come from the publisher's press page.
- **Not read:** Verdin and Klaver 2002 (the publisher page refused). The WRSI classes come from USGS and World Bank pages instead.
- **Legal texts:** the EU and US texts were read on mirror sites (legislation.gov.uk, lawplayer.com, Cornell LII), because EUR-Lex and eCFR answered automated reads with bot checks, which were not bypassed. They still need a human check on the official pages.
- **PDF-only sources, not read:** the IPC manual, the Cadre Harmonisé manual, India's PMFBY guidelines, and African Risk Capacity's trigger notes. No African national law with a % crop-loss threshold was found on open pages.
- **China:** the 10 % "affected area" class, often quoted with the 30 % and 80 % classes, was not confirmed on any open page.
- **GEOGLAM global page:** it contradicts itself on where "poor" ends (5–10 % in the class definition, 5–25 % in the introduction). The early-warning page, which the floor and 25 % edge rest on, is consistent.

**Why the first proposal (0.5 % floor) was dropped:**
- No source supports a floor near 0.5 %; it was a numerical choice.
- Its only basis was continuity with today's maize drought tiers, whose "none" edge sits at 100 % of the rainfall requirement, i.e. zero loss.
- Continuity alone did not outweigh the sources, which put the first loss class at 5–10 %.

**Record of the options as first drafted:**

| Tier | Option B1 (not adopted) | Option B2 (**decided**, Pete, 9 Dec 2026) |
|---|---|---|
| none | L < 0.5 % (numerical floor) | L < 10 % |
| moderate | 0.5 % ≤ L < 25 % | 10 % ≤ L < 25 % |
| severe | 25 % ≤ L < 50 % | 25 % ≤ L < 50 % |
| extreme | L ≥ 50 % | L ≥ 50 % |

**Why 25 and 50 (first draft, before the literature check):**
- For maize drought, today's edges (rain at 100, 80 and 60 % of requirement) sit exactly at 0, 25 and 50 % loss on the central ky line (1.25; Doorenbos and Kassam 1979). B1 keeps maize drought as it is: 0.4 % of Kenya season-years move (below).
- Impact-defined severity has precedent:
  - Agricultural drought is defined by its effect on the crop, not by rainfall alone (Wilhite and Glantz 1985).
  - Index insurance sets its trigger and exit on the loss to be covered (Carter et al. 2017).
  - EU rural-development rules pay out for losses above 30 % of average production (Regulation (EU) No 1305/2013, Art. 37), cut to 20 % in 2017 (Regulation (EU) 2017/2393). The 30 % level sits inside the severe band, the 20 % level inside moderate.

**How the choice was reached (record):**
- The first draft recommended B1, because it keeps "none" as "no loss", as drought is today.
- The literature check (1a) found no source for a floor near 0.5 %. Classes defined on yield shortfall start at 10 % (GEOGLAM Crop Monitor for Early Warning) or 5 % (GEOGLAM global and AMIS). A 10 % floor is also about the size of the average national loss in a drought or heat year.
- Recommendation now: **B2** (10 / 25 / 50). Under B2, "none" means "predicted loss under 10 %", not "no loss".
- Cost of B2: it moves seasons with small predicted losses from moderate to none. That is 6–7 % of Kenya maize drought season-years and 17 % of Kenya maize heat season-years against B1.
- Pete chose B2 the same day (above).

**What the bands imply in hazard terms (central parameters):**

| Crop | Drought: rain fraction at 25 / 50 % loss | Heat: degree days at 25 / 50 % loss |
|---|---|---|
| maize, cowpea (ky about 1.25) | 0.80 / 0.60 (as today) | k 0.01: 29 / 69 DD |
| common bean (ky 1.15) | 0.78 / 0.57 | no function (0013) |
| sorghum (ky 0.9) | 0.72 / 0.44 | k 0.01 at 32.5 °C: 29 / 69 DD |
| groundnut, pearl millet, pigeon pea (ky 0.7) | 0.64 / 0.29 | groundnut proposal k 0.0013: 221 / 533 DD |
| rice | (its ky) | k 0.003: 96 / 231 DD |
| any crop at the drought high ky 2.5 | 0.90 / 0.80 | — |

### 1a. Band edges: what the literature supports

*Literature check asked by Pete, 9 Dec 2026 ("Yes, check first"). Stream B, 9 Dec 2026. Open HTML sources only. EUR-Lex and eCFR returned bot checks, which were not bypassed, so the EU and US texts were read on HTML mirrors (legislation.gov.uk, lawplayer.com, Cornell LII); a person should re-check them on the official pages. Searches are logged in `data/search_log.csv` (SL-HL-BANDS-*). No evidence register rows: these sources set a method, not a crop's loss. Pending expert review.*

**What the sources measure, and why that matters for transfer.**
- Our L is the predicted loss from one hazard against the crop's unstressed expected yield.
- Early-warning classes measure the shortfall against a recent average (GEOGLAM: the last 5 years), which already contains the average stress.
- Compensation rules measure the loss against an average or approved yield, from all causes.
- So no source transfers exactly. The edges can borrow their levels, but not their meaning one to one.

| Source | Used for | Level(s), as % loss | Region | Read | Transfer to our tiers |
|---|---|---|---|---|---|
| GEOGLAM Crop Monitor for Early Warning, classification system | Expert crop-condition classes for food-insecure countries | Favourable: within 10 % of the 5-year average; Poor: 10–25 % below; Failure: 25 % or more below. No class above 25 % | Global, mainly SSA | Full HTML, read twice | Good for the floor (10 %) and the 25 % edge. Has no 50 % class |
| GEOGLAM Crop Monitor, global classification system | Same, global synthesis | Favourable within 5–10 %; Poor from 5 % below; Failure 25 % or more below. The page contradicts itself on where Poor ends | Global | Full HTML, read twice | Supports 25 %. Floor at 5–10 %, unclear |
| FEWS NET and USGS water requirement satisfaction index (WRSI) classes (Verdin and Klaver 2002) | Seasonal crop water-balance monitoring | WRSI below 50 = failure; 50–60 poor; 60–80 mediocre; 80–95 average. Not in loss units | Africa | Secondary HTML (World Bank catalogue, USGS product page). Wiley page refused | Through FAO ky (WRSI read as ETa/ETm; our derivation, not in any legend): for maize, WRSI 80 = 25 % loss and 60 = 50 %; WRSI 50 = 62 % for maize but 35 % for groundnut. Indirect support for 25 and 50 % |
| Funk et al. 2021 | Kenya water balance against yields | Below-normal yields followed when mean WRSI fell below about 60 | Kenya | Full HTML | Fits the 50 % edge for maize through ky. Weak county-level skill |
| Regulation (EU) No 1305/2013 Art 37; Regulation (EU) 2017/2393 | Public support for crop insurance | Over 30 % of average production; cut to over 20 % in 2017 | EU | Full article (UK mirror) | 25 % lies between the old and new levels |
| Regulation (EU) 2021/2115 Art 76 | Risk-management tools 2023–27 | At least 20 % loss of average production | EU | Full text (mirror) | 20 % lies inside our moderate band |
| Commission Regulation (EU) 2022/2472, Art 2 and Art 25 | State aid for weather events treated like natural disasters | Over 30 % of average production | EU | Full text (mirror) | Disaster-level loss = our severe band |
| 7 CFR 759.5 | US county disaster designation | At least 30 % production loss of one crop | USA | Full section (LII) | Severe band |
| 7 CFR 1437.3 and 1437.5 (NAP) | Aid for uninsured crops | Basic cover pays on yield loss over 50 % | USA | Full section (LII) | Matches the 50 % edge exactly |
| 7 CFR 402.4 (catastrophic cover) | Federal crop insurance | Individual policy pays on loss over 50 %; area policy on county loss over 35 % | USA | Full section (LII) | 50 % edge; area level in severe |
| USDA ERS, crop insurance programme page | Buy-up and area add-on cover | Deductibles of 15–50 % loss; area add-ons pay from 10 % loss | USA | Full HTML | Some support for a 10 % floor |
| India PMFBY (insurer page) | Area-yield indemnity | Indemnity at 70 / 80 / 90 % of average yield, so payouts start at 30 / 20 / 10 % shortfall | India | Insurer page only; official guidelines are PDF, not read | Weak support for a 10 % floor |
| Tian and Boken 2005 | Chinese disaster statistics terms | "Damaged area": yield loss over 30 %; "no-yield area": over 80 %. The 10 % "affected area" class often quoted was not confirmed on an open page | China | Abstract only | 30 % edge; 80 % is unreachable for our low-ky crops (below) |
| Mann et al. 2019 | Predicting village-level drought losses | "Substantial" loss = 25 % or more | Ethiopia | Abstract | Direct SSA use of 25 % |
| Lesk et al. 2016 | Drought and heat effects on national cereal production | Mean loss 9–10 % in drought and in extreme-heat years | Global | Abstract only (Europe PMC) | An average bad year sits near a 10 % floor |
| Kim et al. 2019 | Drought yield losses per event | About 8 % wheat, 7 % maize and soy, 3 % rice | Global | Abstract and publisher's press page (per-crop figures from the press page) | Average drought event below 10 % |
| Mulungu et al. 2026 | Losses in the 2023/24 El Niño drought | Per 1 SD rainfall deficit: maize 30 %, rice 26 %, sorghum 9 %, millet 12 %, groundnut 16 % | Zambia | Abstract | A severe regional drought reaches 25–30 % for maize, about 10 % for drought-tolerant cereals |
| Ray et al. 2015 | Year-to-year yield variation | SD about 22 % of mean for maize, 17 % wheat, 13 % rice | Global | Full HTML | 0.5 % is far below ordinary noise; 10 % is about half an SD |
| Leng and Hall 2019 | Drought sensitivity of yields | Same SPI drought classes for all crops; dry years yield up to 25 % less than wet | Top producers, no SSA | Full HTML | One class set for all crops |
| Kamali et al. 2022; Vogel et al. 2021 | Yield-loss classes and crop failure | Classes by SD (Kamali) or by local 5th percentile (Vogel) | SSA; global | Full HTML | Crop-relative alternative to fixed % edges |

**Verdict per edge (Pending expert review):**
- **Floor.** No source supports 0.5 %; it is a numerical choice. Sources put the start of a loss class at 5–10 %, with 10 % the closest match: the GEOGLAM early-warning scheme, used for the same countries. A 10 % floor fits "none = within ordinary year-to-year variation", since the average national drought or heat year loses about 10 % (Lesk), the average drought event 3–8 % (Kim), and yields vary by 13–22 % SD (Ray). So the literature points to **10 %** (B2) or, at the low end, 5 %.
- **Moderate/severe edge at 25 %.** **Supported.** It is the "failure" edge in both GEOGLAM schemes and the "substantial loss" edge in Ethiopia (Mann 2019). Compensation law clusters at 30 % (old EU rule, EU state aid, US disaster designation, Chinese "damaged area"), with the EU now at 20 %. So 30 % is the main alternative. It comes from rules for paying aid, not from classing yield losses.
- **Severe/extreme edge at 50 %.** **Weaker support.** No yield-shortfall class scheme found has a class above 25 %. The direct support is US compensation rules (NAP and catastrophic cover pay above 50 %), plus the WRSI failure line read through ky for maize. Partly a project convention. The Chinese 80 % "no-yield" level does not suit our functions: with a linear ky below 0.8, loss can never reach 80 % (groundnut, pearl millet, pigeon pea), so the extreme tier would be empty for those crops.
- **One band set for all crops and both hazards.** **Defensible.** No source found uses different % classes for different crops or hazards: GEOGLAM, the EU and US rules and Leng and Hall all apply one set to every crop. Crops differ in how often they reach each band, not in where the bands sit. The literature does have one alternative: crop-relative floors in SD or percentile units (Vogel 2021, Kamali 2022). Not proposed here, because it would tie "none" to each place's own noise rather than to a loss.

**Tier changes against B1 for the edge sets the literature suggests** (share of crop-area weighted season-years, central parameters; `kenya_test.py` and `sahel_test.py` with `LDT_BANDS`; Sahel run file of 5 Dec, T2):

| Crop, hazard | B2 (10/25/50) | 5/25/50 | 10/30/50 | 10/30/80 |
|---|---|---|---|---|
| Maize heat, Kenya | 16.6 % | 11.5 % | 18.2 % | 21.7 % |
| Sorghum heat, Kenya | 8.1 % | 6.2 % | 8.5 % | 9.0 % |
| Pearl millet heat, Sahel | 24.2 % | 16.4 % | 27.0 % | 31.0 % |
| Sorghum heat, Sahel | 18.3 % | 10.7 % | 23.4 % | 47.4 % |
| Maize drought, Kenya | 6.4 % | 3.1 % | 8.9 % | 16.1 % |
| Sorghum drought, Kenya | 6.5 % | 3.2 % | 8.2 % | 12.0 % |
| Common bean drought, Kenya | 4.1 % | 2.0 % | 5.8 % | 8.8 % |
| Cowpea drought, Kenya | 5.7 % | 2.5 % | 10.2 % | 38.4 % |
| Groundnut drought, Kenya | 2.4 % | 1.4 % | 2.6 % | 2.7 % |

Reading:
- A higher floor moves seasons from moderate to none only; nothing else changes.
- Moving the severe edge from 25 to 30 % adds 1–5 points more, as seasons move from severe to moderate. It also moves maize drought off today's 80 % rain-fraction edge, to 76 %.
- 80 % for extreme empties that tier for most crops and moves many seasons (cowpea 38 %, Sahel sorghum 47 %). Not recommended.

**Where no source exists and the edge stays a project convention:** the exact 50 % edge outside US compensation rules, and the choice of exactly 25 % over 30 %. Both are inside the range the sources span, but no source fixes them for a loss class defined like ours.

**Recommendation (Pending expert review): B2 (10 / 25 / 50).** The 10 % floor and the 25 % edge have the most direct support. Keep 50 %, marked as a convention with policy precedent. 10 / 30 / 50 is the alternative if Pete prefers the compensation-law level for "severe". *Pete chose B2 on 9 Dec 2026 (point 1).*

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
| Compound class `hot_dry` (0009 section 2) | Derived: a season is `hot_dry` when Ld and Lh are both at least the moderate floor, which is now **10 %** (point 1): Ld ≥ 10 % and Lh ≥ 10 %. Its tier comes from the combined loss, not from "the higher of the two tiers". The flag stays, so `m` can still be rated on it |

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
- Consequence of the B2 bands, now decided (a fact for Streams A and A2, not a ruling on their rows): Stream A2 reports that ERA trial seasons with 1–5 % predicted heat loss are "moderate" under B1 and would drop to "none" under a 10 % floor. Under B2 those trials leave the moderate heat bin, so its pooled `m` would rest on fewer, more stressed seasons.
- Streams A and A2 own those rows. This record changes none of them. Drought re-binning can start now (point 10); heat re-binning waits for point 9.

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

### 9. Degree-day basis for Lobell's k (decided for maize)

**Decided (Pete, 9 Dec 2026, in the orchestrator session; Pending expert review):** maize degree days are counted on **Lobell's basis**. Pete's answer, "Lobell's basis", was to this question:

> Which basis for maize degree days? Lobell's basis (recommended): hourly curve between daily minimum and maximum, sowing to 150 days; matches the paper; pipeline needs minimum temperature and a rebuild. Or keep today's: daily maximum over the heat window; no pipeline change; reads 1.3x high in Kenya.

**The rule for maize:**
- L_heat = 1 − exp(−k × DD30), with k 0.01 (0.017 high).
- DD30 is the degree days above 30 °C, with each hour's temperature interpolated between daily Tmin and Tmax on a sine curve.
- DD30 is summed from sowing (the season's onset in the pipeline) to 150 days or to maturity.
- **Interim:** until the pipeline delivers that, every maize heat figure on today's metric (daily Tmax minus 30 over the heat window) is marked interim. That includes the tier losses in `hazard_loss` and the Kenya and Sahel tests in point 2.
- The 30 °C base is unchanged. Pete has not ruled on it.
- **Considered and not adopted:**
  - Keeping today's metric (daily Tmax over the heat window).
  - Scaling k to about 0.008 on today's metric. This was not offered to Pete: it is crude and fitted to Kenya only.
- The warm offset of the Kenya Tmax source (about +2.9 °C against stations) is a separate issue. It is not settled here.

**Evidence for the choice (Pending expert review):**
- **Lobell et al. 2011 (E-0006), Methods, full text read 24 Nov 2026:**
  - Each hour's temperature is interpolated between daily Tmin and Tmax on a sine curve (equation 2).
  - Degree days above 30 °C are summed from sowing to 150 days after sowing.
  - The model is fitted to log yield, so k = 0.01 (0.017 under drought) is a per-degree-day coefficient on that basis only.
  - The trials span about 0–120 such degree days.
  - Applying k to degree days counted any other way changes its meaning.

**Lobell's method, checked line by line.** Pete asked, 9 Dec 2026, to "carefully check lobell's methodology to make sure we are calculating the GDD properly".
- The orchestrator read the paper and its Supplementary Information (team library, `Literature/hazard_loss`) and listed ten findings: the orchestrator's independent read, 9 Dec 2026.
- Stream B then checked each against the same PDFs on 9 Dec 2026. Figure values are read off the figures and are approximate.
- Pending expert review.

| # | Finding (orchestrator's read) | Stream B's check against the PDFs |
|---|---|---|
| 1 | Hourly time step. T_t is the hour's mean temperature on a sine curve between daily Tmin and Tmax. DD_t = T_t − 30 when T_t > 30, else 0, with no upper cap (Topt = ∞). N = hours from sowing to maturity | **Confirmed** (Methods, eq. 2). One addition: the paper sums hourly terms but calls the result degree days without stating a division by 24. The range in SI Fig. S1 (0–120) only makes sense as degree days, so the division is implied |
| 2 | Maturity was reported at few sites, so the mean length, 150 days (3,600 h), was used for every trial. The intended window is sowing to maturity; 150 days is a workaround. It starts at each trial's sowing date, not at rainfall onset | **Confirmed** (Methods; main text: "from sowing to 150 days after sowing for each trial"). So "150 days or maturity" in this record means: maturity is what Lobell meant, 150 days is what he could compute. Our pipeline starts at rainfall onset, which is a proxy for sowing (see the window-start question below) |
| 3 | SI Fig. S1 shows GDD30+ per trial from 0 to about 120 over the season; the panel is mislabelled "Days > 30C" (the caption says GDD30+). Most optimal trials sit below 20. Kenya's 6.9 falls in that mass; 39.2 would be in the tail | **Confirmed.** Under optimal management most trials are in the lowest bin; drought trials spread to about 60. Plausibility check: the cube's season sine values (6.9 at a 12 °C range, 9.9 at 6.2 °C) sit in the optimal-trial mass, and the Tmax-basis 39.2 sits in its tail. Caveat: ours are crop-area means over cells, theirs are single trials |
| 4 | Model: log(yield) = a1·GDD8,30 + a2·GDD30+ + a3·rain in the 21 days around anthesis + station and year fixed effects. So −0.01 is a within-station marginal effect. Using 1 − exp(−k·GDD30+) as an absolute loss against zero heat is our extrapolation; Lobell applies it to changes (+1 °C) | **Confirmed** (eq. 1; Fig. 2b and 3 use +1 °C). GDD8,30 was not significant in either regime. Other moisture terms gave similar temperature sensitivity (SI Fig. S6). Our use as an absolute loss is an extrapolation, to be named as such beside the function |
| 5 | Daily Tmin and Tmax from GSOD stations by thin-plate spline on latitude, longitude and elevation (cross-validated error 1.9 °C for mean temperature). CHIRTS-ERA5 with the 0010 offset is a different product, and a threshold metric is very sensitive to level | **Confirmed** (Methods: RMSE 1.3 °C, cross-validated 1.9 °C). The paper adds that residual daily error attenuates the coefficients towards zero, so k is if anything conservative on its own data. On ours, the level difference matters more than the attenuation |
| 6 | 17,713 optimal and 3,244 managed-drought trials, 1999–2007, 123 stations, eastern and southern Africa (about 10° N to 30° S; no Sahel). Season mean temperature about 16–28 °C. Beyond GDD30+ of about 120, or outside that region, is extrapolation | **Confirmed** (text; Fig. 1; Fig. 2b axis 16–28 °C). Applying k in the Sahel, and to pearl millet and sorghum through the general rule, goes outside the sample |
| 7 | Fig. 2a's 95 % interval for the optimal GDD30+ coefficient runs from about 0 to about −0.02. `loss_functions` has param_low = param_central = 0.01, so no lower bound is carried. 0.017 is the managed-drought estimate, not an upper confidence bound | **Confirmed** (Fig. 2a; the drought interval is about −0.010 to −0.024). **Flag for the maize row:** the low value should come from the interval (near 0), and "high" should be labelled as the drought-regime estimate, not an upper bound. Not changed here |
| 8 | SI Fig. S3, optimal: about −0.07 per degree day for the 21 days around silking (interval about −0.035 to beyond −0.10), about 0 before silking, slightly positive and not significant after. Drought: about −0.047 pre-silking, −0.023 silking, +0.03 post-silking | **Confirmed, with one correction.** Under drought, post-silking (+0.03) has an interval of about +0.011 to +0.051, so it is significantly positive, not just positive. Optimal post-silking (+0.01, about −0.015 to +0.035) is not significant. Two figure faults to keep in mind: the S3 caption says "same as Figure 2b" but it shows coefficients like Fig. 2a, and the lower y-axis tick prints "0.05" where it means −0.05. Stage limits (caption): pre-silk = planting to 10 days before silking; silk = 21 days around silking; post-silk = 10 days after silking to 150 days |
| 9 | Text cross-check: yields are hurt where temperatures commonly exceed 30 °C, roughly season Tavg of 23 °C or Tmax of 28 °C. Cells with season mean Tmax below 28 °C should show little maize heat loss on the new basis | **Confirmed** (p. 44). Added to the QC list below |
| 10 | High-N trials "would exaggerate the impacts on actual farmers under present conditions" | **Confirmed** (p. 44, about the Fig. 3 maps). Already in E-0006; keep it next to the function |

**Our calculation, checked:**
- **The single sine equals Lobell's hourly construction.** The analytic single-sine formula (Baskerville and Emin 1969; `sine_dd` in 0012's `s03_classify.py` and A2's `era_rebin_0014.py`) gives the same degree days.
  - The orchestrator checked eight Tmin/Tmax pairs: largest difference 0.015 DD per day.
  - Stream B checked eight pairs against a 1,440-step integration: identical to 0.001 DD.
  - Daily Tmax − 30 is 2.6 to 14 times the sine value, and the ratio falls as days get hotter. So no single factor converts one into the other.
- **kenya_test.py is not on Lobell's basis in two ways.** It assumes the daily range instead of using real Tmin, and it rebuilds degree days from dekad hot-day counts per rung, not from daily values. So the 5.6 % (and 7.4 % at 6.2 °C) are approximations. The real test needs Tmin in the daily copy, or the ERA site files (site check below).

**Consequences for what we apply:**
- **Stage results against the season-long k.** Under optimal management the season-long −0.01 averages a strong silking effect with near-zero effects elsewhere.
  - So sine degree days in a heat window with k 0.01 (0001's 24 Nov amendment; 0012's `dd_main`) understate against the paper's own stage result whenever the window centres on silking.
  - In the Kenya cube: sine DD in the two dekads around silking × 0.07 gives 3.0 % mean loss, against 1.5 % for the 60-day heat window at k 0.01 (12 °C range). That is about twice, not several times, because the 60-day window also holds post-silking days.
- **Today's pipeline metric sits near the stage model by coincidence.** Tmax − 30 in the heat window with k 0.01 equals about 0.045–0.065 per sine degree day there (the Tmax-to-sine ratio is 6.4 at a 12 °C range, 4.5 at 6.2 °C). That is close to S3's silking coefficient of about 0.07, but over a 60-day window, not 21 days. It is coincidence, not design. Today's metric is nearer the paper's stage model than its season model.
- **Pete chose the season-long basis.** That stands. The stage-weighted variant is a labelled sensitivity and an option for expert review. Caveat: S3 gives its coefficients only as a figure, with the faults noted above.

**Stage-weighted sensitivity (Kenya cube, maize, labelled sensitivity only):**
- Method: sine DD in dekads 5–6 after onset (days 50–69) × 0.07.
  - 21 days around silking is approximated by two dekads.
  - Silking is put at about day 60 from the cc4a-hazards maize stages (stages 3–4 start at day 40–65 and end at day 55–85).
- Store: the 9 Dec dekad store, pinned with `LDT_DEKAD_DIR`, because the package's current settings point at a store not yet built.

| Daily range | Silking sine DD | Mean loss, stage (k 0.07) | Mean loss, season (k 0.01, Lobell's basis) | B2 tiers, stage (none/mod/sev/ext) | B2 tiers, season | Stage vs season, tier changed |
|---|---|---|---|---|---|---|
| 12 °C | 0.55 | 3.0 % | 5.6 % | 91.2 / 4.8 / 2.9 / 1.1 | 83.4 / 9.4 / 5.7 / 1.6 | 12.9 % |
| 6.2 °C | 0.79 | 4.0 % | 7.4 % | 89.4 / 5.0 / 3.5 / 2.1 | 79.5 / 10.3 / 6.8 / 3.4 | 16.3 % |

- In Kenya the stage-weighted loss is lower on average than the season-long one. The hot days of the season fall more outside silking than in it.
- The two put 13–16 % of season-years in different tiers.

**Heat under drought (hot, dry seasons):**
- Decision 0002 point 7 applies the drought-regime k (0.017) when the season is also in a drought tier, and combines the two losses by the product rule.
  - Under loss tiers, "in a drought tier" becomes Ld ≥ 10 %.
- **What Lobell found:** heat sensitivity itself rises under drought (−0.017 against −0.01). So switching k matches the direction.
  - But his drought trials were managed stress: irrigation cut after establishment, through flowering and grain filling. That is two regimes, not a gradient.
  - A switch at Ld ≥ 10 % is our rule. It applies the managed-stress coefficient to mild droughts.
- **Flag:** `kenya_test.py`'s combined maize loss (point 2) used k 0.01 throughout. It did not switch to 0.017 in dry seasons, so its combined figures understate against 0002 point 7.

**Main result: real pipeline degree days** (Kenya cube `f3949d0570514eac`, built 9 Dec 2026; read only; `kenya_test.py` with `LDT_DEKAD_DIR`; Pending expert review). This is the test point 9 was waiting for.

*Spot-check of the rebuilt cube (stream B, 9 Dec 2026):*
- **Old variables unchanged.** In 12 random dekads, `rain_sum`, `tmax_sum`, `tmax_max`, `tmax_valid_days` and `rain_days` are identical to the old store `a2f7d18a…`, value by value. So are `hot_days` at rungs 30, 32.5, 35.5, 41 and 46 °C, and the ladder.
- **`degree_days` at 30 °C is plausible**, checked in 300 random land cells over all 1,620 dekads:
  - it is never above zero in a dekad with no day above 30 °C;
  - it is never more than the Tmax-minus-30 sum from the hot-day ladder;
  - the ladder sum is 3.7 times the sine sum overall (median dekad 4.7, IQR 3.6–7.1). That matches the pipeline's 3.4 for 2019.

*Kenya maize, first season, degree days above 30 °C, onset to +150 days (15 dekads), crop-area weighted. Tmin and Tmax both offset-corrected (Pete). Bands 10 / 25 / 50.*

| Window placement | Mean sine DD30 | Mean loss k 0.01 | Mean loss k 0.017 | Tiers k 0.01 (none / mod / sev / ext) | Tier changed against today's tiers | Today's metric (Tmax − 30, heat window, k 0.01) |
|---|---|---|---|---|---|---|
| **Median of the years' onsets (main; pipeline default)** | **8.8** | **6.9 %** | **10.3 %** | **79.9 / 10.0 / 7.6 / 2.5** | **21.4 %** | 12.5 Tmax DD, 8.4 % |
| `mean_start` (sensitivity) | 11.0 | 8.4 % | 12.4 % | 76.6 / 10.7 / 8.8 / 3.9 | 22.2 % | 12.9 Tmax DD, 8.8 % |
| Each year's onset (sensitivity) | 7.9 | 6.2 % | 9.3 % | 82.4 / 9.2 / 6.1 / 2.3 | 18.5 % | 10.3 Tmax DD, 7.2 % |

- At the median onset, today's metric reads 1.2 times Lobell's basis (8.4 against 6.9 %).
- Against today's metric turned into loss tiers, 19.3 % of season-years change tier.
- **Real daily range** (Tmax − Tmin over the same window, maize area, median onset): crop-area-weighted mean 9.2 °C, median 9.4 °C (5–95 %: 6.2–11.3 °C).
  - The 8.9 °C assumed from the trial sites was about 0.3–0.5 °C too narrow.
  - The original 12 °C was about 2.6–2.8 °C too wide.
  - The real degree days (8.8) are close to the 8.9 °C assumed-range figure for the same placement (9.1), so the earlier interim numbers were nearly right.
- **Lobell's text check passes** (median onset).
  - Season-years with season mean Tmax below 28 °C are 62.5 % of the maize crop-area-years. Their mean predicted loss is 0.55 %.
  - At 28 °C or above, the mean loss is 17.6 %.
- **Stage sensitivity on real degree days** (two dekads around silking × 0.07, labelled only): mean loss 4.0 % (median onset), 4.2 % (`mean_start`), 3.4 % (each year's onset). 15–18 % of season-years differ in tier from the season-long basis.
- **Onset + cycle (labelled variant, Lobell's intent of sowing to maturity):** on the calendar's per-cell maize cycle (provisional, see the flowering sub-point), mean loss is 5.8 % against 6.9 % for onset + 150 days.
- **Sorghum at 32.5 °C** (sensitivity only; its basis is not ruled):
  - Median onset: mean sine DD 1.4, mean loss 1.2 % at k 0.01, against 1.4 % on today's metric. Tiers 96.6 / 2.6 / 0.6 / 0.1, with 4.8 % of season-years changing against today's tiers.
  - The text check holds: 39 % of crop-area-years are below a 28 °C season mean, with 0.03 % mean loss.
  - Pearl millet waits for the Sahel cube.

**Sahel: real pipeline degree days** (cube `8265609813f91507`, calendar `e383843ec43d2cd7`, 9 Dec 2026; `sahel_real_dd.py`, stores only; windows at the usual onset; crop-area weighted; bands 10 / 25 / 50; Pending expert review).

*Spot-check:*
- In 8 random dekads, rain, Tmax sums, maxima, valid days and hot_days (3 rungs) are identical to the old store `eaba68b1…`.
- Degree days at 30 °C (300 cells, all dekads) are never above zero without a day above 30 °C, and never above the ladder Tmax sum. The ladder/sine ratio is 2.9.

| Crop, base, window | Mean sine DD | Mean loss k 0.01 | Mean loss k 0.017 | Tiers k 0.01 (none / mod / sev / ext) | Changed vs today's T2 tiers |
|---|---|---|---|---|---|
| Pearl millet, 36 °C, onset +150 d | 16.8 | 14.6 % | 22.6 % | 39.9 / 42.2 / 17.3 / 0.6 | 45.9 % |
| Pearl millet, 36 °C, onset + calendar cycle (median 114 d) | 10.3 | 9.3 % | 14.9 % | 60.4 / 34.7 / 4.8 / 0.1 | 47.7 % |
| Pearl millet, 32.5 °C, +150 d (sensitivity) | 99.1 | 57.2 % | 72.5 % | 5.1 / 7.3 / 18.0 / 69.6 | 94.9 % |
| Pearl millet, 30 °C, +150 d (sensitivity) | 232.5 | 84.3 % | 92.9 % | 0.6 / 1.2 / 4.9 / 93.4 | 99.4 % |
| Sorghum, 32.5 °C, onset +150 d | 66.9 | 42.7 % | 57.0 % | 12.2 / 16.3 / 29.1 / 42.4 | 67.7 % |
| Sorghum, 32.5 °C, onset + calendar cycle (median 110 d) | 51.7 | 37.1 % | 51.9 % | 12.3 / 16.1 / 42.8 / 28.8 | 61.3 % |

Today's metric (Tmax degree days over the heat window, k 0.01):
- Pearl millet: 10.6 Tmax DD, mean loss 8.5 %. Today's T2 tiers are 66.3 / 31.7 / 2.0 / 0.0.
- Sorghum: 44.8 Tmax DD, mean loss 29.6 %. Today's T2 tiers are 21.1 / 41.0 / 30.9 / 6.9.

- **Pearl millet at 36 °C does not collapse on a sine day** (the flag in the scope table). The season-long window holds more hot hours than the heat window: 16.8 sine DD against 10.6 Tmax DD. Mean loss is 9–15 % at k 0.01, close to today's 8.5 %.
- Bases of 30 or 32.5 °C with k 0.01 give 57–93 % mean loss, so they are ruled out at this rate.
- **Sorghum at 32.5 °C over the season** gives 37–43 % mean loss at k 0.01, and puts 29–42 % of season-years in the extreme tier. That is implausible as an average Sahel loss. The maize rate on sorghum's base, summed over the whole season, overstates here.
- **Yield test (HarvestStat, main season)** (rho < 0 means more predicted loss goes with lower yield):

  | Crop | Unit-years | Units | Rho, season-long loss | Rho, today's metric |
  |---|---|---|---|---|
  | Pearl millet | 6,670 | 213 | −0.01 to +0.01 (base 36 °C), intervals spanning 0 | +0.005 to +0.039 |
  | Sorghum | 7,649 | 258 | +0.04 to +0.07, significant | +0.03 to +0.04 |

  - The expected negative sign appears for neither crop, as in the Kenya maize test.
  - The Sahel yields therefore give no support to the heat-loss functions, on either basis.
- **Recommendations (Pending expert review; Pete decides, base and rate together):**
  - **Pearl millet:** base 36 °C, season sine degree days, k 0.01 (as now, a lower bound). The window, onset +150 days or the calendar cycle, is still to be ruled.
    - *Ruled 10 Dec 2026 (Pete):* "Crop cycle". Degree days above 36 °C over the crop's own cycle, not a fixed 150 days. The cycle will come from the cc4a-hazards season-fit maturity classes; until then the stopgap is a fixed 110 days (11 dekads, the pearl millet drought cycle), close to the calendar's Sahel median of 114 days (mean loss 9.3 % at k 0.01 on the calendar cycle, table above).
  - **Sorghum:** do not move to season-long degree days at k 0.01 and 32.5 °C. Either keep the heat-window sum, or lower the rate (k 0.01 is the maize trial rate, Lobell's GDD30+ spanning about 0–120 degree days), or raise the base.
    - *Ruled 9 Dec 2026 (Pete):* keep a flowering window, wide and approximate; not whole season. Window proposal and numbers in the sorghum sub-point below (after the flowering-weight sub-point).
  - **Pigeon pea:** inherits whatever sorghum gets (0013 amendment). Its own thresholds are 26 / 33 / 40 °C.

**History: earlier Kenya figures from assumed daily ranges (superseded by the real degree days above).**

**Kenya cube, maize:** crop-area-weighted mean per season-year, first season, from onset.

*How these degree days were made (stated at the pipeline session's request, 9 Dec 2026):*
- **Not pipeline output.** cc4a-hazards has no degree-day variable. Stream B derived them in `analysis/loss_defined_tiers/kenya_test.py` from the dekad cube's hot-day counts: the number of days with Tmax above each rung of the temperature ladder, about every 0.5 °C, from 24 to 46 °C.
- **"Daily Tmax minus 30"** is the sum over rungs from 30 °C up of days above the rung times the rung width. It approximates Σ max(0, Tmax − 30) to about 0.5 °C, and it does not count heat above the 46 °C top rung.
- **"Sine day, 12 °C range"** puts each day's Tmax at the middle of its half-degree bin and assumes Tmin = Tmax − 12 °C. Then it integrates a single sine curve above 30 °C. No Tmin was used.
- **Tmax level:** corrected Tmax. The cube read is the cc4a-hazards Kenya dekad store `a2f7d18a…`, whose sums and counts are of Tmax corrected by the decision-0010 offset (shift 0 SE). Kenya Tmax read about 2.9 °C warm before correction.
- **Window start:** each year's own rainfall onset (cc4a-hazards onset store), first season. Windows are whole dekads: onset to +15 dekads for "150 days"; onset +5 dekads, 6 long for the maize heat window.

| Degree days above 30 °C | Heat window (today) | Onset to +150 days (Lobell's season) |
|---|---|---|
| Daily Tmax minus 30 (pipeline) | 10.3 | 39.2 |
| Sine day, 12 °C range (Lobell's construction) | 1.6 | 6.9 |
| Mean loss at k 0.01 | 7.2 % (today: Tmax, window) | 5.6 % (Lobell's basis) |

**Reading:**
- The two departures from Lobell's basis pull in opposite directions:
  - Tmax degree days are about 6 times the sine-day degree days. Applying k to them overstates.
  - The heat window holds about a quarter of the season's hot degree days. That understates.
- Net, at the assumed 12 °C range, today's practice gives a mean maize heat loss 1.3 times Lobell's basis in Kenya (7.2 against 5.6 %).
- **But the 1.3 depends on the assumed range** (site check below). On Pete's Tmin convention (same offset, the source's 8.9 °C range at Kenyan sites), the cube gives 8.1 DD and 6.3 %, so today's metric reads about 1.15 times high. With raw Tmin instead (6.2 °C, sensitivity), it gives 9.9 DD and 7.4 %, about the same as today's 7.2 %. So today's metric is not clearly high or low against Lobell's basis. The difference is in which seasons carry the loss, not in the mean. The decision rests on matching the paper's construction, not on the 1.3.
- The two errors cancel only on average. Season by season, a short hot spell at flowering weighs more under today's metric.

**Evidence gaps for this choice:**
- **No Tmin in the cube or the Sahel run.**
  - The cc4a-hazards stores hold daily Tmax and rainfall only.
  - Tmin is in the same pinned CHIRTS-ERA5 store and grid, but the acquire stage's daily copy does not include it. The pipeline would add it there.
  - **Tmin does exist for the trial sites:** the decision-0012 ERA climate files (`d12_era_all/climate`) hold CHIRTS-ERA5 Tmin beside Tmax. 0012 already computed single-sine degree days from them (`dd_main`, at each crop's moderate threshold over the heat window).
  - Tmin has not been checked against stations. Decision 0010 fits the offset to Tmax; Pete ruled on 9 Dec 2026 that Tmin takes the same offset (below).
- **Tmin level: decided by Pete.** Tmin is corrected by the same cell offset as Tmax, which keeps the source's daily range.
  - Pete's answer, "Yes, same offset", was given in the cc4a-hazards session on 9 Dec 2026 at 13:35:13 UTC (checked by the orchestrator in that session's transcript). It is recorded there as cc4a-hazards decision 0015 point 5, uncommitted.
  - The question was: correct Tmin by the same offset as Tmax (keeps the source's daily range, about 9 °C in the Kenya maize season), or Tmax only (about 6 °C, more degree days above 30 °C)?
  - Main figures below are on that convention.
  - Corrected Tmax with raw Tmin (as 0012), and the assumed 12 °C range, are now labelled sensitivities.
  - **Still no station check of the Tmin level.** The offset is fitted to station Tmax (decision 0010).
- **The 12 °C daily range was an assumption, and the trial sites do not support it.** This is a site-level check, not a cube result; script `analysis/loss_defined_tiers/era_range_check.py`, read-only on the 0012 files, unweighted means over site-seasons.

  | Maize, planting to +150 days | All SSA ERA sites (618 site-seasons, 167 sites) | Kenya box (121 site-seasons, 39 sites) |
  |---|---|---|
  | **Main (Pete, same offset): daily range** | **8.1 °C** | **8.9 °C** |
  | **Main: DD30, sine, Tmax and Tmin both corrected** | **18.6 (loss 13.8 %)** | **6.7 (loss 5.6 %)** |
  | Today's metric: DD30, Tmax minus 30, heat window only | 21.8 (loss 14.0 %) | 7.8 (loss 5.3 %) |
  | DD30, daily Tmax minus 30, whole 150 days | 77.3 | 31.3 |
  | Sensitivity: daily range, corrected Tmax − raw Tmin (quartiles) | 7.3 °C (6.3–8.6) | 6.2 °C (5.0–7.5) |
  | Sensitivity: DD30, sine, corrected Tmax with raw Tmin (as 0012) | 19.1 (loss 14.1 %) | 8.6 (loss 6.7 %) |
  | Sensitivity: DD30, sine with an assumed 12 °C range | 16.2 (loss 12.3 %) | 6.2 (loss 5.3 %) |

  - The source's daily range is about 8–9 °C, not 12.
  - On the main convention, sine degree days are 4–15 % above the 12 °C figures.
  - At Kenyan sites, mean loss on Lobell's basis (5.6 %) is about equal to today's heat-window metric (5.3 %).
  - Across all SSA sites the conventions barely differ (offsets there are small). In Kenya they do: raw minus corrected range averages +2.7 °C at the Kenyan sites.
  - The Kenya box (lat −4.7 to 5.0, lon 33.9 to 41.9) also takes in border areas of neighbouring countries.
  - **Cube, by assumed range** (Kenya maize, onset to +150 days, k 0.01; dekad hot-day counts, not real Tmin):

    | Assumed daily range | Stands for | Sine DD30 | Mean loss | Today's 7.2 % against it |
    |---|---|---|---|---|
    | **8.9 °C** | **Main: the source's raw range at Kenyan sites (Pete, same offset)** | **8.1** | **6.3 %** | **about 1.15 times** |
    | 6.2 °C | Sensitivity: corrected Tmax minus raw Tmin | 9.9 | 7.4 % | about equal |
    | 12 °C | Sensitivity: the old interim assumption (no source) | 6.9 | 5.6 % | about 1.3 times |
    | — | Today's metric (Tmax − 30, heat window) | 10.3 Tmax DD | 7.2 % | — |

  - Interim. The real figure waits for the rebuilt Kenya cube (cc4a-hazards dekads key `f3949d0570514eac`), which carries real pipeline degree days from daily Tmin and Tmax. Stream B reruns this check on it when it is announced.
  - Stream A2's ERA re-bin on Lobell's basis has landed (commit 5e9cf9f, `analysis/heat_buffering_offset/era_rebin_0014.py`, interim), with a Tmin-offset variant (bb7e6e4). Its main variant uses, for maize, the sine day above 30 °C from sowing to +150 days. Sorghum and pearl millet keep the heat-window sine sum, because their basis is not ruled. It is not duplicated here.

**How CHIRTS-ERA5 makes Tmin, and what it means for the offset** (stream B, 9 Dec 2026; Pending expert review):
- The Climate Hazards Center product pages (CHIRTS-ERA5 and CHIRTS-daily, open HTML, read 9 Dec 2026) say the same thing: daily Tmin is CHIRTS Tmax minus the daily range from ERA5 (ERA5 Tmax − ERA5 Tmin) at each 0.05° pixel.
  - Product references: CHIRTS-ERA5, Climate Hazards Center 2025, DataCite <https://doi.org/10.15780/G2F08J>. CHIRTS-daily: Verdin et al. 2020 (Crossref-checked). The paper itself was not read: the publisher page redirected to a login, so the method is taken from the product pages.
- **So Pete's ruling is consistent with how the product is built, in part.**
  - A level error in CHIRTS Tmax passes one to one into Tmin, because Tmin = Tmax − range. So the same offset applies.
  - Errors in the ERA5 daily range are not corrected. The pages describe no correction to the range.
  - Whether station Tmin has the same offset as station Tmax is untested.
- The cc4a-hazards session cites Parsons et al. 2022 for this; stream B has not located or read that source.
- **No cube test outside Kenya.** The cube comparison is for first-season Kenya maize only. The ERA site check covers 167 SSA sites, but at trial planting dates, not a grid.
- **Stage weighting is dropped.** Lobell's Supplementary Fig. S3 shows sensitivity is highest around silking. The 150-day sum weights a hot day at emergence like a hot day at silking. A stage-specific k could restore this later; no source gives one for SSA in our form.
- **150 days against real cycle length.** Lobell fixed 150 days for his trials. Real cycles vary by variety and zone. "To maturity" is closer to the meaning of the sum, but it changes the exposure k was fitted on. The pipeline should report both. cc4a-hazards decision 0013 (9 Dec 2026) fixes cycle length per cell, with thermal time on daily mean temperature, which needs the same Tmin.
- **Window placement: decided by Pete.** Windows sit at the cell's usual onset.
  - Pete's answer, "Yes, mean onset", was given in the cc4a-hazards session on 9 Dec 2026 at 13:39:51 UTC (checked by the orchestrator in that session's transcript). It is recorded there as cc4a-hazards decision 0016, accepted, uncommitted.
  - The question was where the degree-day window (sowing to +150 days) sits: at each year's onset or at the mean onset.
  - What follows in the pipeline:
    - A window sits at the cell's usual onset, on the same dates every year in a cell.
    - Heat, degree days and the annual-crop drought window are all summed over it. For Lobell's window, sowing is the usual onset, then +150 days.
    - Each year's own onset is kept as drought information (late start, failed season). How it enters drought is still open.
    - One sensitivity run places windows at each year's onset.
  - **Pipeline proposal, not Pete's ruling, awaiting Pete:** "usual onset" is the median of the years' onsets in a cell, not the onset store's climatological `mean_start`. The median is 14 days later in Kenya's first season and 6 days later in the Sahel.
  - **Stream B's Kenya figures elsewhere in this record used each year's onset (point 2), so they are now the sensitivity case.**
  - **Difference from Lobell:** he summed from each trial's actual sowing date. A fixed usual onset is a cell-level stand-in for sowing, not a sowing date. The ERA site checks (stream B's `era_range_check.py`, A2's re-bin) stay on the trials' planting dates. That is right for trials and needs no change.
- **Kenya cube rerun with fixed windows** (9 Dec dekad store, read only; `LDT_ONSET`; Tmin on Pete's convention, assumed 8.9 °C range; B2 bands; maize, first season):

  | Placement | Today's metric (Tmax − 30, heat window): mean loss | Lobell's basis (sine, usual onset to +150 days): mean loss | Sine DD30, 150 days | Heat B2 tiers, Lobell's basis (none / mod / sev / ext) | Drought B2 tiers (none / mod / sev / ext) |
  |---|---|---|---|---|---|
  | Each year's onset (sensitivity; earlier figures) | 7.2 % | 6.3 % | 8.1 | 81.6 / 9.8 / 6.3 / 2.3 | 71.4 / 8.7 / 11.0 / 8.9 |
  | Median of the years' onsets (pipeline proposal) | 8.4 % | 7.1 % | 9.1 | 79.1 / 10.8 / 7.4 / 2.7 | 62.0 / 9.4 / 13.8 / 14.7 |
  | Stored `mean_start` | 8.8 % | 8.7 % | 11.4 | 75.4 / 11.6 / 9.3 / 3.8 | 60.3 / 9.5 / 14.4 / 15.8 |

  - Fixed windows raise both heat and drought losses in Kenya.
    - They put a window in every year, including years with no detected season, which then count towards drought (and heat) instead of dropping out.
    - In years with a late onset, the fixed window starts before the rains. Stream B has not separated how much of the rise comes from each cause.
  - `mean_start` is earlier than the median (by 14 days in Kenya's first season, per the pipeline), and its 150 days hold more degree days above 30 °C (11.4 against 9.1). Its maize heat loss on Lobell's basis is about a quarter higher than the median's.
  - Today's metric against Lobell's basis: about 1.15 times (each year's onset), 1.2 times (median), 1.0 times (`mean_start`).
  - Interim on two counts: the Tmin range is assumed, and degree days come from dekad hot-day counts. The rebuilt cube gives the real figures.
- **Field trials, well fertilised.** Lobell notes nitrogen stress mutes the heat response, so low-input farms may lose less. That is unchanged by this choice.

**Flowering weight on a normalised season (Pete's idea, tested; not decided; Pending expert review).**

*The idea.* Pete, orchestrator session, 9 Dec 2026, asked whether to keep maize heat loss on whole-season degree days or weight flowering:

> "would be nice to weight flowering, but I do not think we have enough precision in being able to implement with much accuracy (but could be possible if done at a vague level e.g. the season length is standardized to 0-1 and flowring happens at 0.5-0.6) we could weight a window around that e.g 0.4-0.7 or something?)"

The whole-season basis stays decided until he says otherwise.

*Anchoring (orchestrator's argument, checked by stream B).*
- Lobell's two results agree if heat matters only around silking. SI Fig. S3 gives about −0.07 per degree day over 21 days (0.07 × 21 = 1.47). The headline is −0.01 over 150 days (0.01 × 150 = 1.5).
- So weights w(s) over the normalised season s (0–1), with a season mean of 1, give k(s) = 0.01 × w(s). This is anchored to the paper's stated rate; the figure only shapes the weights.
- Checked, with one qualification: the two only give the same total loss when heat is spread evenly over the season. Real heat is not (the results below differ).
- Pete's window 0.4–0.7 is 30 % of the season, so k = 0.01 / 0.3 = 0.033 inside and 0 outside. From the other direction, 0.07 × 21 / 45 = 0.033 on a 150-day season. Same number.

*Variants run* (`analysis/loss_defined_tiers/flowering_weights.py`; Kenya cube `f3949d0570514eac`; maize; sine degree days above 30 °C; both temperatures corrected; bands 10 / 25 / 50):

| Variant | k per degree day |
|---|---|
| W0 | whole season, k 0.01 (decided) |
| W1 | 0.033 in s 0.4–0.7, 0 elsewhere (Pete's sketch) |
| W2 | 0.02 in s 0.4–0.7, 0.0057 elsewhere (softer; season mean 1) |
| W3 | 0.07 in 21 days centred on s 0.5, 0 elsewhere (Lobell's silking stage) |
| T | today's metric (Tmax − 30 over the heat window, k 0.01) |

*Stores and placement.*
- The script reads the cc4a-hazards stores only and imports no pipeline code (that repository has uncommitted changes).
- Stores used: dekads `f3949d0570514eac`; calendar `713f2211b833bf80` (cc4a-hazards 0017, proposed; everything except the onset is provisional); onset `20cd46c6d112589c`.
- Main placement: the calendar's usual onset (median of the years' onsets). It falls in the same dekad as stream B's own median in 92 % of land cells, and within one dekad in 98 %.
- The real-degree-day table above came from `kenya_test.py`, which does import cc4a-hazards code. This script reproduces its main figures independently: W0 6.93 %, today's metric 8.46 % against 8.4 %.

*Two cycle lengths.*
- Main: a fixed 150-day cycle, as the decided basis ("onset + 150 days").
- Labelled variant: the calendar's per-cell maize `cycle_days` ("onset + cycle", closer to Lobell's intent of sowing to maturity).
- **Flag:** `cycle_days` rests on an unruled pipeline parameter: 1,500 degree days between 10 and 30 °C, one maturity class, from Kassam et al. 1991 figures. Over maize cells it runs from 84 to 218 days (5–95 %), with a maximum of 365.
  - It is too long where farmers grow early maize (the pipeline reports 184 days at Machakos).
  - Cells longer than 190 days (13 % of the maize area) are cut at 190 days here.
  - The s 0.4–0.7 window therefore moves a great deal between cells.

*Mapping to dekads.*
- With a 150-day cycle, s 0.4–0.7 is days 60–105, and W3 covers days 64.5–85.5.
- Each dekad's degree days are spread evenly over its 10 days, so a window edge inside a dekad takes the matching share (W1: dekads 6–9 whole, dekad 10 half).
- Rounding each dekad to wholly in or out instead ("coarse") moves W1's mean loss from 4.1 to 3.7 % (median onset, 150 days). The share of season-years whose tier differs from W0 hardly moves (15.5 against 15.8 %). Coarsening matters for the mean, not for the tiers.

*Results* (median onset, the pipeline default):

| Cycle | W0 | W1 | W2 | W3 | T |
|---|---|---|---|---|---|
| 150 days: mean loss | 6.9 % | 4.1 % | 5.8 % | 3.8 % | 8.5 % |
| 150 days: tiers (none / mod / sev / ext) | 80.0 / 9.9 / 7.6 / 2.5 | 88.9 / 5.6 / 3.4 / 2.0 | 82.6 / 9.8 / 5.5 / 2.0 | 89.7 / 5.4 / 3.1 / 1.9 | 78.9 / 8.5 / 7.0 / 5.6 |
| 150 days: tier differs from W0 | — | 15.5 % | 8.1 % | 16.5 % | 19.5 % |
| Calendar cycle (0013, median 111 days over maize cells): mean loss | 5.8 % | 3.5 % | 4.8 % | 5.2 % | 8.5 % |
| Calendar cycle: tier differs from W0 | — | 11.5 % | 5.5 % | 10.6 % | 21.7 % |

- In Kenya, flowering weights lower the mean loss: more of the season's heat falls outside s 0.4–0.7 than inside it.
- **Cycle choice:** going from 150 days to the calendar cycle moves W0 from 6.9 to 5.8 %, W1 from 4.1 to 3.5 % and W3 from 3.8 to 5.2 %. W1 against W0 tier differences fall from 15.5 to 11.5 %. So the cycle length moves the answer about as much as the weighting does.
- **The practical size of Pete's choice:** W1 against whole-season changes the tier of 12–16 % of season-years. The other placements give 13–18 % (`mean_start`) and 10–14 % (each year's onset).

*Yield test: does any variant order observed yields?*
- Data: HarvestStat Africa v1.2, Kenya maize, "Long" season (planted March, harvested August), 46 county units with at least 10 years, 894 unit-years, 1991–2024.
- Method: log yield detrended linearly per unit; predicted loss averaged over each unit's maize cells; Spearman ρ; 95 % intervals from 1,000 bootstrap draws over units. ρ < 0 means more predicted loss goes with lower yield.

| Median onset, 150 days | W0 | W1 | W2 | W3 | T |
|---|---|---|---|---|---|
| All unit-years: ρ (95 %) | +0.06 (0.00 to 0.10) | +0.07 (0.01 to 0.13) | +0.06 (0.01 to 0.10) | +0.07 (0.00 to 0.13) | +0.08 (0.01 to 0.13) |
| Partial on drought loss: ρ | +0.08 (0.02 to 0.13) | +0.10 (0.03 to 0.17) | +0.08 (0.03 to 0.14) | +0.10 (0.03 to 0.17) | +0.11 (0.04 to 0.17) |
| Drought loss under 10 % (n 454): ρ | −0.01 (−0.09 to 0.08) | +0.02 (−0.10 to 0.12) | 0.00 (−0.09 to 0.09) | +0.02 (−0.10 to 0.13) | +0.03 (−0.09 to 0.12) |
| Difference from W0 (partial) | — | +0.02 (−0.01 to 0.07) | +0.01 (0.00 to 0.01) | +0.02 (−0.01 to 0.07) | +0.03 (−0.01 to 0.07) |

- **The data cannot separate the variants.** Every difference from W0 has an interval spanning zero, except tiny ones for W2 and, under `mean_start`, W1 and W3 (+0.03), which point the wrong way.
- **More important: no variant, today's metric included, orders Kenyan county yields the expected way.**
  - The correlations are weakly positive (more predicted heat loss goes with slightly higher yields). In seasons without drought they are about zero.
  - The same holds at every placement: at each year's onset, ρ ranges from +0.09 to +0.11.
- Possible reasons, none tested:
  - County averages mix hot lowland cells with the cool highlands, where most maize is grown and warming helps. Lobell finds gains below about 23 °C, and our loss function has no benefit term.
  - Heat co-occurs with other good-season conditions.
  - Kenya's county statistics are noisy.
- So the Kenya yields give no support for any heat-loss variant. This is a finding for expert review in its own right, not only for the weighting.

*Where silking falls in the season.*
- Lobell's SI Fig. S3 stages: pre-silking = planting to 10 days before silking; silking = 21 days around it; post-silking = 10 days after silking to 150 days.
- The cc4a-hazards maize stages put tasselling and silking between day 40–65 (start) and day 55–85 (end).
- **Literature (Crossref-checked; full HTML read):** flowering falls at about **0.51–0.55 of the cycle** in African field data.
  - Chisanga et al. 2021, Zambia, three hybrids, three sowing dates: anthesis 63–69 days after planting, maturity 122–130 days.
  - Tonnang et al. 2020, Ethiopia, hybrid BH660 at three altitudes: flowering at 0.51–0.53 of sowing-to-maturity, even though the season runs from 138 to 251 days.
  - FAO-56 (Allen et al. 1998, Table 11) gives maize stage lengths but does not mark silking. Taking silking as the start of mid-season gives 0.44–0.45; that reading is stream B's, not FAO's.
  - So Pete's "0.5–0.6" sits on the late side of these figures. A window of 0.4–0.7 contains them.
  - No source found gives silking itself (rather than anthesis or "flowering") as days after planting together with maturity.

*Limits:*
- S3 is read off a figure, with wide intervals (optimal silking: about −0.035 to beyond −0.10).
- The drought-trial pattern differs: pre-silking −0.047, silking −0.023, post-silking +0.03 (significantly positive). A flowering-only weight would miss drought-season heat before silking.
- Fixed windows at the usual onset blur the timing by the spread of real onsets around it.
- Dekad steps blur it further. Silking itself moves with variety and temperature (the calendar's maize cycle runs from 84 to 218 days over maize cells).

*Recommendation (Pending expert review):*
- Keep the whole-season basis (W0), as decided.
- Do not adopt W1–W3 now: the yield data cannot tell them apart, and the timing is too uncertain at dekad and cell level.
- If expert review wants a flowering weight, W2 is the safer form: it changes the fewest tiers (5–10 %) and keeps heat outside flowering in play, as the drought trials need.
- Before any weighting choice, deal with the larger issue: Kenyan county yields do not confirm the heat loss under any variant.

**Sorghum: a wide, approximate flowering window (Pete, 9 Dec 2026; window, count and rate ruled 10 Dec 2026; interim, low confidence; Pending expert review).**

*Ruling.* Pete, orchestrator session, 9 Dec 2026, asked to choose for sorghum heat (pigeon pea follows) between keeping a flowering window (recommended: today's method, marked interim) and lowering the rate, after whole-season degree days at the maize rate gave 37–43 % mean Sahel loss:

> "ok keep flowring window, but i has to be approxmiate and wide not very precise"

His sketch for maize, earlier the same day, shows what he means by wide and approximate: the season scaled to 0–1, flowering at about 0.5–0.6, and a window around it such as 0.4–0.7 (quoted in the flowering-weight sub-point above).

What is decided:
- Sorghum is **not** moved to whole-season degree days.
- Sorghum keeps a flowering window, defined widely and approximately. **Interim; Pending expert review.**
- ~~Still open: the window definition (proposed below), the rate, the base, and the degree-day construction.~~ **Ruled 10 Dec 2026** (Pete, relayed by the orchestrator, his words checked there): "Yes, 0.5 to 0.9" (window) and "Curve, scaled rate" (count and rate).
  - Window: 0.5–0.9 of the crop cycle, whole dekads (floor of 0.5 C to ceiling of 0.9 C, C the calendar cycle in dekads).
  - Count: sine degree days (hourly curve between daily Tmin and Tmax, as for maize) above 32.5 °C.
  - Rate: k 0.025 (low 0.025, high 0.0425 under drought). **A rescaling by stream B and the orchestrator, not a published rate:** the maize trial rate k 0.01 (whole season) divided by the window's 0.4 share of the cycle, so a window holding all of a season's hot hours would give the maize loss.
  - Interim, low confidence, Pending expert review. No sorghum heat function has yet ordered observed yields (Sahel ρ +0.009 for this window, below). Placement caveat kept: a one-dekad shift changes 20–40 % of Sahel tiers.
  - Base 32.5 °C stays (decision 0009 section 5).
  - Pigeon pea follows (proxy). Both rows changed in `data/loss_functions.csv` on 10 Dec 2026.
  - **Tier bands of their own (`data/hazard_loss_rule.csv`, interim).** The general heat bands (Kenya maize, heat window) do not fit the new count: at k 0.025 they gave 19 / 65 / 92 % tier losses. The new bands are the p25, median and p75 of sine degree days in 0.5–0.9 of the cycle among Sahel season-years in each of today's tiers (T2 thresholds, heat window), sorghum-area weighted. Pigeon pea takes the same bands by proxy (its own exposure is not computed).

    **Tier window, 13 Dec 2026 (Pete: "A: loss window").** Season-years are now grouped by today's T2 tiers counted in the loss window itself, 0.5–0.9 of the cycle, not in the crop-table window (days 40–100 after sowing). The bands below replace those of 10 Dec 2026 (kept in the last columns). Sahel cube `8265609813f91507`, calendar `2c885c3a5454d506`.

    | Tier | Share of Sahel crop-area-years | Sine DD p25 / median / p75 | Tier loss, central (low–high) | 10 Dec 2026 (tiers in days 40–100): share, DD, loss | First version, old calendar | Before (general bands, k 0.01) |
    |---|---|---|---|---|---|---|
    | moderate | 30.8 % | 1.7 / 3.2 / 4.8 | 8 % (4–18 %) | 33.6 %; 2.7 / 6.0 / 10.3; 14 % (7–35 %) | 1.3 / 4.1 / 9.2: 10 % | 8 % (5–20 %) |
    | severe | 36.5 % | 9.1 / 12.3 / 16.8 | 26 % (20–51 %) | 20.1 %; 7.4 / 12.0 / 18.4; 26 % (17–54 %) | 5.5 / 9.5 / 15.5: 21 % | 34 % (19–65 %) |
    | extreme | 10.4 % | 26.0 / 31.2 / 39.2 | 54 % (48–81 %) | 14.0 %; 18.1 / 25.2 / 34.3; 47 % (36–77 %) | 16.3 / 22.1 / 29.5: 42 % | 64 % (50–95 %) |

    - Counting tiers in the loss window makes the bands consistent with the loss: they no longer overlap (moderate p75 4.8 below severe p25 9.1; on 10 Dec 7.4 to 10.3 overlapped), and the moderate spread narrows from 7–35 % to 4–18 %. Re-running the old grouping on calendar `2c885c3a5454d506` gives the 10 Dec bands back within 0.15 DD, a check on the change.

    - **Updated 10 Dec 2026 to the new Sahel calendar `85343ac08a80ad33`** (cc4a-hazards 0020, Pete's ruling): windows start at `sowing`, which is onset + 15 days in one-season West Africa, and the photoperiod cycle is 137 days (was 152). Both the tier window and the loss window start 15 days later, so more seasons reach the extreme tier (14.0 % against 6.9 %) and tier losses rise by 4–5 points. Kenya is unchanged (`sowing` equals `onset` there).
    - On the superseded calendar (`e383843ec43d2cd7`, from onset) the shares equalled today's Sahel T2 tiers (point 9, Sahel results), a check on the tier code.
    - Known step at 1,100 mm of yearly rain (cc4a-hazards): above it sorghum falls back to one cycle length (110 days), below it the photoperiod rule gives 131–139 days. The 0.5–0.9 window shows that step.
    - ~~**Open:** which window the tiers are counted in.~~ Settled 13 Dec 2026 (Pete, "A: loss window"): 0.5–0.9 of the cycle. Still open: cc4a-hazards to confirm the pipeline counts sorghum and pigeon pea tiers in the same window. Kenya is rarely hot (moderate in 6.3 % of season-years, median 1.0 DD; severe 0.4 %, median 11.9) and adds little area, so the bands are Sahel bands.
    - Replace the bands when the loss-defined tiers of this record are adopted.
    - Run: `sorghum_wide_window.py … bands-only` (13 Dec 2026; Sahel cube `8265609813f91507` with calendar `2c885c3a5454d506`; the script starts windows at `sowing` when the calendar has it, and counts tiers in 0.5–0.9 of the cycle; a last argument `tiers-T` gives the 10 Dec grouping).

*Today's sorghum heat window, as a fraction of the cycle.*
- The loss uses the cc4a-hazards crop-table window: from 4 dekads after the usual onset, 6 dekads long (days 40–100). It comes from the Concern (2017) stages "floral initiation, anthesis" to "blooming, soft dough" (decision 0007 there), rounded to dekads. It is the same number of days in every cell.
- Against the calendar cycle (cc4a-hazards 0017, proposed), sorghum-area medians:

  | Cells (cycle rule) | Share of sorghum area | Cycle | Today's window as a fraction of the cycle | Calendar's own heat window (0017, not used by the loss today) |
  |---|---|---|---|---|
  | Kenya, all (Concern stage sum) | 100 % of 0.55 Mha | 110 d | 0.36–0.91 | 0.38–0.88 |
  | Sahel, photoperiod rule | 52 % of 13.6 Mha | 152 d | 0.26–0.66 | 0.79–1.00 (flowering to maturity, 32 d) |
  | Sahel, Sahel fixed length | 26 % | 95 d | 0.42–1.05 (runs past maturity) | 0.39–0.89 |
  | Sahel, Concern stage sum | 22 % | 110 d | 0.36–0.91 | 0.38–0.88 |

- So today's window is wider than 0.4–0.7: about 0.55 of a 110-day cycle against 0.3, and it reaches further into grain filling. In photoperiod cells it ends before flowering.

*Where sorghum flowers in its cycle (literature).*
- **Day-neutral or thermal-time types:** half-bloom usually comes at about **two-thirds** of the time from planting to physiological maturity, and flowering to maturity takes about one-third. Growing-point differentiation comes at about one-third (Texas A&M AgriLife Research and Extension Center at San Angelo, from Vanderlip's *How a sorghum plant develops*; Vanderlip and Reeves 1972 define the stages). The calendar's flowering at maturity minus 32 days gives 0.66–0.71 in the same cells, which agrees.
- **Heat-sensitive stages:** 10-day heat spells at flowering and in the 10 days before it cut seed set and yield most; heat 10–30 days after flowering also cut yield, more at the start of grain filling (Prasad et al. 2008, growth chamber). Days 10 to 5 before anthesis and 5 days either side of it were the most sensitive for floret fertility; heat in grain filling cut grain weight (Prasad et al. 2015). A sensitive span from late booting to mid grain filling is therefore about **0.55–0.9** of a thermal-type cycle.
- **Photoperiod-sensitive Sahel and savanna types:** they flower by day length, about 10 days before the usual end of the rains, and mature 30–35 days later (cc4a-hazards 0013, citing Haussmann et al. 2012 and Sissoko et al. 2018; Kouressy et al. 2008 and Folliard et al. 2004 model this response in Mali, titles only, not read). The calendar puts flowering at **0.77–0.81 of the cycle** (10–90 % of photoperiod area; median 0.79). The "day 266" in the orchestrator's brief is the day of year: usual onset about day 144 plus about 120 days to flowering, in a 152-day cycle.
- **One fraction for both?** 0.4–0.7 does not fit sorghum: thermal-type flowering (0.67) sits at its end, and photoperiod flowering (0.79) lies outside it. On the Sahel cube, flowering (maturity minus 32 days) falls inside the window in 26 % of sorghum area for 0.4–0.7, 52 % for 0.35–0.75, and **100 % for 0.5–0.9**. So one fraction can serve both kinds of cell, if it is 0.5–0.9. That window trims the last tenth of grain filling in photoperiod cells.

*Numbers* (`analysis/loss_defined_tiers/sorghum_wide_window.py`; Sahel cube `8265609813f91507` with calendar `e383843ec43d2cd7`, 1981–2025; Kenya cube `f3949d0570514eac` with calendar `713f2211b833bf80`; first season; windows at the usual onset; base 32.5 °C; bands 10 / 25 / 50; sorghum-area weighted). Windows are whole dekads from the usual onset, with cycle C = rint(cycle_days / 10). A fraction a–b runs from floor(aC) to ceil(bC), rounded outwards so it is never narrower than asked. "Shift" moves the window one dekad earlier or later at the same length; the share is of crop-area-years whose tier changes against the unshifted window. The season-anchored rate is k 0.01 divided by the window's share of the season (0.033 for 0.4–0.7, 0.025 for 0.35–0.75 and 0.5–0.9), as for W1 in maize.

Sahel (13.6 Mha):

| Window | Construction, k | Mean DD | Mean loss | Tiers (none / mod / sev / ext) | Tier differs from current row | Shift −1 dekad: mean loss (tiers changed) | Shift +1 dekad |
|---|---|---|---|---|---|---|---|
| Today (days 40–100) | Tmax, 0.01: **current row** | 44.8 | 29.6 % | 29.4 / 21.9 / 25.7 / 22.9 | — | 36.2 % (36.5 %) | 27.8 % (26.4 %) |
| Today (days 40–100) | sine, 0.01 | 8.8 | 7.8 % | 72.4 / 20.6 / 6.5 / 0.5 | 70.1 % | 9.9 % (19.1 %) | 8.1 % (11.6 %) |
| Calendar heat window (0017) | Tmax, 0.01 | 50.8 | 35.2 % | 19.4 / 15.4 / 35.8 / 29.5 | 42.7 % | 31.1 % (41.3 %) | 41.4 % (33.1 %) |
| Calendar heat window (0017) | sine, 0.01 | 10.4 | 9.4 % | 59.7 / 34.9 / 5.2 / 0.2 | 64.9 % | 8.0 % (21.6 %) | 12.2 % (23.6 %) |
| 0.4–0.7 | Tmax, 0.01 | 21.8 | 17.5 % | 45.1 / 25.6 / 24.1 / 5.3 | 45.9 % | 22.3 % (30.4 %) | 17.0 % (24.3 %) |
| 0.4–0.7 | sine, 0.01 | 3.9 | 3.7 % | 89.5 / 9.9 / 0.6 / 0.0 | 70.6 % | 5.3 % (10.3 %) | 3.6 % (6.6 %) |
| 0.4–0.7 | sine, 0.033 | 3.9 | 10.9 % | 62.7 / 22.9 / 12.5 / 1.9 | 65.9 % | 15.1 % (26.0 %) | 10.6 % (20.0 %) |
| 0.35–0.75 | Tmax, 0.01 | 40.4 | 28.4 % | 28.6 / 23.2 / 27.1 / 21.1 | 30.7 % | 35.2 % (33.9 %) | 27.3 % (27.1 %) |
| 0.35–0.75 | sine, 0.01 | 7.8 | 7.0 % | 73.5 / 22.3 / 4.1 / 0.2 | 70.2 % | 9.8 % (17.2 %) | 6.7 % (11.5 %) |
| 0.35–0.75 | sine, 0.025 | 7.8 | 15.5 % | 51.3 / 24.4 / 19.5 / 4.8 | 56.0 % | 20.9 % (31.1 %) | 14.7 % (22.0 %) |
| **0.5–0.9** | Tmax, 0.01 | 41.9 | 29.8 % | 26.2 / 19.0 / 33.5 / 21.3 | 51.4 % | 25.3 % (36.4 %) | 37.9 % (36.0 %) |
| **0.5–0.9** | sine, 0.01 | 8.1 | 7.4 % | 71.1 / 25.3 / 3.5 / 0.1 | 67.3 % | 5.8 % (16.0 %) | 10.7 % (24.0 %) |
| **0.5–0.9** | sine, 0.025 | 8.1 | 16.4 % | 44.8 / 29.2 / 22.0 / 4.0 | 56.7 % | 13.1 % (30.5 %) | 22.8 % (36.7 %) |
| Flowering (maturity − 32 d), −3 to +2 dekads | Tmax, 0.01 | 44.5 | 31.0 % | 26.5 / 18.0 / 31.1 / 24.4 | 41.6 % | 28.4 % (37.6 %) | 36.5 % (35.8 %) |
| Flowering (maturity − 32 d), −3 to +2 dekads | sine, 0.01 | 8.9 | 8.1 % | 67.5 / 27.6 / 4.7 / 0.2 | 68.1 % | 7.9 % (18.7 %) | 10.0 % (22.5 %) |
| Flowering (maturity − 32 d), −3 to +2 dekads | sine, 0.01 × C/5 (median 0.022) | 8.9 | 17.6 % | 41.2 / 28.6 / 25.9 / 4.2 | 55.6 % | 16.0 % (35.0 %) | 22.3 % (36.2 %) |
| Whole season (onset to calendar cycle), reference | Tmax, 0.01 | 209.5 | 78.0 % | 2.5 / 3.0 / 8.6 / 85.9 | 74.6 % | 83.1 % (8.9 %) | 73.9 % (10.5 %) |
| Whole season (onset to calendar cycle), reference | sine, 0.01 | 51.7 | 37.1 % | 12.3 / 16.1 / 42.8 / 28.8 | 54.0 % | 44.0 % (27.5 %) | 32.6 % (22.4 %) |

Kenya (0.55 Mha; 110-day cycle everywhere): sorghum rarely reaches 32.5 °C. Current row: 1.7 Tmax DD, mean loss 1.4 %, tiers 95.7 / 2.5 / 1.4 / 0.4; a one-dekad shift changes 2.3–2.4 % of tiers. 0.5–0.9: 1.3 Tmax DD, 1.1 %; on sine degree days, 0.2 DD and 0.2 % (0.4 % at k 0.025). Whole season: 7.6 Tmax DD and 5.5 %, or 1.2 sine DD and 1.1 %. Every window is within 2.5 % of today's tiers on Tmax and within 4.3 % on sine degree days.

*Reading:*
- **Construction matters more than the window.** In the Sahel, Tmax degree days above 32.5 °C are about five times sine degree days in every window (44.8 against 8.8 for today's window). On today's construction, 0.5–0.9 keeps the current level (29.8 % against 29.6 %); 0.4–0.7 halves it (17.5 %). On sine degree days every in-season window gives 4–9 DD: 4–8 % mean loss at k 0.01, and 11–18 % at the season-anchored rate.
- **Sahel heat sits at the edges of the season.** Season sine degree days are 51.7, but any window between 0.35 and 0.9 holds only 4–9. Most hours above 32.5 °C fall in the weeks just after onset, before the rains cool the days, and some after the rains end. That is why the season-long sum gave implausible losses and a flowering window does not.
- **The test of "not very precise" fails for every window.** A one-dekad shift changes 24–41 % of Sahel tiers on today's construction, and 20–37 % on sine degree days at the season-anchored rates (mean losses 11–18 %). A wider window does not help: 0.35–0.75 moves no less than 0.4–0.7. The window edges sit on the steep heat gradient around onset and cessation, so placement matters whatever the width. Only 0.4–0.7 at k 0.01 moves little (7–10 %), and only because it sits in the cool mid-season and almost every season stays in "none". The whole-season sum changes few tiers (9–11 %) only because 86 % of seasons are already extreme. Kenya moves little because it has little heat.
- **Yield test (Sahel, HarvestStat main season, 7,649 unit-years in 258 units, 1981–2023; Kenya has no 'Long'-season sorghum unit with 10 or more years):** no window, on either construction, gives the expected negative ρ. All unit-years: +0.001 to +0.032. Partial on drought loss: −0.002 to +0.038, with only the whole-season Tmax sum below zero, and it is not significant. Drought loss under 10 %: +0.016 to +0.044. Today's window and the maturity-anchored window are significantly positive in places; the 0.4–0.7, 0.35–0.75 and 0.5–0.9 windows have intervals spanning zero, or touching it.

*Recommendation (Pending expert review; Pete decides):*
- **Window: 0.5–0.9 of the calendar cycle, in whole dekads** (start floor(0.5 C), end ceil(0.9 C)), from the usual onset.
  - It is a fraction, not a phenology date, and holds flowering in both thermal-time cells (about 0.67) and photoperiod cells (about 0.79): 100 % of Sahel sorghum area, against 26 % for 0.4–0.7.
  - It matches the sensitive span in the literature (late booting to mid grain filling, about 0.55–0.9).
  - It leaves out the hot weeks after sowing that made the season-long sum implausible.
  - On today's construction it keeps the current level of loss (29.8 % against 29.6 %), so taking it changes the window, not the size of sorghum losses.
  - Its weakness is shared by every option: tiers move with a one-dekad shift. Placement uncertainty stays a caveat on sorghum heat tiers in the Sahel.
- **Rate, base and construction stay open** and should be decided together. Same window, Sahel mean loss: 29.8 % (Tmax degree days, k 0.01, today's construction), 7.4 % (sine, k 0.01), 16.4 % (sine, season-anchored k 0.025). Pigeon pea inherits whichever is chosen.
- **One rule for the other crops?** Not one fraction, but one form: a window from about 0.15 of the cycle before the crop's flowering fraction to about 0.2 after, in whole dekads, rounded outwards.
  - Maize (flowering at 0.51–0.55, literature above) gives about 0.4–0.7, which is Pete's sketch and the W1 option. Maize keeps whole-season degree days, as decided; this only fixes the window W1 would use if expert review asks for a flowering weight.
  - Sorghum (0.67 thermal, 0.79 photoperiod) gives about 0.5–0.9.
  - The other general-rule cereals (barley, wheat, small millet, other cereals) would need their own flowering fraction from the literature. None has been checked, so they keep today's heat window until then.
  - Pearl millet: the recommendation stays season sine degree days at 36 °C (Sahel results above). If Pete prefers a window there too, the same form applies, with photoperiod-type flowering from the calendar.
- **Yield caveat stays attached:** no heat function or window, sorghum's included, has yet ordered observed yields in the expected direction (Kenya maize, Sahel pearl millet and sorghum).
- **For the pipeline (note, not a request):** the calendar's own per-cell heat window (0017) differs from the crop-table window used today. It changes 43 % of Sahel sorghum tiers on today's construction (mean loss 35.2 % against 29.6 %). In photoperiod cells it runs from flowering to maturity (0.79–1.00).

**Scope beyond maize: proposal only (Pete has ruled on maize, nothing else).** Each heat loss function is listed with the degree-day construction and season window its source used, against what we apply today:

| Function in `loss_functions` | Source of k | Source: construction, window, base | Applied today | Mismatch |
|---|---|---|---|---|
| maize (own) | Lobell et al. 2011 (E-0006) | Hourly sine from Tmin and Tmax; sowing to 150 days; 30 °C | Daily Tmax minus 30; heat window | Construction and window. **Decided: Lobell's basis** |
| general cereal rule (barley, wheat, small millet, other cereals) | Lobell et al. 2011, lent by decision 0002 | As maize | Daily Tmax above each crop's `heat_moderate_c`; heat window | Construction, window and base: k fitted at 30 °C is applied at other bases (decision 0005) |
| sorghum (general k, base 32.5 °C) | Lobell et al. 2011; Schlenker and Lobell 2010 (F-0007) as cross-check: daily sine from Tmin and Tmax, whole growing season, country yields | As maize | Daily Tmax minus 32.5; heat window | Construction, window, base. **Sahel cube (9 Dec 2026):** season sine DD at 32.5 °C give 37–43 % mean loss at k 0.01, which is implausible. **Ruled (Pete, 9 Dec 2026): not moved to whole-season degree days; a flowering window is kept, wide and approximate. Interim, Pending expert review.** Proposed window: 0.5–0.9 of the calendar cycle in whole dekads (sorghum sub-point). **Ruled 10 Dec 2026 (Pete): 0.5–0.9 of the cycle, sine degree days, k 0.025 (rescaled, not published). Interim, low confidence; in `loss_functions`** |
| pearl millet (general k, base 36 °C) | Lobell et al. 2011 | As maize | Daily Tmax minus 36; heat window | Construction, window, base. ~~Flag: on a sine day DD and loss would fall sharply.~~ **Checked on the Sahel cube (9 Dec 2026): they do not.** Season sine DD at 36 °C are 10–17, giving 9–15 % mean loss against 8.5 % today. Recommended: base 36 °C, season sine DD, k 0.01. **Ruled 10 Dec 2026 (Pete, "Crop cycle"): sine DD over the crop's own cycle; stopgap 110 days (11 dekads) until the season-fit maturity classes exist; in `loss_functions`** |
| rice (own) | Dong et al. 2023 (E-0540) | Hourly degree days above 30 °C; fixed season 1 May to 30 Sep (about the whole season); 30 °C | Daily Tmax minus 30 in practice (the row's metric says hourly); heat window | Construction (in practice) and window. **Open (10 Dec 2026, with stream A2):** k was fitted on flooded rice (95 % irrigated) against air temperature in humid Northeast China. Panicle cooling under flooding depends on humidity (none or warming in humid still air; 5–7 °C in dry air; A2 hand-over `Heat buffering evidence/A2-rice-baseline-handover-2026-12-10.md`). So the rate may overstate the loss for flooded rice in the dry Sahel and understate it for rainfed rice. Any offset would need humidity or vapour-pressure deficit, not a fixed °C. No cooling offset for irrigated rice (it would count the water's cooling twice). Rice rows unchanged |
| groundnut (own) | Schlenker and Lobell 2010 (E-0689); crop model as support (E-2011) | Daily sine from Tmin and Tmax; whole growing season (crop calendar); 30 °C; country yields | Sine degree days above 30 °C from sowing over the calendar cycle (128 days); own tier bands | None. **Accepted 11 Dec 2026 (Pete, "Accept as proposed"): k 0.0013 (0.0004–0.0022), medium within the range of validity (about 170 season degree days), low beyond; in `loss_functions` (decision 0013 amendment of 11 Dec 2026)** |
| groundnut, high value (not used) | Sembene et al. 2025 (E-0691) | Degree days above 35 °C over the growing season, ERA5; the temperature statistic is not seen | Not used: context only, sets no parameter (11 Dec 2026) | Construction unknown |
| soybean (proposal) | Schauberger et al. 2017 (E-0694) | Days in 3 °C temperature bins from Tmin and Tmax; season March to August; per-day effect converted to per degree day by an assumed excess | Proposal: degree days above 30 °C over the heat window | Form (time in bins, not degree days), window and construction |
| cassava, yam, other roots | none (`form` none) | — | No heat loss | None |

Reading:
- Every source with a degree-day slope used a sine or hourly construction from Tmin and Tmax, over the whole season. None used daily Tmax over a reproductive window.
- So the maize decision, if extended, would move every function onto its source's basis.
- The biggest effect would be for pearl millet at 36 °C. Its base and its k need to be looked at together.

**Amendment text for other records (to apply once 0014 leaves Draft; not edited yet):**
- **0001 point 3:** replace "summed over the heat window" with "summed from sowing (onset) to 150 days or maturity, hourly on a sine curve between daily Tmin and Tmax, as in Lobell et al. 2011 (decision 0014 point 9)". The 24 Nov amendment already adopted Lobell's construction but kept the heat window. This closes that gap for maize.
- **0002, Context and the `metric` example:** "degree days above the crop's moderate threshold in its heat window" becomes "degree days above `metric_base_c` over the window its source used (maize: sowing to 150 days)".
- **0005, `exp_dd` row of the forms table:** "DD = hourly degree days above `metric_base_c` over the heat window" becomes "… over the season window of the source that fitted k". For Lobell, that is sowing to 150 days.
- **0009 section 1:** the heat window stays for the day-count descriptors only (point 3); losses no longer use it for maize.
- **`docs/hazard_loss_rule.md`, heat section:** it already says how Lobell counted. Drop the heat-window wording for maize, and mark the general bands as interim.
- **`data/loss_functions.csv`, maize `metric` field** (at rebuild, point 10): "hourly sine degree days above 30 °C from Tmin and Tmax, sowing to 150 days".

### 10. What gets rebuilt, and in what order (plan only; nothing done yet)

Marks: **now** = stream B can do it in cc4a-evidence without the pipeline; **needs Tmin** = waits for the sine degree days that point 9 now requires (decided 9 Dec 2026), which need daily Tmin; **pipeline** = a request to cc4a-hazards (read only for stream B). Draft request: OneDrive topic folder "Stress tiers and heat loss", "2026-12-09 - REQUEST - cc4a-hazards loss tiers and sine degree days.md".

**Data on disk (checked 9 Dec 2026):** the cc4a-hazards Kenya and Sahel stores hold daily Tmax and rainfall only (dekad cube, hot-day ladder, onset). No pipeline store holds Tmin. The source (CHIRTS-ERA5 daily) has it in the same pinned store and grid, and the pipeline already opens it for its station covariates; the acquire stage would add it to the daily copy. That is a download and a pipeline step, so stream B does not do it. The ERA trial-site files of decision 0012 do hold Tmin; stream B used them read-only for the daily-range check in point 9. Until then, maize heat on Lobell's basis can only be approximated from the Tmax ladder with an assumed daily range (point 9), and is marked interim. Sine degree days cannot be derived from dekad sums; the pipeline must compute them from the daily copy, per base temperature, and sum them to dekads.

**A. cc4a-evidence (stream B's files, and shared files on the orchestrator's go)**

1. **now:** `data/rule_parameters.csv`: add the band set as parameters (`loss_band_moderate` 0.10, `loss_band_severe` 0.25, `loss_band_extreme` 0.50, band-set name `B2`), with decision 0014 as the source. build.py reads the bands from there, never from code.
2. **now:** `data/definitions.csv` and `data/dictionary.csv`: the meaning of each tier as a loss band ("none" = L < 10 %); a "no estimate" level for crop and hazard pairs with no function (point 5); the band-set and `loss_functions`-version provenance fields (point 4).
3. **now (drought), needs Tmin (heat):** `build.py`, `hazard_loss()`. Today it takes hazard bands from `data/hazard_loss_rule.csv` and derives a loss per tier. Under loss tiers it runs the other way: each tier is a loss band, and build.py inverts each crop's function to give the hazard values at the band edges.
   - Drought: rain fraction 1 − edge / ky, at central, low and high ky. Maize central 0.92 / 0.80 / 0.60.
   - Heat: degree days −ln(1 − edge) / k. These edges do not depend on how degree days are counted (maize at k 0.01: 10.5 / 28.8 / 69.3 DD). What changes under point 9 is how many seasons reach them, which needs the pipeline.
   - The tier's representative loss also needs settling: the band middle in the table for now, the mean of the seasons in the tier once the pipeline gives it.
4. **now (drought, and heat edges), needs Tmin (heat tier losses and shares):** `tables/hazard_loss.csv` and `tables/crop_thresholds.csv` rebuilt from that.
   - Drought levels in `crop_thresholds` become crop-specific: 1 − edge / ky times the requirement, instead of 1.0 / 0.8 / 0.6 for every crop.
   - Heat temperatures stay, as descriptors (point 3).
   - `data/hazard_loss_rule.csv` (the general hazard bands) becomes a superseded record, kept for the history. The heat-tier columns in `data/crop_thresholds_inputs.csv` are the orchestrator's file and are not touched.
5. **now:** build.py checks:
   - bands increasing and inside (0, 1);
   - every tier row matches its function at the band edges;
   - deferred functions give "no estimate", never "none";
   - the low ≤ central ≤ high ordering of the implied hazard edges;
   - provenance fields filled.
6. **now (text), applied once 0014 leaves Draft:** amendment notes in 0001 (tiers become loss bands), 0002 point 3 (tier losses are now band edges inverted through the function, not losses at hazard bands), and 0009 sections 1–2 (day rule and N1 guard become descriptors; `hot_dry` derived at Ld and Lh ≥ 10 %, tier from the combined loss). Also `docs/hazard_loss_rule.md` rewritten to match.
7. **now:** in `data/loss_functions.csv`, the maize heat row's `metric` becomes "hourly sine degree days above 30 °C from Tmin and Tmax, sowing to 150 days". k is unchanged. Mark today's maize tier losses interim (point 9). The other heat rows wait for Pete, one function at a time (point 9 scope table).

**B. Requests to cc4a-hazards (pipeline; stream B does not edit that repo)**

8. **pipeline, drought now:** compute the season rainfall fraction per cell, crop and season, apply ky and tier by the B2 bands (point 7, steps 2–3 and 5). Drought does not depend on the degree-day basis.
   - The drought window is fixed at the cell's usual onset too (cc4a-hazards 0016). In Kenya that raises drought tiers against each year's onset: none 62 % instead of 71 % for maize (point 9 table), because failed and late seasons now fall inside a fixed window.
   - Each year's own onset is separate drought information (late start, failed season). How it enters the drought loss is still open: a second drought term, a ky on the shortened season, or a flag. It is not settled here.
9. **pipeline, needs Tmin:** acquire daily Tmin (with a station check like the Tmax offset), compute sine degree days above each function's base from onset to 150 days (and to maturity, for comparison), apply each crop's heat function, combine Ld and Lh, and tier the combined loss.
10. **pipeline:** keep day counts against the three temperatures as descriptor outputs (point 3), and write the `loss_functions` commit and band-set name into the provenance.
11. **pipeline, after 8–9:** QC re-run on loss tiers before adoption: constant-tier share, yield ordering, and the Sahel HarvestStat test (0009 section 5).

**C. Other streams (flag only)**

12. Streams A and A2: re-bin D12 and all-ERA trial seasons by the control's predicted loss under B2. Drought can start now. Heat waits for sine degree days from Tmin (point 6). Trial sites with station Tmin could be done earlier.

**Order:**
- First: 1, 2 and 5. Then 3 and 4 for drought, with request 8 sent to cc4a-hazards. These can all go ahead now.
- Also now: 7 (the maize metric text), and the request note to cc4a-hazards (8–10).
- When the pipeline has Tmin: request 9, then 3 and 4 for heat.
- Then the QC re-run (11). After it passes: 0014 leaves Draft, and the amendments in 6 and in point 9 are applied.

### Before 0014 leaves Draft

Accepted on 18 Dec 2026 before these were done (Pete, "Accept and update table (Recommended)"). They remain open.

**18 Dec 2026, drought done:** point 10 items 1–4 are done for drought (Pete, 18 Dec 2026, "Drought now, heat later (Recommended)"): the band set is in `rule_parameters`, the `none` and `no_estimate` levels and the `band_set` field are in `definitions` and `dictionary`, `build.py` derives each crop's drought bands from its ky, and `hazard_loss` and `crop_thresholds` are rebuilt. The amendments of item 6 are applied for drought to 0001, 0002 and 0009 (0005 states no drought tiers). Heat waits. The `loss_functions` version field (point 4) is not added: `build.py` cannot know the commit at build time.

**18 Dec 2026, extreme drought central value.** Pete was asked: "what is the typical loss of an 'extreme' drought season? For maize the band is rain below 60 % of water need." His answer, typed on 18 Dec 2026 and relayed by the orchestrator: "Half the need, as before (Recommended)". The extreme tier's central loss is taken at half the requirement (`drought_extreme_central_at` = 0.5 in `rule_parameters`) where that lies inside the crop's extreme band (ky ≥ 1); crops with ky below 1, whose extreme band ends below 0.5, take the band centre. Moderate and severe stay at the band centre. Maize extreme stays at 62 %; groundnut (ky 0.70) is 60 %. **Provisional:** to be revisited when the pipeline gives the observed spread of extreme seasons. Pending expert review.

1. **QC re-run on loss tiers** (point 10, request 11): constant-tier share, yield ordering, and the Sahel HarvestStat test. It needs drought tiers from the pipeline, and heat tiers on sine degree days. Add Lobell's text check: cells with season mean Tmax below 28 °C (Tavg below 23 °C) should show little maize heat loss on the new basis. Run the QC on fixed windows (the default), and repeat it on each year's onset (the sensitivity), since the two give different tier shares (point 9). The yield-ordering test should show whether failed seasons inside fixed windows line up with low yields.
2. **Tmin:** ~~acquired~~ done for Kenya (cube `f3949d0570514eac`, 9 Dec 2026; offset-corrected with Tmax by Pete's ruling). Still to do: the Sahel cube (`8265609813f91507`, building), and a **station check of the Tmin level**, which is not yet done.
2b. **Yield check of the heat loss:** Kenyan county maize yields (HarvestStat) show no negative relation with predicted heat loss under any variant, today's metric included (point 9, flowering weight). The Sahel test (0009 section 5) and expert review should look at this before the heat part leaves Draft.
3. **Expert review** of the bands and their evidence (1a), the degree-day basis (point 9), and the "no estimate" rule (point 5).
4. **Pete's rulings on the other heat functions**, one at a time (point 9 scope table). At minimum: pearl millet, whose 36 °C base was set on Tmax day counts and would give almost no degree days on a sine day.
5. **Streams A and A2 re-binning** of trial seasons on loss tiers (point 6), at least for drought, so that `m` is not pooled across old and new tiers.
6. **Human check of the EU and US legal texts** on the official pages (1a limits).
7. Then apply the amendments to 0001, 0002, 0005 and 0009 (point 10 item 6, point 9).

## Open

- ~~Band option B1 or B2 (point 1).~~ Settled 9 Dec 2026: 10 / 25 / 50 % (Pete), after the literature check (1a).
- ~~Loss-defined or hybrid tiers (point 8).~~ Settled 9 Dec 2026: loss-defined (Pete).
- ~~The degree-day definition for Lobell's k (point 9).~~ Settled 9 Dec 2026 for maize: Lobell's basis (Pete). Still open: the Tmin source and its bias; the other heat functions (point 9 scope table); the 30 °C base (not ruled on).
- ~~Window start for degree days and seasons (point 9).~~ Settled 9 Dec 2026: the cell's usual onset (Pete, "Yes, mean onset"; cc4a-hazards 0016). Still open: median of the years' onsets (pipeline proposal) or `mean_start`; and how each year's onset enters drought.
- Whether the 0009 QC tests (constant-tier share, yield ordering) are re-run on loss tiers before adoption. Recommended: the Sahel HarvestStat test (0009 section 5) can be repeated with loss tiers at no extra data cost.

## References

- Carter M, de Janvry A, Sadoulet E, Sarris A (2017). Index insurance for developing country agriculture: a reassessment. *Annual Review of Resource Economics* 9: 421-438. <https://doi.org/10.1146/annurev-resource-100516-053352>
- Doorenbos J, Kassam AH (1979). Yield response to water. FAO Irrigation and Drainage Paper 33. FAO, Rome.
- European Union (2013). Regulation (EU) No 1305/2013 on support for rural development by the European Agricultural Fund for Rural Development, Article 37. *Official Journal of the European Union* L 347: 487. EUR-Lex CELEX 32013R1305.
- European Union (2017). Regulation (EU) 2017/2393 (the Omnibus Regulation), amending Regulation (EU) No 1305/2013 among others. *Official Journal of the European Union* L 350: 15. EUR-Lex CELEX 32017R2393.
- Lobell DB, Bänziger M, Magorokosho C, Vivek B (2011). Nonlinear heat effects on African maize as evidenced by historical yield trials. *Nature Climate Change* 1(1): 42-45. <https://doi.org/10.1038/nclimate1043>
- Anderson WB, Seager R, Baethgen W, Cane M, You L (2019). Synchronous crop failures and climate-forced production variability. *Science Advances* 5: eaaw1976. <https://doi.org/10.1126/sciadv.aaw1976>
- European Court of Auditors (2019). Special report 23/2019: Farmers' income stabilisation. <https://op.europa.eu/webpub/eca/special-reports/cap-23-2019/en/>
- European Union (2021). Regulation (EU) 2021/2115 establishing rules on support for strategic plans under the common agricultural policy, Article 76. EUR-Lex CELEX 32021R2115.
- European Union (2022). Commission Regulation (EU) 2022/2472 declaring certain categories of aid in the agricultural and forestry sectors compatible with the internal market, Articles 2 and 25. EUR-Lex CELEX 32022R2472.
- Funk C, Turner W, McNally A et al. (2021). An agro-pastoral phenological water balance framework for monitoring and predicting growing season water deficits and drought stress. *Frontiers in Climate* 3: 716568. <https://doi.org/10.3389/fclim.2021.716568>
- GEOGLAM Crop Monitor. Early Warning classification system; Global classification system. <https://cropmonitor.org/early-warning-classification-system>; <https://www.cropmonitor.org/global-classification-system> (read 9 Dec 2026; no version or date on the pages).
- Kamali B, Jahanbakhshi F, Dogaru D, Dietrich J, Nendel C, AghaKouchak A (2022). Probabilistic modeling of crop-yield loss risk under drought: a spatial showcase for sub-Saharan Africa. *Environmental Research Letters* 17: 024028. <https://doi.org/10.1088/1748-9326/ac4ec1>
- Kim W, Iizumi T, Nishimori M (2019). Global patterns of crop production losses associated with droughts from 1983 to 2009. *Journal of Applied Meteorology and Climatology* 58: 1233-1244. <https://doi.org/10.1175/jamc-d-18-0174.1>
- Leng G, Hall J (2019). Crop yield sensitivity of global major agricultural countries to droughts and the projected changes in the future. *Science of the Total Environment* 654: 811-821. <https://doi.org/10.1016/j.scitotenv.2018.10.434>
- Lesk C, Rowhani P, Ramankutty N (2016). Influence of extreme weather disasters on global crop production. *Nature* 529: 84-87. <https://doi.org/10.1038/nature16467> (abstract only)
- Mann ML, Warner JM, Malik AS (2019). Predicting high-magnitude, low-frequency crop losses using machine learning: an application to cereal crops in Ethiopia. *Climatic Change* 154: 211-227. <https://doi.org/10.1007/s10584-019-02432-7> (abstract only)
- Mulungu K, Nyirenda Z, Nakamba B, Ngoma H (2026). Crop-specific impacts of the 2023/2024 drought on Zambia's agricultural production. *Climate Services* 44: 100710. <https://doi.org/10.1016/j.cliser.2026.100710> (abstract only)
- Ray DK, Gerber JS, MacDonald GK, West PC (2015). Climate variation explains a third of global crop yield variability. *Nature Communications* 6: 5989. <https://doi.org/10.1038/ncomms6989>
- Tian G, Boken VK (2005). Monitoring agricultural drought in China. In Boken VK, Cracknell AP, Heathcote RL (eds), *Monitoring and Predicting Agricultural Drought: A Global Study*. Oxford University Press, 354-368. <https://doi.org/10.1093/oso/9780195162349.003.0039> (abstract only)
- Tonnang HEZ, Balemi T, Masuki KF et al. (2020). Rapid acquisition, management, and analysis of spatial maize (*Zea mays* L.) phenological data: towards 'big data' for agronomy transformation in Africa. *Agronomy* 10: 1363. <https://doi.org/10.3390/agronomy10091363>
- Allen RG, Pereira LS, Raes D, Smith M (1998). Crop evapotranspiration: guidelines for computing crop water requirements. FAO Irrigation and Drainage Paper 56, Table 11. <https://www.fao.org/4/x0490e/x0490e0b.htm>
- US Code of Federal Regulations: 7 CFR 759.5 (secretarial disaster designation); 7 CFR 1437.3 and 1437.5 (Noninsured Crop Disaster Assistance Program); 7 CFR 402.4 (catastrophic risk protection endorsement). Read on Cornell LII, <https://www.law.cornell.edu/cfr/text/7/759.5> and the matching section pages.
- USDA Economic Research Service. Title XI: crop insurance program provisions. <https://www.ers.usda.gov/> (agriculture improvement act topic page, read 9 Dec 2026).
- Chisanga CB, Phiri E, Chinene VRN (2021). Evaluating APSIM- and DSSAT-CERES-Maize models under rainfed conditions using Zambian rainfed maize cultivars. *Nitrogen* 2: 392-414. <https://doi.org/10.3390/nitrogen2040027>
- Climate Hazards Center (2025). CHIRTS-ERA5. UC Santa Barbara. DataCite <https://doi.org/10.15780/G2F08J>; product page <https://www.chc.ucsb.edu/data/chirts-era5> (read 9 Dec 2026).
- Verdin A, Funk C, Peterson P et al. (2020). Development and validation of the CHIRTS-daily quasi-global high-resolution daily temperature data set. *Scientific Data* 7: 303. <https://doi.org/10.1038/s41597-020-00643-7> (paper not read; method from <https://www.chc.ucsb.edu/data/chirtsdaily>)
- Verdin J, Klaver R (2002). Grid-cell-based crop water accounting for the famine early warning system. *Hydrological Processes* 16: 1617-1630. <https://doi.org/10.1002/hyp.1025> (not read; classes from USGS and World Bank pages)
- Vogel E, Donat MG, Alexander LV et al. (2019). The effects of climate extremes on global agricultural yields. *Environmental Research Letters* 14: 054010. <https://doi.org/10.1088/1748-9326/ab154b>
- Vogel J, Rivoire P, Deidda C et al. (2021). Identifying meteorological drivers of extreme impacts: an application to simulated crop yields. *Earth System Dynamics* 12: 151-172. <https://doi.org/10.5194/esd-12-151-2021>
- Wilhite DA, Glantz MH (1985). Understanding the drought phenomenon: the role of definitions. *Water International* 10(3): 111-120. <https://doi.org/10.1080/02508068508686328>

- Prasad PVV, Pisipati SR, Mutava RN, Tuinstra MR (2008). Sensitivity of grain sorghum to high temperature stress during reproductive development. *Crop Science* 48: 1911-1917. <https://doi.org/10.2135/cropsci2008.01.0036> (abstract read)
- Prasad PVV, Djanaguiraman M, Perumal R, Ciampitti IA (2015). Impact of high temperature stress on floret fertility and individual grain weight of grain sorghum: sensitive stages and thresholds for temperature and duration. *Frontiers in Plant Science* 6: 820. <https://doi.org/10.3389/fpls.2015.00820> (abstract read)
- Vanderlip RL, Reeves HE (1972). Growth stages of sorghum [*Sorghum bicolor* (L.) Moench]. *Agronomy Journal* 64: 13-16. <https://doi.org/10.2134/agronj1972.00021962006400010005x> (abstract read: stage definitions, no timings)
- Texas A&M AgriLife Research and Extension Center at San Angelo. How a sorghum plant develops (web page, from Vanderlip's Kansas State extension bulletin). <https://sanangelo.tamu.edu/agronomy/agronomy-publications/how-a-sorghum-plant-develops> (read 9 Dec 2026; half-bloom at about two-thirds of planting to physiological maturity)
- Kouressy M, Dingkuhn M, Vaksmann M, Heinemann AB (2008). Adaptation to diverse semi-arid environments of sorghum genotypes having different plant type and sensitivity to photoperiod. *Agricultural and Forest Meteorology* 148: 357-371. <https://doi.org/10.1016/j.agrformet.2007.09.009> (title and search-result summary only; not read)
- Folliard A, Traoré PCS, Vaksmann M, Kouressy M (2004). Modeling of sorghum response to photoperiod: a threshold-hyperbolic approach. *Field Crops Research* 89: 59-70. <https://doi.org/10.1016/j.fcr.2004.01.006> (title only; not read)
- Haussmann BIG, Rattunde HF, Weltzien-Rattunde E, Traoré PSC et al. (2012). Breeding strategies for adaptation of pearl millet and sorghum to climate variability and change in West Africa. *Journal of Agronomy and Crop Science* 198: 327-339. <https://doi.org/10.1111/j.1439-037x.2012.00526.x> (as cited in cc4a-hazards decision 0013 for the photoperiod rule; not read by stream B)

DOIs checked against Crossref on 9 Dec 2026. The EU regulations have no DOI; they are cited by CELEX number. The 1a sources' DOIs and author lists were checked against Crossref the same day; the US rules are cited by CFR section and the GEOGLAM and ERS pages by URL. Sources marked abstract only were not read in full. Lobell's degree-day construction is read from the Methods of the paper (copy in the team library).
