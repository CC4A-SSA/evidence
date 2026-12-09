# Groundnut heat loss function: proposal

*Stream B, 9 Dec 2026; revised the same evening after reading Sembene et al. 2025 in full (methods and tables) on Pete's instruction. A proposal for Pete, not in `data/loss_functions.csv`. Pending expert review. Decision 0013: groundnut may not use the maize rule.*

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
| E-0691, Sembene et al. 2025 | Senegal Groundnut Basin, 2019 and 2020: −0.025 log yield per degree day above 35 °C (SE 0.012; household −0.032, field −0.029, with field-quality proxy and year effects −0.045). Degree days from **hourly** ERA5-Land temperature at 75 village points, 10 June to 20 November, ÷ 24 | Farm-level SSA panel, read in full (methods and tables). Only two seasons, temperature varying by village |
| E-0692, Boote et al. 2005 | Chambers: yield falls above a 26 °C mean and reaches zero at 40 °C, about −7 % per °C (computed) | Shape check only |

## How Sembene's degree days are built (read 9 Dec 2026)

- **Temperature:** hourly ERA5-Land 2 m air temperature (0.1°), at each of the 75 village points, extracted in Google Earth Engine. No bias correction is reported.
- **Degree days:** for each hour above 35 °C, the excess over 35, summed and divided by 24, over a **fixed calendar window, 10 June to 20 November** (about 163 days, the same for every household; roughly the whole groundnut season).
  - That is our sine construction at base 35 °C, on a different temperature product (ERA5-Land, not offset-corrected CHIRTS-ERA5).
  - The hourly and single-sine sums agree closely (0014 point 9).
- **Model:** log yield on these degree days, standardised season rainfall and its square, degree days × rainfall, seed and fertiliser, with person fixed effects. Two seasons, spatial bootstrap standard errors (10 km blocks).
  - The −0.025 is the heat effect at mean rainfall. The interaction (−0.015 per SD of rainfall) makes heat worse in wetter seasons.
- **Range in the sample:** village means of 29.8 degree days (SD 24.3) in 2019 and 12.8 (SD 10.3) in 2020, so most villages lie roughly between 0 and 80.
- **Station check in the paper:** degree days from ANACIM station daily maxima give about −0.0025 to −0.0029 per degree day, an order of magnitude smaller. That fits Tmax-based degree days being much larger than hourly ones for the same weather.

## How k was derived

- **Central 0.0013 (base 30, Schlenker and Lobell):** the low-fertiliser coefficient, used as it stands. It is already a log-yield slope per degree day above 30 °C, as `exp_dd` needs.
- **Low 0.0004:** the central value minus 2 SE.
- **High (old, before the full read): 0.007.** This came from moving Sembene's estimate to a 30 °C base on Tmax degree days. That assumption is now known to be wrong: Sembene used hourly temperatures.

## Converting Sembene to our basis (revised 9 Dec 2026)

Our basis is sine degree days from offset-corrected Tmin and Tmax, summed over the season. Two routes:

**Route A: keep base 30 °C.** k30 = k35 × (DD35 / DD30) for the seasons in question. On sine days with a 8–12 °C range:

| Day's Tmax | DD35 / DD30 |
|---|---|
| 36 °C | 0.06 |
| 37 °C | 0.14 |
| 38 °C | 0.21 |
| 40 °C | 0.32 |

- Sembene's seasons average 0.08–0.18 DD35 a day, which suggests mostly 35–37 °C days, so the season ratio is about 0.1–0.2.
- That gives **k30 ≈ 0.025 × 0.15 ≈ 0.004 (0.0015–0.0075)**, before counting the coefficient's own interval.
- But the ratio grows with heat. No single k30 fits both mild and hot seasons: it under-predicts hot seasons and over-predicts mild ones.

**Route B: use Sembene's own base, 35 °C** (recommended form, Pending expert review).
- `exp_dd`, `metric_base_c` 35, sine degree days over the season (onset to maturity, which matches the fixed 10 June to 20 November window).
- k 0.025, low 0.0015 and high 0.0485 (± 1.96 SE). The specification with a field-quality proxy and year effects gives 0.045, inside that range.
- It follows the source's construction, as the Lobell decision does for maize (0014 point 9). The cc4a-hazards cube already stores degree days at 35 °C, so **no new pipeline output is needed**.

