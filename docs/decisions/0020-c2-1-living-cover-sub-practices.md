# 0020 C2.1 is living cover: two sub-practices; mulch moves to C2.2 and harvested intercrops are out

**Status:** Draft, 18 Dec 2026. Pending expert review. Stream A1 wrote this for the orchestrator. Two rulings by Pete, given on question cards in the orchestrator session:

- 18 Dec 2026, on what C2.1 covers: **"Two living sub-practices (Recommended)"**. The option read: an off-season rotation cover and an in-season relay or undersown cover; mulch stays in C2.2.
- 18 Dec 2026, on A1's proposal for the existing rows: **"Apply as proposed (Recommended)"**. The option read: "two mulch rows and the 4 mulch trials move to C2.2; the harvested-intercrop row is dropped; the Gampela trial is kept and flagged; new decision record with checked references; the trial and ERA runs are rerun; one local A1 commit, no push."

On 21 Dec 2026 Pete ruled that C2.1 stays one practice outward, with the two sub-practices kept inside the evidence tables only (**"One row, split internal"**, point 9).

Every classification below is Pending expert review. The practice register in `cc4adapt` is not changed by this record (see Open).

## Context

The practice register v0.2 (`cc4adapt`, `docs/practice_definitions/practice_definitions.csv`, row 8, commit `605eb55`, 2 Nov 2026) names C2.1 "Cover crops / soil cover". It defines it as "Living cover between or within main crop seasons (incl. green manures)" and excludes "Perennial crops; paddy rice; residue retention alone (sits in C2.2)". The CC4A systematic-review vocabulary (`CC4A_Systematic_review/catalogues/vocab_practices.csv`, line 6, commit `f7d37d9`) defines cover crops as non-harvested plants grown in rotation or relay with the main crop, and puts harvested legumes in rotation or intercrop out of scope as crop diversification.

The word "soil cover" in the register's name, and an Alliance data sheet that lists "mulching / soil cover" as C2.1 evidence, had let mulch evidence collect under C2.1. On 18 Dec 2026 all three C2.1 rows of the adaptation table rested on mulch or on a harvested intercrop, and all four D12 trial contrasts mapped to C2.1 were mulch. Sub-session [J]'s source review of 18 Dec (shared notes, `J-2026-12-18-C2.1-definition-research.md`) and A1's proposal of the same day (`2026-12-18 C2.1 cover-crop definition - proposal from stream A1.md`) set out the sources and the row-by-row proposal.

## Decision

1. **Definition.** C2.1 is living cover grown for the soil, not harvested. It has two sub-practices:
   - **C2.1a, off-season cover crop or green manure (rotation):** a living cover or green manure grown in a season or fallow that the main crop does not use. ERA codes `b11.1`, `b12.1` ("in time").
   - **C2.1b, in-season living cover (relay or undersown):** a living cover sown into the standing main crop, or alongside it, in the same season. ERA codes `b11.2`, `b11.3`, `b12.2`, `b12.3`.
2. **Out of C2.1.**
   - Mulch and retained residue, whether the field's own or brought in: these are C2.2. Where a mulch contrast has no tillage contrast, or the mulch is brought in, the row is flagged in its note.
   - Plastic mulch: not soil cover in any source; out of every practice.
   - Harvested legume intercrops and rotations: crop diversification, not one of the 12 practices. Their register rows stay as search records.
   - Improved fallow (C3.5, not taken forward) and perennial crops (register exclusion).
3. **Where the sub-practice is recorded.** A new column `sub_practice` in `data/evidence_register.csv`, `data/hazard_mitigation.csv` and `data/yield_benefit.csv`, set only on C2.1 rows. Levels (`data/definitions.csv`):
   - `C2.1a`, `C2.1b`;
   - `both`: a pooled source that covers the two and does not separate them;
   - `unclear`: the source does not say which;
   - `excluded`: a row kept as a search record, outside C2.1 (evidence register only).

   `practice_id` stays `C2.1`, so the 1:1 crosswalk with TNC and the 12-practice key used by `build.py`, the D12 map and the other streams do not change. `build.py` checks that `sub_practice` is set only on C2.1 rows and that `excluded` and `unclear` appear only in the evidence register.
