"""Paths, parameters and mappings for the D12 coverage analysis (decision 0008).

All method parameters marked PENDING are placeholders, Pending expert review.
The ERA LTE inputs are read-only and internal: outputs go to OneDrive, never to git.
"""

from pathlib import Path

ERA_PKG = Path(
    "/Users/pstewarda/Documents/rprojects/ERA_ltes/audit_2026-11-02/"
    "post_kabete_recovery/michel_package/comparison_seasons_for_Michel.csv"
)
REPO = Path(__file__).resolve().parents[2]
STATIONS = Path(
    "/Users/pstewarda/Documents/rprojects/cc4a-hazards/data/inputs/station_offsets_2015_2024.csv"
)
LTE_DIR = Path(
    "/Users/pstewarda/Library/CloudStorage/OneDrive-CGIAR/Gates Carbon Credits for Adaptation/"
    "Technical Development/Adaptation & Production Benefits/LTE evidence"
)
OUT = LTE_DIR / "d12"
CLIMATE = OUT / "climate"

# --- Stream B (cc4a-evidence main) -------------------------------------------------
# Drought tiers: season rain / requirement (decision 0001).
DROUGHT_EDGES = {"moderate": 1.0, "severe": 0.8, "extreme": 0.6}
# Heat window per crop from cc4a-hazards decision 0007 (midpoints of the ranges), in
# days after sowing: (start, length). None = whole season (roots and tubers).
HEAT_WINDOW = {"maize": (52, 57), "sorghum": (42, 55), "rice": (95, 55), "cassava": None,
               # Pearl millet: 0007 reproductive window, start 44-82 and length 30-73 days ->
               # midpoints 63 and 52 (rounded up); clipped at the season window's end.
               "pearl_millet": (63, 52)}
# Rice heat thresholds (26/28/30 C) are unusable (cc4a-hazards 0007 open point 1).
# Cassava: whole-year window above 27 C on ~357 of 365 days at Ibadan, so every season is
# "moderate" (a chronic constant, not a hazard); left unclassified, as for rice.
HEAT_UNCLASSIFIED = {"rice", "cassava"}
# A site whose heat tier is the same non-"none" tier in every season (e.g. pearl millet at
# Sadore, heat_moderate_c 29 C under a 30-40 C season Tmax) has no heat contrast: its heat
# tier is set to "unclassified" with heat_not_informative = True, per temperature variant
# (orchestrator, 2 Dec 2026). Drought is then classified alone.
# OFF: it does not fire at Sadore (tiers vary between moderate and severe) but would change
# five ERA sites (Embu, Ibadan LTE0124, Gampela, Kouve, Akola); that is a separate decision.
HEAT_CONSTANT_NOT_INFORMATIVE = False

# --- Heat day rule and hot_dry class: evidence-repo decision 0009 (draft, Stream B,
# stream/hazard c0c0e3f), Pending expert review ----------------------------------------
HEAT_MODERATE_SHARE = 0.10  # share of window days above heat_moderate_c (rounded up)
HEAT_MODERATE_MIN_DAYS = 3  # and at least this many days
HEAT_SEVERE_DAYS = 5  # days above heat_severe_c
HEAT_EXTREME_DAYS = 5  # days above heat_extreme_c (after Gourdji et al. 2013)
COMPOUND_RULE = "0009_hot_dry"  # hot_dry: >= moderate on both; tier = higher of the two

# --- Estimator ------------------------------------------------------------------------
MIN_NORMAL = 2
MIN_TIER = 1
MIN_LC = 0.10  # m not reported when the control loses < 10 %
MIN_LC_POOL = 0.20  # m from trials with L_C < 20 % is listed but kept out of the cell median (unstable ratio)
N_BOOT = 2000
SEED = 20261130
DESCRIPTIVE_BELOW_TRIALS = 3

# --- Comparison -> CC4A practice (by ERA group id suffix) ---------------------------
# Value: (practice_id, note). Groups not listed are "none" (not a CC4A contrast).
PRACTICE = {
    # Kabete residue return within nutrient regime: residue component of C2.2
    **{g: ("C2.2", "residue return vs removal, same nutrient regime")
       for g in ["3ff18c", "6fb277", "75b0a8", "889b56", "948b56", "94e328", "a60087", "bfaf0b", "f2e158"]},
    "a0668a": ("C2.2", "rip-line + residue vs mouldboard, residue removed"),
    "cf54dd": ("C2.2", "direct seeding + residue vs mouldboard, residue removed"),
    "2e2c41": ("C2.2", "basins + residue vs mouldboard, residue removed"),
    "5e92af": ("C2.2", "direct seeding + residue vs mouldboard, residue removed"),
    "5ce9a8": ("within", "basins vs direct seeding: two C2.2 variants"),
    "68d63c": ("C2.2", "no-till + residue vs ox-plough"),
    "83a28d": ("C2.2", "reduced tillage (no harrowing) vs plough + harrow; weak contrast"),
    "06c726": ("C2.2", "no-till: surface residue vs residue removed"),
    "efb806": ("C2.2", "no-till + residue vs mouldboard + surface mulch (tillage contrast)"),
    "472f9f": ("within", "NT + residue + chisel vs NT + residue"),
    "78efe2": ("C2.2", "replaced surface mulch vs incorporated residue under mouldboard (was C2.1; decision 0020)"),
    "00bc77": ("none", "disc + rotary vs mouldboard: not reduced tillage"),
    "be52b5": ("none", "contour ridges"),
    "67c7e5": ("C2.2", "residue mulch (+N); supplemental irrigation (was C2.1; decision 0020)"),
    "8ea6fb": ("C2.2", "residue mulch (-N); supplemental irrigation (was C2.1; decision 0020)"),
    "8b140a": ("C3.2", "Leucaena alleys + NPK vs no trees + NPK"),
    "dcbf8a": ("C3.2", "Leucaena alley cropping vs natural regrowth"),
    "ca9ecf": ("C2.2", "Piliostigma branch surface mulch vs no input; brought-in shrub mulch, flagged (was C2.1; decision 0020)"),
    "6cd71f": ("C2.2", "zero tillage vs conventional (rice, India)"),
    "146542": ("C2.2", "reduced tillage + herbicide vs conventional (India)"),
    "b7f8d1": ("C2.2", "reduced tillage vs conventional (India)"),
    "0b1d65": ("C2.2", "maize stover input 1.2 t C (residue input, no tillage contrast)"),
    "da1dbb": ("C2.2", "maize stover input 4 t C (residue input, no tillage contrast)"),
}

