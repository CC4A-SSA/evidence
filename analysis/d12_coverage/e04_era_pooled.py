"""All-ERA step 4: pooled meta-regression of lnRR on hazard tier (after Steward et al. 2018).

For each practice x commodity x hazard (drought, heat, hot_dry), single-season comparisons
(main run) or all comparisons (sensitivity, `all`): weighted least squares of
lnRR = ln(treatment / control yield) on tier dummies, normal seasons as the reference.
Weights are replicate-based, Rep/2 (Adams et al. 1997, equal reps per arm). Standard errors
are cluster-robust by ERA study (CR1), with t(G - 1) intervals.

delta_tier = lnRR(stress tier) - lnRR(normal). At the control-arm loss L_C, the treatment
loss is L_T = 1 - (1 - L_C) exp(delta), so the implied m = 1 - L_T / L_C. L_C is Stream B's
predicted loss for the stress seasons (s04_estimate.predicted_loss, as D12's L_pred_streamB).

A tier is reported as "pooled" only with >= POOL_MIN_STUDIES studies holding a season in that
tier and >= POOL_MIN_STUDIES holding a normal season. All choices: Pending expert review.

Run with any Python with pandas and scipy:  python e04_era_pooled.py [all]
"""

import sys

import numpy as np
import pandas as pd
from scipy import stats as st

import config as C
import config_era_all as E

C.OUT = E.OUT
from s04_estimate import hazard_class, predicted_loss  # noqa: E402

LEVELS = {"drought": ["moderate", "severe", "extreme"], "heat": ["moderate", "severe", "extreme"],
          "hot_dry": ["moderate", "severe", "extreme"]}


def wls_cluster(y, X, w, cl):
    sw = np.sqrt(w)
    Xw, yw = X * sw[:, None], y * sw
    bread = np.linalg.pinv(Xw.T @ Xw)
    b = bread @ Xw.T @ yw
    e = y - X @ b
    meat = np.zeros((X.shape[1], X.shape[1]))
    groups = pd.unique(cl)
    for g in groups:
        i = cl == g
        u = (X[i] * (w[i] * e[i])[:, None]).sum(0)
        meat += np.outer(u, u)
    n, k, G = len(y), X.shape[1], len(groups)
    c = G / (G - 1) * (n - 1) / (n - k) if G > 1 and n > k else np.nan
    V = c * bread @ meat @ bread
    return b, np.sqrt(np.clip(np.diag(V), 0, None)), G


def implied_m(delta, lc):
    if not (np.isfinite(delta) and np.isfinite(lc)) or lc < C.MIN_LC:
        return np.nan
    lt = 1 - (1 - lc) * np.exp(delta)
    return 1 - lt / lc


