"""All-ERA step 5: coverage by practice x commodity x hazard, with ERA comparisons screened and used.

Status, best first:
  measured     - within-group m estimable for >= 1 multi-season ERA comparison (D12 estimator)
  pooled       - pooled lnRR-on-tier regression meets the study minimum for >= 1 tier
  seasons_only - ERA comparisons have classified stress seasons of this hazard, but neither of the above
  none         - nothing classified for this hazard (includes practices with nothing screened)

Counts: ERA rows and comparisons (study x site x treatment x control description x commodity)
screened (SSA, yield or livestock productivity outcome, practice code in the contrast), usable
(dates, coordinates, thresholds; not already in D12), and used (entering a measured m or a
pooled tier estimate for that hazard). Writes coverage_era_all.csv and coverage_era_all_tiers.csv.

Date stability (decision 0011): per cell, the comparison-seasons whose central-window class is this
hazard, and how many of them are date-stable (same class and tier in all 9 windows). Only stable
seasons enter the main run's m and pooled estimates. Classes: decision 0014 loss tiers
(0014/season_classes_0014.csv, decision 0022).

Run with any Python with pandas:  python -I e05_era_coverage.py [run folder name]
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import config as C  # noqa: E402
import config_era_all as E  # noqa: E402
from e03_0014_era_classify import hazard_tier  # noqa: E402

HAZ = ["drought", "heat", "hot_dry"]


def stability(comp):
    """Comparison-seasons per practice x commodity x hazard at the central window, and how many are stable."""
    t = pd.read_csv(E.OUT / "0014" / "season_classes_0014.csv")
    t["hazard"], t["tier"] = hazard_tier(t["class_central"], t["tier_central"])
    d = comp.merge(t[["season_key", "hazard", "date_stable", "flips_1se"]], on="season_key")
    return (d.groupby(["practice_id", "commodity", "hazard"])
              .agg(stress_seasons_central=("season_key", "size"), stress_seasons_date_stable=("date_stable", "sum"),
                   stress_seasons_flip_1se=("flips_1se", "sum"))
              .reset_index())


def main(run=""):
    folder = E.OUT / run if run else E.OUT
    practices = pd.read_csv(C.REPO / "data" / "practices_in_scope.csv")
    scr = pd.read_csv(E.OUT / "screen.csv", low_memory=False)
    scr["comparison"] = (scr["Code"].astype(str) + "|" + scr["Site.ID"].astype(str) + "|"
                         + scr["T.Descrip"].astype(str) + "|" + scr["C.Descrip"].astype(str))
    comp = pd.read_csv(E.OUT / "comparisons.csv")
    stab = stability(comp)
    tr = pd.read_csv(folder / "comparison_estimates.csv")
    tr["climate_flag"] = tr["climate_flag"].fillna("")
    po = pd.read_csv(folder / "pooled_estimates_single.csv")
    cl = pd.read_csv(folder / "pooled_input_all.csv")

    base = (scr.groupby(["practice_id", "commodity"])
              .agg(era_rows_screened=("Index", "size"), era_comparisons_screened=("comparison", "nunique"),
                   era_studies_screened=("Code", "nunique"), era_rows_usable=("usable", "sum"))
              .reset_index())
    use = (comp.groupby(["practice_id", "commodity"])
               .agg(era_comparisons_usable=("group_id", "nunique"), era_studies_usable=("Code", "nunique"),
                    era_multi_season_groups=("route", lambda v: int((v == "multi_season").sum())))
               .reset_index())
    base = base.merge(use, on=["practice_id", "commodity"], how="left")
    missing = [p for p in practices["practice_id"] if p not in set(base["practice_id"])]
    base = pd.concat([base, pd.DataFrame({"practice_id": missing, "commodity": "(none screened)"})],
                     ignore_index=True)

    rows, tiers = [], []
    for r in base.itertuples(index=False):
        for hz in HAZ:
            k = (r.practice_id, r.commodity)
            m = tr[(tr["practice_id"] == k[0]) & (tr["crop"] == k[1]) & (tr["hazard"] == hz)
                   & tr["estimable"].astype(bool)]
            if hz != "drought":
                m = m[m["climate_flag"].eq("")]
            m_any = m[m["tier"].eq("any")]
            stable = m_any[m_any["L_C"] >= C.MIN_LC_POOL]
            p = po[(po["practice_id"] == k[0]) & (po["crop"] == k[1]) & (po["hazard"] == hz)]
            pw = p[p["tier"].eq("any_within_study")]  # sensitivity only; does not set the status
            p = p[~p["tier"].eq("any_within_study")]
            p_ok = p[p["pooled"]]
            p_any = p[p["tier"].eq("any")]
            s = cl[(cl["practice_id"] == k[0]) & (cl["commodity"] == k[1]) & (cl["hazard"] == hz)]
            used = set(m["group_id"])
            if len(p_ok):
                pin = pd.read_csv(folder / "pooled_input_single.csv")
                pin = pin[(pin["practice_id"] == k[0]) & (pin["commodity"] == k[1])
                          & pin["hazard"].isin(["normal", hz])]
                if hz != "drought":
                    pin = pin[pin["climate_flag"].fillna("").eq("")]
                used |= set(pin["group_id"])
            status = ("measured" if len(m) else "pooled" if len(p_ok) else "seasons_only" if len(s) else "none")
            pa = p_any.iloc[0] if len(p_any) else None
            sb = stab[(stab["practice_id"] == k[0]) & (stab["commodity"] == k[1]) & (stab["hazard"] == hz)]
            rows.append({
                "practice_id": k[0], "commodity": k[1], "hazard": hz, "status": status,
                "era_rows_screened": int(r.era_rows_screened) if pd.notna(r.era_rows_screened) else 0,
                "era_comparisons_screened": int(r.era_comparisons_screened) if pd.notna(r.era_comparisons_screened) else 0,
                "era_studies_screened": int(r.era_studies_screened) if pd.notna(r.era_studies_screened) else 0,
                "era_comparisons_usable": int(r.era_comparisons_usable) if pd.notna(r.era_comparisons_usable) else 0,
                "era_comparisons_used": len(used),
                "era_comparisons_with_stress_season": s["group_id"].nunique(),
                "era_studies_with_stress_season": s["Code"].nunique(),
                "stress_seasons_central": int(sb["stress_seasons_central"].sum()),
                "stress_seasons_date_stable": int(sb["stress_seasons_date_stable"].sum()),
                "studies_used": comp.loc[comp["group_id"].isin(used), "Code"].nunique(),
                "n_groups_m": m["group_id"].nunique(), "n_trials_m": m["trial_id"].nunique(),
                "m_median_any": float(stable["m"].median()) if len(stable) else np.nan,
                "pooled_tiers": "|".join(p_ok["tier"]),
                "pooled_delta_any": pa["delta"] if pa is not None else np.nan,
                "pooled_delta_any_low": pa["delta_low"] if pa is not None else np.nan,
                "pooled_delta_any_high": pa["delta_high"] if pa is not None else np.nan,
                "pooled_m_implied_any": pa["m_implied"] if pa is not None else np.nan,
                "pooled_studies_stress_any": pa["n_studies_stress"] if pa is not None else 0,
                "pooled_studies_normal": pa["n_studies_normal"] if pa is not None else 0,
                "pooled_any_meets_minimum": bool(pa["pooled"]) if pa is not None else False,
                "within_study_delta_any": pw["delta"].iloc[0] if len(pw) else np.nan,
                "within_study_n_studies": int(pw["n_studies_stress"].iloc[0]) if len(pw) else 0,
                "era_release": E.ERA_RELEASE, "era_licence": E.ERA_LICENCE,
                "run": run or "main",
                "status_note": "Pending expert review: practice mapping, dates (0011), tiers and pooling",
            })
            for tier in ["moderate", "severe", "extreme", "any"]:
                mt = m[m["tier"].eq(tier)]
                pt = p[p["tier"].eq(tier)]
                st_ = s if tier == "any" else s[s["tier"].eq(tier)]
                if not (len(mt) or len(pt) or len(st_)):
                    continue
                tiers.append({"practice_id": k[0], "commodity": k[1], "hazard": hz, "tier": tier,
                              "n_groups_m": mt["group_id"].nunique(),
                              "m_median": float(mt.loc[mt["L_C"] >= C.MIN_LC_POOL, "m"].median())
                              if len(mt) else np.nan,
                              "pooled": bool(pt["pooled"].any()) if len(pt) else False,
                              "pooled_delta": pt["delta"].iloc[0] if len(pt) else np.nan,
                              "pooled_m_implied": pt["m_implied"].iloc[0] if len(pt) else np.nan,
                              "n_studies_stress": st_["Code"].nunique(), "n_stress_obs": len(st_)})
    out = pd.DataFrame(rows)
    out.to_csv(folder / "coverage_era_all.csv", index=False)
    pd.DataFrame(tiers).to_csv(folder / "coverage_era_all_tiers.csv", index=False)
    print(out.groupby(["hazard", "status"]).size().unstack(fill_value=0).to_string())
    show = out[out["status"].isin(["measured", "pooled"])]
    print(show[["practice_id", "commodity", "hazard", "status", "era_comparisons_screened",
                "era_comparisons_used", "n_trials_m", "m_median_any", "pooled_delta_any",
                "pooled_m_implied_any"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
