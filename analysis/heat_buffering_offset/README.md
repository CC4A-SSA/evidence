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

## Run 3 (16 Dec 2026): `offset_run3.py`

Pete approved run 3 on 16 Dec 2026 ("Approve"): practices other than trees (part 2 of the heat job: mulch, residue; irrigation as evidence only), ΔT up to 3 °C, on stream B's bands. An attempt on 9 Dec 2026 with `offset_m.py` stopped because the cc4a-hazards dekad stage was being rebuilt.

`offset_m.py` (runs 1 and 2) is kept as it was. It no longer matches the loss rows: it counts Tmax-only degree days on a fixed 12 °C daily range, in the crop-table heat windows, at k 0.01 for every crop. `offset_run3.py` follows the rows as they stand:
- **Stores:** cc4a-hazards calendar v7 and its dekads (Kenya calendar 0d8698cd7f05a252, dekads b1a8c8663cc28490; Sahel 15aaaa53f19caaea, 867ec06078cb50f8), read only with zarr; Tmin corrected by its own offset (cc4a-hazards decision 0027).
- **Loss:** each crop's heat row in `data/loss_functions.csv` (form, base, k central and high, groundnut two-slope), over the row's window in whole dekads from the calendar's sowing dekad, as `../loss_defined_tiers/season_dd_bands.py`. Rice uses the calendar heat window, as its row names. Maize follows its row of 16 Dec 2026 (decision 0018, Pete: "Cap at cycle"): sowing to min(150 days, calendar cycle), a dekad counting when its midpoint falls inside, as `season_dd_bands.py days=0,150` and the cc4a-hazards seasons stage v4. For rows with a `valid_metric_max` (maize, 120 degree days) the output gives the share of area-years, of control loss and of each m's avoided loss that comes from seasons above it.
- **Cooling:** every day's Tmax lowered by ΔT, Tmin unchanged (the 0015 rule cools the daily maximum); a sensitivity lowers Tmin too. The store keeps degree days only at fixed bases, so the cooled sum is rebuilt per dekad from the Tmax ladder (bin middles) and the dekad's mean Tmin, and applied to the stored degree days as a ratio. The output prints the rebuilt-to-stored ratio as a check.
- **Tiers:** today's T2 tiers in the row's tier window (how B built the bands); season-years inside B's band (p25-p75) for each tier, read from `data/hazard_loss_rule.csv` at run time; and the 0014 loss bands on the control loss.
- **ΔT:** 0.25, 0.5, 1, 2 and 3 °C by default; `OFFSET_DT` (JSON map of label to ΔT list) overrides.

Run from the cc4a-hazards folder's virtual environment:

    <cc4a-hazards>/.venv/bin/python -I offset_run3.py <dekads.zarr> <calendar.zarr> <spam2020V1r2_SSA_A_TA.csv> <kenya|sahel> <out.txt> [crops]

Run of 16 Dec 2026 on cc4a-evidence 2134e4e (B's v7 bands): output in OneDrive, `Heat buffering evidence/offset-run3-kenya-2026-12-16.txt` and `offset-run3-sahel-2026-12-16.txt`, with the note `A2-heat-run3-2026-12-16.md`. Those two files also hold `maize` and `maize_cycle` sections from before the maize ruling of 16 Dec; they are not used. The maize preview of 16 Dec (sowing to 150 days, not cut at the cycle; superseded) is in `offset-run3-kenya-maize150-PREVIEW-2026-12-16.txt` and `offset-run3-sahel-maize150-PREVIEW-2026-12-16.txt`.

Maize rerun of 17 Dec 2026 on cc4a-evidence 8a18186 (capped window and maize bands of da8aae5): `offset-run3-kenya-maize-capped-2026-12-17.txt` and `offset-run3-sahel-maize-capped-2026-12-17.txt`, with the note `A2-heat-run3-maize-capped-2026-12-17.md`. Sahel maize stays in, flagged Pending expert review (Pete, 17 Dec 2026: "Keep, flag"; caveat in decision 0018).

Legume rerun of 23 Dec 2026 on cc4a-evidence c74107c (decision 0026, C2.2 legume; orchestrator request): soybean added to `offset_run3.py` (whole cycle, base 30 °C, stream B's row and bands). Common bean's heat row is piecewise in window mean temperature, which `offset_run3.py` does not handle, so `offset_run3_bean.py` runs it on the same stores, calendar, window construction and weights: Tmax lowered by ΔT moves the daily mean by ΔT / 2 ("both" moves it by ΔT). Lentil has no season in the v7 calendars and no 32 °C degree-day base in the dekads, so it is not run. Output in OneDrive, `Heat buffering evidence/offset-run3-legumes-{kenya,sahel}-2026-12-23.txt`.
