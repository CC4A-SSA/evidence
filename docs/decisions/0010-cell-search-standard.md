# 0010 Minimum search before a cell may say "no evidence"

**Status:** Draft, 3 Dec 2026. Pending expert review. Drafted by stream A2 at the orchestrator's request, relaying Pete's rule: a cell may say "no evidence" only if we can prove we did a decent search. It adds `data/search_log.csv` and its schema (`data/dictionary.csv`, table `search_log`; `data/definitions.csv`, variables `search_source` and `search_outcome`). It changes no value in any table. `build.py` is not changed; the orchestrator adds the check (point 10).

## Context

A **cell** is practice × commodity group × hazard: the 63 practice × group pairs with `applies = yes` in `applicability`, times drought and heat, gives 126 cells. Compound heat and drought is stream B's class (decision 0009). It is not a separate cell: a search for compound seasons is logged under both hazards.

Today a cell with no `hazard_mitigation` row cannot be told apart from a cell nobody searched:

- **Stream A2's phase-1 searches (25 Nov)** were web searches in five strands. The README records the strands but not the exact strings or hit counts, so they cannot be rerun (`Adaptation synthesis evidence/README.md`, Search log).
- **The Mistral pipeline (pilot 4)** logs exact OpenAlex strings, hits per line, records screened and seed recall for each target (`runs/<T>/discover_log.json`, `screen_counts.json`). It has run for 6 cells of practice evidence (A2, A2b, A2c, A2d), counting 12 when split by commodity group.
- **Namita's systematic review** defines a search log, test strings against a known-includes set, and a stop rule with citation closure (`CC4A_Systematic_review`, `docs/synthesis/03-search-strategy.md`, §0). Its database searches have not been run yet. Its extraction tables hold a 5-paper full-text pilot taken from the WB 2022 NbS extraction.

**What the standards ask:**

- **CEE** (Pullin et al. 2022), with its search guidance (Livoreil et al. 2017):
  - search several bibliographic sources plus grey literature and organisational repositories;
  - build and test the strings against a list of known relevant papers;
  - record every search so it can be repeated.
- **PRISMA-S** (Rethlefsen et al. 2021) asks the report to give:
  - each database and other source by name;
  - the full strings and limits for each;
  - the date of each search;
  - records found per source, and how duplicates were removed.

  ROSES (Haddaway et al. 2018) is CEE's reporting form for the same items.
- **Seed recall:** checking strings against a test set of known papers is the usual objective check (Hausner et al. 2012).
- **When to stop:** there is no single point at which a search is complete. A stop needs a stated, justified rule (Booth 2010).

## Decision (proposed)

### 1. One row per search per cell

`data/search_log.csv` has one row per search run against one source for one cell.

- A search that covers several cells has one row per cell under the same `search_id`. The key is `search_id`, `practice_id`, `commodity` and `hazard`.
- `commodity` is the group, or `general` when the query had no commodity terms. A `general` row covers every group the practice applies to.

The columns are defined in `data/dictionary.csv`.

### 2. Required sources

A cell can be "no evidence" only when each of these has a row for it:

| Source (`source`) | Why |
|---|---|
| OpenAlex through the Mistral pipeline (`openalex_mistral`) | The main bibliographic database. Its strings, counts and screens are logged by the runner. |
| CGSpace (`cgspace`) | CGIAR reports, theses and grey literature not indexed elsewhere. |
| AGRIS (`agris`) | FAO's database, which covers national and regional agricultural journals. |
| CGIAR, CIMMYT, IITA and ICRISAT Dataverses (`dataverse_cgiar`, `dataverse_cimmyt`, `dataverse_iita`, `dataverse_icrisat`) | Trial datasets with seasons, which can give stress-season contrasts that no paper reports. |
| GARDIAN (`gardian`) | CGIAR-wide search of datasets and publications. |
| ERA (`era`) | ERA codes treatment and control means with season information for SSA practices. Query by the practice's ERA codes. |
| Namita's systematic review (`cc4a_systematic_review`) | Read-only. Its source, study and effect tables, so the two efforts are not duplicated. |
| Citation chase (`citation_chase`) | See point 7. |

