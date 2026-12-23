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
| C2.2 legume | Run 3 has groundnut and pigeon pea. Moderate: groundnut, Sahel m 0.22 and Kenya 0.26, so the row takes 0.22, level low. Severe: groundnut Sahel 0.14 and pigeon pea Kenya 0.48, so the row takes 0.14, level low. No extreme result |
| C2.2 rice (conditional: upland or rainfed rice only) | Moderate: Sahel 0.13 (loss band), level low. Severe: Sahel 0.07 and Kenya 0.24 (T2), so the row takes 0.07, level none |
| C2.2 root_tuber, oilseed, fruit, other_crop | No heat function for any crop in the group: ΔT 0 / 0.5 / 2 °C waits (point 5) |
| C2.2 sugar_crop | Sugarcane has a heat function but no tier rows and no run: ΔT waits |
| C2.1 all groups (living cover, decision 0020) | No mechanism evidence. The register has no canopy or air temperature measurement under a living cover. E-1039 is yield evidence for cereal, not one of these cells |
| C2.3 all groups (biochar) | No mechanism evidence. No canopy or air temperature measurement under biochar in the register; the heat searches of 9 Dec 2026 (A2, part 2) found none |
| C4.1 all groups (enhanced rock weathering) | No mechanism evidence. The silicon physiology evidence (E-1105) is not a temperature change, so no route converts it (point 1) |

The application covers the register as of main 2ebc313. Search log rows for C2.1, C2.3 and C4.1 heat are the A2 heat searches of 9 Dec 2026 and A3's ERA rows `SL-A3-ERA-2026.1`.

## Limits

- **One ΔT on every day.** Cooling is likely larger on hot, dry days and smaller under cloud (0015).
- **Canopy temperature is not the air temperature the slopes were fitted on** (Siebert et al. 2017; 0015 point 3).
- **Mulch can also warm the canopy** late in the season after heavy early water use (E-1180). The low ΔT of 0 covers that only in part.
- **m is the avoided heat loss only.** The practice's normal-season effect stays in `yield_benefit` (0015 point 4).

## References (Crossref-checked 23 Dec 2026)

- Bhatt M et al. (2022) Effect of straw mulching and irrigation on physiological activities, yield of maize (Zea mays L.) and soil physical properties. Annals of Plant and Soil Research 24:360–367. https://doi.org/10.47815/apsr.2022.10176 (E-1178)
- Dhaliwal LK, Buttar GS, Kingra PK, Singh S, Kaur S (2021) Effect of mulching, row direction and spacing on microclimate and wheat yield at Ludhiana. Journal of Agrometeorology 21:42–45. https://doi.org/10.54386/jam.v21i1.202 (E-1176)
- Eskandari I, Navid H, Moradi F (2015) Evaluation of conservation and conventional tillage systems using thermal infrared images in the cold dryland region of Iran. Yüzüncü Yıl Üniversitesi Tarım Bilimleri Dergisi 25:244–253. https://doi.org/10.29133/yyutbd.236371 (E-1177)
- Joshi R, Singh CB et al. (2018) Mulching effects on stress management of cotton in relation to irrigation and nitrogen levels. International Journal of Bio-resource and Stress Management 9:733–739. https://doi.org/10.23910/ijbsm/2018.9.6.1921 (E-1155)
- Lobell DB, Bänziger M, Magorokosho C, Vivek B (2011) Nonlinear heat effects on African maize as evidenced by historical yield trials. Nature Climate Change 1:42–45. https://doi.org/10.1038/nclimate1043
- Schlenker W, Roberts MJ (2009) Nonlinear temperature effects indicate severe damages to U.S. crop yields under climate change. Proceedings of the National Academy of Sciences 106:15594–15598. https://doi.org/10.1073/pnas.0906865106
- Siebert S, Webber H, Zhao G, Ewert F (2017) Heat stress is overestimated in climate impact studies for irrigated agriculture. Environmental Research Letters 12:054023. https://doi.org/10.1088/1748-9326/aa702f

E-1179 (Nie et al. 2010) and E-1180 (Zhang et al. 2014) are Chinese-language papers with OpenAlex records and no Crossref DOI. Their sources rows in `data/sources.csv` give the links.
