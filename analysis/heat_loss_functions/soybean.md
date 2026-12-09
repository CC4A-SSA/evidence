# Soybean heat loss function: proposal

*Stream B, 9 Dec 2026. A proposal for Pete, not in `data/loss_functions.csv`. Pending expert review. Decision 0013: soybean may not use the maize rule.*

## Proposed row

| Field | Value |
|---|---|
| form | `exp_dd`: loss = 1 − exp(−k × DD) |
| metric | degree days above 30 °C over the heat window |
| metric_base_c | 30. This differs from soybean's `heat_moderate_c` (28), so `build.py` needs soybean bands counted from 30 °C (pipeline). Alternatively, the pipeline moves soybean's moderate threshold to 30 °C |
| k central | **0.006** per degree day |
| k low | 0.003 |
| k high | 0.010 |
| basis | own |
| evidence_ids | E-0694, E-0695, E-0582, E-0583, E-0586, E-0687 |
| confidence | low |

## Source numbers

| Evidence | What it gives |
|---|---|
| E-0694, Schauberger et al. 2017 | US rainfed counties 1980–2010: Table 1 yield factors 0.88 (30–36 °C bin) and 0.95 (above 36 °C), with 13.1 days above 30 °C per season, give −1.4 % per day above 30 °C (computed). Irrigated counties show little decline |
| E-0695, Zhao et al. 2026 | Extreme-degree-day threshold for soybean is 33.7 ± 3.9 °C across 20–55° N (abstract). Supports a base near 30–34 °C, not 28 °C |
| Schlenker and Roberts 2009 (S-SCHLENKER2009) | Yields rise up to 30 °C for soybean and fall steeply above it (abstract) |
| E-0583, E-0586 | Season-long field warming of +2.4 to +3.5 °C gives −25 % |
| E-0582 | Mean Tmax 41.6 °C against 36–38 °C during seed filling: −32 % |
| E-0687 | Greenhouse, 38/24 °C against a 32 °C day for 30 days: −31 % |

## How k was derived

- **Central 0.006:** from E-0694, the loss per day above 30 °C divided by an assumed mean excess on those days. The paper's bins are 3 °C wide, and the 30–36 °C bin dominates. An excess of 2–3 °C gives 0.0137 / 2.5 ≈ 0.005–0.007, taken as 0.006.
- **Low 0.003:** half the central value. It allows for the 33.7 °C threshold (E-0695): a higher real threshold means fewer damaging degree days above 30 °C.
- **High 0.010:** the warming contrasts (−25 % for +2.4 to +3.5 °C over a season) fit k of about 0.008–0.012, if a hot season adds 25–35 degree days above 30 °C. That assumption is ours.

## What it does to tier losses

Computed on the general bands, which count from each crop's moderate threshold (28 °C for soybean). That overstates the degree days above 30 °C, so the losses are an upper indication until soybean bands from 30 °C exist.

| Tier | Old: maize rule | Proposed |
|---|---|---|
| moderate | 8 % (5–20) | **5 %** (2–12) |
| severe | 34 % (19–65) | **22 %** (6–46) |
| extreme | 64 % (50–95) | **45 %** (19–83) |

## What is weak

1. **k rests on a conversion.** Schauberger reports time in bins, not degree days. The per-day figure becomes a per-degree-day figure only through an assumed mean excess. The soybean bin coefficients are in Fig. 1b only.
2. **All slope data are US rainfed.** Heat there is partly drought, so the slope may carry a drought share. Nothing is from SSA soybean.
3. **Base mismatch.** The base of 30 °C is not soybean's moderate threshold of 28 °C, so the pipeline must supply bands from 30 °C or move the threshold. Until then `build.py` cannot derive soybean tier losses from this row.
4. Annan and Schlenker 2015 (extreme-degree-day coefficients) and Zhao et al. 2026 (slopes) are PDF-only or subscription. Reading them would firm up k.

## Ask for Pete

Accept k 0.006 (0.003–0.010) at base 30 °C as soybean's own row, and ask the pipeline for soybean bands from 30 °C?
