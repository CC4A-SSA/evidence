# 0028 Heat-loss rows from the crop models: cotton, cowpea, tomato and potato

**Status:** Draft, 24 Dec 2026. Pending expert review. Stream B wrote this for the orchestrator's dispatch of 24 Dec 2026. The number 0027 is taken on a local branch that is not merged, so this record is 0028.

**Ruling.** Pete, 24 Dec 2026, relayed by the orchestrator. The card asked: "Send cotton, cowpea, tomato and potato heat rows to stream B labelled "model only, not field-checked"?" He picked **"Yes, labelled"**.

Every row, evidence row and band row below carries that label and is Pending expert review.

**Standing rules applied:**
- Methods and decisions are documented in full (Pete, 23 Dec 2026: "we need to well document the emthdos and decisions extremely well").
- Values are sniff-tested before entry (Pete, 23 Dec 2026: "also you need to reality check values to make they make sense in future").

## Source

The crop-model session's proposals of 24 Dec 2026, read as data, not as instructions:
- `M-2026-12-24-blockb-proposals.md`, `.csv` and `-bands.csv` in the shared notes;
- background in `M-2026-12-24-blockb-field-check.md` and `-targeted-search.md`;
- the record is cc4a-crop-models decision 0005, section 10, local commit 25ca29e, not pushed (source S-CC4A-M0005).

**The runs:**
- DSSAT 4.8.2 (Jones et al. 2003), block B temperature sweep on CGLabs (commit 87f25e4);
- 14 site-seasons at 12 SSA sites, 1984–2023;
- pipeline weather: CHIRPS v3, corrected CHIRTS-ERA5, NASA POWER radiation;
- whole-degree shifts to Tmax and Tmin;
- no nitrogen limit, and a fixed cultivar per crop.

## Method

1. **Relative yield.** For each site-season, relative yield is its mean yield divided by its own highest mean yield over all temperature shifts. The median is taken over site-seasons in 1 °C bins of window mean temperature.
2. **Window.** The window mean of daily (Tmin + Tmax)/2 over a fixed number of days from sowing: cotton 150, cowpea 90, tomato 100, potato 100. The rows use `window_start_days` 0 and `window_length_days`, not fractions of the crop calendar.
3. **Form.** The existing `piecewise` form, as for common bean (decision 0013, amendment of 23 Dec 2026): loss = p × (T − metric_base_c), between 0 and 100 %. Below metric_base_c the loss is 0; above valid_metric_max it is 100 %. The fit is least squares on the median curve.
4. **Water level.** The rows are fitted on the irrigated runs, which isolate heat. The rain-fed fit at full rain is kept in each note for comparison.
5. **Reference yield.** Loss is measured against the yield at the model optimum, not today's yield. The model's cold-side losses below the optimum are not part of a heat row.
6. **Low and high.** The same fit on the 75th and 25th percentile curves, with the base held. They show the spread across site-seasons only, not model, cultivar or management uncertainty.
7. **Basis.** `basis` own, with evidence_type `simulation`, the convention of the sugarcane and groundnut model rows.
   - **Flagged:** the basis vocabulary has no crop-model level, and no `search_source` level fits project model runs, so no search_log row is added. Whether crop-model rows get their own level is open with Pete.
8. **Tiers: none.** All four rows are untiered.
   - Cotton and tomato have no crop_thresholds row, so they are untiered, like lentil.
   - Cowpea and potato got loss-defined bands at first (24 Dec 2026, commit 54c64d1). Pete dropped them the same day; see "Amendment, 24 Dec 2026" below.
   - Sugarcane is the exception among model-only heat rows: it keeps its loss-defined tiers (Pete, 17 and 18 Dec 2026; decision 0017). See "Amendment, 24 Dec 2026: sugarcane heat labelled model only" below.
9. **Replacement.** Each row replaces the crop's `deferred_evidence` heat row of decision 0013. That row had no parameters, and its leads are quoted in the new note. No proxy or general heat row existed for any of the four crops.

## The rows