**Further rules:**

- A source with nothing relevant still gets a row, with `n_found = 0`. That row is the proof.
- If a source cannot be reached (bot wall, login, guestbook), log a row that says so in `notes`. The cell then stays below standard.
- No form, guestbook or data request is filled in without Pete's go.

### 3. Query terms

- **Blocks.** Each query combines a practice block, a hazard block and an outcome block. Add a commodity block when the cell is not `general`.
  - Practice terms come from the practice definition and, where it exists, Namita's keyword list (`catalogues/keyword_list.R`, read-only).
  - Hazard terms:
    - drought: drought, "dry spell", "water stress", "water deficit", "rainfall deficit", "below-average rainfall", "rainout shelter", El Niño;
    - heat: "heat stress", "high temperature", "hot season", "heat wave", THI, "temperature-humidity index".
  - Outcome terms:
    - crops: yield, "grain yield";
    - livestock: "milk yield", "weight gain", "daily gain", liveweight, "feed intake";
    - forage: "forage yield", "dry matter yield".
- **Simple search boxes.** CGSpace, AGRIS, the Dataverses and GARDIAN take the shortest workable form: practice term plus hazard term, plus commodity where needed. The string is logged exactly as typed, with its filters.
- **No geography in the string.** SSA is preferred at screening, not in the query. A within-site stress contrast from elsewhere can still inform `m`.
- **No wildcards in OpenAlex.** It does not accept truncation (`transplant*` gave HTTP 400 on 26 Nov), so spell out word forms.

### 4. Seed recall check

- **Before the search:** list 2 to 5 known relevant papers (seeds) per cell or per target, each checked on Crossref.
- **Recording:** `seed_recall` is k/n, the seeds the strings retrieved before any seed was added by hand.
- **Target:** at least 90 % for the OpenAlex strings, as in Namita's protocol (03, §0).
- **Below target:** find the words the missed seeds use, add them, rerun, and log both runs.
- **No seed known:** record `none`. Check the strings instead against a seed from a neighbouring cell (same practice and other hazard, or same hazard and related practice), and say so in `notes`.

### 5. Counts

| Column | Counts |
|---|---|
| `n_found` | Records returned after removing duplicates within the search |
| `n_screened` | Records screened on title and abstract. When it is below `n_found`, `notes` gives the cap and the ranking used. |
| `n_included` | Papers or datasets with at least one accepted evidence-register row for this cell |

Title/abstract includes, papers extracted and why they failed go in `notes`, with ISSUES references.

### 6. Outcome

`outcome` takes one of three values:

- **`evidence`:** at least one accepted register row from a field setting, with a within-site stress contrast, for this cell.
- **`partial`:** one of two cases, and `notes` says which:
  - rows exist only as proxies (artificial setting, normal dry season, pooled without a stress split, mechanism, or another commodity group);
  - the search was cut short.
- **`searched_no_evidence`:** the search finished and found nothing usable.

**A cell is "no evidence" only when all of these hold:**

- every source in point 2 has a row covering it (its group or `general`);
- its OpenAlex row states `seed_recall`;
- the stop rule (point 7) is met;
- none of its rows says `evidence` or `partial`.

Otherwise its status is "not yet searched to standard". It must not be written as "no evidence".

### 7. When to stop

Stop when all of these hold (an optimal rule, not an exhaustive one: Booth 2010):

1. every source in point 2 has been searched;
2. seed recall is at least 90 %, or no seed is known and that is stated;
3. one round of citation chasing has found nothing new for the cell: backward and forward citations of the included papers and seeds, through OpenAlex;
4. the last two sources searched added no new include.

**Budget or time cap:** if a cap set by the orchestrator is reached first, the outcome is `partial` with "stopped at cap", never `searched_no_evidence`.

