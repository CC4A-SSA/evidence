# 0031 Pigeon pea heat window: flowering to maturity (0.7–1.0 of the cycle), from flowering and pod-filling literature

**Status:** Accepted, 26 Dec 2026, by Pete's ruling below. Pending expert review. Stream B wrote this for the orchestrator's dispatch of 26 Dec 2026. The number 0027 is taken on a local branch that is not merged; 0030 is bambara groundnut (same day).

**Standing rules applied:**
- Methods and decisions are documented in full (Pete, 23 Dec 2026).
- Values are reality-checked before they enter a table (Pete, 23 Dec 2026).
- Rules for maps of Africa are place-free (Pete, 24 Dec 2026: rules tuned to one place are not acceptable).

## Ruling

Pete, 26 Dec 2026, typed to the orchestrator and relayed to stream B. The question "Set the pigeon pea heat window from flowering and podding literature, replacing the sorghum one?" got **"Yes, from literature"**. The scope is the window only: the rate and the base stay the sorghum proxy.

## The problem

The `pigeon_pea,heat` row in `data/loss_functions.csv` (form `exp_dd`, base 32.5 °C, k 0.025, `basis` proxy from sorghum, E-2010) summed sine degree days over 0.5–0.9 of the crop cycle. That window was set for sorghum on a 120-day cycle and carried to pigeon pea (decision 0013 amendments of 9 and 15 Dec 2026). With calendar v15 (cc4a-hazards decision 0043: 240 days from sowing everywhere, season 2 in two-season cells) the same fractions became days 120–216, February to May after an October sowing in Kenya. The share of severe-heat seasons rose from 7 % to 26 %. Decision 0013 (amendment of 24 Dec 2026) flagged this.

## Evidence on when pigeon pea flowers and fills pods

Searched 26 Dec 2026 by a stream B literature sub-agent; the two sources that set the window were then re-read by stream B: Gwata and Shimelis from the chapter HTML, Simion et al. from the Crossref abstract record. No PDFs were opened. All DOIs below were checked against Crossref on 26 Dec 2026 for title, authors, year and journal.

| Source (read) | Place | Type | Flowering (DAS) | Maturity (DAS) | Flowering ÷ maturity |
|---|---|---|---|---|---|
| Gwata & Shimelis 2013, Table 1 (full text, HTML) — E-2029 | Chitedze, Malawi, 14° S | MtawaJuni, local landrace | 119 (50 %) | 172 | **0.69** |
| same | same | Royes, commercial check | 83 | 173 | 0.48 |
| same | same | 8 new lines, mean (range) | 97 (84–112) | 161 (153–167) | 0.60 (0.55–0.67) |
| Simion et al. 2022 (abstract) — E-2030 | 6 lowland sites, Ethiopia | Humbo local, long-duration landrace | 164 (75 %) | 221 (90 %) | **0.74** |
| same | same | Ashenafi (ICEAP 00554), medium | 115 (75 %) | 171 (90 %) | 0.67 |
| Togun & Tayo 1990 (abstract) — E-2031 | Ibadan, Nigeria | Cita-1, Cita-2 | pods mature 35–42 d after pollination; 99 % of mature pods from flowers opening within 24 d of first flower | – | – |
| Omanga et al. 1996 (abstract) | Kenya, 7 sites, 0–4° S, 50–2000 m | 12 medium and late genotypes | 70 to more than 300, by site and sowing date | – | – |
| Ellis et al. 1998 (abstract) | Katumani, Kenya, pots | KAT 777, late, daylength-sensitive | 106–160 after emergence at 19 °C | – | – |
| Silim et al. 2007 (abstract) | Kenya, 4 altitudes | 6 genotypes, extra-short to long | no days given; long types ICEAP 00040 and T-7 most sensitive to photoperiod | – | – |
| Mligo & Craufurd 2005 (search snippet of the abstract only; page refused) | Tanzania, 6 sites | 10 cultivars | 55–320 | – | – (not used) |

Classes: Gwata and Shimelis (2013, section 2) put medium-duration types at about 150 days and long-duration types, most landraces of southern Africa, at "up to 240 days". Smith et al. (2016, abstract) report that long-duration pigeon pea in Malawi fills grain into the dry season. Model papers (Carberry et al. 2001; Robertson et al. 2001) were found but not used for the window.

**What the evidence does not give:** no source read pairs flowering with a maturity above 230 days in East or southern Africa; no African pod-filling duration for a long type; nothing in days for Uganda, Mozambique or Zambia. Høgh-Jensen et al. (Malawi), Silim and Omanga 2001 (short duration) and Gwata and Siambi 2009 could not be read (PDF only or pages refused).

## Decision

The `pigeon_pea,heat` window is **0.7 to 1.0 of the crop cycle** (`window_start_frac` 0.7, `window_end_frac` 1), from flowering to maturity. It is a fraction of each cell's own cycle, with no calendar dates and nothing tuned to one country.