# --- LTE -> trial_id (A1 trial_ids.csv; new ones added there as provisional) -------
TRIAL = {
    "Kabete_1976": "TR-KABETE-1976", "LTE0009": "TR-AWASSA-1996", "LTE0022": "TR-ZIMUTO-2004",
    "LTE0031": "TR-MACHANGA-2012", "LTE0059": "TR-EMBU-2002", "LTE0065": "TR-MONZE-2005",
    "LTE0071": "TR-MELKASSA-2011", "LTE0098": "TR-IBADAN-1976", "LTE0113": "TR-MBITA-2005",
    "LTE0114": "TR-MBITA-2005", "LTE0123": "TR-IBADAN-2000", "LTE0124": "TR-IBADAN-1989",
    "LTE0128": "TR-IBADAN-1980", "LTE0140": "TR-KATUMANI-GM-1990", "LTE0141": "TR-KATUMANI-NP-1990",
    "LTE0170": "TR-GAMPELA-2007", "LTE0177": "TR-KOUVE-1983", "LTE0204": "TR-ALMORA-2001",
    "LTE0216": "TR-AKOLA-2004", "LTE0222": "TR-BALLOWAL-2000", "LTE0223": "TR-LUDHIANA-1984",
    "LTE0226": "TR-PALAMPUR-1995", "LTE0239": "TR-JABALPUR-1990",
}
INDIA = {"LTE0204", "LTE0216", "LTE0222", "LTE0223", "LTE0226", "LTE0239"}
IRRIGATED_NO_DROUGHT = {"LTE0113", "LTE0114"}  # Mbita: supplemental irrigation, all arms
CROP = {"Maize": "maize", "Sorghum": "sorghum", "Rice": "rice", "Cassava": "cassava"}

# --- Open (non-ERA) trials ------------------------------------------------------------
# ICRISAT Sadore long-term millet trial, open data doi:10.21421/D2/AVKD0T (CC BY 4.0),
# downloaded 2 Dec 2026. Untrusted data: read as a table only. Codes are undocumented;
# the inferences below are Pending expert review (Bado et al. 2022 design; R03 asks).
SADORE = {
    "table": LTE_DIR / "open_data" / "R03_sadore" / "sadore_data.tab",
    "sha256": "1108cb2c28cbd6be5c4217dffe34375420c5cae787c7d864a57a00dc509fdd57",
    "lte_id": "OPEN-SADORE",
    "trial_id": "TR-SADORE-1986",
    "lat": 13.258, "lon": 2.304,  # centre of the Dataverse bounding box
    "crop": "pearl_millet",
    "practice_id": "C2.2",  # residue mulch; was C2.1 (decision 0020)
    "residue_col": "Croprotation",  # inferred: the residue-mulch split, mislabelled
    "residue_codes": {"CR1": 2, "CR0": 1},  # inferred from means (622 vs 458 kg/ha)
    "n_codes": {2: "N1", 1: "N0"},  # inferred from means (613 vs 467 kg/ha)
    # Sowing: no dates recorded. Bado et al. 2022: sown "after 20 mm of rain". Onset as
    # Sivakumar (1988): first day from 1 May when 3-day CHIRPS rain reaches 20 mm; the
    # 30-day dry-spell condition is not applied (the trial sowed on the 20 mm event).
    "onset_from": (5, 1), "onset_mm": 20.0, "onset_days": 3,
    # Season window: sowing + 90 days (Bado 2022: rainy season about 90 days). PENDING.
    "cycle_days": 90,
}
TRIAL["OPEN-SADORE"] = SADORE["trial_id"]
# Trials whose estimates rest on inferred codes: marked "+prov" on the coverage map.
PROVISIONAL_TRIALS = {SADORE["trial_id"]: "inferred treatment codes, Pending expert review",
                      # decision 0020 (Pete, 18 Dec 2026, "Apply as proposed"): kept in C2.2 and flagged
                      "TR-GAMPELA-2007": "brought-in shrub branch mulch (Piliostigma), not the field's own residue "
                                         "and no tillage contrast (decision 0020), Pending expert review"}
# Candidate-register sites whose data are now in the pipeline (not shown as "no data yet").
CANDIDATES_IN_PIPELINE = ("ICRISAT Sadoré",)
