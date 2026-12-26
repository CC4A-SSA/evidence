# 0029 Taro and cocoyam heat: zero loss assumed because no evidence was found, not by proxy from cassava

**Status:** Accepted, 25 Dec 2026, by Pete's ruling below. Pending expert review. Stream B wrote this for the orchestrator's dispatch of 25 Dec 2026. The number 0027 is taken on a local branch that is not merged, so the next free number on main is 0029.

**Standing rules applied:**
- Methods and decisions are documented in full (Pete, 23 Dec 2026: "we need to well document the emthdos and decisions extremely well").
- Values are sniff-tested before entry (Pete, 23 Dec 2026: "also you need to reality check values to make they make sense in future").

## Ruling

Pete, 25 Dec 2026, typed to the orchestrator and relayed to stream B. The card "Keep taro at zero heat loss, worded "no evidence found" instead of "proxy from cassava"?" got **"Yes, no-evidence zero"**.

Before he answered, the orchestrator told him:
- Taro has no row of its own. It sits in the `other_roots` row (taro, cocoyam; MapSPAM "other roots and tubers").
- The Concern Worldwide (2017) optimum for taro is 21–27 °C, against 22–33 °C for cassava. The EcoCrop optimum maximum is 28 °C, against 29 °C.
- A full literature search found no taro heat trial (440 taro records; 847 for sunflower).
- The DSSAT AROIDS shape (loss from about 26 °C, 7.5 % per °C) fails the yield check by 4–13 times. It stays in cc4a-crop-models decision 0006 as a sensitivity check only.

The record of what was weighed (options T1 to T5) is cc4a-crop-models decision 0006, section 9 (accepted at 69b1165). The ruling is closest to T5, but taro is not left out of the tables: it stays in `other_roots` at zero.

## The problem

Until today the `other_roots` heat row (`form` none) said "Deliberate zero by proxy from cassava (warm-adapted tuber, EcoCrop optimum similar)", with `basis` proxy, `proxy_commodity` cassava and evidence E-0516 (Blanc 2012, the cassava coefficient in the SSA panel, not significant).

That wording claimed more than the evidence holds:
- **Cassava's zero rests on cassava evidence** (Blanc 2012 SSA panel not significant; a positive coefficient in Schlenker and Lobell 2010; crop models put the optimum high). None of it is about taro.
- **Taro's optimum is cooler than cassava's.** The figures were checked in `data/crop_thresholds_inputs.csv` on 25 Dec 2026: Concern 21–27 °C for taro, 22–33 °C for cassava; EcoCrop optimum maximum 28 °C (taro, *Colocasia esculenta*) and 29 °C (cassava). The upper Concern bound differs by 6 °C. So a zero carried over from cassava would hide a heat response taro may have.

## Decision

1. **Wording.** The row now says plainly "No evidence found, zero assumed". The zero is an assumption, not a finding of no effect and not a proxy.
2. **Fields.** `form` stays `none` (no loss). `basis` is a new level, **`no_evidence`**. `proxy_commodity` and `evidence_ids` are now empty: no evidence row supports the zero, and the cassava row E-0516 no longer appears against taro.
3. **Vocabulary** (`data/definitions.csv`):
   - New `loss_basis` level `no_evidence`: "No evidence found for this crop and no proxy used: zero loss is assumed and stated as an assumption, not a finding of no effect."
   - `loss_form` `none` was defined as "evidence of no effect". It now reads: evidence of no effect (basis own or proxy), or, with basis `no_evidence`, no evidence found and zero assumed.
   - The dictionary's `basis` description names the new level.
   - Why a new level: `own` would say the parameters come from taro evidence, `proxy` would keep the cassava claim, and `deferred` means "no parameters yet" for rows waiting on evidence (form `deferred_evidence`). Pete chose a stated zero, not a deferral.
4. **Tiers.** The `other_roots` heat tier rows in `tables/hazard_loss.csv` stay at 0 % loss on the general bands (band set 0001). Their evidence ids lose E-0516 and keep the band evidence (E-0006, E-0007, E-0122 to E-0124). No value changes.
5. **The yam row is not covered by this ruling** and is left as it is (still "by proxy from cassava"). Pete kept that proxy on 26 Dec 2026; see the amendment below.

## Why not the other routes

- **Literature (T1).** OpenAlex returned 440 taro records. All were screened: 63 included, 2 read under the licence gate, neither with a taro loss per °C (Leach 2024 has no temperature contrast; Wamba et al. 2025 is farmer testimony pooled across crops). No cocoyam (*Xanthosoma*) paper reached extraction. The best unread lead is a controlled soil-temperature study (Sugimoto et al. 2001). Source: cc4a-crop-models 0006 section 8.2.
- **DSSAT AROIDS shape (T2).** Three cultivars give irrigated yields 4–13 times the trial yields at Embu, Kenya (13.4–20.8 t/ha fresh; Wambui et al. 2023) and at Nyankpala, Ghana (11.7–13.0 t/ha; Boampong et al. 2020), and a fixed-day harvest reports no corms where the crop has not matured (0006 section 6.2, flags F34 and F35). Its relative shape is the same across cultivars (yield per day flat at 20–24 °C, falling above about 26 °C; 7.5 % per °C), but nothing in the field tests it. It stays in 0006 as a sensitivity check only.
- **Proxy from another root crop (T3).** Cassava, yam and potato differ widely in heat response; the cassava proxy is the wording this decision removes.
- **APSIM taro (T4).** A taro model exists in APSIM (MODSIM2025 paper) and a taro simulation study exists for Vanuatu (Park et al. 2026). Neither has been read; setting up a second model framework was not chosen for now.

