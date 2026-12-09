# Groundnut heat loss function: proposal

*Stream B, 9 Dec 2026. A proposal for Pete, not in `data/loss_functions.csv`. Pending expert review. Decision 0013: groundnut may not use the maize rule.*

## Proposed row

| Field | Value |
|---|---|
| form | `exp_dd`: loss = 1 − exp(−k × DD) |
| metric | degree days above 30 °C over the heat window |
| metric_base_c | 30. This equals groundnut's `heat_moderate_c` (30), so the general bands apply and no new pipeline output is needed |
| k central | **0.0013** per degree day |
| k low | 0.0004 |
| k high | 0.007 |
| basis | own |
| evidence_ids | E-0689, E-0690, E-0691, E-0692 |
| confidence | low |

## Source numbers

| Evidence | What it gives | Weight |
|---|---|---|
| E-0689, Schlenker and Lobell 2010, supplement Table A3 | Low-fertiliser SSA countries, FAO yields 1961–2002: −0.00130 log yield per degree day above 30 °C (SE 0.000451, p < 0.01) | Main source. The only SSA slope in our form and base |
| E-0690, same table | High-fertiliser countries (South Africa, Zimbabwe): −0.00260, not significant | Same direction, wide error |
| E-0691, Sembene et al. 2025 | Senegal Groundnut Basin, 1,123 households, 2 seasons: −2.5 % yield per extreme-heat degree day above 35 °C (ERA5) | Strong design (farm level, SSA), abstract only. The temperature statistic is not seen |
| E-0692, Boote et al. 2005 | Chambers: yield falls above a 26 °C mean and reaches zero at 40 °C, about −7 % per °C (computed) | Shape check only |

## How k was derived

- **Central 0.0013:** the low-fertiliser coefficient, used as it stands. It is already a log-yield slope per degree day above 30 °C, as `exp_dd` needs.
- **Low 0.0004:** the central value minus 2 SE.
- **High 0.007:** the Senegal estimate moved to a 30 °C base, roughly. On a day with Tmax 37 °C, Tmax degree days are 7 above 30 °C and 2 above 35 °C. A loss of 2.5 % per DD above 35 °C gives 5 % that day, which is about 0.7 % per DD above 30 °C, so k is about 0.007. Over Tmax 36–40 °C the conversion runs 0.004–0.010. This assumes Tmax-based degree days. If Sembene used hourly or daily-mean degree days, the number changes.

## What it does to tier losses

Computed with `build.py`'s rule on the general bands: low at p25, central at the median, high at p75.

| Tier | Old: maize rule (k 0.01, high 0.017) | Proposed (k 0.0013, low 0.0004, high 0.007) |
|---|---|---|
| moderate | 8 % (5–20) | **1 %** (0–9) |
| severe | 34 % (19–65) | **5 %** (1–35) |
| extreme | 64 % (50–95) | **12 %** (3–72) |

## What is weak

1. **The central value is probably too low.** Country-level yields average over good and bad fields and over the season, which attenuates slopes. In the same table, low-fertiliser maize gets −0.000234 (not significant), against k 0.01 from field trials (Lobell 2011). That is why the high value is taken from the farm-level Senegal estimate. The central value is a lower bound, like pearl millet's E2 k.
2. **Sembene 2025 was read from the abstract only.** The working-paper full text is an open PDF (RePEc, Virginia Tech AAEC working paper 2025-02). Opening it needs Pete's permission. If permitted, it can fix the central value, which is likely between 0.0013 and 0.007.
3. **Degree-day construction differs.** Schlenker and Lobell integrate a sinusoidal daily curve from Tmin and Tmax, while the pipeline uses daily Tmax with an assumed range (interim Kenya-cube degree days). Both count above 30 °C, but exposure per hot day is not identical.
4. **Drought.** The high parameter is used in hot-and-dry seasons (0002 point 7). No source here gives a drought-season slope for groundnut.
5. **Hamidou et al. 2012 (Niger)** found no heat loss in well-watered pod yield (screen, abstract). Not read.

## Ask for Pete

Accept k 0.0013 (0.0004–0.007) at base 30 °C as groundnut's own row, as a lower bound? Or first allow opening the Senegal working-paper PDF?
