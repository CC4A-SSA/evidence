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
- the record is cc4a-crop-models decision 0005, section 10, commit 25ca29e on main (source S-CC4A-M0005).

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

**Source.** The crop-model session refit the same cowpea runs as a heat threshold: cc4a-crop-models decision 0007, sections 4.1–4.3 and 7 (commit b635e49 on main; read at that commit only). New source `S-CC4A-M0007`.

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

## Amendment, 24 Dec 2026: cotton and tomato heat rows refitted on yield per day (option A)

**Ruling.** Pete, 24 Dec 2026, typed to the orchestrator.
- The card "Replace the cotton heat row with option A (loss from 30 °C season mean, 12 % per °C)?" got **"Yes, cotton A"**.
- The card "Replace the tomato heat row with option A (loss from 25 °C season mean, 13 % per °C)?" got **"Yes, tomato A"**.

**Source.** cc4a-crop-models decision 0008, commit af4454f, accepted at aa1b4d0 (main). Every figure below was taken from 0008 itself. The accepting commit changes no value. New source `S-CC4A-M0008`.

**Method.** The crop-model session refit the same runs on yield per day, against a reference band where the pooled per-day curve is flat. The reference yield is the yield per day in that band, times the season's own length at that temperature. So the shorter season of a fixed cultivar is not counted as loss (0007 section 6 found it was most of the earlier decline). Tomato's fewer harvests from a shorter season are not counted either (F30).

**The rows** (`data/loss_functions.csv`, replacing the rows of 54c64d1):

| Field | Cotton | Tomato |
|---|---|---|
| form, window | `piecewise`; mean daily mean temperature, 150 days from sowing | `piecewise`; 100 days from sowing |
| metric_base_c | 30.05 °C (29.0–30.95, note only) | 25.15 °C (25.0–25.25, note only) |
| param | 0.12 per °C (0.10–0.145) | 0.13 per °C (0.12–0.135) |
| 100 % loss at | 38.4 °C (37.9–38.9) | 32.8 °C (32.6–33.1) |
| reference yield | yield per day at 22–26 °C × season length | yield per day at 18–22 °C × season length |
| valid range | 18.7–38.9 °C | 19.0–33.1 °C |
| evidence | **E-2026** (new) | **E-2027** (new) |

Both rows: "Model only, not field-checked"; basis own with evidence_type simulation; confidence low; Pending expert review; no tier rows. Cotton and tomato have no heat thresholds, so `untiered()` already leaves them out. E-2021 and E-2023 stay in the register as records, marked as not in use, as E-2022 is.

**Flags carried in the notes.**
- F27: cotton's single slope misses the 26–30 °C per-day decline.
- F28: the hottest sites' references are extrapolated.
- F29: tomato is sown in the rainy season in the sweep, but West African farmers grow it mostly in the dry season. The large "today" losses describe a season farmers mostly avoid. The tomato note says so in a line for users.
- F30: fewer tomato harvests are not counted.
- F31: cotton option C would mix bases; it was not chosen.
- F13 and F14 from 0005 also stand.

**Reality check (stream B, 24 Dec 2026, recomputed from the rows against 0008 sections 3.3 and 4.3).**

Cotton:
- 0.12 × (38.38 − 30.05) = 1.0.
- Today it charges 0–1 % at the seven West African site-seasons at 27.7–30.1 °C, where cotton is widely grown. The previous row charged 30–44 % there and failed the check.
- At +2 °C it charges 2–9 % at Numan, Maradi and Nioro, 20 % at Bambey and 25 % at Richard Toll. 0008 gives 19 and 24 %; the difference is the rounding of site means.
- The break equals a season-mean Tmax of about 35.1 °C. That fits Najeeb et al. (2017), whose daytime onset is 30–36 °C, and Blanc et al. (2008), who found no heat damage in Mali up to a seasonal mean Tmax of 35.6 °C.

Tomato:
- 0.13 × (32.84 − 25.15) = 1.0.
- It charges 0 today at the Kenyan site-seasons (19.0–24.8 °C). The previous row charged 6–41 %, with 41 % at Kiboko, where the model's per-day yield is 0.93.
- It charges 33–62 % today at the West African site-seasons at 27.7–29.9 °C, and 80 % at Richard Toll. This reproduces the model's own per-day loss within about 10 points.
- These losses are large but plausible for tomato under chronic heat. Sato et al. (2000) found no fruit set at a chronic 32/26 °C in four of five cultivars, and the row charges nothing at their optimal regimes. The mean ratio of the two Ayenan et al. (2022) contrasts is 0.53 against 0.55 from the row.
- The losses carry F29.

