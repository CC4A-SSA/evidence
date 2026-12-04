# 0011 Season dates for the all-ERA extension of D12

**Status:** Draft, 3 Dec 2026. Pending expert review. Stream A3 wrote this before any climate download, as the orchestrator asked: Pete flagged that a single midpoint planting and harvest date is not enough. The orchestrator approved it on 3 Dec 2026 and relayed Pete's answers to open points 1–3, which are now folded into points 1, 2 and 4. Every method choice remains Pending expert review.

It extends decision 0008 (D12) from ERA's long-term experiments to all of ERA's paired treatment–control comparisons in sub-Saharan Africa. It covers only how each season's dates are set and how date uncertainty carries through to the stress tier. The tier rules themselves are unchanged (decisions 0001, 0009; 0008 points 4–6).

## Context

### What ERA records

- **Fields.** `Plant.Start`, `Plant.End`, `Harvest.Start` and `Harvest.End` are calendar dates, entered as a range: "Planting Date Start/End (dd/mm/yy)" (ERA registry, `era-docs` 2026.2-rc.3 `fields.csv`). The extraction rules warn if the year differs from the measurement year by more than 1, if `Plant.End` is before `Plant.Start`, or if harvest comes less than 30 days after planting (`round-*.qmd` field rules).
- **`M.Year.Start`** is "the first year the measurement was taken; for yield … the harvest year (rather than the planting year)". A decimal `.1` or `.2` marks season 1 or 2. `M.Year.End` is filled only for results averaged over several years (`ERAg/R/data.R`).
- **No date-precision field.** ERA has no column saying a date is known only to the month or season. Month-only dates show up in the data as the 1st to the last day of the month (see the profile below).
- **No estimated dates in the release.** Release 2026.1 contains only the compiled tables. ERA's own estimated dates live in its climate pipeline, not in the release.

### ERA's own climate-linkage code (reused, read-only)

`era-data-pipeline/R/add_geodata/3_generate_climate_stats.R` and its functions already handle most of these problems. This record follows them unless it says otherwise:

| ERA step | What it does |
|---|---|
| `Plant.End` missing | Set to `Plant.Start`. |
| `est_pday` | Fills a missing planting date with the median from records nearby (coordinates rounded from 5 down to 1 decimal place), same crop (then crop subtype), same `M.Year` and season. Skips irrigated trials, except rice. |
| `est_pday2` | Fallback: circular mean of planting day-of-year at the same site or within 1, 10 or 50 km, ±42 days. |
| `match_sos` / `SOSLTmatch` | Where planting is uncertain by more than 90 days, or missing, use CHIRPS start-of-season: planting from SOS − 5 to SOS + 90 days. |
| `est_pday_rain` | Where the planting range is 7–90 days wide, scans CHIRPS from 5 days before `Plant.Start` to `Plant.End`. Planting is the day after a 3-day sum first passes 30 mm; if none, 20 mm in the next 14 days, then 15 mm in the 14 after. |
| `SLen` | Uses the rainfall date only if it falls inside the reported range and the range is at least 20 days wide (`max_uncertainty = 20`). Otherwise uses the range midpoint. |
| Season length | From ERA rows whose planting and harvest ranges are both ≤ 7 days wide and whose season is ≥ 30 days, median per crop, at least 5 rows. This replaces EcoCrop cycle lengths, which are too long for Africa (for example 65–365 days for maize). |
| `est_slen` | Fills a missing harvest with the season length of nearby rows, same crop. |
| Checks | Flags a season length that differs by more than 60 % from the crop norm as a suspected date error, and drops seasons of 50 days or less. |

### ERA issue #94 (date decoding)

