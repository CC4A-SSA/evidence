"""All-ERA step 6: search-log rows for the ERA source, one per practice x commodity group x hazard.

Schema: decision 0010 (stream A2, stream/adaptation-synth), table search_log in data/dictionary.csv.
Cells: every practice x commodity group with applies = yes in data/applicability.csv, x drought and
heat. Compound (hot_dry) seasons count under both hazards, as 0010 says.

Counts per cell, from the main run (decision 0011 dates, decision 0014 classes as in 0022):
- n_found = n_screened: ERA comparisons (study x site x treatment x control) screened, i.e. SSA,
  yield (or livestock productivity), with the practice's ERA code in the contrast, crops in the group;
- n_included: ERA studies whose comparisons enter a measured m or a pooled estimate for the hazard.
outcome (provisional until rows enter the evidence register; the orchestrator decides):
- evidence: >= 1 measured within-trial m (within-site stress contrast);
- partial: a pooled estimate only (stress contrast between sites, study random effect), or
  stress seasons that are classified but not estimable;
- searched_no_evidence: nothing classified for the hazard.

Writes OUT/search_log_era.csv (internal, for A2 / the orchestrator to merge into data/search_log.csv).
Run:  python -I e06_era_search_log.py
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import config as C  # noqa: E402
import config_era_all as E  # noqa: E402

SEARCH_ID = "SL-A3-ERA-2026.1"
RUN_DATE = "2026-12-23"  # rerun on the 0014 classes (decision 0022)
LIVESTOCK = {"Cattle (Meat)": "cattle", "Cattle (Milk)": "cattle", "Sheep (Meat)": "sheep_goats",
             "Sheep (Wool)": "sheep_goats", "Goat (Meat)": "sheep_goats", "Goat (Milk)": "sheep_goats",
             "Camel (Milk)": "camels", "Camel (Meat)": "camels"}
# ERA crop products with no CC4A commodity row: grouped for the search log only (they are screened, not
# used: no Stream B thresholds).
EXTRA_GROUP = {
    "sugar_crop": ["Sugar Cane (Cane)"],
    "fruit": ["Grape (Wine)", "Banana (Ripe Sweet)", "Orange"],
    "perennial_tree_crop": ["Coffee Robusta (Pods)", "Cocoa or Cacao", "Cocoa or Cacao (Pods)", "Cocoa or Cacao (Beans)"],
    "fibre": ["Cotton (Seed)", "Cotton (Lint or Fibre)", "Roselle or Hibiscus (Fibre)"],
    "cereal": ["Teff", "Finger Millet", "Durum Wheat", "Oats", "Maize-Sorghum"],
    "legume": ["Long Bean", "Mung Bean or Green Gram", "Peas", "Broad or Fava Bean", "Lupin"],
    "vegetable": ["Ginger", "Tomato (Total Yield)", "Tomato (Marketable Yield)", "Tomato (Non-marketable Yield)",
                  "Eggplant", "Onion and Shallot (Total Yield)", "Onion and Shallot (Marketable Yield)", "Cucumber",
                  "Fluted Pumpkin", "Garlic", "Cabbage", "Okra", "Pepper (Fruit)", "African Nightshade",
                  "Capsicum or Bell Pepper", "Carrot", "Scallions, Green Onions or Spring Onions", "Swiss Chard",
                  "Cassava or Yuca (Leaf)", "Sweet Potato (Leaf)"],
    "root_tuber": ["Yautia or New Cocoyam"],
    "oilseed": ["Jatropha (Seed)", "Sunflower (Seed)"],
    "other_crop": ["Fodder (Trees)", "Napier Grass", "Patula Pine", "Gum Arabic", "Faidherbia albida (Wood)",
                   "Leucaena leucocephala (Wood)", "Cardamom", "Pepper (Seed)"],
}
EXTRA = {prod: g for g, prods in EXTRA_GROUP.items() for prod in prods}
NO_CODE = {
    "C4.1": "ERA has no code for enhanced rock weathering (b32 liming is not ERW); nothing to screen.",
    "C1.2": ("ERA has no DSR or SRI code (b15 does not exist in era_master_codes 2025-05-12). SRI appears only as "
             "treatment text under b37 deficit irrigation in AG0108 (Materu 2018, Tanzania, 2 irrigated seasons, "
             "6 rows): irrigated, so no drought tier, and rice heat thresholds are unusable (cc4a-hazards 0007)."),
}


def main():
    app = pd.read_csv(C.REPO / "data" / "applicability.csv")
    app = app[app["applies"].eq("yes")]
    grp = pd.read_csv(C.REPO / "data" / "commodities.csv").query("kind == 'crop'").set_index("commodity")["commodity_group"]
    scr = pd.read_csv(E.OUT / "screen.csv", low_memory=False)
    scr["group"] = scr["commodity"].map(grp)
    scr["group"] = scr["group"].fillna(scr["Product"].map(EXTRA))
    scr.loc[scr["dataset"].eq("era_compiled_ls"), "group"] = scr["Product"].map(LIVESTOCK)
    scr["comparison"] = (scr["Code"].astype(str) + "|" + scr["Site.ID"].astype(str) + "|"
                         + scr["T.Descrip"].astype(str) + "|" + scr["C.Descrip"].astype(str))
    cov = pd.read_csv(E.OUT / "coverage_era_all.csv")
    cov["group"] = cov["commodity"].map(grp)
    comp = pd.read_csv(E.OUT / "comparisons.csv")
    comp["group"] = comp["commodity"].map(grp)
    tr = pd.read_csv(E.OUT / "comparison_estimates.csv")
    pin = pd.read_csv(E.OUT / "pooled_input_single.csv")
    po = pd.read_csv(E.OUT / "pooled_estimates_single.csv")
    unmapped = scr[scr["group"].isna()]

    rows = []
    for a in app.itertuples(index=False):
        pid, g = a.practice_id, a.commodity_group
        codes = "|".join(sorted(E.PRACTICE_CODES.get(pid, set()))) or "none"
        s = scr[(scr["practice_id"] == pid) & (scr["group"] == g)]
        reasons = s.loc[~s["usable"], "reason"].value_counts()
        for hz in ("drought", "heat"):
            hzs = [hz, "hot_dry"]
            c = cov[(cov["practice_id"] == pid) & (cov["group"] == g) & cov["hazard"].isin(hzs)]
            m = tr[(tr["practice_id"] == pid) & (tr["crop"].map(grp) == g) & tr["hazard"].isin(hzs)
                   & tr["estimable"].astype(bool)]
            pok = po[(po["practice_id"] == pid) & (po["crop"].map(grp) == g) & po["hazard"].isin(hzs) & po["pooled"]]
            used = set(m["group_id"])
            for _, p in pok.iterrows():
                pi = pin[(pin["practice_id"] == pid) & (pin["commodity"] == p["crop"])
                         & pin["hazard"].isin(["normal", p["hazard"]])]
                used |= set(pi["group_id"])
            n_inc = comp.loc[comp["group_id"].isin(used), "Code"].nunique()
            status = set(c["status"])
            outcome = ("evidence" if "measured" in status else
                       "partial" if status & {"pooled", "seasons_only"} else "searched_no_evidence")
            if pid in NO_CODE:
                note = NO_CODE[pid]
            elif len(s) == 0:
                note = "No ERA comparison with this practice code for crops in this group in SSA."
            else:
                note = (f"ERA rows screened {len(s)}, usable {int(s['usable'].sum())}; comparisons usable "
                        f"{comp[(comp['practice_id'] == pid) & (comp['group'] == g)]['group_id'].nunique()}; "
                        f"{hz}/hot_dry stress seasons at central window {int(c['stress_seasons_central'].sum())}, "
                        f"date-stable {int(c['stress_seasons_date_stable'].sum())}; cell status "
                        f"{'/'.join(sorted(status)) or 'none'}. Not used: "
                        + "; ".join(f"{k} {v}" for k, v in reasons.head(5).items()) + ".")
            if outcome == "partial" and "measured" not in status:
                note += (" Partial: pooled across studies (between-site stress contrast)" if "pooled" in status
                         else " Partial: stress seasons classified but no estimable m or pooled tier")
                note += "."
            rows.append({
                "search_id": SEARCH_ID, "practice_id": pid, "commodity": g, "hazard": hz, "source": "era",
                "query": (f"ERA release 2026.1 era_compiled (CC BY 4.0, md5 {E.ERA_AG_MD5[:8]}) and era_compiled_ls: "
                          f"World Bank SSA, Out.SubInd = Crop Yield (livestock: Out.Pillar = Productivity), "
                          f"plist contains {codes}; dates per decision 0011, classes and tiers per decisions 0014 and 0022; "
                          f"comparisons already in D12 excluded"),
                "date": RUN_DATE, "n_found": s["comparison"].nunique(), "n_screened": s["comparison"].nunique(),
                "n_included": n_inc, "seed_recall": "none", "outcome": outcome,
                "notes": note + " Outcome provisional (Pending expert review; stream A3, d12_era_all).",
            })
    out = pd.DataFrame(rows)
    out.to_csv(E.OUT / "search_log_era.csv", index=False)
    print(out.groupby(["hazard", "outcome"]).size().unstack(fill_value=0).to_string())
    if len(unmapped):
        print("screened rows with no CC4A commodity group (not in any cell):",
              unmapped["commodity"].value_counts().head(15).to_dict())


if __name__ == "__main__":
    main()
