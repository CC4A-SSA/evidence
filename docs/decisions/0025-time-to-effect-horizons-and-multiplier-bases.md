# 0025 Time to effect: horizons, states and multiplier bases

**Status:** Draft, 23 Dec 2026. Pending expert review. Session [T] wrote this for the orchestrator's gap-fill dispatch of 23 Dec 2026. It records the method behind `data/time_to_effect.csv` (commit 6b9c915, merged as dbb3bfe). Pete has not ruled on it yet; the open points below need a ruling.

## Context

The avoided-loss calculation reports benefits for 2030 and 2035. The yield and mitigation tables hold one value per cell with no time dimension. Some practices take years to work (trees, conservation agriculture); others work from the first season (alternate wetting and drying).

The [T] review compiled what the literature says about benefit against years since adoption. It holds 161 findings, TF-0001 to TF-0161. They are in `time_findings.csv` and `candidate_functions.md`, in the OneDrive folder `Technical Development/Adaptation & Production Benefits/Time to effectiveness evidence/`.

`time_to_effect.csv` condenses that review into one row per practice and outcome. This record sets out the choices made in doing so.

## Decision

1. **Two horizons, counted from adoption.**
   - 2030 is read as 3 to 4 years since adoption (`state_y3_4`, `multiplier_y3_4`).
   - 2035 is read as 8 to 9 years since adoption (`state_y8_9`, `multiplier_y8_9`).
   - This assumes adoption in the 2026–27 seasons, the arithmetic used in the time-horizon correspondence of 8–9 Dec 2026.
   - It is an assumption about programme timing, not a finding from the evidence. A later adoption year shifts both horizons; see Open 1.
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
     - Whether the current C3.2 cereal table value (+110 %, decision 0023) is a mature value is not known; see Open 3.
6. **Adaptation rows carry no multiplier.** No source gives the adaptation benefit m (the share of hazard loss removed) by years since adoption. The adaptation rows rest on the timing of mechanisms, recorded in `evidence_kind`:
   - `proxy_mechanism`: infiltration, water saving, canopy cooling, shade, dry-season feed (for example, the infiltration gain does not depend on years in place: Basche and DeLonge 2019);
   - `measured`: the few direct tests, such as Steward et al. (2018), Table A.6;
   - `inference`.

   The one direct test of duration against stress, Steward et al. (2018), found no robust duration term. In its data set the median observation is only 3 years after the start of conservation agriculture. A multiplier for m would therefore be an assumption, and the table does not make it.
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

## Consequences

- The calculation can apply a multiplier for four yield rows. Elsewhere it must use the state only (with `unknown` meaning no time adjustment can be justified), or a rule set by Pete.
- No time adjustment is defined for any mitigation value.

## Open

1. **Adoption year.** If adoption is staggered or later than 2026–27, 2030 and 2035 map to fewer years since adoption. A schedule of adoption years would change which column applies. Pete to rule.
2. **How the calculation uses `unknown` and `partial` without a multiplier.** Options:
   - full effect;
   - no effect until the evidence improves;
   - a labelled assumed ramp.
   This is a method choice for Pete, not something the evidence settles.
3. **Age behind each table value (question T5).**
   - For annual-crop practices, the meta-analyses behind `yield_benefit` mostly pool trials of 1 to 3 years, so those values are early-years values.
   - For tree practices, the values come from established systems.
   - Recording the age a table value refers to would make the `table_value` / `mature_effect` choice explicit for every row. Only C2.2 has it today.
4. **Questions T3, T4, T6 and T7** (with [O]) block values:
   - T3: split C3.1 into planted Faidherbia, FMNR and coppiced shrubs.
   - T4: the time origin for C3.3, when shade is added to existing stands.
   - T6: what G1.2 is (rotation or rest).
   - T7: TNC tree growth curves as a labelled proxy for crown size.
5. **Stream C's second read of Rusinamhodzi et al. (2011), Fig. 3** (16 Dec 2026). It moves the no-till class means down by 0.07 t/ha. It is not applied, pending Pete. It does not change any multiplier here.

## References

Checked against Crossref on 23 Dec 2026.

- Akinnifesi FK, Makumba W, Kwesiga FR (2006). Sustainable maize production using gliricidia/maize intercropping in southern Malawi. *Experimental Agriculture* 42: 441–457. https://doi.org/10.1017/s0014479706003814
- Basche AD, DeLonge MS (2019). Comparing infiltration rates in soils managed with conventional and alternative farming methods: a meta-analysis. *PLOS ONE* 14: e0215702. https://doi.org/10.1371/journal.pone.0215702
- Corbeels M, Naudin K, Whitbread AM, Kühne R, Letourmy P (2020). Limits of conservation agriculture to overcome low crop yields in sub-Saharan Africa. *Nature Food* 1: 447–454. https://doi.org/10.1038/s43016-020-0114-x
- Rusinamhodzi L, Corbeels M, van Wijk MT, Rufino MC, Nyamangara J, Giller KE (2011). A meta-analysis of long-term effects of conservation agriculture on maize grain yield under rain-fed conditions. *Agronomy for Sustainable Development* 31: 657–673. https://doi.org/10.1007/s13593-011-0040-2
- Steward PR, Dougill AJ, Thierfelder C, Pittelkow CM, Stringer LC, Kudzala M et al. (2018). The adaptive capacity of maize-based conservation agriculture systems to climate stress in tropical and subtropical environments: a meta-regression of yields. *Agriculture, Ecosystems & Environment* 251: 194–202. https://doi.org/10.1016/j.agee.2017.09.019
- Wu XH, Wang W, Yin CM, Hou HJ, Xie KJ, Xie XL (2017). Water consumption, grain yield, and water productivity in response to field water management in double rice systems in China. *PLOS ONE* 12: e0189280. https://doi.org/10.1371/journal.pone.0189280
