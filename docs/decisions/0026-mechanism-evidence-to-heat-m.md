# 0026 Mechanism evidence to a heat mitigation value

**Status:** Draft, 23 Dec 2026. Pending expert review. Stream A2 wrote this for the orchestrator's heat-mechanism dispatch of 23 Dec 2026. Stream A1 cites it for the C1.x, C3.x and livestock cells. On 23 Dec 2026 stream A2 added the section "Crop-model check of the cells still open", on Pete's rulings "Crop-model simulation" and "A" (no heat credit, model findings documented here).

**Ruling it rests on:** Pete, 23 Dec 2026, relayed by the orchestrator. On the card "How should we fill the 44 heat mitigation cells that no trials cover?" he picked **"Mechanism evidence"**. The alternative was to leave those cells at no credit. The rule of 25 Nov 2026 still holds: mechanism evidence is used only for cells with no yield evidence in any stream.

**Builds on:** draft decision 0015, which turns a temperature reduction into m, and offset run 3, which Pete approved on 16 Dec 2026 ("Approve"; `analysis/heat_buffering_offset/offset_run3.py`). This record makes that route the rule for the cells below and settles the choices 0015 left open.

## Scope

The heat cells of `hazard_mitigation` that have no trial evidence. These are the A3 list of 23 Dec 2026: ERA check of the 44 NOTHING cells, in the shared notes. A cell that later gets yield evidence under heat moves to that evidence, and its mechanism row is replaced.

## Decision

1. **What counts as mechanism evidence.** A measured change in the temperature the crop or animal feels, under the practice against without it, in the same place and on the same days. In order of preference (0015 point 3):
   1. air temperature at crop height at the daily maximum;
   2. canopy or organ temperature (canopy, leaf, meristem, panicle);
   3. mean or seasonal air-temperature offsets.

   The following do not count, because no route turns them into avoided heat loss:
   - soil temperature;
   - soil water;
   - physiology markers (silicon, antioxidants, chlorophyll);
   - body temperature, respiration rate or THI in animals (see point 6).

   Measurements taken in a cool season or outside the crop's heat window are excluded.

2. **ΔT per practice.** From the qualifying measurements of the practice:
   - **central** = the median;
   - **low** = the smallest;
   - **high** = the largest;
   - all rounded down to the run grid (0.25, 0.5, 1, 2, 3 °C).

   A study that reports no difference, or only warming with no magnitude, enters as 0. This makes conflicting evidence pull the central value down, not out of the set. The row's `delta_t_c` is the central ΔT with the sign of the column (negative = cooler).

3. **Transfer between crops.** A soil-cover or canopy-cooling ΔT measured on one annual field crop may be used for another annual field crop of the same practice. The row's note says which crop it was measured on. It is never transferred to perennials, tree crops or animals.

4. **ΔT to m.** m = 1 − L(DD_T) / L(DD_C), with each crop's own heat loss function. Every day's Tmax in the function's window is lowered by ΔT. m is computed per season on the cc4a-hazards stores, and averaged by area within each tier (0015 point 1; offset run 3). For a group cell:
   - m comes from the crops in the group that run 3 computed;
   - the row takes the **lowest** m across those crops and regions at the central ΔT;
   - the others are given in the note.

   The level is the `mitigation_potential` bin nearest to m (definitions table). The note gives m at the low and high ΔT.

5. **Crops with no heat loss function, or no run.** For these the crop has no heat tier (decision 0014 point 5), so no row is written. The record's application table gives the cell's ΔT, ready for when stream B adds the function or a run covers the crop.

6. **Livestock.** No livestock heat loss function exists (0015 point 6). Rows may give the change in air temperature at animal height as `delta_t_c`, with THI and animal-response values in the note, and m stays blank. The level stays on direct animal-output evidence where any exists (as the G2.1 heat rows). A THI route needs a livestock heat function from stream B first.

7. **Every row:**
   - confidence low;
   - its note starts `mechanism:` and says "Pending expert review";
   - it cites decision 0026.

   A row whose ΔT shows warming is not rated harm on mechanism evidence alone: decision 0016 needs a with/without comparison under the hazard.

8. **No evidence.** A cell with no qualifying measurement gets no row. It is listed below as "no mechanism evidence", with what was searched.

## Application (stream A2 cells: C2.x and C4.1, 23 Dec 2026)

**C2.2 (mulch and residue).** The qualifying measurements are canopy temperatures in warm-season or hot conditions:

| Evidence | Crop and place | Canopy change |
|---|---|---|
| E-1176 | Wheat, Ludhiana | −0.5 °C |
| E-1179 | Spring maize at booting, Shaanxi, canopy minus air | −1.95 °C at 14:00 |
| E-1155 | Cotton, Ludhiana | −2.3 °C, midpoint of the printed ranges |
| E-1178 | Winter maize, Pantnagar | no difference: enters as 0 |
| E-1180 | Dryland wheat at grain filling | warmer, magnitude not given: enters as 0 |

- E-1177 (no-till residue, −3.7 °C) is excluded: cold dryland of Iran, not a heat condition.
- Median of {0, 0, 0.5, 1.95, 2.3} = 0.5 °C, so ΔT is 0 / 0.5 / 2 °C (2.3 rounded down to the grid). This matches the mulch mapping of offset run 3.