4. **Rows changed on 18 Dec 2026.**
   - **Adaptation table** (`hazard_mitigation.csv`): C2.1 × cereal × drought moderate (E-0106, Bayala et al. 2012, mulching) moves to C2.2. C2.1 × vegetable × heat moderate (E-1146, organic mulch on sweet pepper) moves to C2.2, flagged as brought-in mulch without a tillage contrast. C2.1 × maize × heat moderate (E-1039, harvested legume intercrop) is dropped. C2.1 has no adaptation-table row after this.
   - **Evidence register** (36 C2.1 rows before): 9 re-keyed to C2.2 (E-1124, E-1126, E-1146, E-1147, E-1155, E-1176, E-1178, E-1179, E-1180). E-1147's plastic-mulch arm is out; only its straw arm is kept. E-1146 is flagged as brought-in mulch. Of the 27 rows left in C2.1: 12 `C2.1a`, 10 `both`, 1 `unclear` (E-1072), 4 `excluded` (E-1039, E-1040, E-1066 harvested intercrops; E-0330 a CA bundle with harvested rotations and intercrops). E-0748 stays `both`; its mulching half is E-0106 in C2.2. The C2.1 rows of `search_log.csv` are not changed, since they record what was searched.
   - **D12 trials** (`analysis/d12_coverage/config.py`): Mbita, Sadoré, Ibadan 1980 (surface mulch against incorporated residue) and Gampela move from C2.1 to C2.2. Gampela (Piliostigma branch mulch, brought in, no tillage contrast) is kept and listed under `PROVISIONAL_TRIALS` ("+prov" on the map). The Mbita hold-out of 0008 point 13 moves with it, to C2.2 × maize × heat moderate. D12 has no C2.1 trial after this.
   - **All-ERA crosswalk** (`config_era_all.py`, 0008 point 12 and 0012): `b27`, `b27.1`, `b27.2`, `b27.3` (mulch) move from C2.1 to C2.2. C2.1 keeps `b11*` and `b12*`, with the sub-practice mapping above recorded in `C21_SUB_PRACTICE`. The ERA estimates are not yet split by sub-practice.
5. **Green manure bundled with mulch (ruled 18 Dec 2026).** The all-ERA screen counts a comparison that hits both C2.1 and C2.2 under C2.2 only (`e01_era_screen.practices`). Before this record that applied to green manure with reduced tillage. With mulch now C2.2, it also takes ERA comparisons of green manure with mulch and no tillage arm out of C2.1. In the screened `comparisons.csv` after the rerun, 148 C2.2 rows (73 groups, 16 studies) carry green manure in their bundle, against 44 rows (19 groups, 6 studies) before; about 104 rows, 54 groups and 10 studies moved.
   - **Question put to Pete** (via the orchestrator, 18 Dec 2026): "Side effect of the cover-crop ruling: about 104 ERA comparisons (10 studies) combine green manure with mulch. The screen now counts them under C2.2 (mulch) only. Where should they count?"
   - **Ruling:** Pete, 18 Dec 2026: **"C2.2 only, flagged (Recommended)"**. The option read: current behaviour; the benefit is counted once, as the register's bundle rule says; the living-cover part cannot be separated from the mulch effect in these trials.
   - **What it does:** no change in which rows count where, so no rerun. The green-manure code stays in the `bundle` column of every such row. Multi-season rows that enter the estimates also carry it in `practice_note` (`config_era_all.C22_GREEN_MANURE_NOTE`, from the next run of step e03). Pending expert review.

6. **Applicability of C2.1 to perennial crops (ruled 18 Dec 2026).** `data/applicability.csv` had C2.1 `fruit` = yes and `perennial_tree_crop` = conditional, against the register's exclusion of perennial crops.
   - **Question put to Pete** (via the orchestrator, 18 Dec 2026): "C2.1 (living cover crops): the applicability table says fruit = yes and perennial tree crops = conditional, but the practice register excludes perennial crops. Which should hold?"
   - **Ruling:** Pete, 18 Dec 2026: **"Follow the register (Recommended)"**. The option read: set fruit and perennial tree crops to "no" for C2.1; it matches the definition (an off-season rotation cover and an in-season relay cover both need an annual crop); cover under trees can come back later as its own practice.
   - **What it does:** C2.1 × `fruit` and C2.1 × `perennial_tree_crop` are `no` in `data/applicability.csv`, so nothing is computed for those pairs. Pending expert review.

