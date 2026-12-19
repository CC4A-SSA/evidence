# 0021 The yield benefit is not capped in the central run; cells above a zone yield frontier are flagged, and a cap is a sensitivity run

**Status:** Draft, 19 Dec 2026, written by stream C and filed as Draft on Pete's ruling of 19 Dec 2026. It closes Open point 6 of decision 0019. Four rulings by Pete, given on question cards in the orchestrator session:

1. 18 Dec 2026, cap policy: **"Uncapped, flag, test cap (Recommended)"**. The central run is uncapped; cells where the gain exceeds attainable yield are flagged; a cap is run only as a sensitivity test. That ruling named Gerber attainable yield for ten crops and a MapSPAM zone percentile for the rest as the flag sources.
2. 18 Dec 2026, download of the Gerber attainable-yield layers by stream C: **"Yes, C may download (Recommended)"**.
3. 19 Dec 2026, flag rule: **"Zone 95th for all crops (Recommended)"**. One rule for every crop: the 95th percentile of rainfed MapSPAM yield per crop and zone. Gerber is used only as the sensitivity cap for its ten crops. **This replaces the two-source flag in ruling 1**; both rulings are kept here, in order.
4. 19 Dec 2026, filing: **"File as Draft now (Recommended)"**, with the open points below.

Everything not in a ruling is proposed and **Pending expert review**. Not legal advice.

## Context

Decision 0019 gives the production benefit as `(A − B) × (1 − E[L])` with `A = B(1 + p)`. A fixed percentage gain on a cell that already yields well can push `A` past what any field in that region reaches. Decision 0019 planned to cap `A` at attainable yield from GAEZ v4. FAO's catalogue gives GAEZ v4 as CC BY-NC-SA 4.0 (the version is unresolved: a documentation snippet says 3.0 IGO). The CC BY 4.0 release of our outputs cannot be share-alike or non-commercial. The licence text is silent on numbers used in a calculation, so whether a cap value makes the result an adaptation is a question for expert review, and for FAO. It is avoided here by not using GAEZ.

Decision 0004 handles the same kind of problem for dry pixels: flag where `E[L] > 0.5`, run a 0.5 cap as a sensitivity test, do not cap the central run.

## Decision

### 1. Central run: uncapped (ruled)

`A = B(1 + p)` with no ceiling. The production benefit is as in decision 0019 point 4.

### 2. Flag: zone 95th percentile, every crop (ruled)

A cell and crop is **flagged** where `B(1 + p)` exceeds the 95th percentile of rainfed MapSPAM 2020 yield for that crop within the cell's zone (point 4). The flag is a column in the layer. Flagged cells keep their uncapped value in the central run. Reports give the share of cells and of production benefit that are flagged, per crop.

### 3. Cap run: sensitivity only, Gerber layers for ten crops (ruled; details proposed)

The sensitivity run sets `A = min(B(1 + p), Y_att)` for the ten crops in the Gerber et al. (2024) attainable-yield layers (maize, sorghum, wheat, rice, soybean, cassava, barley, sugarcane, oil palm, rapeseed), and reports the change in total production benefit per crop. It is not a central result and not in the headline. No cap run is ruled for other crops.

- Source: Zenodo record 10234041, `AttainableYieldLayers.zip` (124,508,340 bytes), DOI 10.5281/zenodo.10234041, licence **CC BY 4.0** as stated on the record (record read 18 Dec 2026). Fetched 18 Dec 2026. sha256 `d882b69dfe9e53d39ba450cbca55c00aeab319b236a19e4685a168c743f7f2b7`; the md5 matches the record. The files are kept outside this repository.
- What it is (Europe PMC full text of the paper, read by a research agent through a page summariser, not by me): attainable yield is the 95th percentile (tau = 0.95) of observed regional yield, fitted each year by quantile regression on a continuous surface of growing degree days, precipitation, irrigated fraction, soil properties and slope. It uses no discrete climate bins. It is an observed-yield frontier, not a crop-model potential. The Discussion says the method may overestimate yield gaps in Africa (limited rooting depth), and that top-down ceilings can also fall below local production.
- Tested 18 Dec 2026: 801 GeoTIFFs, 10 crops × 40 years (1973–2012; the record abstract says 1975–2010). Only 2010 and 2012 were opened. Each is a 4320 × 2160 grid (5 arc-minutes, EPSG:4326, global), float64, NaN as no data, no unit tag; values read as t/ha.
- Our commodities that map to the ten crops are those listed above. Not covered: pearl millet, groundnut, cowpea, banana, coffee and the rest.
- Sub-Saharan Africa coverage, 2010 (cells with attainable yield above zero; median and maximum, t/ha as published; SSA is lon −20 to 52, lat −35 to 20; a zero is a cell with no cropland for that crop):

