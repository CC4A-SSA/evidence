"""Step 4 (0014): m, F1 and F3 per comparison x hazard class x loss tier, on the 0014 classes.

Same estimator as step 4 (s04_estimate.estimate: g_norm, L_C, L_T, m, bootstrap, trial pooling,
control-arm check) with the class and tier of step 3 (0014) instead of the 0009 hazard tiers.
Normal seasons (baseline, decision 0004) are those with predicted loss under 10 % and no excess rain.
Stream B's predicted loss for a cell is the mean over its stress seasons of the crop's own Ld (drought),
Lh (heat) or combined L (hot_dry); the control-arm check compares each drought season's observed
control loss with its own Ld.

Held seasons (crops in s03_classify_0014.HELD; none since maize was released on 17 Dec 2026) are
left out.

Maize heat Pending expert review (Pete, 17 Dec 2026, "Keep, flag"; decision 0018): comparison and
trial rows carry maize_heat_pending_review and its reason when they rest on a flagged season from
step 3: any row of a trial whose maize seasons lie in the Sahel run's box (their normal baseline
depends on Lh too), or a row whose stress seasons include a season above the maize row's valid range
(120 DD). They stay in the estimates.

Writes to OUT/0014/: paired_seasons_classified{tag}.csv, comparison_estimates{tag}.csv,
trial_estimates{tag}.csv, control_loss_check{tag}.csv, cell_stability.csv.

    $PY s04_estimate_0014.py            # main, the cell stability (+/-1 SE) and the sensitivities
"""

import numpy as np
import pandas as pd

import config as C
from s03_classify_0014 import OUT
from s04_estimate import estimate, stability_table

TAGS = {"main": "", "era5l": "_sens_era5l", "tmax_only": "_sens_tmax_only", "p_high": "_sens_p_high"}
REASON_SAHEL = "Pending expert review: maize heat in the Sahel run's box (decision 0018)"
REASON_RANGE = "Pending expert review: stress season above the maize valid range (120 DD)"
POOL_KEYS = ["practice_id", "crop", "hazard", "tier", "trial_id", "region", "climate_flag"]


def classed(t, v):
    tv = t[["season_key", "climate_flag", "rain_ratio", "excess", "maize_heat_sahel", "dd_above_valid_max"]].copy()
    cls = t[f"class_{v}"]
    tv["hazard"] = np.where(cls == "none", np.where(t[f"normal_{v}"], "normal", "excess"), cls)
    tv["tier"] = np.where(tv["hazard"].isin(["normal", "excess"]), "none", t[f"tier_{v}"])
    tv["Ld"], tv["Lh"], tv["L"] = t[f"Ld_{v}"], t[f"Lh_{v}"], t[f"L_{v}"]
    return tv


def lpred(hz, s):
    col = {"drought": "Ld", "heat": "Lh", "hot_dry": "L"}.get(hz)
    return float(s[col].mean()) if col else np.nan


def flag_pending_review(d, out, tag):
    """Add maize_heat_pending_review and its reason to comparison and trial estimates (see module doc)."""
    sahel_groups = set(d.loc[d["maize_heat_sahel"], "group_id"])
    over = set(zip(d.loc[d["dd_above_valid_max"], "group_id"], d.loc[d["dd_above_valid_max"], "season_label"].astype(str)))
    e = pd.read_csv(out / f"comparison_estimates{tag}.csv")

    def why(r):
        rs = []
        if r.group_id in sahel_groups:
            rs.append(REASON_SAHEL)
        if any((r.group_id, x) in over for x in str(r.stress_seasons).split("|")):
            rs.append(REASON_RANGE)
        return "; ".join(rs)

    e["maize_heat_pending_review_reason"] = [why(r) for r in e.itertuples()] if len(e) else []
    e["maize_heat_pending_review"] = e["maize_heat_pending_review_reason"] != ""
    e.to_csv(out / f"comparison_estimates{tag}.csv", index=False)
    tr = pd.read_csv(out / f"trial_estimates{tag}.csv")
    cc = e[e["practice_id"].str.match(r"^[CG]\d")].copy()
    for k in POOL_KEYS:
        cc[k] = cc[k].fillna("")
        tr[k] = tr[k].fillna("")
    f = (cc.groupby(POOL_KEYS).agg(
        maize_heat_pending_review=("maize_heat_pending_review", "any"),
        maize_heat_pending_review_reason=("maize_heat_pending_review_reason",
                                       lambda s: "; ".join(sorted({x for v in s for x in v.split("; ") if x}))))
         .reset_index())
    tr = tr.merge(f, on=POOL_KEYS, how="left", validate="one_to_one")
    tr.to_csv(out / f"trial_estimates{tag}.csv", index=False)


def main():
    rng = np.random.default_rng(C.SEED)
    p = pd.read_csv(C.OUT / "paired_seasons.csv")
    t = pd.read_csv(OUT / "season_tiers_0014.csv")
    t["climate_flag"] = t["climate_flag"].fillna("")
    t = t[~t["held"]]
    p = p[p["season_key"].isin(set(t["season_key"]))]
    print("seasons not held:", t["season_key"].nunique(), "| paired rows:", len(p))
    for v, tag in TAGS.items():
        d = p.merge(classed(t, v), on="season_key", how="inner")
        d.to_csv(OUT / f"paired_seasons_classified{tag}.csv", index=False)
        estimate(d, OUT, tag, lpred, lambda r: float(r.Ld), rng)
        flag_pending_review(d, OUT, tag)
    stability_table(p, {"main": classed(t, "main"), "plus": classed(t, "se_plus"),
                        "minus": classed(t, "se_minus")}, OUT)


if __name__ == "__main__":
    main()
