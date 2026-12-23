# 0025 Time to effect: horizons, states and multiplier bases

**Status:** Draft, 23 Dec 2026. Pending expert review. Session [T] wrote this for the orchestrator's gap-fill dispatch of 23 Dec 2026. It records the method behind `data/time_to_effect.csv` (commit 6b9c915, merged as dbb3bfe). Updated 23 Dec 2026 with eight rulings by Pete, relayed by [O]: the labelled assumed ramp (Open 2, point 9), the adoption year (Open 1, point 1), one row for C3.1 (T3, point 10), the C3.3 time origin (T4, point 12), rotational grazing only for G1.2 (T6, point 13) one fading application for C2.3 and C4.1 (Open 6, point 14) TNC tree growth curves as a labelled proxy (T7, point 15) and stream C's second figure read (Open 5). The age of each table value (Open 3) is now recorded as data (point 11). All open points are now ruled.

## Context

The avoided-loss calculation reports benefits for 2030 and 2035. The yield and mitigation tables hold one value per cell with no time dimension. Some practices take years to work (trees, conservation agriculture); others work from the first season (alternate wetting and drying).

The [T] review compiled what the literature says about benefit against years since adoption. It holds 161 findings, TF-0001 to TF-0161. They are in `time_findings.csv` and `candidate_functions.md`, in the OneDrive folder `Technical Development/Adaptation & Production Benefits/Time to effectiveness evidence/`.

`time_to_effect.csv` condenses that review into one row per practice and outcome. This record sets out the choices made in doing so.

## Decision

1. **Two horizons, counted from adoption.**
   - 2030 is read as 3 to 4 years since adoption (`state_y3_4`, `multiplier_y3_4`).
   - 2035 is read as 8 to 9 years since adoption (`state_y8_9`, `multiplier_y8_9`).
   - Both count from adoption in the 2026–27 seasons, the arithmetic used in the time-horizon correspondence of 8–9 Dec 2026. Pete ruled on 23 Dec 2026 to keep this ("2026–27, as drafted"); a staggered schedule was the other option.
   - It is a choice about programme timing, not a finding from the evidence. A later adoption year would shift both horizons.
2. **Yield and adaptation are separate rows.** Pete's hypothesis was that the two share one time profile. The evidence read supports it for two practices only: C1.1 and G1.1. For five practices the evidence contradicts it: C2.1, C2.2, C1.2, C3.3 and G2.1. The `shared_profile` column records this per practice. No row borrows the yield profile for adaptation.
3. **States are judged against the mature effect.**
   - `state_y3_4` and `state_y8_9` take one of five values: `penalty`, `none`, `partial`, `full` or `unknown`.
   - Each is judged against the practice's mature effect, not against the current table value.
   - `unknown` is used whenever no source read gives the state at that age. It is not filled by inference.
4. **Numeric multipliers only where a source gives numbers by year.** Four rows have them:

   | Row | 3 to 4 years | 8 to 9 years | Basis | Source |
   |---|---|---|---|---|
   | C1.1 rice, yield | 1.0 | 1.0 | mature_effect | Flat in an 18-year trial (Wu et al. 2017) and other long Asian series |
   | C2.2 general, yield | 0.96 | 2.46 | table_value | The duration line in Corbeels et al. (2020, Fig. 4), read by stream C (YB-219) |
   | C3.2 cereal, yield | 0.6 | 1.0 | mature_effect | Makoka gliricidia–maize trial (Akinnifesi et al. 2006, Table 3) |
   | G1.1 general, yield | 1.0 | | mature_effect | Forage establishment within one year (several sources, TF-0136 to TF-0143) |

5. **Two multiplier bases.** The basis depends on where the table value sits on the time profile.
   - **`table_value`** is used when the current `yield_benefit` value is itself an early-years value from the same evidence as the time profile.
     - For C2.2, the pooled +3.7 % comes from trials of 1 to 10 years. It sits on the Corbeels line at about 3.6 years.
     - Discounting it again for 2030 would count the lag twice. So the multiplier scales the table value directly: 3.55 / 3.7 at 3.5 years, and 9.1 / 3.7 at 8.5 years.
     - The 8.5-year value stays inside the 1 to 10 years the line was fitted on. The line is a fit through a wide scatter, so the multipliers carry its uncertainty.
   - **`mature_effect`** is used when the profile is a ramp or step towards a plateau and the table value is, or is taken to be, a mature value.
     - For C3.2, the Makoka multiplier is the gain in a year divided by the mean gain of maize seasons 4 to 10.
     - Whether the current C3.2 cereal table value (+110 %, decision 0023) is a mature value is not known; point 11 records what the sources say about its age.