| Cell | Result |
|---|---|
| C2.2 legume | Run 3 plus the legume rerun of 23 Dec 2026 (stream B's soybean and common bean rows; `offset_run3.py` and `offset_run3_bean.py`). Moderate, m at 0.5 °C: common bean Sahel 0.13, common bean Kenya 0.17, groundnut Sahel 0.22, soybean Sahel 0.23, soybean Kenya 0.24, groundnut Kenya 0.26, so the row takes 0.13, level low (was 0.22, low). Severe: common bean Sahel 0.07, common bean Kenya 0.08, groundnut Sahel 0.14, soybean Sahel 0.15, soybean Kenya 0.18, pigeon pea Kenya 0.48, so the row takes 0.07, level none (was 0.14, low). Common bean's row is in window mean temperature, so 0.5 °C off Tmax is 0.25 °C off its metric. Lentil has no calendar season in the hazard stores: no run. No extreme row |
| C2.2 rice (conditional: upland or rainfed rice only) | Moderate: Sahel 0.13 (loss band), level low. Severe: Sahel 0.07 and Kenya 0.24 (T2), so the row takes 0.07, level none |
| C2.2 root_tuber, oilseed, fruit, other_crop | No heat function for any crop in the group: ΔT 0 / 0.5 / 2 °C waits (point 5) |
| C2.2 sugar_crop | Sugarcane has a heat function and three loss-defined tier rows (decision 0017), but no offset run 3 run: ΔT waits. (Corrected 24 Dec 2026: this cell said "no tier rows", which was wrong. The later crop-model check, section A below, ran the trash blanket.) |
| C2.1 all groups (living cover, decision 0020) | No mechanism evidence. The register has no canopy or air temperature measurement under a living cover. E-1039 is yield evidence for cereal, not one of these cells |
| C2.3 all groups (biochar) | No mechanism evidence. No canopy or air temperature measurement under biochar in the register; the heat searches of 9 Dec 2026 (A2, part 2) found none |
| C4.1 all groups (enhanced rock weathering) | No mechanism evidence. The silicon physiology evidence (E-1105) is not a temperature change, so no route converts it (point 1) |

The application covers the register as of main 2ebc313. Search log rows for C2.1, C2.3 and C4.1 heat are the A2 heat searches of 9 Dec 2026 and A3's ERA rows `SL-A3-ERA-2026.1`.

## Application (stream A1 cells: C1.x, C3.x and livestock, 23 Dec 2026)

Of A3's 44 cells, those in A1's share are C1.2 rice and the G1.1 and G1.2 livestock cells. No C3.x heat cell is on the list: every C3.1 and C3.2 heat cell has register evidence (the gap map of 22 Dec 2026 has them as "evidence only" or with a value), so they are outside this record's scope. The register had no mechanism row for any of these cells, so stream A1 ran a supplementary web search on 23 Dec 2026 (search log `SL-A1-HM-WEB`; abstracts read, DOIs checked on Crossref; not rerunnable).

**No row is written for any A1 cell.** None has a qualifying measurement under point 1.

| Cell | Result |
|---|---|
| C1.2 rice (DSR / SRI) | No mechanism evidence for the practice. No study measures crop, canopy or panicle temperature under direct seeding or SRI against puddled transplanted rice. What exists compares water regime only, and its sign is mixed. Senegal field trials found night-time meristem temperature lower without ponded water, but the abstracts give no magnitude (Stuerz et al. 2014a, b). A Philippine eddy-covariance study found 48 % more sensible heat flux over aerobic rice, a flux and not a temperature (Alberto et al. 2009). A pot trial in Wuhan found alternate wetting and drying cooled panicles by 0.6–1.8 °C under high temperature (Gao et al. 2025). That is practice C1.1, which has yield evidence under heat, so it is not used there either. Point 3 transfers ΔT between crops of one practice, not between practices |
| G1.1 cattle, sheep_goats; camels (conditional) (improved on-farm forage) | No mechanism evidence. Feed does not change the air temperature at animal height (point 6). The diet trials found measure rectal temperature, respiration rate, intake or milk under high THI, which point 1 excludes. They also point both ways. Lower-fibre roughage under THI 77–87 raised intake and milk and lowered rectal temperature in Thai crossbred dairy cows (Kanjanapruthipong and Thaboot 2006; Kanjanapruthipong et al. 2010). In US cows West et al. (1999) found no fibre × hot-weather interaction, and in Hereford feedlot cattle under excessive heat load a higher-roughage diet lowered body temperature (Mader et al. 1999). Nor do these trials test improved forage against farmers' forage. No trial was found for camels |
| G1.2 cattle, sheep_goats; camels (conditional) (planned rotational grazing) | No mechanism evidence. No study compares heat load under rotational and continuous grazing. The nearest results are shade from trees in silvopasture against unshaded rotational grazing (Lemes et al. 2021, which is G2.1) and housing cows at midday, neither of which is this practice |

What would change this:
- **Rice:** a field measurement of canopy or panicle temperature under DSR or SRI against transplanted rice in the heat window.
- **Livestock:** a livestock heat loss function from stream B, so that a THI or animal-response route could be written (point 6).

## Crop-model check of the cells still open (23 Dec 2026)

Everything in this section is Pending expert review. It adds no `hazard_mitigation` row and changes no value. Its purpose is to record why the cells below stay at no heat credit, and what that rests on.

### Rulings

Pete, 23 Dec 2026, on two cards in the orchestrator session, relayed by the orchestrator:

1. Card: "The 40 heat cells still lack evidence after the ERA, B and mechanism routes. Leave them at no credit, or ask the crop-model session to simulate them?" Pete: **"Crop-model simulation"**. Deadline: mid-January 2027.
2. Card: "The crop models give zero heat benefit for cover and biochar, a drought-only benefit for cane trash, and a negative value for rice DSR/SRI. How should these go into the mitigation table?" Pete: **"A - but we need to well document the emthdos and decisions extremely well"**. Option A as the orchestrator read it:
   - all these cells stay at no heat credit;
   - the model findings go into this record as the basis;
   - cane trash is not credited as heat, because its benefit is drought;
   - the negative rice value is recorded and flagged Pending expert review, but is not applied as a penalty.

The runs were made by the crop-model session [M] in the private repository `cc4a-crop-models` (decision 0003 there, commit 87f25e4; tables `runs/heatgap_m_table.csv` and `runs/heatgap_m_points.csv`). [M] rewrote decision 0003 in commit 6b2e2da the same day and added rice diagnostic runs (`runs/heatgap_rice_diag.csv`, `runs/heatgap_rice_diag_sites.csv`); the m table did not change. The rice reasoning below follows the rewrite (see "Correction, 23 Dec 2026" in section 4). That repository is not public, so the method is set out in full below.

### 1. The count: 42 cells, not 40

A3's list had 44 heat cells with no trial evidence (36 `yes`, 8 `conditional`). The A2 application above filled 2 of them, C2.2 legume and C2.2 rice, as 4 rows (moderate and severe for each). That leaves **42 cells**. The card's "40" appears to have subtracted the 4 rows rather than the 2 cells. The A1 application found no mechanism row for C1.2 rice or the livestock cells, so all 42 were still open.

[M] sorted the 42 by whether a crop model can represent them.

**A. A model can run them now: 10 cells.** Each has a crop with a heat loss function in `data/loss_functions.csv` (so there is a heat tier for m to attach to, point 5) and a model that can represent the practice.

| Cell | Crops run | Outcome |
|---|---|---|
| C1.2 rice (DSR, SRI) | rice | Run: negative m |
| C2.1 legume (living cover) | groundnut, soybean, common bean | Run: zero |
| C2.1 rice (conditional) | rice | Not run (section 5) |
| C2.1 sugar_crop | sugarcane | Not run (section 5) |
| C2.2 sugar_crop (trash blanket) | sugarcane | Run: rain-fed only, drought |
| C2.3 cereal (biochar) | maize | Run: zero |
| C2.3 legume (biochar) | groundnut, soybean, common bean | Run: zero |
| C2.3 rice (conditional) | rice | Run: zero |
| C2.3 sugar_crop (biochar) | sugarcane | Run: zero under rain; one irrigated site is an artefact |
| C2.3 perennial_tree_crop (conditional) | arabica coffee | Not run (section 5) |

Seven of the ten were run; three were not.

**B. A model exists, but the crop has no heat loss function: 10 cells.** Not started.

| Cells | Crops a model could cover | Crops no model covers |
|---|---|---|
| C2.1, C2.2, C2.3 root_tuber | potato, taro | cassava and yam (their heat row is `none`, so there is no heat loss to reduce); sweet potato (no model) |
| C2.1, C2.3 fibre | cotton | |
| C2.1, C2.3 vegetable | tomato | onion (no model) |
| C2.1, C2.2, C2.3 oilseed | sunflower | sesame (no model) |

To run these cells, each crop first needs a heat loss function derived from a model sweep and checked against field data, as was done for groundnut. A new loss row is stream B's table and needs Pete's ruling, so [M] did not start it. [M] estimates 1–2 days per crop.

**C. No crop model can represent them: 22 cells.**

- **Livestock, 6 cells:** G1.1 and G1.2 for cattle, sheep_goats and camels (camels conditional). There is no animal model in the toolset and no livestock heat loss function.
- **C4.1 enhanced rock weathering, 11 cells** (9 `yes`, plus rice and perennial_tree_crop `conditional`). Neither DSSAT nor DynACof simulates silicate weathering. Neither has any route from silicon, calcium or magnesium supply to heat tolerance. Entering it as a change in soil properties would invent the effect.
- **C2.2 and C2.3 fruit, 2 cells.** Banana has no DSSAT model, and its heat row is deferred.
- **C2.1, C2.2 and C2.3 other_crop, 3 cells.** The group has no crop to run, and tobacco has no model.

10 + 10 + 22 = 42.

### 2. Method

**Models.** DSSAT 4.8.2, Linux build from the `ag-cube-cm` repository of the CGIAR Climate Data Hub, commit 2a34217 (Jones et al. 2003; Hoogenboom et al. 2019).

| Crop | Model | Cultivar |
|---|---|---|
| Rice | CERES-Rice (RICER048; Ritchie et al. 1998) | IB0015 IR 64, heat-sterility threshold THOT 28 °C. The cultivar file has no African-fitted rice entry |
| Maize | CERES-Maize (MZCER048; Ritchie et al. 1998) | Site-fitted entries from the cultivar file: H614 (Kitale), H512 (Embu), Katumani Composite (Katumani, Kiboko), Oba Super 2 (Samaru, Numan), Obatanpa (Nyankpala), Sotubaka (Sotuba) |
| Groundnut | CROPGRO-Peanut (Boote et al. 1998) | GH0001 Chinese, a 90-day Spanish type fitted to trials in northern Ghana (Naab et al. 2004) |
| Soybean | CROPGRO-Soybean | 990007, the cultivar file's generic maturity group 7, a low-latitude group. The file has no African-fitted entry |
| Common bean | CROPGRO-Drybean | IB0014 Canadian Wonder, a red-kidney bush bean long grown in East Africa |
| Sugarcane | Canegro (Jones and Singels 2018) | NCo376, 12-month ratoons started on 15 October |

The rice, soybean and common bean cultivars were added for these runs and are Pending expert review. DynACof (arabica) was not run (section 5).

**Sites.**
- Field crops: 12 sites.
  - Kenya: Embu, Katumani, Kiboko, Kitale.
  - Senegal: Bambey, Nioro du Rip, Richard-Toll.
  - Mali: Sotuba.
  - Niger: Maradi.
  - Nigeria: Numan, Samaru.
  - Ghana: Nyankpala.
- Maize ran only at the 8 sites with a fitted cultivar.
- Sugarcane: 7 sites. Chiredzi (Zimbabwe), La Mercy (South Africa), Kenana (Sudan), Metahara (Ethiopia), Nchalo (Malawi), Numan (Nigeria) and Richard-Toll (Senegal).
- Kenyan sites have two seasons where the calendar gives two.

**Weather.**
- Field crops: the CC4A hazard pipeline's site export.
  - Rain: CHIRPS v3 (CHIRPS method: Funk et al. 2015).
  - Daily Tmax and Tmin: CHIRTS-ERA5, each corrected by its own site offset (cc4a-hazards decision 0027).
  - Radiation: NASA POWER.
- Sugarcane: the hazard session's corrected extract for its 7 sites.
- No new data were downloaded.

**Soils.**
- Field crops: ISRIC SoilGrids 2.0 profiles at each site (Poggio et al. 2021).
- Sugarcane: the generic DSSAT profile IB00000005, which holds 139 mm of plant-available water.

**Seasons.**
- Sowing is on the pipeline's rainfall-onset date each year, with its sowing delay.
- Rice is transplanted, or sown, on that same day.
- These are paired runs: practice and control share the same sowing dates, so a calendar error affects both arms alike.

**Warming.** Daily Tmax and Tmin are both raised by 0, 1, 2, 3, 4 and 5 °C.

**Water.**
- **Irrigated:**
  - Field crops: automatic irrigation refills the top 40 cm whenever it falls below 80 % of available water.
  - Sugarcane: refills the top 60 cm at 70 %.
  - Rice: has its own schedule, given with the practices below.
- **Rain-fed:** 100 % of observed rainfall.

**Years.** 40 crops per site and season, sown 1984 to 2023.

**Nitrogen.** Not simulated: the crop is never short of nitrogen, as in all earlier CC4A sweeps.

**How each practice was represented.** Each practice run is paired with a control run that differs only in the practice.

| Cell | Practice run | Control run |
|---|---|---|
| C1.2 rice, DSR | Dry seed drilled at 100 plants/m², no puddling. Irrigated: a 50 mm flood every 7 days from day 14 after sowing (after establishment on stored water) to day 150; the pond drains and the soil dries between floods | Puddled, transplanted rice: 21-day seedlings, 3 per hill, 25 hills/m². Irrigated: kept flooded at 50 mm from transplanting |
| C1.2 rice, SRI | Puddled; 10-day seedlings, 1 per hill, 16 hills/m² (25 × 25 cm). Irrigated: a 50 mm flood every 7 days from transplanting to day 150, drying between floods | As above |
| C2.1 legume, living cover | 3 t/ha of legume-cover residue on the surface at the start. Under rain, the soil starts at its lower limit 30 days before sowing, because the cover has used the stored water. The cover's own growth is not simulated | No residue. Under rain, the soil starts at a quarter of available water 30 days before sowing |
| C2.2 sugar_crop, trash blanket | 10 t/ha of trash left on the surface at the start of each ratoon | No residue (trash removed or burnt) |
| C2.3 cereal, legume, rice, sugar_crop, biochar | Soil-water properties of the top 20 cm changed by the pooled means of the meta-analysis of Edeh et al. (2020): drained upper limit +20.4 %, lower limit +16.7 %, saturation +9.1 %, bulk density −0.8 %. A layer partly inside 20 cm gets the share that is inside | Unchanged soil |

Rice water applies to every rice run, both control and practice:
- bunds are 100 mm high and percolation is 2 mm/day;
- rain-fed rice has the same bunds and puddling, with no water added;
- the 7-day flood cycle approximates "safe" alternate wetting and drying, in which a field is reflooded when the water falls about 15 cm below the surface (Carrijo et al. 2017);
- DSSAT can hold a constant pond only on a puddled field, so DSR could not use the control's water method.

The SRI elements follow Thakur et al. (2010), and the DSR contrast follows Kumar and Ladha (2011). The 25 × 25 cm SRI spacing is the usual one (Stoop et al. 2002; that DOI was checked but the abstract was not read).

Cover crop and trash amounts:
- **Cover crop:** 3 t/ha is at the low end of legume covers in East Africa, so it is the cautious choice for m. Mucuna gave 8–12 t/ha in Uganda (Kaizzi et al. 2004); Crotalaria gave 1–3 t/ha in Tanzania (Baijukya et al. 2005; the abstract does not say dry matter). A concurrent living mulch cannot be run, because DSSAT has no intercropping.
- **Sugarcane trash:** 10 t/ha is mid-range. Fresh trash holds 7–12 t/ha of dry matter (Robertson and Thorburn 2007). Carvalho et al. (2017) find most of the benefit of keeping straw when at least 7 t/ha stays. Olivier and Singels (2015) measured a 26 % cut in crop water use under a residue layer in South Africa.

Biochar is represented through soil water only; DSSAT has no biochar chemistry. Organic carbon is left unchanged, which does not matter with nitrogen switched off. Razzaghi et al. (2020) found much larger water-holding gains in coarse soils (field capacity +51 %, wilting point +47 %) and little in fine soils. That texture contrast is a sensitivity test that has not been run.

**m.** Calculated for each crop, site, season, water level and warming x from +1 to +5 °C:

- Y(x) is the mean yield over the 40 years, counting failed crops as zero.
- The heat loss is L(x) = 1 − Y(x) / Y(0). It is computed separately for the practice and the control, each against its own +0 °C run. A yield gain from the practice that is the same at every temperature therefore does not count as heat mitigation.
- m(x) = 1 − L_practice(x) / L_control(x). This is point 4's definition, with model yields in place of a loss function.

**Loss bands.**
- Each point is placed in a tier by its control loss, using the bands of decision 0014: moderate 10–25 %, severe 25–50 %, extreme 50 % or more.
- Points with a control loss under 10 % carry no m.
- A crop's m for a tier is the median over its points in that band. The tables also give the range, the number of points and the number of sites.
- 1,500 points give 70 crop × practice × water × band rows.

**Group-cell rule.** A CC4A group cell takes the lowest crop median, as point 4 does for mechanism rows. C1.2 has two practices, so it takes the lower of DSR and SRI.

**Run record.**
- 18 sets, 223 site jobs, every one exit 0, on 23 Dec 2026.
- Before the full runs, [M] checked at one site that each practice acts in the model:
  - 10 t/ha of mulch cut maize soil evaporation at Nyankpala from 219 to 102 mm;
  - the biochar soil text parsed, and the layer changes were applied as intended;
  - all three rice systems ran at Sotuba.

### 3. Results

**Group cells.** Each value is the lowest crop median, to 2 decimals, from `runs/heatgap_m_table.csv`. Each cell gives moderate / severe / extreme. "–" means there are no points in that band.

| Cell | Irrigated | Rain-fed 100 % |
|---|---|---|
| C1.2 rice (DSR, SRI) | −0.16 / −0.14 / −0.08 | −0.16 / −0.14 / 0.00 |
| C2.1 legume (cover) | −0.01 / 0.00 / 0.00 | −0.01 / 0.01 / −0.01 |
| C2.2 sugar_crop (trash) | 0.06 / −0.07 / – | 0.13 / 0.10 / 0.01 |
| C2.3 cereal (biochar) | 0.00 / 0.00 / 0.00 | −0.01 / 0.00 / 0.00 |
| C2.3 legume (biochar) | 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 |
| C2.3 rice (biochar) | 0.00 / 0.00 / 0.00 | 0.01 / 0.01 / 0.00 |
| C2.3 sugar_crop (biochar) | 0.60 / 0.39 / – | 0.00 / 0.01 / 0.00 |

**Read the irrigated column for rice.** Under rain, CERES-Rice holds bunded rice before heading for months at dry sites, so its timing is not plausible there (section 4, point 3). The rain-fed rice values (C1.2 and C2.3 rice) mix those stalled crops in and are shown for completeness only.

[M]'s summary gives C2.1 legume rain-fed moderate as −0.02. The table's value is −0.015 (soybean), which this record rounds to −0.01.

**By crop.** Each value is the median m, with the number of sites in brackets.

| Cell | Crop, practice | Irrigated: moderate / severe / extreme | Rain-fed 100 %: moderate / severe / extreme |
|---|---|---|---|
| C1.2 | rice, DSR | −0.12 (11) / −0.12 (11) / −0.08 (8) | 0.15 (10) / −0.04 (10) / 0.00 (9) |
| C1.2 | rice, SRI | −0.16 (11) / −0.14 (11) / −0.08 (8) | −0.16 (10) / −0.14 (10) / 0.00 (9) |
| C2.1 | common bean, cover | −0.01 (10) / 0.00 (9) / 0.00 (8) | 0.02 (10) / 0.02 (9) / 0.01 (8) |
| C2.1 | groundnut, cover | 0.00 (11) / 0.01 (7) / 0.00 (2) | 0.03 (8) / 0.01 (6) / −0.01 (4) |
| C2.1 | soybean, cover | 0.03 (7) / 0.00 (5) / 0.00 (1) | −0.01 (7) / 0.02 (5) / −0.01 (3) |
| C2.2 | sugarcane, trash blanket | 0.06 (1) / −0.07 (1) / – | 0.13 (6) / 0.10 (6) / 0.01 (2) |
| C2.3 | common bean, biochar | 0.00 (10) / 0.00 (9) / 0.00 (8) | 0.00 (10) / 0.00 (9) / 0.00 (8) |
| C2.3 | groundnut, biochar | 0.00 (11) / 0.01 (7) / 0.00 (2) | 0.01 (8) / 0.01 (6) / 0.00 (4) |
| C2.3 | maize, biochar | 0.00 (8) / 0.00 (8) / 0.00 (3) | −0.01 (6) / 0.00 (6) / 0.00 (3) |
| C2.3 | rice, biochar | 0.00 (11) / 0.00 (11) / 0.00 (8) | 0.01 (10) / 0.01 (10) / 0.00 (9) |
| C2.3 | soybean, biochar | 0.00 (7) / 0.00 (5) / 0.00 (1) | 0.01 (7) / 0.01 (5) / 0.00 (3) |
| C2.3 | sugarcane, biochar | 0.60 (1) / 0.39 (1) / – | 0.00 (6) / 0.01 (6) / 0.00 (2) |

Further detail from the table:
- **C1.2 rice:** in the irrigated runs both practices also yield less than the control at +0 °C (DSR −5 to −12 %, SRI −12 to −19 %). m does not count that difference, because each arm's loss is measured against its own +0 °C yield.
- **C1.2 rice, DSR rain-fed moderate:** the only positive rice value (0.15). Its points range from −0.13 to 2.37, so the median is not stable, and it is a rain-fed rice value, which includes crops whose timing stalled at dry sites. Not used.
- **C2.2 sugarcane trash, rain-fed:** trash raises yield at +0 °C by 31 % (moderate points) and 43 % (severe points). With irrigation, the gain is 1 %.
- **Thin bands:** a band with 1 or 2 sites does not give a robust median. These are both sugarcane irrigated bands, and the extreme bands of soybean, groundnut and sugarcane.

### 4. What the models cannot show

DSSAT and DynACof give the crop the same air temperature with and without the practice. Neither model has a canopy energy balance that a mulch, a cover or a soil change could cool. So a model m can arise only through:

- **soil water:** more water, so less drought stress in hot years;
- **soil temperature at emergence;**
- **crop timing:** a different season length moves flowering into hotter or cooler days;
- **rice only:** the planting method and stand (seedling age, plants per hill, density), which change both the timing and the yield potential.

**A zero m from these runs therefore means the practice gave no heat benefit through water or timing** (nitrogen is not simulated, so it is not a route here). It is not evidence that the practice gives no canopy cooling. The canopy-cooling route is the one points 1–4 of this record use, and the models cannot test it. Where a cell later gets a measured canopy or air temperature change (point 1), that evidence takes precedence over the model zero.

Two further consequences:

1. **Irrigated m is expected to be near zero** for the soil practices, because water does not limit the crop there. The irrigated column is the cleaner heat-only reading.
2. **Rain-fed m overlaps drought mitigation.** Part of it is the practice's drought effect, showing in hot years.
3. **Rain-fed rice timing is not plausible at dry sites.** In CERES-Rice a bunded field with no standing water and short of water slows development before heading. Under rain this holds the crop for months. Mean days from planting to anthesis at +0 °C, rain-fed against irrigated: Richard-Toll 380 against 75; Katumani 236 and 263 against 107 and 117; Bambey 201 against 72; Embu 184 and 200 against 95 and 98; Kiboko 172 against 79; Maradi 150 against 76; Kitale 130 against 119; Sotuba, Samaru, Nyankpala and Numan 82–96 against 74–83. Only Sotuba, Samaru, Nyankpala, Numan and Kitale are plausible. A rain-fed rice run restricted to those five sites was not made. Every rice m in this section is therefore read from the irrigated runs.

**Correction, 23 Dec 2026.** The first version of this section, committed the same day (13eae0d), listed a fourth route: "CERES-Rice only: floodwater temperature, which sets the growing-point temperature early in the season". It also gave that route as one physical reason for the negative rice m (section 5, point 4). Both came from the first version of [M]'s decision 0003. [M] then read the CERES-Rice source (DSSAT dssat-csm-os, tag v4.8.6.7; the runs used 4.8.2) and found no water-temperature variable in rice phenology or in the flood routines (`RI_Phenol.for`, `FLOODI.for`, `Flood_Chem.for`, `Flood_Irrig.for`). Before leaf 10, thermal time uses a soil temperature estimated from air temperature and radiation; after it, an hourly sine of air temperature. [M] withdrew the claim in the rewrite of 0003 (cc4a-crop-models 6b2e2da). The route and the reason are replaced here by planting and stand, from [M]'s diagnostic runs. No value changed. Pete's ruling on the rice cell (option A: recorded, flagged, not applied) is unchanged; only the stated reason is.

### 5. Decisions and reasons

1. **C2.1 living cover (legume) and C2.3 biochar (cereal, legume, rice, sugar_crop): no heat credit.**
   - Every crop median lies between −0.02 and +0.03, except the one sugarcane irrigated site, which is covered in point 2.
   - That is zero on the `mitigation_potential` scale: the nearest bin is none.
   - The reason is the one in section 4: these practices have no route to the crop's heat loss in the models other than water. At the Edeh et al. (2020) biochar sizes, and with a 3 t/ha cover residue, the extra water is too small to matter.
   - No row is written, because a none row would claim a result for the canopy-cooling route that was not tested. The cells stay at no credit, and this section records why.
2. **C2.3 sugar_crop biochar, irrigated 0.60 / 0.39: not used.**
   - It comes from one site, Numan, with 2 points and 1 point.
   - Automatic irrigation refills only the top 60 cm, which leaves the cane short of water in hot years there. Biochar's extra storage fills that gap.
   - This is a water artefact of the irrigation rule, not a heat effect. Under rain at 6 sites the value is 0.00 / 0.01.
3. **C2.2 sugar_crop trash blanket, rain-fed 0.13 / 0.10: not credited as heat.**
   - The benefit appears only under rain: the irrigated values are 0.06 and −0.07, from one site.
   - The trash raises yield at +0 °C by 31–43 %, so its m is the practice's drought mitigation, showing in hot years. Trash cuts soil evaporation, and Olivier and Singels (2015) measured a 26 % cut in crop water use.
   - **Double-counting:** credit this as heat and as drought, and the same saved water counts twice. Under the loss rule, each hazard's m acts on its own loss, and the two losses are then combined (decision 0016 point 4; 0002 point 7). Compound heat-and-drought is not a separate hazard (decision 0010).
   - So the rain-fed value is drought evidence. It belongs to the C2.2 sugar_crop drought cell if that cell is ever filled from models. That needs its own ruling, and no drought row is written here.
   - The C2.2 sugar_crop heat cell stays at no credit.
4. **C1.2 rice, DSR and SRI, −0.16 / −0.14: recorded, flagged Pending expert review, not applied as a penalty.**
   - *What the models show:* in the irrigated runs, both practices lose a larger share of yield to heat than flooded transplanted rice, at 8 to 11 sites (irrigated: SRI −0.16 / −0.14 / −0.08, DSR −0.12 / −0.12 / −0.08). The rain-fed values are not used (section 4, point 3).
   - *Physical reason, from [M]'s diagnostic runs* (rewritten 0003, section 9; corrected 23 Dec 2026, see section 4). [M] ran four extra irrigated sets, each changing one thing: the control's planting with the practices' weekly floods, and SRI and DSR each kept under a constant flood. Pooled over 14 site-seasons and 40 years, heat loss at +3 °C:
     - control 0.275, control planting with weekly floods 0.274;
     - SRI 0.293, SRI kept flooded 0.293;
     - DSR 0.278, DSR kept flooded 0.277.
     - **The water regime makes no difference.** Each pair that differs only in water gives the same heat loss. In CERES-Rice, heat sterility (THOT, 28 °C for IR 64) is computed from air temperature around booting (0.75 × Tmax + 0.25 × Tmin, a 10 % loss of grain number per degree above THOT). Water management can change it only by moving the booting date.
     - **The planting does it.** SRI's sparse stand of single 10-day seedlings starts from a yield about 13 % lower (8,090 against 9,301 kg/ha at +0 °C). It loses fewer kilograms to heat than the control at 10 of 14 site-seasons, but a larger share of its smaller yield at 10 of 14. Most of SRI's negative m is a smaller denominator, not a larger heat effect.
     - DSR has no nursery. Sown on the control's transplanting day, it reaches anthesis about 14 days later in the field (101 against 87 days), and later in the calendar, which at most of these sites is hotter. The share of crop-years with a mean Tmax above 33 °C around anthesis rises from 0.22 to 0.28 at +0 °C. This part is partly an artefact of the run design: a farmer using DSR would usually sow earlier than the transplanting date. With a sowing calendar for each method, DSR's timing penalty could shrink or reverse.
     - Neither is the field mechanism that points 1–4 of this record weigh: standing water and transpiration cooling the panicle, or drying at flowering raising sterility. The model has neither process.
   - *Reality check (Pete's standing rule of 23 Dec 2026).* Irrigated control yield 9.3 t/ha at +0 °C: high for African farms, but a nitrogen-unlimited, fully irrigated IR 64 run gives potential yield, not farm yield, and m is a ratio of each arm to itself. Days to anthesis under irrigation, 87 (72–119 by site): plausible for IR 64. Heat loss at +3 °C, 27.5 %, about 9 % per degree: about three times the global mean rice response of about 3.2 % per degree (Zhao et al. 2017). The sites are hot, and the model's sterility rule is linear in air temperature with a threshold of 28 °C, so a steeper response is expected; it is flagged, not corrected. Rain-fed days to anthesis of 130–380 are not plausible and are excluded (section 4, point 3).
   - *Why it is not applied:*
     - Applied, −0.16 would bin to harm_low (−0.125 to −0.375; decision 0016).
     - Decision 0016's build check requires a harm level to rest on a with/without field comparison under the hazard, and model output is not that.
     - Point 7 of this record already bars a harm rating on mechanism evidence alone.
     - The cultivar is IR 64, which is not fitted to African sites.
     - The model result comes from stand and sowing date, which are run-design choices, not from a heat process the practice changes.
     - The field evidence is mixed, and none of it tests DSR or SRI against transplanted rice under heat.
       - Standing water can cool panicles in dry air: up to 6.8 °C below air temperature in flooded fields at 34.5 °C and 21 % humidity in New South Wales (Matsui et al. 2007), and up to 3.4 and 5.5 °C under 15 cm of ponding in Japanese paddies (Wang et al. 2015).
       - In humid, still air the cooling fails: sunlit panicles in irrigated paddies were up to 4 °C above air at about 35 °C and 70 % humidity in central China (Tian et al. 2010).
       - In Senegal, night-time meristem temperature was lower without ponded water (Stuerz et al. 2014a, b; no magnitude in the abstracts).
       - In pots, the timing of drying matters. Alternate wetting and drying from heading under heat cut spikelet fertility (for example 64 % to 33 %; Okpala et al. 2025). Drying during tillering, before heat at panicle initiation, raised it (Gao et al. 2025, practice C1.1).
   - *What would be needed to confirm it or set it aside:*
     - Model runs with each method on its own usual local sowing date (a rice calendar per method), so that DSR is not penalised for a late sowing the design imposed.
     - Multi-season field trials at hot African sites comparing DSR with puddled transplanting, and SRI with conventional transplanting, on each method's usual sowing date, recording booting and anthesis dates, spikelet fertility and panicle temperature. A larger relative loss in hot seasons for DSR or SRI would confirm the model's sign; an equal or smaller one, or panicle temperatures under DSR or alternate wetting and drying no higher than under flooding at booting and anthesis, would refute it.
     - A field effect of water on sterility at the same flowering date, in either direction, would show the model misses a process.
     - An African-fitted rice cultivar.
     - ERA trials of C1.2 with a heat season under decision 0012. A3 found none on 23 Dec 2026.
   - The C1.2 rice heat cell stays at no credit, with no harm level.
5. **Block B (10 cells) and block C (22 cells):** no credit.
   - Block B waits on model-derived heat loss functions. That is stream B's table and a ruling for Pete.
   - Block C has no model route.

### 6. Not run, and why

- **C2.1 rice (conditional: upland or rain-fed rice only).**
  - The rice runs are lowland, bunded rice, which is not the condition of this cell.
  - No cover set was built for rice.
  - C2.3 rice was run in the same lowland set. Upland rice is unbunded and rain-fed, but the rain-fed bunded runs have implausible timing at dry sites (section 4, point 3), so the irrigated column is the one read (0.00 / 0.00 / 0.00). Neither column represents upland rice.
- **C2.1 sugar_crop.** A cover crop fits only between cane cycles, once in 5 to 6 ratoon years. In a ratoon-by-ratoon run its effect is too small to measure, so no set was run.
- **C2.3 perennial_tree_crop (conditional; arabica coffee).**
  - Biochar in DynACof would enter as higher water holding in its soil layers. That needs the soil-water fix of `cc4a-crop-models` decision 0001, which the DynACof authors have not yet reviewed.
  - It was not run, and stays at no credit until that review.

## Limits

- **One ΔT on every day.** Cooling is likely larger on hot, dry days and smaller under cloud (0015).
- **Canopy temperature is not the air temperature the slopes were fitted on** (Siebert et al. 2017; 0015 point 3).
- **Mulch can also warm the canopy** late in the season after heavy early water use (E-1180). The low ΔT of 0 covers that only in part.
- **m is the avoided heat loss only.** The practice's normal-season effect stays in `yield_benefit` (0015 point 4).

## References (Crossref-checked 23 Dec 2026; the A1-cell entries checked by stream A1 the same day)

- Bhatt M et al. (2022) Effect of straw mulching and irrigation on physiological activities, yield of maize (Zea mays L.) and soil physical properties. Annals of Plant and Soil Research 24:360–367. https://doi.org/10.47815/apsr.2022.10176 (E-1178)
- Dhaliwal LK, Buttar GS, Kingra PK, Singh S, Kaur S (2021) Effect of mulching, row direction and spacing on microclimate and wheat yield at Ludhiana. Journal of Agrometeorology 21:42–45. https://doi.org/10.54386/jam.v21i1.202 (E-1176)
- Eskandari I, Navid H, Moradi F (2015) Evaluation of conservation and conventional tillage systems using thermal infrared images in the cold dryland region of Iran. Yüzüncü Yıl Üniversitesi Tarım Bilimleri Dergisi 25:244–253. https://doi.org/10.29133/yyutbd.236371 (E-1177)
- Joshi R, Singh CB et al. (2018) Mulching effects on stress management of cotton in relation to irrigation and nitrogen levels. International Journal of Bio-resource and Stress Management 9:733–739. https://doi.org/10.23910/ijbsm/2018.9.6.1921 (E-1155)
- Alberto MCR, Wassmann R, Hirano T, Miyata A, Kumar A, Padre A, Amante M (2009) CO2/heat fluxes in rice fields: comparative assessment of flooded and non-flooded fields in the Philippines. Agricultural and Forest Meteorology 149:1737–1750. https://doi.org/10.1016/j.agrformet.2009.06.003 (A1 cells; abstract read)
- Gao T, Xie K, Hu Q, Wu C, Wang Z, Wang W, Xiong D, Huang J, Peng S, Cui K (2025) Alternate wetting and drying irrigation at tillering stage enhances the heat tolerance of rice by increasing sucrose and cytokinin content in panicles. Frontiers in Plant Science 16:1598652. https://doi.org/10.3389/fpls.2025.1598652 (A1 cells; pot trial; full text HTML, first part)
- Kanjanapruthipong J, Thaboot B (2006) Effects of neutral detergent fiber from rice straw on blood metabolites and productivity of dairy cows in the Tropics Center [title as on Crossref]. Asian-Australasian Journal of Animal Sciences 19:356–362. https://doi.org/10.5713/ajas.2006.356 (A1 cells; abstract read)
- Kanjanapruthipong J, Homwong N, Buatong N (2010) Effects of prepartum roughage neutral detergent fiber levels on periparturient dry matter intake, metabolism, and lactation in heat-stressed dairy cows. Journal of Dairy Science 93:2589–2597. https://doi.org/10.3168/jds.2009-2424 (A1 cells; abstract read)
- Lemes AP, Garcia AR, Pezzopane JRM, et al. (2021) Silvopastoral system is an alternative to improve animal welfare and productive performance in meat production systems. Scientific Reports 11:14092. https://doi.org/10.1038/s41598-021-93609-7 (A1 cells; abstract read)
- Mader TL, Gaughan JB, Young BA, Albin RC, Howes AD (1999) Feedlot diet roughage level for Hereford cattle exposed to excessive heat load. The Professional Animal Scientist 15:53–62. https://doi.org/10.15232/s1080-7446(15)31724-1 (A1 cells; abstract read)
- Stuerz S, Sow A, Muller B, Manneh B, Asch F (2014a) Yield components in response to thermal environment and irrigation system in lowland rice in the Sahel. Field Crops Research 163:47–54. https://doi.org/10.1016/j.fcr.2014.04.004 (A1 cells; abstract read)
- Stuerz S, Sow A, Muller B, Manneh B, Asch F (2014b) Canopy microclimate and gas-exchange in response to irrigation system in lowland rice in the Sahel. Field Crops Research 163:64–73. https://doi.org/10.1016/j.fcr.2014.04.002 (A1 cells; abstract read)
- West JW, Hill GM, Fernandez JM, Mandebvu P, Mullinix BG (1999) Effects of dietary fiber on intake, milk yield, and digestion by lactating dairy cows during cool or hot, humid weather. Journal of Dairy Science 82:2455–2465. https://doi.org/10.3168/jds.s0022-0302(99)75497-4 (A1 cells; abstract read)
- Lobell DB, Bänziger M, Magorokosho C, Vivek B (2011) Nonlinear heat effects on African maize as evidenced by historical yield trials. Nature Climate Change 1:42–45. https://doi.org/10.1038/nclimate1043
- Schlenker W, Roberts MJ (2009) Nonlinear temperature effects indicate severe damages to U.S. crop yields under climate change. Proceedings of the National Academy of Sciences 106:15594–15598. https://doi.org/10.1073/pnas.0906865106
- Siebert S, Webber H, Zhao G, Ewert F (2017) Heat stress is overestimated in climate impact studies for irrigated agriculture. Environmental Research Letters 12:054023. https://doi.org/10.1088/1748-9326/aa702f

E-1179 (Nie et al. 2010) and E-1180 (Zhang et al. 2014) are Chinese-language papers with OpenAlex records and no Crossref DOI. Their sources rows in `data/sources.csv` give the links.

Crop-model section (DOIs checked against Crossref by stream A2, 23 Dec 2026; [M] read the abstracts, except Stoop et al. 2002):

- Baijukya FP, de Ridder N, Giller KE (2005) Managing legume cover crops and their residues to enhance productivity of degraded soils in the humid tropics: a case study in Bukoba District, Tanzania. Nutrient Cycling in Agroecosystems 73:75–87. https://doi.org/10.1007/s10705-005-7262-0
- Boote KJ, Jones JW, Hoogenboom G, Pickering NB (1998) The CROPGRO model for grain legumes. In: Tsuji GY, Hoogenboom G, Thornton PK (eds) Understanding Options for Agricultural Production. Systems Approaches for Sustainable Agricultural Development 7. Springer, Dordrecht, pp 99–128. https://doi.org/10.1007/978-94-017-3624-4_6
- Carrijo DR, Lundy ME, Linquist BA (2017) Rice yields and water use under alternate wetting and drying irrigation: a meta-analysis. Field Crops Research 203:173–180. https://doi.org/10.1016/j.fcr.2016.12.002
- Carvalho JLN, Nogueirol RC, Menandro LMS, Bordonal RO, Borges CD, Cantarella H, Franco HCJ (2017) Agronomic and environmental implications of sugarcane straw removal: a major review. GCB Bioenergy 9:1181–1195. https://doi.org/10.1111/gcbb.12410 (Crossref issue date 2016, online first)
- Edeh IG, Mašek O, Buss W (2020) A meta-analysis on biochar's effects on soil water properties – new insights and future research challenges. Science of the Total Environment 714:136857. https://doi.org/10.1016/j.scitotenv.2020.136857
- Matsui T, Kobayasi K, Yoshimoto M, Hasegawa T (2007) Stability of rice pollination in the field under hot and dry conditions in the Riverina region of New South Wales, Australia. Plant Production Science 10:57–63. https://doi.org/10.1626/pps.10.57 (abstract read by [M])
- Okpala NE, Du B, Bimpong D, Amenyogbe MK, Aloryi KD, Liu Y, Yan P, Chen L (2025) The effect of alternate wetting and drying (AWD) on spikelet fertility, grain traits and the biosynthesis of 2-acetyl-1-pyrroline (2-AP) in rice grown under high temperature. BMC Plant Biology 25:1725. https://doi.org/10.1186/s12870-025-07694-1 (abstract and results read by [M])
- Tian X, Matsui T, Li S, Yoshimoto M, Kobayasi K, Hasegawa T (2010) Heat-induced floret sterility of hybrid rice (Oryza sativa L.) cultivars under humid and low wind conditions in the field of Jianghan Basin, China. Plant Production Science 13:243–251. https://doi.org/10.1626/pps.13.243 (abstract read by [M])
- Wang Y, Oue H, Limin SG, Laban S (2015) Effects of water ponding on decreasing leaf and panicle temperature in rice paddy fields. Jurnal Teknologi 76(15). https://doi.org/10.11113/jt.v76.5965 (abstract read by [M])
- Zhao C, Liu B, Piao S, et al. (2017) Temperature increase reduces global yields of major crops in four independent estimates. Proceedings of the National Academy of Sciences 114:9326–9331. https://doi.org/10.1073/pnas.1701762114 (reality check; global rice response, about 3.2 % per °C)
- Funk C, Peterson P, Landsfeld M, et al. (2015) The climate hazards infrared precipitation with stations—a new environmental record for monitoring extremes. Scientific Data 2:150066. https://doi.org/10.1038/sdata.2015.66 (the CHIRPS method; the runs use CHIRPS v3)
- Hoogenboom G, Porter CH, Boote KJ, et al. (2019) The DSSAT crop modeling ecosystem. In: Boote KJ (ed) Advances in Crop Modelling for a Sustainable Agriculture. Burleigh Dodds Science Publishing, Cambridge, pp 173–216. https://doi.org/10.19103/AS.2019.0061.10
- Jones JW, Hoogenboom G, Porter CH, et al. (2003) The DSSAT cropping system model. European Journal of Agronomy 18:235–265. https://doi.org/10.1016/S1161-0301(02)00107-7
- Jones MR, Singels A (2018) Refining the Canegro model for improved simulation of climate change impacts on sugarcane. European Journal of Agronomy 100:76–86. https://doi.org/10.1016/j.eja.2017.12.009
- Kaizzi KC, Ssali H, Vlek PLG (2004) The potential of velvet bean (Mucuna pruriens) and N fertilizers in maize production on contrasting soils and agro-ecological zones of East Uganda. Nutrient Cycling in Agroecosystems 68:59–72. https://doi.org/10.1023/B:FRES.0000012233.27360.60
- Kumar V, Ladha JK (2011) Direct seeding of rice: recent developments and future research needs. Advances in Agronomy 111:297–413. https://doi.org/10.1016/B978-0-12-387689-8.00001-1
- Naab JB, Singh P, Boote KJ, Jones JW, Marfo KO (2004) Using the CROPGRO-Peanut model to quantify yield gaps of peanut in the Guinean Savanna zone of Ghana. Agronomy Journal 96:1231–1242. https://doi.org/10.2134/agronj2004.1231
- Olivier FC, Singels A (2015) Increasing water use efficiency of irrigated sugarcane production in South Africa through better agronomic practices. Field Crops Research 176:87–98. https://doi.org/10.1016/j.fcr.2015.02.010
- Poggio L, de Sousa LM, Batjes NH, et al. (2021) SoilGrids 2.0: producing soil information for the globe with quantified spatial uncertainty. SOIL 7:217–240. https://doi.org/10.5194/soil-7-217-2021
- Razzaghi F, Obour PB, Arthur E (2020) Does biochar improve soil water retention? A systematic review and meta-analysis. Geoderma 361:114055. https://doi.org/10.1016/j.geoderma.2019.114055
- Ritchie JT, Singh U, Godwin DC, Bowen WT (1998) Cereal growth, development and yield. In: Tsuji GY, Hoogenboom G, Thornton PK (eds) Understanding Options for Agricultural Production. Systems Approaches for Sustainable Agricultural Development 7. Springer, Dordrecht, pp 79–98. https://doi.org/10.1007/978-94-017-3624-4_5
- Robertson FA, Thorburn PJ (2007) Decomposition of sugarcane harvest residue in different climatic zones. Australian Journal of Soil Research 45:1–11. https://doi.org/10.1071/SR06079 (Crossref now lists the journal as Soil Research)
- Stoop WA, Uphoff N, Kassam A (2002) A review of agricultural research issues raised by the system of rice intensification (SRI) from Madagascar: opportunities for improving farming systems for resource-poor farmers. Agricultural Systems 71:249–274. https://doi.org/10.1016/S0308-521X(01)00070-1 (DOI checked; abstract not read)
- Thakur AK, Uphoff N, Antony E (2010) An assessment of physiological effects of system of rice intensification (SRI) practices compared with recommended rice cultivation practices in India. Experimental Agriculture 46:77–98. https://doi.org/10.1017/S0014479709990548 (Crossref issue date 2009, online first)

The Stuerz et al. (2014a, b) and Gao et al. (2025) entries above, checked by stream A1, are also cited in this section.