**Absolute-level check (stream B's arithmetic, crude):**
- Applied as a loss against zero heat, k 0.025 predicts mean losses of 53 % in 2019 (29.8 degree days) and 27 % in 2020 (12.8). So 2019 yields would be about 36 % below 2020's.
- The paper's own summary table has household yields 12 % lower in 2019 (611 against 692 kg/ha). That contrast implies about 0.007 per degree day. It is crude: rainfall, prices and inputs also differed between the years.
- So the paper's marginal effect, read as an absolute loss, probably overstates. The same caution applies to every slope read as a loss against zero heat (0014 point 9, finding 4).

**Level caution:** a 35 °C threshold is very sensitive to the temperature level. ERA5-Land and offset-corrected CHIRTS-ERA5 may differ by a degree or more in the Groundnut Basin, and no comparison has been made. Before route B is used, compare the cube's degree days above 35 °C with Sembene's village means for 2019 and 2020, once the Sahel cube covers Senegal.

### Revised proposal (Pending expert review; Pete decides)

| Option | Form | k central (low–high) | Comment |
|---|---|---|---|
| **B (recommended)** | base 35 °C, season sine DD | 0.025 (0.0015–0.0485) | The source's own construction; no new pipeline output. The absolute-level check suggests the central value overstates, so a central near 0.01 may be safer; that is a judgement, not a source value |
| A | base 30 °C, season sine DD | 0.004 (0.0015–0.0075) | Converted; does not fit both mild and hot seasons |
| Old | base 30 °C (Schlenker and Lobell) | 0.0013 (0.0004–0.007) | Country-level, attenuated; now a lower bound only |

Under B, the 10 / 25 / 50 % loss edges fall at 4.2, 11.5 and 27.7 degree days above 35 °C at k 0.025, and at 10.5, 28.8 and 69.3 at k 0.01.

## What it does to tier losses

Computed with `build.py`'s rule on the general bands: low at p25, central at the median, high at p75.

| Tier | Old: maize rule (k 0.01, high 0.017) | Proposed (k 0.0013, low 0.0004, high 0.007) |
|---|---|---|
| moderate | 8 % (5–20) | **1 %** (0–9) |
| severe | 34 % (19–65) | **5 %** (1–35) |
| extreme | 64 % (50–95) | **12 %** (3–72) |

## What is weak

1. **The central value is probably too low.** Country-level yields average over good and bad fields and over the season, which attenuates slopes. In the same table, low-fertiliser maize gets −0.000234 (not significant), against k 0.01 from field trials (Lobell 2011). That is why the high value is taken from the farm-level Senegal estimate. The central value is a lower bound, like pearl millet's E2 k.
2. **Sembene 2025 is now read** (methods and tables, 9 Dec 2026). It rests on two seasons, and its temperature varies only by village. Its level product (ERA5-Land) differs from ours.
3. **Degree-day construction.** Schlenker and Lobell integrate a sinusoidal daily curve from Tmin and Tmax (base 30); Sembene sums hourly ERA5-Land (base 35). The pipeline now has sine degree days from offset-corrected Tmin and Tmax at both bases (Kenya cube; the Sahel cube is building).
4. **Drought.** The high parameter is used in hot-and-dry seasons (0002 point 7). No source here gives a drought-season slope for groundnut.
5. **Hamidou et al. 2012 (Niger)** found no heat loss in well-watered pod yield (screen, abstract). Not read.

## Ask for Pete

- Which option: B at base 35 °C (recommended), A at base 30 °C, or the old base-30 lower bound?
- Under B, keep the paper's central 0.025, or take a lower central value because of the absolute-level check?
- Note for the pipeline: base 35 °C is already in the degree-day cube, so nothing needs adding. The check that is needed is ERA5-Land against the cube's level in the Groundnut Basin.