6. **Adaptation rows carry no evidence multiplier.** No source gives the adaptation benefit m (the share of hazard loss removed) by years since adoption. The adaptation rows rest on the timing of mechanisms, recorded in `evidence_kind`:
   - `proxy_mechanism`: infiltration, water saving, canopy cooling, shade, dry-season feed (for example, the infiltration gain does not depend on years in place: Basche and DeLonge 2019);
   - `measured`: the few direct tests, such as Steward et al. (2018), Table A.6;
   - `inference`.

   The one direct test of duration against stress, Steward et al. (2018), found no robust duration term. In its data set the median observation is only 3 years after the start of conservation agriculture. A multiplier for m is therefore an assumption. Since Pete's ruling of 23 Dec 2026 it is made, and labelled as such, in the assumed columns (point 9).
7. **Grain.** One row per practice and outcome.
   - `commodity_group` is `general` unless the time evidence is specific to one group: C1.1 and C1.2 rice, C3.2 cereal, C3.3 perennial_tree_crop.
   - A `general` row stands for every group the practice applies to, as in `yield_benefit`.
   - Most general rows rest on maize or cereal trials, so using them for other groups is an extrapolation. Each such row says so in its note.
8. **Checks in `build.py`.**
   - The group must be `general` or one the practice applies to.
   - `hazard` must be `n/a` on yield rows and set on adaptation rows.
   - A multiplier needs a basis.
   - Each row's note starts "Pending expert review".
   - No low year bound is above its high bound.
   - In `yield_benefit` and `hazard_mitigation`, an age has both bounds or neither, and `age_basis` starts "Not stated" when there is none.
   - Assumed multipliers are given exactly where point 9 asks for them, carry a stated shape and a basis starting "Assumed, not evidence", and match the value the shape gives at 3.5 and 8.5 years.
9. **Labelled assumed ramp where the evidence gives no number.** Pete ruled on 23 Dec 2026 (relayed by [O]) that where a state is `partial` or `unknown` and no source gives a multiplier, the calculation uses a labelled assumed ramp. The options he did not pick were full effect and no effect until the evidence improves.
   - The assumption sits in its own columns, apart from the evidence: `assumed_form`, `assumed_lag_years`, `assumed_years_to_full`, `assumed_years_to_nil`, `assumed_multiplier_y3_4`, `assumed_multiplier_y8_9` and `assumed_basis`. Every `assumed_basis` starts "Assumed, not evidence".
   - An assumed multiplier is given for a horizon only when the state there is `partial` or `unknown` and the evidence multiplier is empty. Where the state is `full`, `none` or `penalty`, or a source gives a number, there is none.
   - Three shapes. `flat`: full from the first season. `linear_ramp`: nothing until the lag, then a straight rise to full, then held. `ramp_then_fade`: for one application of an amendment, a straight rise to full, then a straight fall to nil.
   - The value is read off the shape at 3.5 years (2030) and 8.5 years (2035), the mid-points of the two horizons. It is a share of the mature effect (`multiplier_basis` = `mature_effect`).
   - The lag and years to full come from the row's own lag and maturity ages in the review. Where the review gives a range, the full effect is put at the high end, so the ramp leans slow.
   - Seventeen rows carry assumed values:

   | Row | Shape | Lag | Full | Nil | 3 to 4 years | 8 to 9 years | Main sources for the ages |
   |---|---|---|---|---|---|---|---|
   | C1.1 rice, adaptation | flat | 0 | 0 | | | 1.00 | Wu et al. 2017 |
   | C1.2 rice, yield | linear_ramp | 3 | 6 | | | 1.00 | Jat et al. 2014 |
   | C1.2 rice, adaptation | flat | 0 | 0 | | | 1.00 | TF-0135 (Senegal) |
   | C2.1 general, yield | linear_ramp | 1 | 8 | | 0.36 | 1.00 | Kouyaté et al. 2000 |
   | C2.1 general, adaptation | flat | 0 | 0 | | 1.00 | 1.00 | Basche and DeLonge 2019 |
   | C2.3 general, yield | ramp_then_fade | 0 | 3 | 10 | | 0.21 | Yang et al. 2025; Kätterer et al. 2019 |
   | C2.3 general, adaptation | ramp_then_fade | 0 | 3 | 10 | | 0.21 | Kätterer et al. 2019 |
   | C3.1 general, yield | linear_ramp | 6 | 20 | | 0.00 | 0.18 | Okorio and Maghembe 1994; Poschen 1986 |
   | C3.1 general, adaptation | linear_ramp | 6 | 20 | | 0.00 | 0.18 | Yengwe et al. 2018 |
   | C3.2 cereal, adaptation | linear_ramp | 1 | 5 | | 0.62 | 1.00 | Akinnifesi et al. 2006 |
   | C3.3 perennial_tree_crop, adaptation | linear_ramp | 0 | 7 | | 0.50 | | Rigal et al. 2020; Niether et al. 2018 |
   | C4.1 general, yield | ramp_then_fade | 0 | 0 | 5 | 0.30 | 0.00 | Oppong Danso et al. 2025 |
   | C4.1 general, adaptation | ramp_then_fade | 0 | 0 | 5 | 0.30 | 0.00 | Oppong Danso et al. 2025 |
   | G1.1 general, yield | linear_ramp | 0 | 1 | | | 1.00 | TF-0136 to TF-0143 |
   | G1.1 general, adaptation | linear_ramp | 0 | 1 | | | 1.00 | TF-0145 |
   | G1.2 general, adaptation | linear_ramp | 0 | 5 | | 0.70 | 1.00 | Odadi et al. 2017 |
   | G2.1 general, adaptation | linear_ramp | 2 | 10 | | 0.19 | 0.81 | McManus et al. 2026 |

   - Some of these rest on a choice. C3.1 has one profile for the practice (point 10); it follows new trees and leans slow. G1.2 is rotational grazing only (point 13); its adaptation timing comes from planned grazing, and whether there is any benefit is a question for m. C2.3 and C4.1 are one application that fades (point 14).
   - The C2.3 and C4.1 rows fade rather than ramp. The ruling named a ramp; a fade is the same rule (a stated shape, labelled as assumed) applied to effects that peak and then wear off.
   - Penalty states (C3.3 yield and G2.1 yield at 8 to 9 years) are outside the ruling and have no number.
