# 0023 Yield-benefit values for C1.2 rice, C3.1 cereal, C3.2 cereal and G2.1 cattle

**Status:** Draft, 23 Dec 2026. Pending expert review. Stream C wrote this for the orchestrator's gap-fill dispatch of 23 Dec 2026. No ruling by Pete yet; the open points below need one.

## Context

The gap map of 22 Dec 2026 listed these four cells as EVIDENCE ONLY in `yield_benefit`: the register held commodity-specific rows but the table held no value. This record says how each value was read from the register and why three of the four are 0.

## Decision

Rules used for all four rows (decision 0019 point 3 sets the `basis` column):

1. **One value per cell, from the most specific evidence, in percent of the control's yield.** A gain reported only in t/ha or kg per animal, with no control mean in the register, is not converted; it stays in the note.
2. **Pooled evidence is `pooled`.** Every row cites a source that averages over all seasons, so all four are `basis = pooled`. They feed the production layer only as a labelled pooled gain (decision 0019 points 3 and 7).
3. **Where the sources disagree on the sign, the value is 0 and the range shows the spread.** Zero here means no yield credit is taken. It does not mean a measured null effect.
4. **Confidence follows `definitions.csv`.** Low where the evidence is outside Africa, or the sign changes with species or practice; medium where an African meta-analysis and field studies agree on direction.

| Cell | Value (%) | Range | Basis | Confidence | Why |
|---|---|---|---|---|---|
| C1.2 rice | 0 | -12 to +24 | pooled | low | SRI and DSR have opposite signs; African SRI trials sit near 0 |
| C3.1 cereal | 0 | none | pooled | low | all-species parkland mean 0.02 t/ha; sign depends on species and site |
| C3.2 cereal | +110 | +80 to +200 | pooled | medium | alley cropping RR 2.1 (1.8 to 2.5) in SSA; maize studies agree |
| G2.1 cattle | 0 | -14 to open | pooled | low | per-animal output similar, per-hectare similar or lower; evidence mostly Brazil |

### C1.2 rice (DSR / SRI)

The cell holds two practices. SRI against recommended or flooded management: +24 % in a descriptive compilation of 78 comparisons (Thakur et al. 2023), but African controlled trials give about 0 in Senegal (Krupnik et al. 2012; Dossou-Yovo et al. 2022 report -5 % dry and +2 % wet season), +17.5 % and +52.4 % in Tanzania (Mboyerwa et al. 2022), and +66 % in Mali farmer fields where SRI plots also received about four times the organic matter (Styger et al. 2011). Direct-seeded against transplanted rice: -12 % pooled and -7 % without climatic stress (Xu et al. 2019), Asia dominant, three Côte d'Ivoire observations. A single mean of the two would weigh unlike practices, so no credit is taken. The range runs from the DSR pooled value to the SRI compilation.

### C3.1 cereal (parklands)

Bayala et al. (2012) find a mean cereal yield difference of 0.02 t/ha under parkland trees across 63 West African reports, with no gain in 65.6 % of pairs. Faidherbia albida stands out (maize +150 %, sorghum +73 % under the canopy against the open field; Sileshi 2016), but that is a point comparison under the crown, not yield per hectare. Gains are larger at sites under 800 mm (0.3 to 0.4 t/ha, kept in `hazard_mitigation`) and absent above. The value is the all-species average.

### C3.2 cereal (alley cropping / intercropping)

Kuyah et al. (2019) report a response ratio of 2.1 (95 % CI 1.8 to 2.5) for alley cropping in sub-Saharan Africa, 77 % of cases above 1. The maize studies agree: coppicing woody legumes +1.6 t/ha over unfertilised maize (Sileshi et al. 2008), gliricidia prunings tripled maize on station (Akinnifesi et al. 2006) and doubled it on farms (Akinnifesi et al. 2010). Range: the lower confidence limit to the tripling. The value is an **upper indication**: controls are mostly unfertilised maize. Hedgerows (RR 0.9) are a different layout and are not in the value. The Malawi farmer-plot contrast (Nyirenda and Balaka 2019; 5.52 against 1.48 t/ha, both at 92 kg N/ha) is not used.

### G2.1 cattle (silvopasture)

Two meta-analyses outside Africa: average daily gain similar, stocking rate 12 % lower and liveweight gain per hectare -14 % in Brazilian beef systems (Corteze et al. 2026); weight gain per area similar, with higher intake and milk production, under leguminous-tree silvopasture (Oliveira et al. 2023). Broom et al. (2013) is qualitative. The Benin dairy farms (Assani Seidou et al. 2023) compare improved with traditional silvopasture (3.8 against 0.9 kg milk per cow per day in the dry season, 5.2 against 1.3 in the wet), not with treeless pasture, so they are cited but not used for the value.

## Open