def main(scope="single"):
    g = pd.read_csv(E.OUT / "comparisons.csv")
    t = pd.read_csv(E.OUT / "season_tiers.csv")
    cols = ["season_key", "drought_tier", "heat_tier_main", "compound_tier", "normal", "excess", "rain_ratio",
            "dd_main", "climate_flag"]
    d = g.merge(t[cols], on="season_key", how="inner")
    d["climate_flag"] = d["climate_flag"].fillna("")
    hc = d.apply(hazard_class, axis=1, result_type="expand")
    d["hazard"], d["tier"] = hc[0], hc[1]
    if scope == "single":
        d = d[d["route"].eq("single_season")]
    d = d[np.isfinite(d["lnRR"])]
    d["w"] = d["reps"].fillna(2).clip(lower=1) / 2
    d.to_csv(E.OUT / f"pooled_input_{scope}.csv", index=False)

    rows = []
    for (pid, crop), cg in d.groupby(["practice_id", "commodity"]):
        for hz, lev in LEVELS.items():
            # Heat-based classes: pre-1981 seasons (uncorrected ERA5-Land Tmax) are left out.
            sub = cg[(cg["hazard"].eq("normal")) | (cg["hazard"].eq(hz))]
            if hz != "drought":
                sub = sub[sub["climate_flag"].eq("")]
            stress = sub[sub["hazard"].eq(hz)]
            if len(stress) == 0:
                continue
            n_norm_st = sub.loc[sub["hazard"].eq("normal"), "Code"].nunique()
            for spec in ("tiers", "any", "any_within_study"):
                if spec == "any_within_study":
                    # Study fixed effects (weighted demeaning): only studies with both a normal and a
                    # stress season inform delta, so site differences between studies drop out.
                    names = ["any_within_study"]
                    both = sub.groupby("Code")["hazard"].transform(lambda v: v.eq(hz).any() and v.eq("normal").any())
                    sw = sub[both.astype(bool)]
                    if sw["Code"].nunique() < 1:
                        continue
                    wv = sw["w"].to_numpy(float)
                    xs = sw["hazard"].eq(hz).to_numpy(float)
                    ys = sw["lnRR"].to_numpy(float)
                    gm = lambda v: pd.Series(v * wv).groupby(sw["Code"].to_numpy()).transform("sum").to_numpy() / \
                        pd.Series(wv).groupby(sw["Code"].to_numpy()).transform("sum").to_numpy()  # noqa: E731
                    xd, yd = xs - gm(xs), ys - gm(ys)
                    ok = len(sw) > 1 and np.any(xd != 0)
                    if ok:
                        b1, se1, G = wls_cluster(yd, xd[:, None], wv, sw["Code"].to_numpy())
                        b, se = np.r_[np.nan, b1], np.r_[np.nan, se1]
                    s = sw[sw["hazard"].eq(hz)]
                    n_st = s["Code"].nunique()
                    delta = b[1] if ok else np.nan
                    tq = st.t.ppf(0.975, G - 1) if ok and G > 1 else np.nan
                    lc = predicted_loss(hz, s)
                    lo, hi = delta - tq * se[1] if ok else np.nan, delta + tq * se[1] if ok else np.nan
                    rows.append({
                        "scope": scope, "practice_id": pid, "crop": crop, "hazard": hz, "tier": "any_within_study",
                        "n_obs_stress": len(s), "n_obs_normal": int(sw["hazard"].eq("normal").sum()),
                        "n_studies_stress": n_st, "n_studies_normal": n_st, "n_clusters": G if ok else 0,
                        "n_comparisons_used": sw["group_id"].nunique(), "lnRR_normal": np.nan,
                        "delta": delta, "delta_se": se[1] if ok else np.nan, "delta_low": lo, "delta_high": hi,
                        "L_C_streamB": lc, "m_implied": implied_m(delta, lc),
                        "m_implied_low": implied_m(lo, lc), "m_implied_high": implied_m(hi, lc),
                        "pooled": bool(ok and n_st >= E.POOL_MIN_STUDIES),
                        "bundle_share": float((sw["bundle"].fillna("") != "").mean()),
                    })
                    continue
                if spec == "any":
                    names = ["any"]
                    X = np.column_stack([np.ones(len(sub)), sub["hazard"].eq(hz).to_numpy(float)])
                else:
                    names = [lv for lv in lev if (stress["tier"] == lv).any()]
                    X = np.column_stack([np.ones(len(sub))] + [(sub["tier"].eq(lv) & sub["hazard"].eq(hz))
                                                               .to_numpy(float) for lv in names])
                ok = n_norm_st >= 1 and len(sub) > X.shape[1]
                if ok:
                    b, se, G = wls_cluster(sub["lnRR"].to_numpy(float), X, sub["w"].to_numpy(float),
                                           sub["Code"].to_numpy())
                for j, lv in enumerate(names, start=1):
                    s = stress if lv == "any" else stress[stress["tier"].eq(lv)]
                    n_st = s["Code"].nunique()
                    pooled = ok and n_st >= E.POOL_MIN_STUDIES and n_norm_st >= E.POOL_MIN_STUDIES
                    delta = b[j] if ok else np.nan
                    sej = se[j] if ok else np.nan
                    tq = st.t.ppf(0.975, G - 1) if ok and G > 1 else np.nan
                    lc = predicted_loss(hz, s)
                    lo, hi = delta - tq * sej, delta + tq * sej
                    rows.append({
                        "scope": scope, "practice_id": pid, "crop": crop, "hazard": hz, "tier": lv,
                        "n_obs_stress": len(s), "n_obs_normal": int(sub["hazard"].eq("normal").sum()),
                        "n_studies_stress": n_st, "n_studies_normal": n_norm_st, "n_clusters": G if ok else 0,
                        "n_comparisons_used": sub["group_id"].nunique(),
                        "lnRR_normal": b[0] if ok else np.nan, "delta": delta, "delta_se": sej,
                        "delta_low": lo, "delta_high": hi, "L_C_streamB": lc,
                        "m_implied": implied_m(delta, lc),
                        "m_implied_low": implied_m(lo, lc), "m_implied_high": implied_m(hi, lc),
                        "pooled": bool(pooled),
                        "bundle_share": float((sub["bundle"].fillna("") != "").mean()),
                    })
    out = pd.DataFrame(rows)
    out.to_csv(E.OUT / f"pooled_estimates_{scope}.csv", index=False)
    show = out[out["pooled"]][["practice_id", "crop", "hazard", "tier", "n_studies_stress", "n_studies_normal",
                               "delta", "delta_low", "delta_high", "L_C_streamB", "m_implied"]]
    print(show.round(3).to_string(index=False))


if __name__ == "__main__":
    main("all" if len(sys.argv) > 1 and sys.argv[1] == "all" else "single")