### 8. After the stop: fallbacks, in order

These apply only for a cell with no field evidence:

1. **Artificial-setting proxy** (Pete, 26 Nov): pot, greenhouse, pen or feedlot shade studies. Rows say "proxy, not used where field data exist".
2. **Mechanism-only evidence** (Pete, 25 Nov), for example soil water, canopy temperature or THI under shade. It needs its own search, logged under the same cell with "mechanism" at the start of `notes`. Rows are registered as mechanism.
3. **Expert elicitation:** the cell goes to the elicitation list (method proposal D6, step 4), with its `search_log` rows and register rows as the dossier. A value from elicitation is registered as `expert_judgement`.

### 9. Routes that cannot be rerun

Web search, AI chat assistants and Google Scholar are logged as `web_search`. They are supplementary only (CEE; Namita's protocol 03, §0) and never count towards point 2. Rural Scan (`rural_scan`) is a secondary source read at a pinned commit. It counts as a pointer to primary papers, not as a search of them.

### 10. Build check (orchestrator)

The orchestrator adds a check to `build.py` so that every applicable cell with no `hazard_mitigation` row has at least one `search_log` row. The check reports each cell's status from point 6. Suggested allowed values:

- `source`: `search_source` in `definitions.csv`;
- `outcome`: `search_outcome`.

## State on 3 Dec 2026

`data/search_log.csv` has 45 rows:

- **Phase-1 web strands:** 24 rows, one per practice × hazard, all `general`.
- **Rural Scan:** 9 rows.
- **Mistral runs:** A2 (1 row), A2b (2), A2c (2) and A2d (6).
- **Namita's pilot:** 1 row.

**Cells, out of 126:**

| Status | Cells |
|---|---|
| No row at all | 0. The phase-1 rows are `general`, so they touch every cell. |
| Only phase-1 web search or Rural Scan, which cannot be rerun | 114 |
| At least one database row (OpenAlex or Namita's review) | 12 |
| Meeting the standard in point 6 | 0. No cell has rows yet for CGSpace, AGRIS, the Dataverses, GARDIAN, ERA or citation chasing. |

**The 12 cells with a database row:**

- C1.1 rice × heat;
- C1.2 rice × drought and heat;
- C2.2 legume × drought (Namita's pilot only);
- G1.1 cattle and sheep_goats × drought and heat;
- G1.2 cattle and sheep_goats × heat;
- G2.1 cattle and sheep_goats × heat.

**A2d failed its seed check.** Its strings retrieved 0 of its 3 seeds; all three entered the screen only because they were added by hand. So G1.1 × drought needs new strings before it can count as searched.

### Gap list: cells with no database search yet (114)

| Practice | Drought | Heat |
|---|---|---|
| C1.1 AWD | rice | (has a row) |
| C2.1 cover crops | all 9 groups | all 9 groups |
| C2.2 reduced tillage + residue | 8 groups (all but legume) | all 9 groups |
| C2.3 biochar | all 9 groups | all 9 groups |
| C3.1 parklands | all 9 groups | all 9 groups |
| C3.2 alley cropping | all 9 groups | all 9 groups |
| C3.3 shaded perennials | perennial tree crops | perennial tree crops |
| C4.1 ERW | all 9 groups | all 9 groups |
| G1.2 planned grazing | cattle, sheep_goats | (has rows) |
| G2.1 silvopasture | cattle, sheep_goats | (has rows) |

"All 9 groups" means cereal, legume, root_tuber, oilseed, sugar_crop, fibre, vegetable, fruit and other_crop.

Several of these cells already have register rows from A1's trials and the phase-1 reads, for example C2.2 × cereal × drought with 35 rows. They will not show as empty, but they still have no rerunnable search behind them.

### Gap pass, repositories (3 Dec 2026, later the same day)

A2 searched five repositories for all 24 practice × hazard pairs, using `commodity=general`, anonymous and read-only access, and the simple-search-box form from point 3. The pass added 168 `search_log` rows (`SL-GP-*`), so the log now has 213. Hits and screening are in `Adaptation synthesis evidence/gap_pass_2026-12-03/` (OneDrive, not git).

| Source | How | Result |
|---|---|---|
| CGSpace | DSpace REST API | 59 to 3,618 records per pair. The top 30 by relevance were screened (cap). |
| CGIAR Dataverse (Harvard, subtree CGIAR) | Search API | 20 datasets across 6 pairs, all screened. |
| CIMMYT Dataverse | Public search page (the API asks for a key) | 6 datasets across 4 pairs, all screened. |
| ICRISAT Dataverse | Public search page (the API asks for a key) | 0 for every pair. |
| IITA data portal | CKAN API, one sub-query per term pair (CKAN drops bracketed OR groups) | 1 dataset for C2.2 × drought, excluded as an adoption survey. |
| GARDIAN | Public page in a browser | GARDIAN ignores AND/OR and ranks by relevance, so its totals are not match counts. Top 18 titles screened per pair. |
| AGRIS | Not reachable | Cloudflare challenge (HTTP 403) on 3 Dec. Not bypassed. Rows logged with outcome `partial`. |

The screen covered titles and abstracts, with titles only for GARDIAN and the dataset pages. It was done by a Claude subagent against the A2 criteria and checked by A2. Pending expert review.

**What the screen found:**

- 25 keep or proxy records, plus about 45 maybe.
- No full text has been read yet, so `n_included` is 0 and the rows with keepers are `partial`.
- **Keepers worth reading first:**
  - Tuong 2002, establishment × drought in lowland rice, C1.2: A2c's seed, missed by A2c's OpenAlex run.
  - Dataset DVN/G4QLNP, drought resistance of maize in Gliricidia systems, C3.2.
  - Dataset DVN/LVYJQG, rice establishment × drought, C1.2.
  - Two CIMMYT on-farm datasets on CA × drought-tolerant maize (Malawi, Mozambique), C2.2.
  - A CIMMYT large on-farm dataset of zero against conventional tillage × irrigation in wheat (eastern India), C2.2 × heat.
- C4.1 (ERW) found nothing for either hazard. Heat found little outside C3.3 and G2.1.

**Cell status after the pass, out of 126:**

| Status | Cells |
|---|---|
| A hazard_mitigation row | 5 |
| A rerunnable database search on record (build check) | 121 |
| Only routes that cannot be rerun | 0 |
| Meeting the standard in point 6 | 0 |

No cell meets the standard yet, for four reasons:

- AGRIS cannot be reached;
- ERA rows are due from A3;
- Namita's review has not run its searches;
- OpenAlex rows exist for only 12 cells, and no citation chase has been done.

**OpenAlex targets drafted (not run).** There are 10 targets, A2e to A2m and A2d2, in `gap_pass_2026-12-03/targets_draft/`. Together they cover every practice × hazard pair with no OpenAlex row, and A2d2 replaces A2d's drought strings.

- A2d2's strings retrieved all 3 seeds in an OpenAlex pre-test on 3 Dec.
- The pre-test of the other targets was cut short by OpenAlex rate limits (HTTP 429). Their recall will come from the runner's discover step.

**Finding from the seed tests:** many seeds report the stress split only in the full text. Their abstracts carry no drought or heat term: Sida 2018, Akinnifesi 2006, Cambron 2024, Kätterer 2019, Deines 2023. No title/abstract string can retrieve them. Two consequences:

- For these practices the 90 % recall target in point 4 can only be reached through the citation chase in point 7.3, or by dropping the hazard block (which multiplies hits).
- Seeds should be chosen from papers that name the stress in the abstract, with full-text-only papers recorded as chase checks. Pending expert review.

On 4 Dec Pete approved all 10 targets ("Yes, run all 10"; cap $3 each, $30 in total). Before they went to the runner:

- the six full-text-only seeds (Deines 2023, Cambron 2024, Kätterer 2019, Sida 2018, Akinnifesi 2006, Abdulai 2018) were moved out of the seeds blocks into notes, because a screen that excludes a seed stops the run (I-112);
- the two-line targets were cut to `max: 200` per line and `papers: 12` to fit the cap;
- A2d2 takes A2d's criteria block unchanged, so G1.1 × drought is screened the same way in both runs.

### Gap pass, citation chase round 1 (4 Dec 2026)

Seeds of all 10 targets, full-text-only seeds included, chased through anonymous OpenAlex (75 calls, paced, cached):

- backward: references whose title has a practice term;
- forward: citing works that match the practice block in title or abstract.

| Step | Records |
|---|---|
| Candidates | 1,416 |
| Screened on title and abstract (names drought or heat and a yield term) | 119 |
| Screened on title only (the rest, after removing duplicates and registered sources) | 1,245 |
| Keep | 15 |
| Proxy (pot or greenhouse) | 16 |
| Maybe (full text needed) | 143 |

Keeps are mostly C2.2 (7) and C2.3 (6), with one each for C3.2 and C3.3. Nothing was kept for C1.1, C2.1, C3.1, C4.1, G1.1, G1.2 or G2.1.

Each cell has an `SL-GP-CHASE` row in `data/search_log.csv`. The rows are `partial` because full text is unread. Chasing the papers Mistral includes from the 10 targets is still due before point 7.3 is met. Pending expert review.

**Seed recall with the six full-text-only seeds counted (orchestrator, 4 Dec; as for B10 Osman).** The six seeds moved to notes before the run still count in each target's recall. Each target reports both:

- (a) recall by search and screen over all original seeds, the six included;
- (b) recall by search, screen and chase combined.

The 90 % bar in point 4 applies to (b), and only when (a) is shown beside it. (a) comes from the Mistral runs and is not yet in.

The chase found a seed only if it reached it from another seed. A seed's own start node does not count.

| Target | Original seeds | Found by the round 1 chase |
|---|---|---|
| A2e | 1 | 0 |
| A2f | 3 | 2 (Renwick 2021, ac1468; agee.2020.107294) |
| A2g | 3 | 0 |
| A2h | 3 | 0 |
| A2i | 2 | 0 |
| A2j | 2 | 0 |
| A2k | 3 | 2 (Abdulai 2018; scitotenv.2023.165657) |
| A2l | 2 | 0 |
| A2m | 3 | 0 |
| A2d2 | 3 | 0 |
| **All** | **25** | **4** |

Of the six full-text-only seeds, the chase found one:

| Seed | Found? |
|---|---|
| Abdulai 2018 (A2k) | Yes, as a reference of scitotenv.2023.165657 |
| Deines 2023 (A2f) | No |
| Cambron 2024 (A2g) | No |
| Kätterer 2019 (A2h) | No |
| Sida 2018 (A2i) | No |
| Akinnifesi 2006 (A2j) | No |

Most seed pairs within a target do not cite each other. Round 2 chases the papers Mistral includes and may still reach the other five. Until then, (b) cannot reach 90 % for any target except possibly A2f and A2k. Pending expert review.

### Seed choice after the runs (5 Dec 2026)

Seeds must be primary studies that carry the practice contrast and name the stress in the abstract. Reviews, meta-analyses and papers without the target's practice contrast are not seeds: the screen rightly excludes them, and a screened-out seed stops the run (I-112). Pending expert review.

Two targets lost seeds this way after their screens:

- **A2f:** Renwick 2021 tests rotation diversity, not cover or mulch against bare soil (excluded at C3). Recall (a) 1/3 on the original list; (b) 2/3, because the round 1 chase found Renwick.
- **A2g:** Steward 2017 is a meta-regression (excluded at C5); Bouhenache 2025 compares mulch with no mulch and has no tillage arm (excluded at C3; it is mulch evidence, which decision 0020 places in C2.2, flagged for having no tillage contrast; a person must save the PDF). Recall (a) 0/2 on the seeds that went into the run, 0/3 with Cambron 2024; (b) 0/3, because the chase found none of them. The check record Fatumah 2021 was not retrieved either. C3 and C5 were not widened (orchestrator, I-125).
- **A2g replacement seed:** Steward et al. 2019 (10.1016/j.agee.2018.07.009; conservation agriculture against conventional tillage, maize, Malawi, drought and heat imposed under in-field rainout shelters; already E-1067 to E-1069). It cites Steward 2017 and was found in the round 1 chase. It was picked after the screen had included it, so recall after the change (1/1) does not test the strings. Only (a) and (b) on the original seeds count toward the 90 % bar. Thierfelder 2015 was considered and not used because its abstract does not name the stress. Pending expert review.

## What changes if accepted

- `data/search_log.csv` becomes the record behind every empty cell, and every new search adds rows.
- Runner targets (`pilot4/targets/*.md`) already carry strings, seeds and counts. The runner could write its `search_log` rows itself.
- The repository and dataset sources (CGSpace, AGRIS, Dataverses, GARDIAN, ERA) need a search pass for the 114 gap cells. Cells can be grouped by practice × hazard, because most queries carry no commodity terms.
- B-series runs (hazard loss) can use the same log, with `practice_id` empty, if stream B wants it. That is not proposed here.

## Questions for review

1. Is 90 % seed recall right for these small seed sets? With 3 seeds, 90 % means 3 of 3.
2. Should repository searches (CGSpace, AGRIS, Dataverses, GARDIAN) be run per practice × hazard with `general` rows, rather than per commodity group? This draft allows either.
3. Should the four Dataverses be required for livestock cells, where they hold few trials? This draft says yes, because a zero row costs little.
4. Is one round of citation chasing enough?

All of the above is Pending expert review.

## References

- Booth A (2010). How much searching is enough? Comprehensive versus optimal retrieval for technology assessments. *International Journal of Technology Assessment in Health Care* 26(4): 431-435. <https://doi.org/10.1017/S0266462310000966>
- Haddaway NR, Macura B, Whaley P, Pullin AS (2018). ROSES RepOrting standards for Systematic Evidence Syntheses: pro forma, flow-diagram and descriptive summary of the plan and conduct of environmental systematic reviews and systematic maps. *Environmental Evidence* 7: 7. <https://doi.org/10.1186/s13750-018-0121-7>
- Hausner E, Waffenschmidt S, Kaiser T, Simon M (2012). Routine development of objectively derived search strategies. *Systematic Reviews* 1: 19. <https://doi.org/10.1186/2046-4053-1-19>
- Livoreil B, Glanville J, Haddaway NR, Bayliss H, Bethel A, de Lachapelle FF, et al. (2017). Systematic searching for environmental evidence using multiple tools and sources. *Environmental Evidence* 6: 23. <https://doi.org/10.1186/s13750-017-0099-6>
- Pullin AS, Frampton GK, Livoreil B, Petrokofsky G, eds (2022). *Guidelines and Standards for Evidence Synthesis in Environmental Management*, version 5.1. Collaboration for Environmental Evidence. <https://environmentalevidence.org/information-for-authors/> (no Crossref DOI; the citation is from the University of Southampton record, <https://eprints.soton.ac.uk/477961/>; the CEE site blocked automated reads on 3 Dec 2026).
- Rethlefsen ML, Kirtley S, Waffenschmidt S, Ayala AP, Moher D, Page MJ, Koffel JB, PRISMA-S Group (2021). PRISMA-S: an extension to the PRISMA Statement for Reporting Literature Searches in Systematic Reviews. *Systematic Reviews* 10: 39. <https://doi.org/10.1186/s13643-020-01542-z>

The DOIs above were checked on Crossref on 3 Dec 2026 (title, first author and year match).
