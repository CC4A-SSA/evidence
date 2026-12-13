# Heat buffering from tree cooling: offset test

Supports draft decision 0015. This analysis is **indicative and Pending expert review**: no `hazard_mitigation` row comes from it until Pete approves 0015.

`offset_m.py` asks how much of a crop's heat loss would be avoided if trees lowered every day's maximum temperature by ΔT.

- It works season by season on the cc4a-hazards dekad cube, through each crop's `exp_dd` heat loss function.
- It holds no data. It reads the cc4a-hazards stores read-only through that package, as `../loss_defined_tiers/kenya_test.py` does.

## How to run

Kenya:

    cd <cc4a-hazards>
    CC4A_HAZARDS_DATA=<cc4a-hazards>/data .venv/bin/python <this folder>/offset_m.py runs/kenya.yaml <spam2020V1r2_SSA_A_TA.csv> <out.txt>

Sahel, cropland cells only, sorghum and pearl millet:

    CC4A_HAZARDS_DATA=<cc4a-hazards>/data .venv/bin/python <this folder>/offset_m.py runs/sahel.yaml <spam2020V1r2_SSA_A_TA.csv> <out.txt> cropland sorghum,pearl_millet

## Crops and parameters

- **Crops:** maize, sorghum and pearl millet. These are the crops with both an `exp_dd` function and a heat window in cc4a-hazards.
- **Not covered:**
  - Wheat has no heat window in cc4a-hazards.
  - Rice is only conditional for trees over crops.
- **Parameters** are constants at the top of the script, copied on 9 Dec 2026:
  - k = 0.01 per degree day;
  - base temperatures and tiers from `tables/crop_thresholds.csv`;
  - ΔT ranges from the evidence register (see the note in OneDrive, `Heat buffering evidence/indicative-m-from-tree-cooling-2026-12-09.md`).

## Degree-day bases

| Basis | What it is | Role |
|---|---|---|
| Tmax | Degree days from daily Tmax, as the pipeline and today's tiers use | Main |
| sine | A sinusoidal day with a 12 °C range | Sensitivity; this is how Lobell's k was fitted |

## Tiers

The results are shown on two tier versions:

- today's 0009 heat-day tiers;
- the draft 0014 loss bands (0.5 / 25 / 50 %).

## Runs

Both runs were made on 9 Dec 2026. The output is not committed; text copies are in the OneDrive folder `Heat buffering evidence/`.

- **Run 1:** ΔT ranges from the first evidence. C3.1 used 1.0 / 2.5 / 6.0 °C; C3.2 used 1.2 / 3.4 / 6.0 °C.
- **Run 2:** after the full-text reads (E-1159 to E-1175), ΔT was 0.5 / 1.0 / 2.0 °C, with 2.5 and 6.0 °C kept as sensitivity. These are the constants now in the script.

## ERA re-bin under the 0014 loss bands

`era_rebin_0014.py` re-bins the ERA heat and hot_dry trial seasons of decision 0012 by their control's predicted loss, under Pete's bands of 10 / 25 / 50 % (draft 0014, option B2). B1 (0.5 % floor) is shown for reference. This is a proposal only: it changes no 0012 output and no `hazard_mitigation` row.

    python3 era_rebin_0014.py <d12_era_all folder> <out.csv> > <out.txt>

- **Heat loss:** each crop's own `exp_dd` function, at the function base (maize 30 °C, sorghum 32.5 °C, pearl millet 36 °C).
  - 0012 used 28 and 29 °C for sorghum and pearl millet, so their degree days are recomputed from the 0012 climate files.
- **Degree days:**
  - main from 13 Dec 2026 (`rule`): each crop's `loss_functions` row of 10 Dec 2026; see the run of 13 Dec below.
  - before (interim, `peteT`, now a sensitivity): for maize, Pete's basis (0014 point 9, 9 Dec 2026), the sine-shaped day above 30 °C from sowing to 150 days. For sorghum and pearl millet, whose basis was not then ruled, the sine-shaped day over the 0012 heat window.
  - Tmin correction: the main variants (`peteT`) subtract the cell's Tmax offset from Tmin as well as Tmax (Pete, 9 Dec 2026: "same offset"; the cc4a-hazards convention). The `pete` variants correct Tmax only and are a sensitivity.
  - sensitivities: the season-long sum for all crops; the sum to 0012's harvest date; the heat-window sine (0012's construction); and the daily maximum over the heat window.
- **Run of 9 Dec 2026:** the output is in OneDrive, `Heat buffering evidence/era-rebin-0014-2026-12-09.txt`, with the note `A2-heat-part1-era-rebin-2026-12-09.md`.
- **Run of 13 Dec 2026 (main basis `rule`):** sorghum and pearl millet on the bases Pete ruled on 10 Dec 2026, as in `data/loss_functions.csv`; maize unchanged (`peteT`). Tmin and Tmax both corrected; each crop's own rate (central / high).
  - Sorghum: sine-shaped day above 32.5 °C over 0.5–0.9 of the cycle in whole dekads from sowing (the F3 window of `../loss_defined_tiers/sorghum_wide_window.py`), k 0.025 / 0.0425. The cycle is the 0012 season (sowing to its season end), since trial points are not calendar cells; in this run every sorghum season gives days 60–109.
  - Pearl millet: sine-shaped day above 36 °C from sowing over the row's stopgap cycle of 110 days, k 0.01 / 0.017. `ruleM` sums to the 0012 season end instead (sensitivity).
  - Output in OneDrive, `Heat buffering evidence/era-rebin-0014-2026-12-13.txt`, with the note `A2-heat-sorghum-millet-rebin-2026-12-13.md`.

## Run 3 (not yet run)

On 9 Dec 2026 `offset_m.py` was changed so that a rerun needs no code edit:
- its bands now default to Pete's 10 / 25 / 50 % (draft 0014, B2);
- `OFFSET_DT` (a JSON map of practice name to ΔT list) and `OFFSET_BANDS` override the defaults.

Run 3 is meant for the ΔT values of practices other than trees (part 2 of the heat job: mulch, residue, irrigation; 0.3–3 °C). It was attempted on 9 Dec 2026 and stopped:
- the cc4a-hazards dekad stage no longer resolved to a finished output;
- another session was adding a Tmin stage there.

The part 2 note uses run 2 instead, since m for a given ΔT does not depend on the practice.