7. **First C2.1 table rows (ruled 18 Dec 2026).** A1 re-read E-0330 and proposed C2.1 rows from the living-cover evidence in the register (shared notes, `2026-12-18 C2.1 table rows proposal and E-0330 re-read - stream A1.md`).
   - **Questions put to Pete** (via the orchestrator, 18 Dec 2026), with his answers:
     - "C2.1 has no table row since the redefinition. A1 flagged that study E-0330 (maize with vetch) may be in-season living cover, and the register already holds living-cover evidence. What should A1 do next?" **"Re-read and build rows (Recommended)"**.
     - "C2.1 maize yield rows: A1 proposes +69 % (rotation cover) and +27 % (relay cover) from Sileshi 2008, whose comparator is unfertilised maize. Our baseline is medium-input. How should maize be handled?" **"Read Sileshi fully first (Recommended)"**. The option read: A1 has only the confidence intervals, not the paper's point estimates; A1 reads the full text for the point estimates and any fertilised-comparator result, then builds the maize rows; the general row (−4 %) goes in now.
     - "C2.1a (off-season cover) under drought: evidence is mixed and all from outside Africa. A dryland meta-analysis shows −12 % yield in dry climates and one Kansas drought year −79 %; two US trials show no difference. How should the adaptation table rate it?" **"'None', harm in the note (Recommended)"**.
     - "Commit go for A1's C2.1 rows now: the general yield row (−4 %), the two drought rows rated 'none', and study E-0330's vetch arm re-keyed as relay cover? Maize rows follow after the Sileshi read." **"Commit now (Recommended)"**.
   - **E-0330:** its maize/vetch arm is C2.1b. Oats and vetch were relay-sown 3–5 months into the standing maize and left on the surface, not sold (Swanepoel et al. 2018, Table 3 and section 2.3). It is split out as E-1191 (Zeekoegat). The yield changes there are A1's computation from the paper's Table A8: −4 % over 6 seasons, about +7 % in the first two, with maize density in the intercrop arms halved from the third season. E-0330 stays `excluded` for the harvested rotations and intercrops.
   - **Rows added:** yield benefit C2.1 × general, `C2.1a`, −4 % [−12, 15], pooled (E-0745, E-1090). Adaptation table C2.1 × general × drought moderate, `C2.1a`, `none`, with the harm in the note (E-1090, E-1125, E-1045, E-1071, E-1130); and C2.1 × cereal × drought moderate, `both`, `none`, a rainfall gradient (E-1053, E-0755). All low or medium confidence and Pending expert review.
   - **Not added:** maize yield rows (they wait for the Sileshi read), a C2.1b drought row (no with/without evidence under drought for relay cover) and any C2.1 heat row (no evidence). Mechanism evidence (E-1088) is not used.

8. **No C2.1 maize yield row from Sileshi et al. 2008 (ruled 18 Dec 2026).** A1 read the paper in full (shared notes, `2026-12-18 C2.1 maize rows after Sileshi 2008 full read - stream A1.md`). The rotational and relay green-manure results are 95 % confidence intervals only (RR 1.49–1.90 and 1.12–1.43), with no point estimate or n. Every study's control is continuously cropped unfertilised maize, whose mean yield is not reported. There is no comparison of green manure against fertilised maize, and fertiliser alone gains 2.3 t/ha against green manure's 0.8 t/ha on the same control.
   - **Question put to Pete** (via the orchestrator, 18 Dec 2026): "C2.1 maize yield rows: A1 read Sileshi 2008 in full. The rotation and relay results have confidence intervals only (no point estimate), the control is always unfertilised maize, and there is no fertilised comparison. What should the table do for maize?"
   - **Ruling:** Pete, 18 Dec 2026: **"No Sileshi maize row (Recommended)"**. The option read: maize uses the general row (−4 %, pooled); Sileshi stays in the register as applicability evidence (two new register rows); a maize row waits for an SSA source with a fertilised comparator.
   - **What it does:** no C2.1 maize row in `yield_benefit.csv`. Two applicability rows are added to the register: E-1192 (green manure 0.8 against full fertiliser 2.3 t/ha over the same unfertilised control) and E-1193 (median 0.6 and mode about 0.3 against the mean of 0.8 t/ha; publication bias noted). Pending expert review.

9. **One register row; the split stays internal (ruled 21 Dec 2026).** A1's draft for the practice register (shared notes, `2026-12-18 C2.1 register rename draft and TNC note - stream A1.md`) had proposed C2.1a and C2.1b as two new L4 rows under C2.1.
   - **Pete's question** (via the orchestrator, 21 Dec 2026): "why are we suggesting two different practices? does this align with nature-base? why are we making our life more complicatied?"
   - **Ruling:** Pete, 21 Dec 2026: **"One row, split internal"**.
   - **What it does:** C2.1 stays one practice and one register row, living cover as in point 1. The rotation (C2.1a) and relay (C2.1b) split is kept only inside the evidence tables, in the `sub_practice` column (point 3), so that evidence the sources separate is not averaged. No new practice codes go outward: not to the register, TNC, the crosswalk or the map layers. The register draft and the note to TNC now ask for one row. Pending expert review.

## Why

