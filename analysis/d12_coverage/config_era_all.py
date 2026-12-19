"""Paths, parameters and mappings for the all-ERA extension of D12 (decision 0008, point 12).

Every method choice here is Pending expert review. ERA is CC BY 4.0 (release 2026.1); outputs
still go to OneDrive next to D12 until Pete decides on publication.
"""

from pathlib import Path

import config as C

ERA_DIR = Path("/Users/pstewarda/Documents/rprojects/common_data/era/data")
# ERA release version=2026.1, downloaded 3 Dec 2026 by one anonymous HTTPS GET from
# https://digital-atlas.s3.amazonaws.com/era/data/releases/version=2026.1/era_compiled.parquet
# into its own folder (decision 0011 point 1). md5 matches the release manifest. Untrusted data:
# read as a table only. Cell-identical to the pipeline copy A1 used.
ERA_AG = ERA_DIR / "release_2026.1" / "era_compiled.parquet"
ERA_AG_MD5 = "71f2921bea00d5fe5a72e29ed09295e5"
ERA_AG_SHA = "b3439c73932b1ba517222088280b9c0ec71469a58b68e9c39ae52839c50ecf03"
ERA_AG_SHAPE = (199096, 138)
ERA_LS = ERA_DIR / "era_compiled_ls-v1.0-mh_2025-03-19.2-sc_2025_01_30.1-ie_2025_05_09.2-2025-05-09.1.parquet"
ERA_LS_SHA = "c017e4166d70b1aed857d60018909fdaddde7589f24f36f15259e407ecd86a85"
ERA_LS_SHAPE = (6535, 138)
# ERA issue #94 corrected source (published by ERA 24 Nov 2026; Pete: "Yes, use flagged").
ISSUE94_JSON = Path("/Users/pstewarda/Documents/rprojects/_era-review/issue94-dates-2026-11-23/release/"
                    "agronomic_majestic-hippo-2020-2025-04-11.1_industrious-elephant-2023-2025-05-09.2_issue94-2026-11-23.json")
ISSUE94_SHA = "c02bace9352800d7f3c6c07303753efe36b2e5dce52728dc70ae03249da1f0cb"
ISSUE94_HOLD_CODES = {"DK0117"}  # planting dates on hold: no date, no estimate (ERA hold rule)
ERA_RELEASE = "2026.1"
ERA_LICENCE = "CC-BY-4.0"

# Next to (not inside) the LTE evidence folder: these rows are ERA 2026.1 (CC BY 4.0), not LTE data.
OUT = C.LTE_DIR.parent / "d12_era_all"
CLIMATE = OUT / "climate"
CLIMATE_CELLS = OUT / "climate_2015_2024"

# Sub-Saharan Africa: World Bank region (ISO 3166-1 alpha-3).
SSA = set("AGO BEN BWA BFA BDI CPV CMR CAF TCD COM COD COG CIV DJI GNQ ERI SWZ ETH GAB GMB GHA GIN "
          "GNB KEN LSO LBR MDG MWI MLI MRT MUS MOZ NAM NER NGA RWA STP SEN SYC SLE SOM ZAF SSD SDN "
          "TZA TGO UGA ZMB ZWE".split())

# CC4A practice -> era-aom leaf codes found in ERA `plist` (treatment codes absent from the
# control). From the systematic-review vocabulary (CC4A_Systematic_review
# catalogues/vocab_practices.csv, read-only), split for the CC4A register:
# green manure -> C2.1; mulch and no-till or min-till -> C2.2 (decision 0020, Pete 18 Dec 2026:
# C2.1 is living cover only; mulch was C2.1 here before).
PRACTICE_CODES = {
    "C1.1": {"b13"},  # AWD
    # C1.2: ERA has no DSR or SRI code (b15 does not exist in era_master_codes 2025-05-12). SRI
    # appears only as treatment text under b37 (deficit irrigation) in AG0108 (Tanzania, irrigated).
    "C1.2": set(),
    "C2.1": {"b11.1", "b11.2", "b11.3", "b12.1", "b12.2", "b12.3"},
    "C2.2": {"b38", "b39", "b27", "b27.1", "b27.2", "b27.3"},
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

# C2.1 sub-practices (decision 0020): ERA green manure "in time" is off-season rotation cover (C2.1a);
# relay and "in space" green manure are in-season cover (C2.1b). Pete, 18 Dec 2026, "Split and re-estimate
# (Recommended)": e03 and e04 add C2.1a and C2.1b rows (practice_id = the sub-practice) beside the C2.1 rows;
# comparisons carrying both kinds ("both") count only under C2.1. Pending expert review.
C21_SUB_PRACTICE = {"b11.1": "C2.1a", "b12.1": "C2.1a",
                    "b11.2": "C2.1b", "b11.3": "C2.1b", "b12.2": "C2.1b", "b12.3": "C2.1b"}
C21_SPLIT = ("C2.1a", "C2.1b")
TILLAGE = {"b38", "b39"}
# Green manure (b11*, b12*) bundled with mulch or tillage counts under C2.2 only (e01 practices()).
# Pete, 18 Dec 2026, "C2.2 only, flagged (Recommended)": the living-cover part cannot be separated from
# the mulch effect in these trials. Added to practice_note of such rows (decision 0020).
C22_GREEN_MANURE_NOTE = "green manure in bundle, counted under C2.2 only (decision 0020, Pending expert review)"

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

# --- Season dates (decision 0011; all Pending expert review) -------------------------
PRE_CHIRPS = "1981-01-01"     # CHIRPS v3 starts here; earlier windows get no tier
PRECISE_DAYS = 7              # ERA: ranges <= 7 days count as precise when deriving cycle norms
CYCLE_DERIVE_MIN = 30         # ERA: seasons < 30 days are dropped when deriving norms
CYCLE_MIN_ROWS = 5            # ERA: a crop norm needs >= 5 rows
CYCLE_SHORT = 50              # ERA: seasons <= 50 days are date errors
CYCLE_REL_DIFF = 0.6          # ERA: > 60 % from the crop norm is a suspected date error
DEFAULT_CYCLE = 120           # crops without a norm (flagged cycle_default)
WIDE_DAYS = 30                # plant_range_wide flag
YEAR_CONFLICT = 2             # |planting year - M.Year.Start| >= 2 -> date_year_conflict
# Rainfall onset (ERA est_pday_rain / SLen): ranges >= 20 days; scan Plant.Start-5 .. Plant.End;
# day after the first 3-day sum > 30 mm; must fall inside the reported range.
ONSET_MIN_RANGE = 20
ONSET_DAYS_BEFORE = 5
ONSET_WIDTH = 3
ONSET_MM = 30.0
ONSET_SPREAD = 14             # narrowed planting range: onset .. onset + 14 (clipped to Plant.End)

# Comparisons already in D12 (ERA LTE package, Sadore) are excluded by ERA study Code and site.
MULTI_MIN_SEASONS = 3  # groups with >= 3 seasons go to the within-group m (needs 2 normal + 1 stress)

# Pooled meta-regression (after Steward et al. 2018, AGEE 251:194-202).
POOL_MIN_STUDIES = 3  # studies with a stress-tier season and studies with a normal season

ISSUE94_DATES = OUT / "issue94_dates.csv"