- **Start 0.7 (bounds 0.6 to 0.74).** The two long-duration landraces flower at 0.69 (MtawaJuni, 50 % flowering) and 0.74 (Humbo local, 75 % flowering) of their cycles. Their mean is 0.715; 0.7 was used because 75 % flowering comes after flowering starts, so the lower of the two long-type values sits nearer the start of flowering. The low bound 0.6 is the improved-line mean in Malawi (medium types, 0.60); the high bound is Humbo local's 0.74.
- **End 1.0 (bound 0.9).** Pods reach physiological maturity 35–42 days after pollination, and flowers keep opening for about 24 days (Togun and Tayo 1990). From flowering at 0.7 of a 240-day cycle (day 168), the last pods mature about day 168 + 24 + 42 = 234, so pod filling runs to maturity. The sorghum window ended at 0.9; for pigeon pea that would cut off the last pods. The bound 0.9 is kept as a sensitivity.
- **Whole dekads.** As before, the script rounds outwards (start floor, end ceil). On the 240-day calendar cycle the window is dekads 16–23 after sowing: days 160–240, 80 days (was dekads 12–21, days 120–220, 100 days).
- **Unchanged:** rate k 0.025 (low 0.025, high 0.0425), base 32.5 °C, form `exp_dd`, `basis` proxy, `proxy_commodity` sorghum, confidence low, Pending expert review. Evidence ids now E-2010 (rate) and E-2029, E-2030, E-2031 (window). Tiers are counted in the same window (tier window "cycle"), at pigeon pea's own thresholds 26 / 33 / 40 °C.

## Recomputed bands (onset v4 stores, 26 Dec 2026)

Script `analysis/loss_defined_tiers/season_dd_bands.py` with `window=0.7,1.0 season=crop`, tier window `cycle`, as in the onset v4 recheck (decision 0013 amendment of 25 Dec 2026). The old window was rerun first and reproduced the table (severe 1.6 / 3.6 / 8.3).

| Store | Calendar | Dekad cube | Result |
|---|---|---|---|
| Kenya | a7462efe177a07eb | b1a8c8663cc28490 | 6,269 cells, 161.6 kha (season 2: 132.5 kha; season 1: 29.1 kha), 1981–2025 |
| Sahel | bb4c82de1e9f3d7a | 867ec06078cb50f8 | no pigeon pea area in MapSPAM 2020; the script finds no cells, so no Sahel band |

| Kenya pigeon pea | 0.5–0.9 (old) | 0.7–1.0 (new) |
|---|---|---|
| Window after sowing | dekads 12–21, 100 d | dekads 16–23, 80 d |
| Window opens (area share) | Feb 72 %, Mar 19 %, Apr 8 % | Mar 5 %, Apr 81 %, May 13 % |
| Window closes (last dekad) | May 72 %, Jun 19 %, Jul 8 % | Jun 84 %, Jul 13 %, Aug 1 % |
| Shares none / moderate / severe / extreme | 7.8 / 66.3 / 25.9 % / none | 19.6 / 74.4 / **6.0** % / none |
| Moderate band (p25 / median / p75 DD) | 0 / 0 / 0 | 0 / 0 / 0 |
| Severe band | 1.6 / 3.6 / 8.3 | **1.1 / 2.0 / 3.9** |
| Extreme band | placeholder 24.4 / 29.3 / 36.8 (sorghum) | unchanged placeholder; still no extreme season-year |
| Severe tier loss (central; low–high) | 9 % (4–30 %) | 5 % (3–15 %) |
| Mean loss over all crop-area-years, k 0.025 (high 0.0425) | 3.6 % (5.5 %) | 0.5 % (0.8 %) |

**Sensitivity to the bounds (recorded, not used to choose the window):**

| Window | Severe share | Severe band | Mean loss |
|---|---|---|---|
| 0.6–1.0 (low start) | 17.6 % | 1.4 / 2.8 / 6.0 | 2.0 % |
| 0.7–1.0 (chosen) | 6.0 % | 1.1 / 2.0 / 3.9 | 0.5 % |
| 0.74–1.0 (high start) | 3.6 % | 1.1 / 1.8 / 3.6 | 0.3 % |
| 0.7–0.9 (end bound; whole dekads 16–21) | 6.0 % | 1.2 / 2.0 / 3.8 | 0.5 % |

The start drives the result: each step later moves the window further into the cool June months in Kenya. The end bound changes almost nothing, because the last dekads of a 240-day Kenya crop fall in June and July.

## Reality check (stream B, 26 Dec 2026)

