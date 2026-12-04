"""Paths, parameters and mappings for the all-ERA extension of D12 (decision 0008, point 12).

Every method choice here is Pending expert review. ERA is CC BY 4.0 (release 2026.1); outputs
still go to OneDrive next to D12 until Pete decides on publication.
"""

from pathlib import Path

import config as C

ERA_DIR = Path("/Users/pstewarda/Documents/rprojects/common_data/era/data")
# Local copies of the published ERA release version=2026.1 (era-data catalog/manifest.json,
# published 2 Jul 2026, licence CC-BY-4.0). Matched on rows x columns; the release manifest's
# checksums were not fetched.
ERA_AG = ERA_DIR / "era_compiled-v1.0-mh_2025-07-24.1-sc_2025_01_30.1-ie_2025_08_11.1-2025-10-24.1.parquet"
ERA_AG_SHA = "73351cf705f580b3a4c78a3f7479ce3ade2805f32c390116e2d959ca40c7f835"
ERA_AG_SHAPE = (199096, 138)
ERA_LS = ERA_DIR / "era_compiled_ls-v1.0-mh_2025-03-19.2-sc_2025_01_30.1-ie_2025_05_09.2-2025-05-09.1.parquet"
ERA_LS_SHA = "c017e4166d70b1aed857d60018909fdaddde7589f24f36f15259e407ecd86a85"
ERA_LS_SHAPE = (6535, 138)
ERA_RELEASE = "2026.1"
ERA_LICENCE = "CC-BY-4.0"

OUT = C.LTE_DIR / "d12_era_all"
CLIMATE = OUT / "climate"
CLIMATE_CELLS = OUT / "climate_2015_2024"

# Sub-Saharan Africa: World Bank region (ISO 3166-1 alpha-3).
SSA = set("AGO BEN BWA BFA BDI CPV CMR CAF TCD COM COD COG CIV DJI GNQ ERI SWZ ETH GAB GMB GHA GIN "
          "GNB KEN LSO LBR MDG MWI MLI MRT MUS MOZ NAM NER NGA RWA STP SEN SYC SLE SOM ZAF SSD SDN "
          "TZA TGO UGA ZMB ZWE".split())

# CC4A practice -> era-aom leaf codes found in ERA `plist` (treatment codes absent from the
# control). From the systematic-review vocabulary (CC4A_Systematic_review
# catalogues/vocab_practices.csv, read-only), split for the CC4A register:
# mulch or green manure without tillage codes -> C2.1; no-till or min-till -> C2.2.
PRACTICE_CODES = {
    "C1.1": {"b13"},  # AWD
    "C1.2": {"b15"},  # SRI; DSR has no leaf
    "C2.1": {"b11.1", "b11.2", "b11.3", "b12.1", "b12.2", "b12.3", "b27", "b27.1", "b27.2", "b27.3"},
    "C2.2": {"b38", "b39"},
    "C2.3": {"b28"},
    "C3.1": {"a8", "a8.1", "a1"},
    "C3.2": {"a3", "a4", "a4.1", "a14"},
    "C3.3": {"a12"},
    "C4.1": set(),  # ERW: no ERA leaf (b32 liming is not ERW)
    "G1.1": {"d11", "d12", "d17.1", "d17.2", "d17.3", "d18.1", "d18.2", "d18.3", "d20",
             "d22.1", "d22.2", "d22.3"},
    "G1.2": {"d16", "d19"},
    "G2.1": {"a11", "a22"},
}
TILLAGE = {"b38", "b39"}

# ERA Product -> CC4A commodity (crops with thresholds in crop_thresholds_inputs.csv).
CROP = {
    "Maize": "maize", "Sorghum": "sorghum", "Pearl Millet": "pearl_millet", "Rice": "rice",
    "Common Bean": "common_bean", "Cowpea": "cowpea", "Groundnut or Peanut": "groundnut",
    "Groundnut or Peanut (Pod)": "groundnut", "Pigeon Pea": "pigeon_pea", "Soybean": "soybean",
    "Bambara Nut": "bambara_groundnut", "Bambara Groundnut": "bambara_groundnut",
    "Cassava or Yuca": "cassava", "Potato": "potato", "Sweet Potato": "sweet_potato", "Yam": "yam",
    "Taro or Old Cocoyam or Arrowroot": "taro", "Banana": "banana",
    "Plantains and Cooking Banana": "banana", "Sesame Seed": "sesame", "Sunflower": "sunflower",
}

# Heat windows (days after sowing: start, length) for crops beyond D12's, from cc4a-hazards
# 0007 table midpoints, rounded up. None = whole season. Crops absent here (pigeon pea, taro,
# banana, sesame) have no window in 0007, so their heat tier is unclassified.
HEAT_WINDOW = {**C.HEAT_WINDOW,
               "common_bean": (38, 48), "cowpea": (40, 35), "groundnut": (45, 83),
               "soybean": (45, 78), "bambara_groundnut": (53, 80), "sunflower": (75, 55),
               "potato": None, "yam": None, "sweet_potato": None}
HEAT_UNCLASSIFIED = C.HEAT_UNCLASSIFIED | {"sweet_potato", "pigeon_pea", "taro", "banana", "sesame"}

# Season window: planting midpoint to harvest midpoint; without a usable harvest date, the
# crop's median planting-to-harvest days among SSA ERA yield rows that report both.
MIN_CYCLE, MAX_CYCLE = 40, 400
DEFAULT_CYCLE = 120  # crops with fewer than 10 rows reporting both dates

# Comparisons already in D12 (ERA LTE package, Sadore) are excluded by ERA study Code and site.
MULTI_MIN_SEASONS = 3  # groups with >= 3 seasons go to the within-group m (needs 2 normal + 1 stress)

# Pooled meta-regression (after Steward et al. 2018, AGEE 251:194-202).
POOL_MIN_STUDIES = 3  # studies with a stress-tier season and studies with a normal season