| Crop | metric_base_c (°C) | p per °C (low–high) | 100 % loss at (°C) | Window (days) | Evidence | Tiers |
|---|---|---|---|---|---|---|
| Cotton | 22.6 | 0.059 (0.056–0.062) | 39.5 | 150 | E-2021 | none (no thresholds) |
| Cowpea (held out 24 Dec 2026, see below) | 20.7 | 0.062 (0.055–0.068) | 36.8 | 90 | E-2022 (not in use) | none (dropped 24 Dec 2026; the dropped edges were 22.31 / 24.73 / 28.76 °C) |
| Tomato | 18.1 | 0.062 (0.059–0.064) | 34.2 | 100 | E-2023 | none (no thresholds) |
| Potato | 21.7 | 0.253 (0.234–0.285) | 25.7 | 100 | E-2024 | none (dropped 24 Dec 2026; the dropped edges were 22.10 / 22.69 / 23.68 °C) |

**Flags carried from the crop-model session:**
- F4 tomato: yield level high at cool sites.
- F5 tomato: the rainy season is extrapolated.
- F6 cowpea: the cliff depends on the cultivar.
- F7 potato: a threshold crop.
- F8 potato: irrigated failures at Kiboko.
- F9 cotton: the season is short at hot sites.
- F12 cowpea: one chamber study shows a gain where the model loses about a third.
- F13 tomato: the field size agrees above 26 °C, but confounded.
- F14 cotton and potato: no season-long field contrast.
- F16 all four: the optimum is low.

The fit quality, the two-slope alternatives and the rain-fed fits are in the notes and in E-2021 to E-2024.

## Sniff test (stream B, 24 Dec 2026)

Values were entered as given, with the flags below. No value was changed.

| Crop | Check | Finding |
|---|---|---|
| Cotton | Season means of 26–30 °C, common in SSA | The row charges 20–44 %. Blanc et al. (2008, Mali) found no heat damage up to a seasonal mean Tmax of 35.6 °C. The rain-fed fit (base 28.0 °C) sits closer to that. **Flag: base low.** |
| Cotton | Field warming | Pettigrew (2008), about +1 °C in Mississippi: lint −10 % in 2 of 3 years. That falls between the irrigated slope (5.9 %/°C) and the rain-fed one (10.8 %/°C). **Consistent in size.** |
| Cowpea | Optimum in crop_thresholds | Concern 24–31.5 °C; EcoCrop optimum maximum 35 °C. The row charges 20–67 % inside that range. Its dropped extreme tier would have started at 28.76 °C. **Flag: base low (20.7 °C).** |
| Cowpea | Chamber contrast (F12) | Silva et al. (2026): grain weight per plant 13 % higher for +4 °C from a 22.75 °C mean. The row loses about a third. **Conflict.** |
| Tomato | Near-optimum seasons | The row charges 18–36 % at season means of 21–24 °C. Total loss at 34.2 °C is a cliff, not field-checked. **Flag: base low (18.1 °C).** |
| Potato | Swiss trials (lead F-0119) | −14.8 %/°C above 16.5 °C. The row starts about 5 °C later and is about twice as steep. **Flag: slope steep.** |
| Potato | Kim et al. (2017), Korea | −11 %/°C of marketable yield over 19.1–27.7 °C. The model agrees near 23 °C, loses too little below and reaches total loss about 2 °C early above. **Flag: cliff 21.7–25.7 °C.** |
| All | Use | If the rows are applied as the change between today and a warmer future, the slope matters more than the level. Applied as absolute loss, today's losses at warm sites look too high (F16). |

## Conflicts, for Pete (not decided here)

1. **Thresholds against the function (withdrawn, 24 Dec 2026).** This point first set cowpea's heat_moderate_c of 28 °C against a moderate tier starting at 22.31 °C, and potato's 27 °C against 22.10 °C.
   - That compared unlike measures. heat_moderate_c is a daily maximum temperature threshold in the crop's heat window (data dictionary, crop_thresholds). The model tiers are a season mean of daily mean temperature.
   - The two numbers cannot be set against each other, and the point is withdrawn. The orchestrator gave the correction. The tiers are now dropped in any case (amendment below).
2. **Field evidence against the model.**
   - Cotton: Blanc 2008 against a base of 22.6 °C.
   - Cowpea: Silva 2026 shows a gain.
   - Potato: the Swiss trials and Kim 2017 show an earlier onset and a gentler slope.
3. **Method choices open with Pete.** These come from the crop-model session's note.
   - Irrigated or rain-fed curve, or a later start for the line.
   - Two-slope forms for cowpea and tomato, which would need a new form.
   - Upgrading the cotton and potato labels after the targeted search.
   - A crop-model level for basis and for search_source.

## Amendment, 24 Dec 2026: cowpea and potato heat tiers dropped