The cowpea and potato rows are unchanged.

## Amendment, 25 Dec 2026: sunflower heat row entered (OILCROP, CROPGRO upper bound)

**Ruling.** Pete, 25 Dec 2026, typed to the orchestrator. The card "Use the OILCROP sunflower heat row, with CROPGRO as upper bound, labelled model only?" got **"Yes, OILCROP row"**. Before he answered he was told that no field data were found, the two models' values, that CROPGRO charges 33–45 % today at two Senegal sites, that the Rondanini et al. (2006) excerpt gives 4–6 % per °C, and that OILCROP fails the rebound check (cc4a-crop-models 0006 section 9).

**Source.** cc4a-crop-models decision 0006 sections 6.1, 7, 10 and 11, accepted at 69b1165 (main). Every figure below was taken from 0006 itself. New source `S-CC4A-M0006`; new evidence row **E-2028**.

**Method.** As cotton and tomato option A (amendment above): yield per day against a reference band where the pooled per-day curves are flat (20–24 °C season mean), times the season's own length, so the shorter season of a fixed cultivar is not counted. One-slope piecewise fit to the pooled median by 1 °C bins, 5–95 % bands from 1,000 bootstrap resamples of the 14 site-seasons.

**The row** (`data/loss_functions.csv`, replacing the `deferred_evidence` row of decision 0013):

