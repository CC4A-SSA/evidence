# Heat loss function proposals for non-cereal crops

Decision 0013 (9 Dec 2026): the maize-based heat rule may not be used for crops outside the cereal group. This folder holds stream B's proposed function per crop. Nothing here is in `data/loss_functions.csv`. Each proposal goes to Pete one crop at a time, through the orchestrator. Everything is Pending expert review.

## Status per crop in group (i) (own evidence)

| Crop | File | Status | Form | What is missing |
|---|---|---|---|---|
| Groundnut | `groundnut.md` | **Accepted 11 Dec 2026, in `loss_functions`** (base 30 °C, season, k 0.0013); second slope above 300 added 15 Dec 2026 (`groundnut_two_slope_season.py`), refitted on the calendar v6 cycle 16 Dec 2026 (k2 0.0039; `groundnut_two_slope_v6.py`) | `exp_dd_two_slope`, base 30 °C, season from sowing | A Sahel-fitted cultivar for the second slope; Senegal paper (E-0691) read, context only |
| Soybean | `soybean.md` | **Ready for Pete** | `exp_dd`, base 30 °C | Soybean bands from 30 °C (pipeline); the k conversion |
| Rapeseed | — | Not ready | `exp_dd`, base 29.5 °C at flowering (Morrison and Stewart 2002) | All slope sources are closed: Morrison and Stewart 2002, Kutcher 2010, Robertson 2013, Si and Walton 2004. The 2023 meta-analysis is an open PDF only |
| Chickpea | — | Not ready | threshold plus slope | NVT panel and chamber series are blocked or PDF only; Kumar 2013 is closed. Abstract: −22 % at 38/28 °C against 30/20 °C (Bhandari 2020, not yet registered) |
| Common bean | — | Partial | `piecewise` (optimum 23 °C, zero at 32 °C mean; E-0693) | Prasad 2002 (closed) for a slope above 28/18 °C |
| Lentil | — | Partial | degree-hours above 32 °C (E-0696) | Degree-hour form is not in `build.py`. Daily-Tmax conversion (about 0.012 per DD) overstates |
| Other pulses (faba, field pea) | — | Partial | linear from 18 °C (faba, E-0698) | Sadras 2012 field pea panel (closed) |
| Cotton | — | Not ready | threshold plus curve | Reddy 1998 and the Arizona panel are closed. Mali: no loss to 35.6 °C mean Tmax |
| Sunflower | — | Not ready | curve | Rawson 1984 and Rondanini 2006 are closed |
| Potato | — | Partial | `piecewise` above a 16.5 °C seasonal mean (E-0620) | `piecewise` is not in `build.py`. The threshold is temperate |
| Sweet potato | — | Partial | curve, optimum about 22–24 °C | Gajanayake 2015 is closed; Sajjapongse 1988 is a PDF only (ND) |
| Tomato | — | Partial | contrast only (Ayenan 2022, SSA, confounded) | Czech panel (closed) |
| Onion | — | Thin | threshold 16.7 °C mean (Poland) | Slope (PDF only) |
| Sugar beet | — | Thin | optimum Tmax 25.5 °C | Tsialtas 2013 (closed) |

## Forms in build.py added by this stream

- `exp_dd_two_slope` (15 Dec 2026, groundnut): `exp_dd` with a steeper second rate above a break (columns `metric_break`, `param2_*`).
- `vpd_threshold` (21 Dec 2026, arabica coffee): two lines in growing-season mean VPD meeting at a threshold, VPD held at `valid_metric_max` (Kath et al. 2022; `analysis/arabica_heat/`, decision 0017 amendment of 21 Dec 2026).

## Forms not yet in build.py

- `piecewise`: defined in decision 0005, not evaluated by `build.py`. Needed for potato, and likely common bean.
- Degree-hours (lentil, E-0696) are not a defined form. Convert to daily degree days with the pipeline's daily cycle, or add a form.
- `exposure_days` (days above a threshold): defined, not evaluated. Fits Schauberger's soybean metric and Kutcher's canola metric directly.