## Reality check (stream B, 25 Dec 2026)

- The tier losses stay at 0 %, as before; only the wording, basis and evidence change. `build.py --check` passes.
- **What the zero may miss.** Taro is grown hot and wet in West Africa today (Nyankpala, season mean 28 °C), where the AROIDS shape would charge about 15 % (0006 section 7) and 27–39 % at the hot sites at +3 °C (0006 section 6.2). Those numbers are not credible as levels, but they say the zero may understate losses at the warmest sites and under warming. The row note says so.

## Not decided

- A taro or cocoyam heat rate from a field trial, the APSIM taro model, or the soil-temperature lead (each needs a person to fetch or Pete's word to run).
- ~~Whether yam keeps its cassava proxy (not part of this ruling).~~ Decided 26 Dec 2026: it keeps it (amendment below).


## Amendment, 26 Dec 2026: yam keeps the cassava proxy (Pete)

**Question put to Pete** (relayed by the orchestrator): "Keep the yam heat row as a labelled proxy from cassava?"

**Pete's words, 26 Dec 2026:** "Yes, keep proxy".

**Why yam differs from taro.** There is no yam-specific heat evidence either way, as for taro. The difference is the temperature range. Concern Worldwide (2017) optimum growing temperatures, as entered in `data/crop_thresholds_inputs.csv` (columns `ccw_temp_opt_low_c`, `ccw_temp_opt_high_c`):

| Crop | Concern optimum (°C) | Concern pages |
|---|---|---|
| Cassava | 22–33 | 47–50 |
| Yam | 20–33 | 57–59 |
| Taro | 21–27 | 60–61 |

Yam's range matches cassava's at the warm end (33 °C both), so a proxy from cassava is a defensible label. Taro's optimum ends at 27 °C, 6 °C cooler, which is why taro was not given the cassava proxy and became "No evidence found, zero assumed" (this decision, points 1–4).

**What stays.** The yam heat row in `data/loss_functions.csv` keeps `form` none, `basis` proxy, `proxy_commodity` cassava, evidence E-0516, confidence low, status Pending expert review. No value changes. Its note now points to this amendment.

**What it does not cover.** A matching optimum range is not evidence that yam yield does not fall with heat; cassava's zero is itself a deliberate zero. A yam heat rate from field trials or a crop model remains open.

## References (Crossref-checked 25 Dec 2026: title, authors, journal, year; initials only where 0006 gives them)

- Boampong R, Boateng, Adu Amoah, Adu Gyamfi, Aboagye, Ansah (2020) Growth and yield of taro (*Colocasia esculenta* (L) Schott.) as affected by planting distance. International Journal of Agronomy 2020:8863099. doi:10.1155/2020/8863099 (read by the crop-model session)
- Concern Worldwide (2017) crop requirement tables, as used across this repository (`data/crop_thresholds_inputs.csv`; taro pp. 60–61, cassava pp. 47–50). No DOI.
- FAO EcoCrop, as used across this repository (`data/crop_thresholds_inputs.csv`). No DOI.
- Development and evaluation of a Taro Model within the APSIM plant modelling framework (2026). MODSIM2025, 26th International Congress on Modelling and Simulation. doi:10.36334/modsim2025.b02.beletse (the Crossref record has no authors; not read)
- Park S, Lee S, Chun JA, et al. (2026) Integrating crop simulation and climate service delivery for food security in Pacific Island Countries: a taro case study in Vanuatu. Climate Services 44:100708. doi:10.1016/j.cliser.2026.100708 (not read)
- Sugimoto, Koesmaryono, Sato (2001) Effects of controlled soil temperature on dry matter production and tuber growth of eddoe plants (*Colocasia esculenta* (L.) Schott). Environment Control in Biology 39:313–319. doi:10.2525/ecb1963.39.313 (not read)
- Wambui Njuguna S, Karuma, Gicheru, Onwonga (2023) Effects of watering regimes and planting density on taro (*Colocasia esculenta*) growth, yield, and yield components in Embu, Kenya. International Journal of Agronomy 2023:6843217. doi:10.1155/2023/6843217 (read by the crop-model session)
- CC4A crop-model session, decision record 0006 (24–25 Dec 2026), sunflower and taro heat: model or literature. Repository cc4a-crop-models, accepted at 69b1165 (main). Project record, not peer reviewed; source `S-CC4A-M0006`.