10. **C3.1 stays one row.** Pete ruled on 23 Dec 2026 (question T3) to keep C3.1 as one row, not to split it into planted Faidherbia, FMNR and coppiced shrubs. The row carries one time profile. The systems differ (Faidherbia slow, coppiced shrubs flat from the first year, FMNR unknown); that split stays in the internal notes, as for C2.1. The assumed profile (lag 6 years, full at 20) follows new trees, so it leans slow for shrubs and perhaps for FMNR.
11. **Age of each table value.** `yield_benefit` and `hazard_mitigation` gain `age_years_low`, `age_years_high` and `age_basis`: the years since adoption that each value refers to, where the sources say so. This is data, not a method choice. Of 32 rows, 10 have an age:

    | Row | Age (years) | Source |
    |---|---|---|
    | yield C2.2 general, C2.2 maize | 1 to 10 | Corbeels et al. 2020; the general value sits at about 3.6 years |
    | yield C2.1 general | 2 to 3 | Most studies in Abdalla et al. 2019 |
    | yield C4.1 general | 0 to 1 | Mostly pot and greenhouse trials |
    | mitigation C2.2 maize (drought moderate and severe, heat) | 2 to 5 | Steward et al. 2018 data: median 3, interquartile range 2 to 5 |
    | mitigation C2.2 rice drought | 0 to 4 | Husson et al. 2022: no difference in year 0, gain in year 4 |
    | mitigation C3.2 cereal drought | 2 to 3 | Makoka drought seasons (Akinnifesi et al. 2006) |
    | mitigation C4.1 cereal drought | 1 | Third season after one application (Oppong Danso et al. 2025) |

    The other 22 say "Not stated". So most annual-crop values are early-years values (1 to 5 years), and the tree values (C3.1, C3.2 yield, C3.3) have no stated age.