On 23–24 Nov 2026 ERA fixed a bug in the Hippo–Elephant merge (`era-program` issue #94). Some dates had been shifted by 25,569 days (70 years), and others lost. The audit has 194,603 changed date cells: 50,704 shifts corrected and 143,899 dates recovered. 900 source dates are on hold. ERA's rule for holds is: do not guess centuries, years or missing days, and do not estimate dates on held rows (`issue94-manifest.json`, public on the ERA bucket).

Checked against the local 2026.1 compiled file:

- **No shifted dates.** The earliest planting date is 1959. Every study whose dates appear in both the audit and the compiled file matches (183 studies for planting, 75 for harvest).
- **Some dates lost.** In our sub-Saharan screen, 10 studies (221 rows) have no planting date in 2026.1 but have one in the issue #94 audit: AG0094, AG0103, AN0068, DK0038, DK0061, DK0079, EO0021, EO0145, NJ0067, NJ0109. Five studies regain a harvest date.
- **Holds.** Two held studies are in the screen. DK0117 (32 rows) has two-digit-year planting dates and no planting date in 2026.1. NJ0022's hold is on a residue date only.

### What the screen looks like (profile, 3 Dec 2026)

The screen is ERA 2026.1, sub-Saharan Africa, crop yield, a register practice code in `plist`, a crop with Stream B thresholds, and coordinates. It holds 11,954 rows from 484 studies, before the yield-pair and D12 exclusions.

**Planting** (8,650 rows, 72 %, from 338 studies):

| Width of the reported range | Rows |
|---|---|
| Exact (0 days) | 2,788 |
| 1–7 days | 412 |
| 8–14 days | 961 |
| 15–30 days | 2,373 |
| 31–60 days | 900 |
| 61–90 days | 591 |
| Over 90 days | 272 |

- **Month-only** (1st to last day of one month): 1,977 rows, 72 studies.
- **Two or more whole months:** 995 rows, 38 studies.
- **A single date on the 1st:** 246 rows, 20 studies. These may be month-only dates collapsed to the 1st.
- **No planting date:** 3,304 rows; 146 studies have none at all.

**Harvest:**

- Reported for only 2,154 rows (18 %; 24 % of rows that have a planting date). For most seasons, the window end has to come from a season length.
- 42 % of reported harvests are a single day. 637 rows are month-only.

**Year:**

- 764 of 2,048 seasons with both dates run across the new year. 165 planting ranges themselves span 31 December.
- Planting year minus `M.Year.Start`, among rows with a planting date:

| Difference (years) | Rows |
|---|---|
| −1 | 1,419 |
| 0 | 6,715 |
| +1 | 411 |
| 2 or more either way | 105 (56 of them exactly +10) |

- A +1 means planting after the stated harvest year. Many extractors seem to record the planting year as `M.Year`. That does not matter when the dates are full dates.
- 2,870 rows (122 studies) are averages over several years (`M.Year.End` > `M.Year.Start`).

**Season length** (harvest midpoint minus planting midpoint):

- Maize has a median of 122 days, with a 5–95 % range of 86–162 days.
- 64 seasons are over 400 days, 7 are under 40 days, and 4 are negative. These are date errors, or perennial crops such as banana (median 518 days) and cassava (365 days).

## Decision

All points are Pending expert review.

1. **Release.** Use ERA 2026.1 as published.
   - The local files match the release on rows and columns but not on bytes. The local parquet's md5 is `e78d37ff…` against the manifest's `71f2921b…`. The local CSV differs from the release CSV by 6.5 kB, probably from the release's fixes to cells that were not valid UTF-8.
   - Pete approved the download ("Yes, download"). On 3 Dec 2026 the release parquet (`version=2026.1/era_compiled.parquet`, 7,966,255 bytes) was fetched with one anonymous HTTPS GET into its own new folder, outside the repo: `common_data/era/data/release_2026.1/`.
   - Its md5 is `71f2921bea00d5fe5a72e29ed09295e5`, which matches the manifest. Its sha256 is `b3439c73932b1ba517222088280b9c0ec71469a58b68e9c39ae52839c50ecf03`. The code pins both and reads only this file.
   - Every one of its 199,096 × 138 cells is identical to the local copy. Only the file encoding differs.

2. **Issue #94 dates.** ERA published these on 24 Nov, but they are not part of release 2026.1. Proposed:
   - Pete: "Yes, use flagged". Rows are flagged `recovered_94`, and a sensitivity run drops them.
   - The audit file is keyed to ERA's source tables, not to compiled rows, so the dates are read from ERA's corrected source file (`agronomic_…_issue94-2026-11-23.json`, sha256 `c02bace9…`, the same object ERA published on 24 Nov).
   - They are joined on study code, site, measurement year and crop (`Data.Out`: `B.Code`, `Site.ID`, `Time`, `Product`). A date is taken only where that key has exactly one planting range, and only for a compiled row with no planting date. Harvest is filled the same way.
   - Rows on hold (DK0117 planting) get no date and no estimate, following ERA's hold rule.

3. **Which seasons can be tiered at all.** A season gets no tier, and is logged as screened but not used with its reason, if any of these applies:
   - it is an average over several years (`M.Year.End` > `M.Year.Start`). ERA's own climate code drops these too (`nchar(M.Year) > 6`);
   - its planting year is 2 or more years from `M.Year.Start`, or its season length is negative (`date_year_conflict`). This is ERA's own "more than 1 year different" warning;
   - its planting window starts before 1981, when CHIRPS begins (`pre1981`). Drought cannot be tiered, and the heat tier would need uncorrected ERA5-Land, which the orchestrator ruled out on 30 Nov.

4. **Planting range.** Pete: "you should have plant start and plant end dates – these capture the uncertainty in reporting (e.g. May = 1st May to 30th uncertainty window)".
   - The plausible planting dates are exactly `Plant.Start` to `Plant.End`, as recorded. No range is reinterpreted or widened.
   - Where start equals end, the date is precise. A lone date on the 1st is also treated as precise.
   - If `Plant.End` is missing, it is set to `Plant.Start`, as ERA does.
   - The same applies to `Harvest.Start` and `Harvest.End`.
   - Flags `plant_month_only` (the range is the 1st to the last day of one month), `plant_multi_month` (two or more whole months) and `plant_range_wide` (over 30 days) describe the data only. They change no range.

5. **Narrowing planting with rainfall onset.** This follows ERA's `est_pday_rain` and `SLen`.
   - It applies where the reported range is at least 20 days wide.
   - Search CHIRPS v3 from `Plant.Start` − 5 days to `Plant.End`, using ERA's rule: the day after a 3-day sum first passes 30 mm; if none, 20 mm in the next 14 days, then 15 mm in the 14 after.
   - The onset counts only if it falls inside the reported range, as in ERA's `SLen`. ERA's two later 14-day windows always fall after `Plant.End`, so under that rule they never count, and they are not run.
   - The onset day is the day after the first 3-day sum, ending on that day, passes 30 mm. ERA's `zoo::rollapply` call centres the sum and does not offset by `days_before`. This record keeps the rule as ERA describes it, not that indexing.
   - When it does, the planting range becomes onset to onset + 14 days, clipped to `Plant.End` (`plant_onset_narrowed`).
     - The 14 days allow for sowing after onset and for false starts. Farmers in the Sahel often sow over several weeks after the first rains (Marteau et al. 2011).
     - ERA's `est_pday2` uses ±14 days as its default spread.
   - Onset rules on 3-day accumulation follow Sivakumar (1988); Dunning et al. (2016) review onset definitions for Africa.
   - **Main analysis:** the narrowed range. **Sensitivity:** the full reported range.

6. **Missing planting date.** Fill only with ERA's first step, `est_pday`: the median of nearby records, same crop or crop subtype, same `M.Year` and season, within about 11 km (coordinates rounded to 1 decimal place). Flagged `plant_estimated_nearby`, with the median start-to-end range as its range.
   - The ±42-day fallback (`est_pday2`) and the SOS-only fallback are not used. Their ranges are so wide that a tier could almost never be stable, and they would add work for nothing.
   - Seasons that remain without a date are logged as "no planting date".

7. **Window end.**
   - **Harvest reported, season length plausible:** the plausible ends are `Harvest.Start`, the midpoint and `Harvest.End`. If `Harvest.End` is missing, it is set to `Harvest.Start`.
   - **Harvest missing, or season length implausible** (point 8): end = planting + the crop's season length (`harvest_imputed`).
     - The season length is the crop's 25th, 50th and 75th percentile, computed as ERA does: rows with both ranges ≤ 7 days wide and seasons ≥ 30 days. Here they are taken from the sub-Saharan rows, and a crop needs at least 5 rows.
     - A crop with fewer rows uses 100, 120 and 140 days, flagged `cycle_default`; cc4a-hazards has no crop-calendar length table to draw on. On 3 Dec 2026, 12 crops had their own norm, for example maize 109 / 134 / 149 days from 266 rows (`d12_era_all/cycle_norms.csv`).
     - Sacks et al. (2010) give global planting and harvest calendars, against which these lengths can be checked.

8. **Season-length check.**
   - A reported season length counts as implausible (`cycle_implausible`) if it is 50 days or less, or if it differs from the crop median by more than 60 %. These are ERA's own two checks.
   - Its harvest date is then dropped, and point 7's imputed length is used.
   - A negative length is a year error (point 3).

9. **Date stability of the tier.** Pete's main ask.
   - Each season is tiered over a 3 × 3 grid of plausible windows: planting at the start, middle and end of its range (point 4 or 5), crossed with three window ends (point 7). For a reported harvest, those are the earliest, middle and latest harvest dates. For an imputed one, they are the 25th, 50th and 75th percentile lengths added to that planting date.
   - **The heat window moves with planting.** In each of the 9 windows, it is placed by cc4a-hazards 0007 from that window's planting date and clipped at its end.
   - Drought (window rain ÷ crop requirement) is tiered in all 9 windows. So is heat, at the central temperature offset.
   - A season is **stable** for a hazard only if that hazard's tier is the same in all 9 windows. Otherwise it is `date_unstable` for that hazard.
   - The D12 ±1 SE check on the 0010 temperature offset still applies to heat, on the central window. A heat tier must pass both checks.
   - A **normal** season must be stable "none" for both drought and heat. A **compound** season must be stable for both.
   - **Main analysis:** stable seasons only. **Sensitivity:** every season at its central window, to show how much the date filter moves `m`.

10. **Climate download scope.** Per point, fetch the union of every season's widest window: from the earliest `Plant.Start` − 5 days (for the onset search) to the latest possible window end (latest harvest, or `Plant.End` + 75th-percentile length + the onset shift). Nothing outside these windows is fetched.

11. **What each season carries forward.**
    - The flags above, `date_source` (`era_2026.1`, `era_issue94`, `est_pday`), and the plausible planting and end ranges.
    - Per hazard: tier at the central window, the set of tiers across the 9 windows, and `date_stable`.
    - Counts of seasons dropped at each step go to the screen and to the search-log rows.

12. **Crops Stream B cannot tier.** In `crop_thresholds_inputs.csv`, cowpea and potato have no rain requirement, so they get no drought tier. Taro, banana and sesame have no heat threshold, so they get no heat tier. Their seasons are screened and kept, but they are unclassified for that hazard. This is a gap in the thresholds table, not a date rule.

## Why

- ERA already decided most of these questions in its own climate code. Reusing its rules (range handling, nearby fill, rainfall onset, season-length norms and checks) keeps CC4A consistent with how ERA links climate. Pete leads ERA and wrote that code.
- **One midpoint hides the risk.** 48 % of reported planting ranges are over 14 days wide, and 20 % are over 30 days, and 82 % of seasons have no harvest date. Rain summed over a window depends directly on the window's length, and the heat window moves with sowing. A tier that flips within the dates the study allows says nothing about that season.
- **Stability is checked, not averaged.** The rule asks whether the date doubt matters for this season's class. It does not spread the doubt into a weighted tier, so stable seasons keep D12's simple class. The cost is fewer seasons, and the sensitivity run shows that cost.
- **A narrow onset window is still checked.** Rainfall onset is a reasonable sowing signal in rainfed systems (Sivakumar 1988; Waha et al. 2012). But false starts and staggered sowing are common (Marteau et al. 2011). So onset only narrows the range, it is still tested for stability, and the full range is kept as a sensitivity.

## Open points

Pete answered open points 1–3 on 3 Dec 2026 (points 1, 2 and 4 above).

4. The 14-day spread after onset (point 5) and the 9-window grid (point 9) are judgment calls.
5. Seasons where `M.Year` is 1 year after the planting year are kept, because the full dates carry the year. They are counted in the screen so the convention problem can go back to ERA if Pete wants.

## References

Crossref-checked on 3 Dec 2026.

- Dunning CM, Black ECL, Allan RP (2016). The onset and cessation of seasonal rainfall over Africa. *Journal of Geophysical Research: Atmospheres* 121. <https://doi.org/10.1002/2016JD025428>
- Funk C, Peterson P, Landsfeld M, et al. (2015). The climate hazards infrared precipitation with stations: a new environmental record for monitoring extremes. *Scientific Data* 2: 150066. <https://doi.org/10.1038/sdata.2015.66>
- Marteau R, Sultan B, Moron V, et al. (2011). The onset of the rainy season and farmers' sowing strategy for pearl millet cultivation in Southwest Niger. *Agricultural and Forest Meteorology* 151: 1356-1369. <https://doi.org/10.1016/j.agrformet.2011.05.018>
- Sacks WJ, Deryng D, Foley JA, Ramankutty N (2010). Crop planting dates: an analysis of global patterns. *Global Ecology and Biogeography* 19: 607-620. <https://doi.org/10.1111/j.1466-8238.2010.00551.x>
- Sivakumar MVK (1988). Predicting rainy season potential from the onset of rains in Southern Sahelian and Sudanian climatic zones of West Africa. *Agricultural and Forest Meteorology* 42(4): 295-305. <https://doi.org/10.1016/0168-1923(88)90039-1>
- Waha K, van Bussel LGJ, Müller C, Bondeau A (2012). Climate-driven simulation of global crop sowing dates. *Global Ecology and Biogeography* 21: 247-259. <https://doi.org/10.1111/j.1466-8238.2011.00678.x>

**Not literature (code and data):**

- ERA climate code: `era-data-pipeline/R/add_geodata/3_generate_climate_stats.R`, `functions/est_pday.R`, `est_pday_rain.R`, `est_slen.R` (read-only).
- ERA release 2026.1 manifest (CC BY 4.0).
- ERA issue #94 manifest and audit (`era/data/releases/issue94-2026-11-23/`).

For the pooled step later: Steward et al. (2018), *Agriculture, Ecosystems & Environment* 251: 194-202, <https://doi.org/10.1016/j.agee.2017.09.019>, and Hedges, Gurevitch & Curtis (1999), *Ecology* 80: 1150-1156, <https://doi.org/10.1890/0012-9658(1999)080[1150:TMAORR]2.0.CO;2>, were also Crossref-checked on 3 Dec 2026. They belong in the estimate record, not here.