- The register's own definition is living cover "between or within" seasons, and it already excludes residue retention. The two sub-practices make "between" and "within" explicit; nothing new is added to the practice.
- Rotational and relay green manures do not respond alike. In Sileshi et al. (2008), green manure legumes grown as rotational fallows gave a higher maize response than relay intercrops (register E-0754). Pooling the two would average effects that the evidence separates, and the geospatial team credits only the rotation case.
- Cover-crop syntheses treat cover crops as living crops with their own effects on nitrogen, soil water and the next crop (Abdalla et al. 2019; Garba et al. 2022, for drylands). Mulching is assessed among conservation agriculture practices (Bayala et al. 2012), which is the tillage-and-residue practice C2.2.
- Keeping `practice_id` at C2.1 avoids breaking the 12-practice key across streams; the sub-practice is a column, not a new ID, and it is not a register row (point 9).
- Moving mulch, rather than dropping it, keeps evidence that C2.2 can use. The flag on brought-in mulch without a tillage contrast lets the C2.2 reviewer decide whether it counts.

## Consequences

**D12 rerun (18 Dec 2026, internal, OneDrive `LTE evidence/d12/`).** Only `practice_id` and `practice_note` changed in `paired_seasons.csv` (Sadoré 440 rows, Mbita 8, Gampela 5, Ibadan 1980 4); site seasons are identical. The 0009 and 0014 chains (`s04_estimate`, its sensitivities, `s05_coverage`; `s04_estimate_0014`, `s05_coverage_0014`) were rerun.
- No `m` value changed. The trial-estimate tables lose 4 rows each (0009: 52 → 48; 0014: 44 → 40) because Ibadan 1980's C2.1 and C2.2 rows now pool into one C2.2 row per cell (1 + 2 = 3 comparisons).
- The Sadoré cell (0014 tiers, `m` 0.039, provisional) is now C2.2 × pearl millet × heat moderate.
- Mbita's held-out `m` 1.43 now sits in C2.2 × maize × heat moderate, which keeps Monze's measured `m` 0.081 (0014) and −0.092 (0009).
- The Sadoré rows were carried over from the pre-0020 `paired_seasons.csv` with the new practice, not refetched: step `s01b` needs a CHIRPS fetch that its cache no longer holds.

**All-ERA rerun:** by stream A3 (0012 amendment).

## Open

- **Practice register:** rename row 8 to "Cover crops and green manures (living cover)" and write the exclusions in full, as one row with no L4 sub-practice rows (point 9). This is `cc4adapt`, not this repository; it needs TNC's agreement, per the register's status line. Until then `practices_in_scope.csv` keeps the name "Cover crops / soil cover".
- **C2.1 evidence, maize rows:** a C2.1 maize yield row needs a sub-Saharan African source whose comparator is fertilised or medium-input maize, not unfertilised maize (point 8). Until then maize uses the general C2.1a row (−4 %, pooled). The Zeekoegat vetch trial (E-1191, fertilised arms) is one study and confounded with maize density.
- **ERA estimates by sub-practice:** not split yet.
- **Flag on single-season ERA rows:** the green-manure bundle is visible only in `bundle`; a dedicated column was not added (point 5).
- **Hazards:** the register lists excess rain and waterlogging for C2.1; the project's hazard set is drought and heat. Separate from this record.
- **TNC:** whether the cover-crop layer assumes residue retention (crosswalk point G8). Pete to raise.

## References

Checked against Crossref on 18 Dec 2026.

- Abdalla M, Hastings A, Cheng K, Yue Q, Chadwick D, Espenberg M, Truu J, Rees RM, Smith P (2019). A critical review of the impacts of cover crops on nitrogen leaching, net greenhouse gas balance and crop productivity. *Global Change Biology* 25(8): 2530–2543. https://doi.org/10.1111/gcb.14644
- Bayala J, Sileshi G, Coe R, Kalinganire A, Tchoundjeu Z, Sinclair F, Garrity D (2012). Cereal yield response to conservation agriculture practices in drylands of West Africa: A quantitative synthesis. *Journal of Arid Environments* 78: 13–25. https://doi.org/10.1016/j.jaridenv.2011.10.011
- Garba II, Bell LW, Williams A (2022). Cover crop legacy impacts on soil water and nitrogen dynamics, and on subsequent crop yields in drylands: a meta-analysis. *Agronomy for Sustainable Development* 42(3): 34. https://doi.org/10.1007/s13593-022-00760-0
- Sileshi G, Akinnifesi FK, Ajayi OC, Place F (2008). Meta-analysis of maize yield response to woody and herbaceous legumes in sub-Saharan Africa. *Plant and Soil* 307(1–2): 1–19. https://doi.org/10.1007/s11104-008-9547-y

Internal sources (cited by path and commit):

- CC4A practice register v0.2: `cc4adapt`, `docs/practice_definitions/practice_definitions.csv`, row 8, commit `605eb55`.
- CC4A systematic-review vocabulary: `CC4A_Systematic_review/catalogues/vocab_practices.csv`, lines 5–6, commit `f7d37d9`.