1. **C1.2 sub-practices.** `build.py` allows `sub_practice` only on C2.1 (decision 0020). Splitting C1.2 into SRI and DSR rows needs that rule widened. Pete to rule; until then C1.2 stays at 0.
2. **Comparator in C3.2.** +110 % is against mostly unfertilised controls. Whether to apply it to farmers' normal yields, or to scale it down, is a question for the adaptation module and Pete.
3. **Response ratio in Kuyah et al. 2019.** Whether 2.1 is a ratio of means or a back-transformed log ratio was not checked; the paper's page redirects to a sign-in. If back-transformed, decision 0019 point 7 (tau2 / 2) applies.
4. **Abstract-level reads.** Corteze 2026, Oliveira 2023, Akinnifesi 2006 and 2010, Sileshi 2016 and Sileshi 2008 are read from abstracts. Phase-1 rows were AI-read and not spot-checked.
5. **G2.1 unit.** Whether cattle "yield" is per animal or per hectare is not fixed by the table. The row uses per-animal similarity with the per-hectare loss as its low end.
6. **General rows.** A `general` row for C3.1 and C3.2 (Kuyah, all crops) would fill nine more groups each from real evidence. Not added: outside this dispatch's cells.

## References

Checked against Crossref on 23 Dec 2026.

- Akinnifesi FK, Makumba W, Kwesiga FR (2006). Sustainable maize production using gliricidia/maize intercropping in southern Malawi. *Experimental Agriculture* 42: 441–457. https://doi.org/10.1017/s0014479706003814
- Akinnifesi FK, Ajayi OC, Sileshi G, Chirwa PW, Chianu J (2010). Fertiliser trees for sustainable food security in the maize-based production systems of East and Southern Africa: a review. *Agronomy for Sustainable Development* 30: 615–629. https://doi.org/10.1051/agro/2009058
- Assani Seidou A et al. (2023). The effect of the silvopastoral system on milk production and reproductive performance of dairy cows in the drylands of Benin. *Frontiers in Sustainable Food Systems* 7. https://doi.org/10.3389/fsufs.2023.1236581
- Bayala J, Sileshi G, Coe R, Kalinganire A, Tchoundjeu Z, Sinclair F, Garrity D (2012). Cereal yield response to conservation agriculture practices in drylands of West Africa: a quantitative synthesis. *Journal of Arid Environments* 78: 13–25. https://doi.org/10.1016/j.jaridenv.2011.10.011
- Broom DM, Galindo FA, Murgueitio E (2013). Sustainable, efficient livestock production with high biodiversity and good welfare for animals. *Proceedings of the Royal Society B* 280: 20132025. https://doi.org/10.1098/rspb.2013.2025
- Corteze et al. (2026). Forage responses and beef cattle performance in silvopasture systems: a meta-analysis of tropical and subtropical regions. *Grass and Forage Science* 81. https://doi.org/10.1111/gfs.70071
- Dossou-Yovo ER, Devkota KP, Akpoti K, Danvi A, Duku C, Zwart SJ (2022). Thirty years of water management research for rice in sub-Saharan Africa: achievement and perspectives. *Field Crops Research* 283: 108548. https://doi.org/10.1016/j.fcr.2022.108548
- Krupnik TJ et al. (2012). Yield, water productivity and nutrient balances under the System of Rice Intensification and recommended management practices in the Sahel. *Field Crops Research* 130: 155–167. https://doi.org/10.1016/j.fcr.2012.02.003
- Kuyah S, Whitney CW, Jonsson M, Sileshi GW, Oborn I, Muthuri CW, Luedeling E (2019). Agroforestry delivers a win-win solution for ecosystem services in sub-Saharan Africa. A meta-analysis. *Agronomy for Sustainable Development* 39: 47. https://doi.org/10.1007/s13593-019-0589-8
- Mboyerwa PA, Kibret K, Mtakwa P, Aschalew A (2022). Lowering nitrogen rates under the system of rice intensification enhanced rice productivity and nitrogen use efficiency in irrigated lowland rice. *Heliyon* 8: e09140. https://doi.org/10.1016/j.heliyon.2022.e09140
- Nyirenda H, Balaka V (2019). Achieving sustainable agricultural production under farmer conditions in maize-gliricidia intercropping in Salima District, central Malawi. *Heliyon* 5: e02632. https://doi.org/10.1016/j.heliyon.2019.e02632
- Oliveira et al. (2023). Effects of shading on tropical grass characteristics and cattle performance in silvopastoral systems: systematic review and meta-analysis. *Animal Production Science* 63: 1324–1339. https://doi.org/10.1071/an22313
- Sileshi G, Akinnifesi FK, Ajayi OC, Place F (2008). Meta-analysis of maize yield response to woody and herbaceous legumes in sub-Saharan Africa. *Plant and Soil* 307: 1–19. https://doi.org/10.1007/s11104-008-9547-y
- Sileshi GW (2016). The magnitude and spatial extent of influence of Faidherbia albida trees on soil properties and primary productivity in drylands. *Journal of Arid Environments* 132: 1–14. https://doi.org/10.1016/j.jaridenv.2016.03.002
- Styger E et al. (2011). Application of system of rice intensification practices in the arid environment of the Timbuktu region in Mali. *Paddy and Water Environment* 9: 137–144. https://doi.org/10.1007/s10333-010-0237-z
- Thakur AK, Mandal KG, Verma OP, Mohanty RK (2023). Do System of Rice Intensification practices produce rice plants phenotypically and physiologically superior to conventional practice? *Agronomy* 13: 1098. https://doi.org/10.3390/agronomy13041098
- Xu L et al. (2019). Comparing the grain yields of direct-seeded and transplanted rice: a meta-analysis. *Agronomy* 9: 767. https://doi.org/10.3390/agronomy9110767
