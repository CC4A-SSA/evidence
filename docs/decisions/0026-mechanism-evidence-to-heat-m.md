# 0026 Mechanism evidence to a heat mitigation value

**Status:** Draft, 23 Dec 2026. Pending expert review. Stream A2 wrote this for the orchestrator's heat-mechanism dispatch of 23 Dec 2026. Stream A1 cites it for the C1.x, C3.x and livestock cells.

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
| C2.2 sugar_crop | Sugarcane has a heat function but no tier rows and no run: ΔT waits |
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
