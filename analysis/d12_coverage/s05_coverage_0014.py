"""Step 5 (0014): coverage map on the 0014 loss tiers, and the 0009 -> 0014 transition.

Coverage map: step 5 (s05_coverage.main) on the step 4 (0014) estimates in OUT/0014/. Practice x
crop cells of held crops (s03_classify_0014.HELD; none since maize was released on 17 Dec 2026) are
shown as "held". Trial rows flagged maize_heat_pending_review by step 4 (maize heat in the Sahel
run's box, Pending expert review under decision 0018, Pete 17 Dec 2026 "Keep, flag"; or a maize season
above the 120 DD valid range) are listed under provisional_trials ("+prov") with the reason. Trial rows flagged m_held_out by step 4
(single-season m above 1; Pete, 17 Dec 2026, "Keep out but log the decision") give no m to their cell:
the trial counts as seasons only and its m is listed under m_held_out ("m held out").

Transition (OUT/0014/transition_0009_0014.csv and transition_cells_0009_0014.csv):
- seasons: hazard class and tier under 0009 (step 3 and the step 4 class rule, from OUT/season_tiers.csv)
  against class and tier under 0014 (main), for the seasons that are not held;
- cells: practice x crop x hazard x tier cells of the D12 map whose status or m changes, for the crops
  that are not held. Old and new pooled m are not to be mixed (0014 point 6).
"""

import numpy as np
import pandas as pd

import config as C
import s05_coverage
from s03_classify_0014 import HELD, OUT
from s04_estimate import hazard_class


FOOTNOTE = ("+pre-81: the cell also holds heat-tier seasons from uncorrected ERA5-Land (before 1981), kept apart "
            "and not comparable. ~1SE: seasons enter or leave the cell when both temperature offsets (Tmax 0010, "
            "Tmin 0027) move by 1 SE.\n+prov: includes a trial with inferred treatment codes (Sadore), brought-in shrub mulch (Gampela), or maize "
            "heat Pending expert review (Sahel run's box, decision 0018; or a season above the 120 DD valid "
            "range). m held out: single-season m above 1, kept out of the tables (decision 0008 point 13).\n"
            "'unclassified' = tier not known.")


def main():
    t = pd.read_csv(OUT / "season_tiers_0014.csv")
    p = pd.read_csv(C.OUT / "paired_seasons.csv")
    hp = p[p["crop"].isin(HELD) & p["practice_id"].str.match(r"^[CG]\d")]
    held = {(a, b): HELD[b] for a, b in hp[["practice_id", "crop"]].drop_duplicates().itertuples(index=False)}
    s05_coverage.main(out=OUT, held=held, title_note="\n0014 loss tiers (B2 10/25/50 %); maize on the capped window",
                      flag_cols={"maize_heat_pending_review": "maize_heat_pending_review_reason"}, footnote=FOOTNOTE,
                      held_out_cols={"m_held_out": "m_held_out_reason"})

    old = pd.read_csv(C.OUT / "season_tiers.csv")
    hc = old.apply(hazard_class, axis=1, result_type="expand")
    old["class_0009"], old["tier_0009"] = hc[0], hc[1]
    m = t[~t["held"]].merge(old[["season_key", "class_0009", "tier_0009"]], on="season_key")
    m["class_0014"] = np.where(m["class_main"] == "none", np.where(m["normal_main"], "normal", "excess"),
                               m["class_main"])
    m["tier_0014"] = np.where(m["class_0014"].isin(["normal", "excess"]), "none", m["tier_main"])
    tr = (m.groupby(["crop", "class_0009", "tier_0009", "class_0014", "tier_0014"]).size()
          .rename("n_seasons").reset_index())
    tr.to_csv(OUT / "transition_0009_0014.csv", index=False)
    print(tr.to_string(index=False))
    print("held seasons (not compared):", int(t["held"].sum()))

    a = pd.read_csv(C.OUT / "coverage_map.csv")
    b = pd.read_csv(OUT / "coverage_map.csv")
    key = ["practice_id", "commodity", "hazard", "tier"]
    keep = ["status", "n_trials_measured", "m_median_across_trials", "trials"]
    c = a[key + keep].merge(b[key + keep], on=key, how="outer", suffixes=("_0009", "_0014"))
    c = c[~c["commodity"].isin(HELD)]
    trial = {"measured", "seasons_only", "era5land_pre1981"}  # D12 layers only, not register or candidates
    c = c[c["status_0009"].isin(trial) | c["status_0014"].isin(trial)]
    ch = c[(c["status_0009"].fillna("") != c["status_0014"].fillna(""))
           | (c["m_median_across_trials_0009"].fillna(-9) != c["m_median_across_trials_0014"].fillna(-9))]
    ch.to_csv(OUT / "transition_cells_0009_0014.csv", index=False)
    print(ch.to_string(index=False))


if __name__ == "__main__":
    main()