- **Flowering day:** 0.7 × 240 = day 168, in whole dekads day 160. Field values for long types: 164 days to 75 % flowering (Humbo local); 119 days for MtawaJuni, whose cycle is only 172 days; 85 to more than 300 days for late types in Kenya. Day 160–168 for a 240-day type is inside the field range.
- **Window length:** 72 days (0.3 × 240); 80 in whole dekads. It covers the flowering span (about 24 days) plus pod filling (35–42 days), about 66 days. Plausible.
- **Loss:** severe tier 5 % (3–15 %), below the other crops' severe heat tiers (14 to 39 % central); mean 0.5 % in Kenya. Plausible for a crop whose flowering in Kenya now falls in April–June, after the hottest months. **Flag, not changed:** in Kenya this rests on the calendar's season-2 sowing (October) and 240 days. No source read gives a Kenya flowering month for long-duration pigeon pea, so April–June is computed, not observed.

## What it does not cover

- **Day length.** Flowering of long types responds to day length (ICEAP 00040 and T-7 were the most photoperiod-sensitive of six genotypes; Silim et al. 2007). More than about 10° from the equator the crop responds to both day length and temperature (Gwata and Shimelis 2013, section 3.1). Near the equator temperature dominates, and days to flowering in Kenya ranged from 70 to more than 300 (Omanga et al. 1996). In southern Africa, flowering may be tied to the shortening days after March, so a fixed fraction of the cycle may miss the real flowering date when sowing dates differ. Not modelled; Pending expert review.
- **Duration classes.** The calendar gives one 240-day class everywhere (cc4a-hazards 0043). Medium types flower earlier in their cycle (0.60–0.67); a medium class would need its own window.
- **The rate.** The loss per degree day is still sorghum's by proxy (k 0.025, base 32.5 °C), while the tiers count from pigeon pea's 26 °C threshold. Not reopened.
- **The Sahel.** No pigeon pea area in MapSPAM, so no Sahel band. Elsewhere in Africa the window is applied to each cell's own sowing and cycle.

## References (DOIs checked against Crossref, 26 Dec 2026)

- Carberry PS, Ranganathan R, Reddy LJ, Chauhan YS, Robertson MJ (2001) Predicting growth and development of pigeonpea: flowering response to photoperiod. Field Crops Research 69: 151–162. doi:10.1016/S0378-4290(00)00138-6 (abstract; not used for the window)
- Ellis RH, Summerfield RJ, Omanga PA, Qi A, Roberts EH (1998) Flowering in pigeonpea in Kenya: sensitivity to photoperiod and temperature during pre-flowering development. Experimental Agriculture 34: 249–258. doi:10.1017/S0014479798003019 (abstract)
- Gwata ET, Shimelis H (2013) Evaluation of pigeonpea germplasm for important agronomic traits in southern Africa. In: Crop Production, IntechOpen. doi:10.5772/56094 (full text, HTML: Table 1, sections 2 and 3.1; the Crossref author field is garbled, authors taken from the chapter page) — E-2029
- Mligo JK, Craufurd PQ (2005) Adaptation and yield of pigeonpea in different environments in Tanzania. Field Crops Research 94: 43–53. doi:10.1016/j.fcr.2004.11.009 (not read; snippet only, not used)
- Omanga PA, Summerfield RJ, Qi A (1996) Flowering in pigeonpea (*Cajanus cajan*) in Kenya: responses of medium- and late-maturing genotypes to location and date of sowing. Experimental Agriculture 32: 111–128. doi:10.1017/S001447970002603X (abstract)
- Robertson MJ, Carberry PS, Chauhan YS, Ranganathan R, O'Leary GJ (2001) Predicting growth and development of pigeonpea: a simulation model. Field Crops Research 71: 195–210. doi:10.1016/S0378-4290(01)00160-5 (abstract; not used)
- Silim SN, Gwata ET, Coe R, Omanga PA (2007) Response of pigeonpea genotypes of different maturity duration to temperature and photoperiod in Kenya. African Crop Science Journal 15: 73–81. doi:10.4314/acsj.v15i2.54420 (abstract)
- Simion T, Ersulo D, Fikre A (2022) Performance evaluation of pigeon pea (*Cajanus cajan* L. Millsp.) variety for registration in the lowland areas of Ethiopia. Advances in Agriculture 2022: 1–7. doi:10.1155/2022/7013602 (abstract, Crossref record) — E-2030
- Smith A, Snapp S, Dimes J, Gwenambira C, Chikowo R (2016) Doubled-up legume rotations improve soil fertility and maintain productivity under variable conditions in maize-based cropping systems in Malawi. Agricultural Systems 145: 139–149. doi:10.1016/j.agsy.2016.03.008 (abstract)
- Togun AO, Tayo TO (1990) Flowering and pod and seed development in pigeon pea (*Cajanus cajan*). The Journal of Agricultural Science 115: 327–335. doi:10.1017/S0021859600075742 (abstract) — E-2031
- cc4a-hazards decision 0043 (pigeon pea 240 days, season 2) and the onset v4 stores of decision 0044, read only.
