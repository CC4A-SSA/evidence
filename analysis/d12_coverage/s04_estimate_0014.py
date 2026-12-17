"""Step 4 (0014): m, F1 and F3 per comparison x hazard class x loss tier, on the 0014 classes.

Same estimator as step 4 (s04_estimate.estimate: g_norm, L_C, L_T, m, bootstrap, trial pooling,
control-arm check) with the class and tier of step 3 (0014) instead of the 0009 hazard tiers.
Normal seasons (baseline, decision 0004) are those with predicted loss under 10 % and no excess rain.
Stream B's predicted loss for a cell is the mean over its stress seasons of the crop's own Ld (drought),
Lh (heat) or combined L (hot_dry); the control-arm check compares each drought season's observed
control loss with its own Ld.

Held seasons (maize, pending stream B's bands on the capped window) are left out.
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


def classed(t, v):
    tv = t[["season_key", "climate_flag", "rain_ratio", "excess"]].copy()
    cls = t[f"class_{v}"]
    tv["hazard"] = np.where(cls == "none", np.where(t[f"normal_{v}"], "normal", "excess"), cls)
    tv["tier"] = np.where(tv["hazard"].isin(["normal", "excess"]), "none", t[f"tier_{v}"])
    tv["Ld"], tv["Lh"], tv["L"] = t[f"Ld_{v}"], t[f"Lh_{v}"], t[f"L_{v}"]
    return tv


def lpred(hz, s):
    col = {"drought": "Ld", "heat": "Lh", "hot_dry": "L"}.get(hz)
    return float(s[col].mean()) if col else np.nan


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
    stability_table(p, {"main": classed(t, "main"), "plus": classed(t, "se_plus"),
                        "minus": classed(t, "se_minus")}, OUT)


if __name__ == "__main__":
    main()