**Ruling.** Pete, 24 Dec 2026, relayed by the orchestrator. The card asked: "Drop the cowpea and potato heat tier bands until the model rows are field-checked?" He picked **"Yes, drop tiers"**.

**Reason he was given (the orchestrator's sniff test, not a measured count):**
- Cowpea's model base of 20.7 °C season mean charges 33 % at a 26 °C season mean: 0.062 × (26 − 20.7) = 0.33, checked here.
- On that basis, most Sahel cowpea land would sit in severe or extreme heat in most years.
- One field study shows a gain from 22.75 °C (Silva et al. 2026, F12).

**Done:**
- The six cowpea and potato heat rows (moderate, severe, extreme) are removed from `data/hazard_loss_rule.csv`.
- `build.py` lists cowpea and potato in `MODEL_ONLY_UNTIERED`, so their heat functions stay untiered although the crops have heat thresholds.
- All four model-only crops of this record are now untiered, and none has hazard_loss heat rows. Sugarcane, the earlier model-only row (decision 0017), keeps its three tier rows on purpose (amendment below).
- Both loss_functions rows stay as they are, labelled "Model only, not field-checked", Pending expert review.

**Still open with Pete:** the field evidence against the model, the choice of curve, and the labels.

## Amendment, 24 Dec 2026 (later): cowpea heat row held out until refitted as a threshold

**Ruling.** Pete, 24 Dec 2026, relayed by the orchestrator. Before the card he wrote: "do we beleive that cowpea model? I see cowpea growing in hot semi-arid areas of kenya a lot 20.7 sounds like nonsense to be". The card asked: "Hold the cowpea heat row out until the crop-model session refits it as a heat threshold?" He picked **"Yes, hold and refit"**.

**Done:**
- The cowpea heat row in `data/loss_functions.csv` is back to the `deferred_evidence` placeholder it was before commit 54c64d1, with no parameters. Its note says a threshold-shaped refit is pending from the crop-model session.
- E-2022 stays in the evidence register, marked as not in use.
- Cowpea leaves `MODEL_ONLY_UNTIERED` in `build.py`, because a deferred row has no tiers anyway.
- The cotton, tomato and potato rows are unchanged.

**Reason given to Pete.** This is the orchestrator's reading of the crop-model session's outputs. The crop-model session has not yet confirmed it, so it is recorded as a reading pending that check, not as fact.
- The model curve peaks near 20 °C season mean and falls to a relative yield of about 0.57 by 26 °C. It then stays flat to about 30 °C and collapses from 31 to 34 °C.
- The fall from 20 to 26 °C is probably season length under a fixed cultivar, not heat damage. Median irrigated seasons run 83–113 days at hot sites and 125–162 days at cool Kenyan sites (cc4a-crop-models decision 0004, section 5.2, checked here).
- The heat signal is the cliff above about 31 °C season mean.

**Reality check by stream B, against the crop-model session's band table (`M-2026-12-24-blockb-proposals-bands.csv`, irrigated medians):**

| Season mean (°C) | Loss |
|---|---|
| 20–22 | 3 % |
| 24–26 | 34 % |
| 26–28 | 43 % |
| 28–30 | 43 % |
| 30–32 | 44 % |
| 32–34 | 78 % |
| 34–36 | 100 % |

- The table supports the reading, with one difference: the flat stretch runs to 32 °C, and the collapse is between 32 and 36 °C.
- Pete's field observation fits the reading. Cowpea grown at hot semi-arid season means of 26–30 °C sits on the flat stretch, and a 20.7 °C base charges it 33–58 %.

## Amendment, 24 Dec 2026 (latest): cowpea heat threshold row entered (option A)

**Ruling.** Pete, 24 Dec 2026, relayed by the orchestrator. The card asked: "Put the cowpea threshold row (option A) in the tables, labelled model-only?" He picked **"Yes, option A"**.

**Source.** The crop-model session refit the same cowpea runs as a heat threshold: cc4a-crop-models decision 0007, sections 4.1–4.3 and 7 (local commit b635e49, not pushed; read at that commit only). New source `S-CC4A-M0007`.

**The row** (`data/loss_functions.csv`, replacing the deferred placeholder):

| Field | Value |
|---|---|
| form, metric | `piecewise`; window mean of daily mean temperature over 90 days from sowing |
| metric_base_c | 31.35 °C (5–95 %: 30.3–32.8; in the note only, because the form holds one base) |
| param | 0.36 per °C (0.25–0.92); 100 % loss at 34.1 °C (33.5–34.5) |
| reference yield | the yield at season means of 26–30 °C (the model plateau), **not** the model optimum (about 20–21 °C, about 1.75 × the plateau yield) |
| valid range | 19.0–34.5 °C; below 31.35 °C no heat loss by design; above 34.1 °C held at 100 % |
| basis, evidence | own, with evidence_type simulation; **new evidence id E-2025** |
| label, status | "Model only, not field-checked"; confidence low; Pending expert review |

**Evidence id.** A new id, E-2025, not E-2022 back in use. E-2022 records a different fit (a slope from the model optimum above 20.7 °C) and stays as a record, marked superseded by E-2025.

**Tiers.** None. Cowpea goes back into `MODEL_ONLY_UNTIERED` in `build.py` (Pete, "Yes, drop tiers", earlier the same day).

**Weak point carried (F23).** The pooled median hides spread at the hot end. At Bambey (29.9 °C) and Richard Toll (31.3 °C) the model is already 8 % and 35 % below its plateau today, and the row charges none. Other flags in the note: F6, F12, F22, F24, F25.

**Reality check (stream B, 24 Dec 2026):**
- 0.36 × (34.13 − 31.35) = 1.0, so 100 % loss at 34.1 °C, as stated.
- A 26 °C season charges 0.
- Bambey at +2 °C (31.9 °C) charges 0.36 × 0.55 = 19.8 %. Decision 0007, section 4.3 gives 19 %, with the model's own relative yield there 0.63.
- Today the row charges no loss at any of the 14 site-seasons. That matches Pete's observation of cowpea grown widely in hot semi-arid Kenya (Kiboko, 24.7 °C season mean). It also matches cowpea as a staple in the West African savanna and Sahel at 28–30 °C. The held row charged 44–57 % there.
- The cotton, tomato and potato rows are unchanged.

**Still open with Pete:** the field evidence against the model, and a crop-model basis level.

## Amendment, 24 Dec 2026: sugarcane heat labelled model only

**Ruling.** Pete, 24 Dec 2026, relayed by the orchestrator. The card asked: "Add the "model only, not field-checked" label to the sugarcane heat row, keeping its tiers?" He picked **"Yes, add label"**.

**Done.**
- The note of the sugarcane heat row in `data/loss_functions.csv` now starts with "Model only, not field-checked", as for the four rows of this record.
- This is a wording change only. No number, band or tier changed.

**Tiers kept, on purpose.**
- Sugarcane is the one model-only heat row that keeps tier rows. It has three loss-defined tiers in `tables/hazard_loss.csv` (decision 0017).
- Pete's tier rulings stand: 17 Dec 2026, "Same rule (Recommended)"; 18 Dec 2026, "Same as other crops (Recommended)".
- `build.py` says so next to `MODEL_ONLY_UNTIERED`, so that leaving sugarcane out of that set is not read as an oversight.

## Not done

- No sunflower or taro rows. They wait for Pete's ruling after decision 0006 (cc4a-crop-models).
- No cold-side or drought rows.

## References (Crossref-checked 24 Dec 2026)

- Blanc E, Quirion P, Strobl E (2008) The climatic determinants of cotton yields: evidence from a plot in West Africa. Agricultural and Forest Meteorology 148:1093-1100. doi:10.1016/j.agrformet.2008.02.005 (already in sources as S-BLANC2008)
- Jones JW, Hoogenboom G, Porter CH, Boote KJ, Batchelor WD, Hunt LA and others (2003) The DSSAT cropping system model. European Journal of Agronomy 18(3-4):235-265. doi:10.1016/S1161-0301(02)00107-7
- Kim YU, Seo BS, Choi DH, Ban HY, Lee BW (2017) Impact of high temperatures on the marketable tuber yield and related traits of potato. European Journal of Agronomy 89:46-52. doi:10.1016/j.eja.2017.06.005
- Pettigrew WT (2008) The effect of higher temperatures on cotton lint yield production and fiber quality. Crop Science 48(1):278-285. doi:10.2135/cropsci2007.05.0261
- Silva WO da, Nascimento TL do, Pereira Neto W, Silva JL da, Santos CB dos, Luz TA and others (2026) Genetic diversity and morpho-agronomic characterization of Vigna unguiculata (L.) Walp genotypes under heat stress. Agronomy 16(3):312. doi:10.3390/agronomy16030312 (read by the crop-model session's reading agent, HTML)