12. **C3.3 counts from shade-tree planting.** Pete ruled on 23 Dec 2026 (question T4) that time to effect for C3.3 counts from when the shade trees are planted, not from the age of the existing crop stand. Both C3.3 rows use this time origin. Most trials read planted shade and crop together; none adds shade to an existing stand, so the profile rests on that assumption.
13. **G1.2 is planned rotational grazing only.** Pete ruled on 23 Dec 2026 (question T6) that G1.2 means planned rotational grazing, as the in-scope list says, and not rest or deferral.
    - Rest and deferral studies are kept out of every G1.2 value. Excluded from the time-to-effect rows: TF-0154 (Mekuria and Veldkamp 2012), TF-0155 (Verdoodt et al. 2009) and TF-0156, exclosures and grazing exclusion where biomass rises over 3 to 10 years.
    - In the evidence register, E-0118, E-0899 and E-0900 (strategic rest, McDonald et al. 2019) and E-1060 (rest and stocking arms of a grazing-management meta-analysis) are not used in any G1.2 table value. The register rows themselves are left as they are.
    - G1.2 yield stays `none` at both horizons: rotation at the same stocking rate showed no benefit at 3, 6 or 24 years.
    - G1.2 adaptation timing now follows planned grazing in northern Kenya, with gains within 5 years (Odadi et al. 2017). The assumed ramp is full at 5 years, not 10 (point 9). A randomised Namibian programme found lower dry-season cover (Coppock et al. 2022), so the sign stays a question for m.
14. **Biochar (C2.3) and rock weathering (C4.1): one application, fading.** Pete ruled on 23 Dec 2026 (Open 6) to model both as one application whose benefit fades, not as repeated application held at full. The assumed shapes in point 9 stay as they were; their bases now cite the persistence evidence, and every value stays labelled as assumed.
    - C2.3: full at 3 years, nil at 10. The gain rose to year 3 or 4 in single trials (Major et al. 2010) and was larger at 3 years or more than in year 1 (Ye et al. 2020). Of 14 trials of 5 to 10 years, 10 show a falling benefit (Yang et al. 2025). It faded by season 5 on an acid Indonesian soil (Cornelissen et al. 2018) but held for 10 years at a high rate in Kenya (Kätterer et al. 2019). Nil at 10 years sits between these. Values: full at 3 to 4 years, 0.21 at 8 to 9 years.
    - C4.1: full in the first season, nil at 5 years. At 10 t/ha of rock flour the gain was gone within about 2.5 years; at 50 t/ha it held through season 5 (Oppong Danso et al. 2025). In Denmark there was no residual effect in years 2 and 3 (Gunnarsen et al. 2023). No trial follows one application past about 2.5 years, so nil at 5 years leans long for low rates. Values: 0.30 at 3 to 4 years, 0 at 8 to 9 years.
    - The adaptation rows of both practices take the same shape as their yield rows.
15. **TNC tree growth curves as a labelled proxy for canopy growth.** Pete ruled on 23 Dec 2026 (question T7) that when TNC's tree growth curves arrive, they may stand in for canopy growth in the tree practices: C3.1, C3.2, C3.3 and G2.1.
    - Until the curves arrive, the ages to full effect from the literature (point 9) stay as they are.
    - When they are used, each value they set is marked as TNC-derived and as a proxy, apart from both the evidence and the literature-based assumptions.
    - TNC-derived values follow the consortium agreement. This repository is public, so they are kept out of it, and out of anything else public, until the licence is cleared. Until then they live in internal files only.

## Consequences

- The calculation can apply an evidence multiplier for four yield rows and an assumed multiplier for seventeen rows (point 9). Results that use an assumed multiplier should say so.
- States of `full` and `none` with no multiplier read as 1 and 0. The two penalty states have no number.
- No time adjustment is defined for any mitigation value.

## Open

1. **Adoption year.** Ruled by Pete on 23 Dec 2026: 2026–27, as drafted. See Decision point 1.
2. **How the calculation uses `unknown` and `partial` without a multiplier.** Ruled by Pete on 23 Dec 2026: a labelled assumed ramp. See Decision point 9. The assumed shapes and ages themselves are Pending expert review.
3. **Age behind each table value (question T5).** Done as data, 23 Dec 2026: see Decision point 11. Whether the C3.2 +110 % is a mature value is still not known, since the sources do not state its age.
4. **Questions T3, T4, T6 and T7** (with [O]). All four are closed:
   - T3: closed 23 Dec 2026, one row (Decision point 10).
   - T4: closed 23 Dec 2026, from shade-tree planting (Decision point 12).
   - T6: closed 23 Dec 2026, rotational grazing only (Decision point 13).
   - T7: closed 23 Dec 2026, yes as a labelled proxy, kept out of public outputs until the licence is cleared (Decision point 15).