| Crop | SSA cells > 0 | Median | Maximum |
|---|---|---|---|
| Maize | 227,936 | 5.22 | 11.54 |
| Sorghum | 171,289 | 2.10 | 8.45 |
| Rice | 174,724 | 5.32 | 8.92 |
| Wheat | 95,022 | 4.13 | 6.26 |
| Soybean | 47,884 | 3.44 | 3.77 |
| Barley | 64,975 | 8.24 | 21.03 |
| Cassava | 181,319 | 20.29 | 146.59 |
| Sugarcane | 135,659 | 100.70 | 125.33 |
| Oil palm | 78,528 | 13.97 | 33.35 |
| Rapeseed | 5,753 | 2.72 | 2.72 |

- Against MapSPAM 2020 rainfed yield (share of SSA cells with a Gerber value where `Y(1 + p)` exceeds the 2010 attainable yield; cells with no Gerber value cannot be capped):

| Crop | Cells with Gerber value | p = 0 | +16 % | +31 % | +50 % | Median MapSPAM ÷ Gerber |
|---|---|---|---|---|---|---|
| Maize | 90 % | 1.4 % | 2.6 % | 4.0 % | 6.6 % | 0.21 |
| Rice | 76 % | 0.3 % | 0.9 % | 1.7 % | 2.7 % | 0.17 |
| Sugarcane | 59 % | 0.1 % | 0.5 % | 1.4 % | 2.6 % | 0.16 |
| Sorghum | 73 % | 4.7 % | 7.8 % | 11.7 % | 16.9 % | 0.30 |
| Cassava | 86 % | 6.5 % | 9.0 % | 12.7 % | 18.2 % | 0.42 |
| Oil palm | 81 % | 4.0 % | 6.1 % | 9.1 % | 14.9 % | 0.39 |
| Wheat | 37 % | 9.0 % | 11.6 % | 14.6 % | 20.1 % | 0.28 |
| Soybean | 33 % | 4.7 % | 7.3 % | 9.5 % | 11.7 % | 0.26 |
| Barley | 83 % | 1.9 % | 2.5 % | 3.2 % | 3.9 % | 0.07 |
| Rapeseed | 36 % | 13.6 % | 35.6 % | 62.1 % | 74.7 % | 0.83 |

  The gains tried (+16 % and +31 %, the two interim cover-crop figures; +50 %) sit around the table's own values (−4 % to +39 %). Rapeseed has only 2,436 MapSPAM cells and a median yield of 0.015 t/ha, so its figures mean little.
- Limits: the layers end in 2010 to 2012, our baseline is 2020. Cassava has outliers (2012 maximum 327.8 t/ha), so it needs a plausibility trim. The authors say gaps may be overestimated in Africa, so attainable yield may be too high there.

### 4. The zone percentile (ruled as a rule; zone map and values proposed)

- **Percentile: 95th**, the same level as the Gerber definition. Literature: Licker et al. (2010), Mueller et al. (2012) and van Ittersum et al. (2013) use or review a high percentile of observed yields within similar-climate zones as attainable yield. **I did not read any of the three** (paywalled or blocked), so the percentile each uses is unverified; a secondary source, not confirmed from the paper, says Mueller et al. used the 95th percentile in climate bins.
- **Zone:** the project's own agroclimatic zones (the cc4a-zones release v2026.12). **The rule has not yet been run on them.** The test below used a stand-in (Open point 1).
- **Layer:** MapSPAM 2020 v2.0 r2 rainfed yield (IFPRI 2024, DOI 10.7910/DVN/SWPENT), file `spam2020V2r2_global_yield.geotiff.zip` (97,329,519 bytes), obtained by Pete from Harvard Dataverse on 19 Dec 2026 because Dataverse asks for a guestbook entry before download. sha256 `472ede7d4b0de8dfe6527a90e1aff1cb6abaaa5a1f7316da47e7de317ff49750`. Terms: the Dataverse record carries the IFPRI Datasets Terms of Use (December 2019); its licence field is empty, and a CC BY 4.0 statement was not confirmed from the record. Only the rainfed layers were read; yields are kg/ha, divided by 1,000. The file is kept outside this repository.
- **Test result** (stand-in zones; share of cells flagged at each gain; about 5 % at p = 0 by construction):

| Crop group | p = 0 | +16 % | +31 % | +50 % |
|---|---|---|---|---|
| Median across 44 crops (rapeseed left out) | 5.0 % | 9.5 % | 13.9 % | 19.2 % |
| Maize | 4.9 % | 9.7 % | 14.7 % | 19.8 % |
| Sorghum | 5.0 % | 10.2 % | 14.2 % | 18.9 % |
| Pearl millet | 5.0 % | 9.1 % | 13.4 % | 21.5 % |
| Groundnut | 5.0 % | 9.0 % | 13.9 % | 20.8 % |
| Cowpea | 5.0 % | 9.4 % | 14.4 % | 19.5 % |
| Banana | 5.0 % | 8.1 % | 11.6 % | 16.0 % |
| Coffee | 4.9 % | 10.7 % | 17.1 % | 29.7 % |

  Sugar beet has no cells; rapeseed (2,436 cells) is unreliable. The percentile matters: at +16 % the 90th flags a median 17 % of cells (range 13 to 29 %) and the 99th a median 3 % (2 to 8 %). A single pooled sub-Saharan 95th percentile (no zones) flags a median 7.5 % at +16 % (5 to 14 %), a little below the zone figure of 9.5 % (7 to 15 %), so zones change the result only modestly.