| Field | Sunflower |
|---|---|
| form, window | `piecewise`; mean daily mean temperature, 110 days from sowing (`window_start_days` 0, `window_length_days` 110) |
| metric_base_c | 28.55 °C (28.1–28.95, note only) |
| param | central 0.08 per °C (OILCROP Sungold); low 0.07 (OILCROP's own lower band); high 0.128 (CROPGRO Hysun-33 bound, below) |
| 100 % loss at | central 41.05 °C (40.7–41.4); low 42.8 °C; high 36.37 °C |
| reference yield | yield per day at 20–24 °C × season length; irrigated, no N limit |
| valid range | 19.0–41.4 °C (coolest site-season today, 18.95 °C, to the upper band of the central 100 % point) |
| evidence | E-2028 |

"Model only, not field-checked"; basis own with evidence_type simulation; confidence low; Pending expert review.

**How the upper bound is encoded (0006 section 11.2).** The piecewise form holds one start temperature. The high curve keeps OILCROP's start (28.55 °C) and reaches 100 % where CROPGRO does: 1 / (36.37 − 28.55) = 0.128 per °C. It covers CROPGRO's 100 % point and stays within 8 points of CROPGRO from 33 °C up. It does not cover CROPGRO's earlier start at 26.85 °C: between 26.85 and 28.55 °C the high curve charges nothing where CROPGRO charges up to 18 points. 0.128 is not a statistical band; it lies above CROPGRO's own bootstrap slope band (0.10–0.115) because it compresses CROPGRO's range into a shorter one.

**Untiered (build).** Sunflower has a heat threshold (25 °C, Concern), so `untiered()` would otherwise give it tier rows from the general bands. It is added to `MODEL_ONLY_UNTIERED` in `build.py`, with cowpea and potato, under the rule of this decision's first amendment (Pete, 24 Dec 2026, "Yes, drop tiers"): crop-model rows carry no tiers until field-checked. 0006 section 11.5 also says "No tier bands". No `hazard_loss` rows change.

**Flags carried in the note.** F32 (the two models differ about two to one at the hot sites; 8–12.8 % per °C is above the Rondanini excerpt's 4–6 % per °C grain-fill rates, a different measure), F33 (CROPGRO Sungold unusable), F36 (Mardin sowing-date lead, no temperatures), F37 (0–2 % charged today at 27.7–28.7 °C where OILCROP's own per-day yield is 5–11 % down; the bound does not cover it), and OILCROP's failed rebound check (3 site-seasons rise again by 10–14 % between 34.7 and 37.3 °C; above about 35 °C the central row has the least model support).

**Reality check (stream B, 25 Dec 2026, recomputed from the row against 0006 sections 11.3–11.4).**
- 0.08 × (41.05 − 28.55) = 1.0; 0.128 × (36.37 − 28.55) = 1.0; 0.07 × (42.84 − 28.55) = 1.0.
- Today: 0 at the Kenyan and savanna site-seasons up to 28.7 °C; Bambey (29.97 °C) 11 % central, 18 % high; Richard Toll (31.12 °C) 21 % central, 33 % high. 0006 gives 11/18 and 20/33 %; the 1-point difference is rounding of the site mean.
- At +2 °C: Sotuba (27.70 °C) 9 %, Bambey 27 %, Richard Toll 37 %, as 0006.
- Against the other model rows: 8 % per °C is below cotton (12 %) and tomato (13 %), as expected for a crop grown into hot dry seasons; but it is above the only literature rate in hand (Rondanini, F32). Sunflower is a minor crop at the hot Sahel sites; most African sunflower is in Tanzania, Uganda and South Africa, at season means where the row charges nothing today. Plausible, untested.

## Not done

- No sunflower or taro rows. They wait for Pete's ruling after decision 0006 (cc4a-crop-models). Sunflower: entered 25 Dec 2026 (amendment above). Taro: no row; the other_roots heat row is reworded as "no evidence found, zero assumed" (decision 0029).
- No cold-side or drought rows.

## References (Crossref-checked 24 Dec 2026)

- Ayenan MAT, Danquah A, Hanson P, Asante IK, Danquah EY (2022) Tomato (Solanum lycopersicum L.) genotypes respond differently to long-term dry and humid heat stress. Horticulturae 8:118. doi:10.3390/horticulturae8020118 (read by the crop-model session, 0005)
- Blanc E, Quirion P, Strobl E (2008) The climatic determinants of cotton yields: evidence from a plot in West Africa. Agricultural and Forest Meteorology 148:1093-1100. doi:10.1016/j.agrformet.2008.02.005 (already in sources as S-BLANC2008)
- Jones JW, Hoogenboom G, Porter CH, Boote KJ, Batchelor WD, Hunt LA and others (2003) The DSSAT cropping system model. European Journal of Agronomy 18(3-4):235-265. doi:10.1016/S1161-0301(02)00107-7
- Kim YU, Seo BS, Choi DH, Ban HY, Lee BW (2017) Impact of high temperatures on the marketable tuber yield and related traits of potato. European Journal of Agronomy 89:46-52. doi:10.1016/j.eja.2017.06.005
- Najeeb U, Sarwar M, Atwell BJ, Bange MP, Tan DKY (2017) Endogenous ethylene concentration is not a major determinant of fruit abscission in heat-stressed cotton (Gossypium hirsutum L.). Frontiers in Plant Science 8:1615. doi:10.3389/fpls.2017.01615 (read by the crop-model session, 0005)
- Pettigrew WT (2008) The effect of higher temperatures on cotton lint yield production and fiber quality. Crop Science 48(1):278-285. doi:10.2135/cropsci2007.05.0261
- Rondanini D, Mantese A, Savin R, Hall AJ (2006) Responses of sunflower yield and grain quality to alternating day/night high temperature regimes during grain filling: effects of timing, duration and intensity of exposure to stress. Field Crops Research 96:48-62. doi:10.1016/j.fcr.2005.05.006 (excerpt only, read by the crop-model session; Crossref-checked 25 Dec 2026)
- Villalobos FJ, Hall AJ, Ritchie JT, Orgaz F (1996) OILCROP-SUN: a development, growth, and yield model of the sunflower crop. Agronomy Journal 88:403-415. doi:10.2134/agronj1996.00021962008800030008x (Crossref-checked 25 Dec 2026)
- Sato S, Peet MM, Thomas JF (2000) Physiological factors limit fruit set of tomato (Lycopersicon esculentum Mill.) under chronic, mild heat stress. Plant, Cell and Environment 23:719-726. doi:10.1046/j.1365-3040.2000.00589.x (abstract, as read by the crop-model session)
- Silva WO da, Nascimento TL do, Pereira Neto W, Silva JL da, Santos CB dos, Luz TA and others (2026) Genetic diversity and morpho-agronomic characterization of Vigna unguiculata (L.) Walp genotypes under heat stress. Agronomy 16(3):312. doi:10.3390/agronomy16030312 (read by the crop-model session's reading agent, HTML)
