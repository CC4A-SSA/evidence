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

Single-season m above 1 held out (Pete, 17 Dec 2026, "Keep out but log the decision"; decision 0008
point 13): comparison and trial rows of the trial x practice x hazard pairs in HELD_OUT_M carry
m_held_out and its reason, in every tier (including "any") and every run. Their m stays in these
files as an analysis result; step 5 keeps it out of the coverage map's m. The release condition is
more stress seasons supporting the cell; when a run meets it, this step says so, and the release is
still Pending expert review.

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
HELD_OUT_M = {  # (practice_id, crop, hazard, trial_id) -> reason; Pete, 17 Dec 2026, "Keep out but log the decision"
    ("C2.2", "maize", "heat", "TR-MBITA-2005"):  # was C2.1 until decision 0020 (residue mulch)
        "Held out of the evidence tables (Pete, 17 Dec 2026): m above 1 from one stress season at one trial; "
        "the heat class also rests on the +6.6 degC lake-shore Tmin offset (0027). Release when more seasons "
        "support the cell; Pending expert review",
    ("C2.2", "maize", "drought", "TR-ZIMUTO-2004"):
        "Held out of the evidence tables (Pete, 17 Dec 2026): m above 1 from one stress season at one trial. "
        "Release when more seasons support the cell; Pending expert review",
}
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


def flag_held_out(out, tag):
    """Add m_held_out and its reason to comparison and trial estimates (HELD_OUT_M, see module doc)."""
    for f in ("comparison_estimates", "trial_estimates"):
        e = pd.read_csv(out / f"{f}{tag}.csv")
        keys = list(zip(e["practice_id"], e["crop"], e["hazard"], e["trial_id"]))
        e["m_held_out"] = [k in HELD_OUT_M for k in keys]
        e["m_held_out_reason"] = [HELD_OUT_M.get(k, "") for k in keys]
        e.to_csv(out / f"{f}{tag}.csv", index=False)
        if f == "trial_estimates":
            h = e[e["m_held_out"] & e["m"].notna()]
            missing = set(HELD_OUT_M) - set(zip(h["practice_id"], h["crop"], h["hazard"], h["trial_id"]))
            for k in sorted(missing):
                print(f"held-out pair has no m in {tag or 'main'}: {k}")
            for r in h[h["tier"] != "any"].itertuples():
                print(f"m held out ({tag or 'main'}): {r.practice_id} {r.crop} {r.hazard} {r.tier} {r.trial_id} "
                      f"m={r.m:.2f}, {r.n_stress_seasons} stress season(s)")
                if r.n_stress_seasons > 1:
                    print("  release condition met (more than one stress season): still held; Pending expert review")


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
        flag_held_out(OUT, tag)
    stability_table(p, {"main": classed(t, "main"), "plus": classed(t, "se_plus"),
                        "minus": classed(t, "se_minus")}, OUT)


if __name__ == "__main__":
    main()