5. **Stream C's second read of Rusinamhodzi et al. (2011), Fig. 3** (16 Dec 2026). It moves the no-till class means down by 0.07 t/ha. Ruled by Pete on 23 Dec 2026, on the card "Apply stream C's second read of Rusinamhodzi 2011 Fig. 3?": "Apply second read". Applied in the register note of E-0787 (the second-read class means, 17 Dec figure rows YB-220 to YB-222); no table row held the first-read values. It does not change any multiplier here.
6. **One application or repeated, for C2.3 and C4.1.** Ruled by Pete on 23 Dec 2026: one application, fading. See Decision point 14.

## References

Checked against Crossref on 23 Dec 2026.

- Abdalla M, Hastings A, Cheng K, Yue Q, Chadwick D, Espenberg M et al. (2019). A critical review of the impacts of cover crops on nitrogen leaching, net greenhouse gas balance and crop productivity. *Global Change Biology* 25: 2530–2543. https://doi.org/10.1111/gcb.14644
- Akinnifesi FK, Makumba W, Kwesiga FR (2006). Sustainable maize production using gliricidia/maize intercropping in southern Malawi. *Experimental Agriculture* 42: 441–457. https://doi.org/10.1017/s0014479706003814
- Basche AD, DeLonge MS (2019). Comparing infiltration rates in soils managed with conventional and alternative farming methods: a meta-analysis. *PLOS ONE* 14: e0215702. https://doi.org/10.1371/journal.pone.0215702
- Coppock DL, Crowley L, Durham SL, Groves D, Jamison JC, Karlan D et al. (2022). Community-based rangeland management in Namibia improves resource governance but not environmental and economic outcomes. *Communications Earth & Environment* 3: 32. https://doi.org/10.1038/s43247-022-00361-5
- Corbeels M, Naudin K, Whitbread AM, Kühne R, Letourmy P (2020). Limits of conservation agriculture to overcome low crop yields in sub-Saharan Africa. *Nature Food* 1: 447–454. https://doi.org/10.1038/s43016-020-0114-x
- Cornelissen G, Jubaedah, Nurida NL, Hale SE, Martinsen V, Silvani L et al. (2018). Fading positive effect of biochar on crop yield and soil acidity during five growth seasons in an Indonesian Ultisol. *Science of the Total Environment* 634: 561–568. https://doi.org/10.1016/j.scitotenv.2018.03.380
- Gunnarsen KC, Jensen LS, Rosing MT, Dietzen C (2023). Greenlandic glacial rock flour improves crop yield in organic agricultural production. *Nutrient Cycling in Agroecosystems* 126: 51–66. https://doi.org/10.1007/s10705-023-10274-0
- Husson O, Tano BF, Saito K (2022). Designing low-input upland rice-based cropping systems with conservation agriculture for climate change adaptation: a six-year experiment in M’bé, Bouaké, Côte d’Ivoire. *Field Crops Research* 277: 108418. https://doi.org/10.1016/j.fcr.2021.108418
- Jat RK, Sapkota TB, Singh RG, Jat ML, Kumar M, Gupta RK (2014). Seven years of conservation agriculture in a rice–wheat rotation of Eastern Gangetic Plains of South Asia: yield trends and economic profitability. *Field Crops Research* 164: 199–210. https://doi.org/10.1016/j.fcr.2014.04.015
- Kätterer T, Roobroeck D, Andrén O, Kimutai G, Karltun E, Kirchmann H et al. (2019). Biochar addition persistently increased soil fertility and yields in maize-soybean rotations over 10 years in sub-humid regions of Kenya. *Field Crops Research* 235: 18–26. https://doi.org/10.1016/j.fcr.2019.02.015
- Kouyaté Z, Franzluebbers K, Juo ASR, Hossner LR (2000). Tillage, crop residue, legume rotation, and green manure effects on sorghum and millet yields in the semiarid tropics of Mali. *Plant and Soil* 225: 141–151. https://doi.org/10.1023/a:1026589528352
- Major J, Rondon M, Molina D, Riha SJ, Lehmann J (2010). Maize yield and nutrition during 4 years after biochar application to a Colombian savanna oxisol. *Plant and Soil* 333: 117–128. https://doi.org/10.1007/s11104-010-0327-0
- McDonald SE, Lawrence R, Kendall L, Rader R (2019). Ecological, biophysical and production effects of incorporating rest into grazing regimes: a global meta-analysis. *Journal of Applied Ecology* 56: 2723–2731. https://doi.org/10.1111/1365-2664.13496
- McManus C, Pimentel F, Junqueira VS, Balbino LC, Cordeiro LAM, Bernal F et al. (2026). Shade matters: heat stress alleviation in Gyr and Girolando cows through silvopastoral management in tropical conditions. *International Journal of Biometeorology* 70: 27. https://doi.org/10.1007/s00484-025-03063-7
- Mekuria W, Veldkamp E (2012). Restoration of native vegetation following exclosure establishment on communal grazing lands in Tigray, Ethiopia. *Applied Vegetation Science* 15: 71–83. https://doi.org/10.1111/j.1654-109x.2011.01145.x
- Niether W, Armengot L, Andres C, Schneider M, Gerold G (2018). Shade trees and tree pruning alter throughfall and microclimate in cocoa (*Theobroma cacao* L.) production systems. *Annals of Forest Science* 75: 38. https://doi.org/10.1007/s13595-018-0723-9
- Odadi WO, Fargione J, Rubenstein DI (2017). Vegetation, wildlife, and livestock responses to planned grazing management in an African pastoral landscape. *Land Degradation & Development* 28: 2030–2038. https://doi.org/10.1002/ldr.2725
- Okorio J, Maghembe JA (1994). The growth and yield of *Acacia albida* intercropped with maize (*Zea mays*) and beans (*Phaseolus vulgaris*) at Morogoro, Tanzania. *Forest Ecology and Management* 64: 183–190. https://doi.org/10.1016/0378-1127(94)90292-5
- Oppong Danso E, Dietzen C, Arthur E, Rosing MT (2025). Enduring increases in maize yield are a co-benefit of enhanced weathering of Greenlandic glacial rock flour in Ghana. *Nutrient Cycling in Agroecosystems* 131: 761–772. https://doi.org/10.1007/s10705-025-10442-4
- Poschen P (1986). An evaluation of the *Acacia albida*-based agroforestry practices in the Hararghe highlands of Eastern Ethiopia. *Agroforestry Systems* 4: 129–143. https://doi.org/10.1007/bf00141545
- Rigal C, Xu J, Hu G, Qiu M, Vaast P (2020). Coffee production during the transition period from monoculture to agroforestry systems in near optimal growing conditions, in Yunnan Province. *Agricultural Systems* 177: 102696. https://doi.org/10.1016/j.agsy.2019.102696
- Rusinamhodzi L, Corbeels M, van Wijk MT, Rufino MC, Nyamangara J, Giller KE (2011). A meta-analysis of long-term effects of conservation agriculture on maize grain yield under rain-fed conditions. *Agronomy for Sustainable Development* 31: 657–673. https://doi.org/10.1007/s13593-011-0040-2
- Steward PR, Dougill AJ, Thierfelder C, Pittelkow CM, Stringer LC, Kudzala M et al. (2018). The adaptive capacity of maize-based conservation agriculture systems to climate stress in tropical and subtropical environments: a meta-regression of yields. *Agriculture, Ecosystems & Environment* 251: 194–202. https://doi.org/10.1016/j.agee.2017.09.019
- Verdoodt A, Mureithi SM, Ye L, Van Ranst E (2009). Chronosequence analysis of two enclosure management strategies in degraded rangeland of semi-arid Kenya. *Agriculture, Ecosystems & Environment* 129: 332–339. https://doi.org/10.1016/j.agee.2008.10.006
- Wu XH, Wang W, Yin CM, Hou HJ, Xie KJ, Xie XL (2017). Water consumption, grain yield, and water productivity in response to field water management in double rice systems in China. *PLOS ONE* 12: e0189280. https://doi.org/10.1371/journal.pone.0189280
- Yang J, Xia L, van Groenigen KJ, Zhao X, Ti C, Wang W et al. (2025). Sustained benefits of long-term biochar application for food security and climate change mitigation. *Proceedings of the National Academy of Sciences* 122: e2509237122. https://doi.org/10.1073/pnas.2509237122
- Ye L, Camps-Arbestain M, Shen Q, Lehmann J, Singh B, Sabir M (2020). Biochar effects on crop yields with and without fertilizer: a meta-analysis of field studies using separate controls. *Soil Use and Management* 36: 2–18. https://doi.org/10.1111/sum.12546
- Yengwe J, Amalia O, Lungu OI, De Neve S (2018). Quantifying nutrient deposition and yield levels of maize (*Zea mays*) under *Faidherbia albida* agroforestry system in Zambia. *European Journal of Agronomy* 99: 148–155. https://doi.org/10.1016/j.eja.2018.07.004