- **The two sources are not the same threshold.** For the ten shared crops the Gerber value is above the zone 95th percentile of MapSPAM for maize (median ratio 1.7), rice (1.8), sugarcane (1.5), sorghum (1.2) and barley (2.6), and below it for cassava (0.94) and oil palm (0.87). This is why one rule was ruled, and why a Gerber cap run is not read against the flag counts.
- **Weakness.** Where most farmers sit far below the frontier, a percentile of observed yields sits low, so it flags about 5 % of cells before any gain is added and may be too strict where the gain is largest. This is why the output stays a flag, not a cap.

### 5. GAEZ v4 is not used

Its non-commercial share-alike terms do not fit a CC BY 4.0 release. Reopen only if FAO states, in writing, that a cap value used inside a calculation does not make the output an adaptation.

## What changes

| Who | What changes |
|---|---|
| Geospatial team | Drop the GAEZ cap from the central run; add the zone-95th flag column; run the Gerber sensitivity cap for its ten crops; choose the Gerber year and the cassava trim; set the minimum harvested area for a cell to count |
| Stream C | None to the tables. Decision 0019 Open point 6 points here |

## Open

1. **The zone map.** The test used the 16-class sub-Saharan Africa agro-ecological zone raster of HarvestChoice (AEZ16, 5 arc-minutes) as a stand-in. It was already on the author's disk, in a sibling project's data folder, with a readme dated 2015 and a "HarvestChoice User License, Version 2008-01". **Its licence has not been checked** for a public output, and it is not the project's zone map. Before this rule is final it is to be rerun on the project's own agroclimatic zones (the cc4a-zones release v2026.12). Only 6 to 13 zones held 20 or more cells for a crop in the test; smaller zones fell back to the pooled sub-Saharan percentile.
2. **Literature percentiles not read.** Licker et al. (2010), Mueller et al. (2012) and van Ittersum et al. (2013) are cited for the method only. The percentile each uses is **not read** and not verified. Gerber et al. (2024) was read only through a summariser.
3. **Flag counts are per cell, not area-weighted.** The harvested-area file was not downloaded. Counts include every cell with a positive rainfed yield, with no minimum area, so they may differ from shares of harvested area or production.
4. **Gerber coverage is thin for wheat and soybean.** About two thirds of their SSA cells have no Gerber value (37 % and 33 % have one), and rapeseed is similar (36 %), so the Gerber sensitivity cap leaves those cells uncapped.
5. **Gerber attainable yield for SSA** may be too high (the authors' own caution), and ends in 2010–2012. Whether to scale it is not decided.
6. **Licence of the GAEZ v4 portal terms** was not reachable; not needed while GAEZ is unused.

## References

Crossref-checked on 18 Dec 2026 (DOIs resolve with authors, year, journal and pages as written). Content read: Gerber et al. (Europe PMC full text, through a summariser; 19 Dec 2026). Licker et al., Mueller et al. and van Ittersum et al.: **not read**, only their records.

- Gerber JS, Ray DK, Makowski D, Butler EE, Mueller ND, West PC, Johnson JA, Polasky S, Samberg LH, Siebert S, Sloat L (2024). Global spatially explicit yield gap time trends reveal regions at risk of future crop yield stagnation. *Nature Food* 5(2): 125–135. <https://doi.org/10.1038/s43016-023-00913-8>
- Licker R, Johnston M, Foley JA, Barford C, Kucharik CJ, Monfreda C, Ramankutty N (2010). Mind the gap: how do climate and agricultural management explain the 'yield gap' of croplands around the world? *Global Ecology and Biogeography* 19(6): 769–782. <https://doi.org/10.1111/j.1466-8238.2010.00563.x> (percentile not read)
- Mueller ND, Gerber JS, Johnston M, Ray DK, Ramankutty N, Foley JA (2012). Closing yield gaps through nutrient and water management. *Nature* 490(7419): 254–257. <https://doi.org/10.1038/nature11420> (percentile not read)
- van Ittersum MK, Cassman KG, Grassini P, Wolf J, Tittonell P, Hochman Z (2013). Yield gap analysis with local to global relevance: a review. *Field Crops Research* 143: 4–17. <https://doi.org/10.1016/j.fcr.2012.09.009> (percentile not read)
- IFPRI (2024). Global Spatially-Disaggregated Crop Production Statistics Data for 2020 Version 2.0. Harvard Dataverse. <https://doi.org/10.7910/DVN/SWPENT>
- Decision 0004 (flag-then-test-cap for dry pixels) and decision 0019 (Open point 6).

Considered and not used: Aramburu-Merlos et al. (2024), *Nature Food* 5(8): 667–672, <https://doi.org/10.1038/s43016-024-01029-3> (GYGA gridded yield potential; maize, wheat and rice only; 372.5 MB).
