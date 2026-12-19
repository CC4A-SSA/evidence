"""All-ERA step 4: pooled meta-regression of lnRR on hazard tier (after Steward et al. 2018).

For each practice x commodity x hazard (drought, heat, hot_dry), single-season comparisons
(main run) or all comparisons (sensitivity, `all`): a weighted linear mixed model of
lnRR = ln(treatment / control yield) on tier dummies, normal seasons as the reference, with a
random intercept per ERA study (REML), after Steward et al. (2018). Residual variance is
sigma^2 / w with replicate-based weights w = Rep/2 (Adams et al. 1997, equal reps per arm);
intervals use t(G - 1), G = studies. A1's study fixed-effects spec (any_within_study) is kept
as a robustness check.

Only date-stable seasons carry a class (decision 0011). The classes are the decision 0014 loss
tiers of e03_0014_era_classify.py (decision 0022; Pete, 19 Dec 2026: "Move to 0014 classes
(Recommended)"), read from season_tiers.csv in the run folder (OUT for the main run; OUT/sens_* for
the sensitivities).

delta_tier = lnRR(stress tier) - lnRR(normal). At the control-arm loss L_C, the treatment
loss is L_T = 1 - (1 - L_C) exp(delta), so the implied m = 1 - L_T / L_C. L_C (column
L_C_streamB) is the mean 0014 predicted loss of the cell's stress seasons at their central window:
Ld for drought, Lh for heat, L for hot_dry (e03_0014_era_classify.lpred, as D12's 0014 estimator).

A tier is reported as "pooled" only with >= POOL_MIN_STUDIES studies holding a season in that
tier and >= POOL_MIN_STUDIES holding a normal season. All choices: Pending expert review.

Run with any Python with pandas and scipy:  python -I e04_era_pooled.py [single|all] [run folder name]
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize
from scipy import stats as st

sys.path.insert(0, str(Path(__file__).parent))
import config as C  # noqa: E402
import config_era_all as E  # noqa: E402

C.OUT = E.OUT
from e03_0014_era_classify import lpred  # noqa: E402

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


def reml_ri(y, X, w, cl):
    """Weighted random-intercept model by REML: y = X b + u_study + e, Var(u) = tau2,
    Var(e) = sigma2 / w. Returns b, se(b), number of studies, tau2, sigma2."""
    groups = [np.flatnonzero(cl == g) for g in pd.unique(cl)]
    k = X.shape[1]

    def parts(theta):
        tau2, s2 = np.exp(theta)
        XtVX, XtVy, logdet = np.zeros((k, k)), np.zeros(k), 0.0
        cache = []
        for i in groups:
            di = w[i] / s2  # D^-1 diagonal
            a = di.sum()
            c = tau2 / (1 + tau2 * a)
            Xi, yi = X[i], y[i]
            XD, yD = Xi * di[:, None], yi * di
            XtVX += Xi.T @ XD - c * np.outer(XD.sum(0), XD.sum(0))
            XtVy += XD.T @ yi - c * XD.sum(0) * yD.sum()
            logdet += -np.log(di).sum() + np.log1p(tau2 * a)
            cache.append((i, di, c))
        return XtVX, XtVy, logdet, cache

    def nll(theta):
        XtVX, XtVy, logdet, cache = parts(theta)
        try:
            b = np.linalg.solve(XtVX, XtVy)
        except np.linalg.LinAlgError:
            return 1e12
        q = 0.0
        for i, di, c in cache:
            r = y[i] - X[i] @ b
            rD = r * di
            q += r @ rD - c * rD.sum() ** 2
        sign, ld = np.linalg.slogdet(XtVX)
        return 0.5 * (logdet + ld + q) if sign > 0 else 1e12

    v0 = max(np.var(y), 1e-4)
    best = min((optimize.minimize(nll, np.log([v0 * f, v0]), method="Nelder-Mead",
                                  options={"xatol": 1e-6, "fatol": 1e-8, "maxiter": 4000})
                for f in (0.1, 1.0)), key=lambda r: r.fun)
    XtVX, XtVy, _, _ = parts(best.x)
    cov = np.linalg.pinv(XtVX)
    b = cov @ XtVy
    tau2, s2 = np.exp(best.x)
    return b, np.sqrt(np.clip(np.diag(cov), 0, None)), len(groups), tau2, s2


def implied_m(delta, lc):
    if not (np.isfinite(delta) and np.isfinite(lc)) or lc < C.MIN_LC:
        return np.nan
    lt = 1 - (1 - lc) * np.exp(delta)
    return 1 - lt / lc


def main(scope="single", run=""):
    folder = E.OUT / run if run else E.OUT
    g = pd.read_csv(E.OUT / "comparisons.csv")
    t = pd.read_csv(folder / "season_tiers.csv")
    if run == "sens_no94":
        g = g[~g["recovered_94"].astype(bool)]
    cols = ["season_key", "hazard", "tier", "Ld", "Lh", "L", "rain_ratio", "climate_flag"]
    d = g.merge(t[cols], on="season_key", how="inner")
    d["climate_flag"] = d["climate_flag"].fillna("")
    if scope == "single":
        d = d[d["route"].eq("single_season")]
    d = d[np.isfinite(d["lnRR"])]
    d["w"] = d["reps"].fillna(2).clip(lower=1) / 2
    d.to_csv(folder / f"pooled_input_{scope}.csv", index=False)

    # C2.1a / C2.1b rows beside C2.1 (decision 0020); "both" comparisons stay in C2.1 only.
    sp = d[d["practice_id"].eq("C2.1") & d["sub_practice"].isin(E.C21_SPLIT)].copy()
    sp["practice_id"] = sp["sub_practice"]
    d = pd.concat([d, sp], ignore_index=True)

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
                    lc = lpred(hz, s)
                    lo, hi = delta - tq * se[1] if ok else np.nan, delta + tq * se[1] if ok else np.nan
                    rows.append({
                        "scope": scope, "practice_id": pid, "crop": crop, "hazard": hz, "tier": "any_within_study",
                        "n_obs_stress": len(s), "n_obs_normal": int(sw["hazard"].eq("normal").sum()),
                        "n_studies_stress": n_st, "n_studies_normal": n_st, "n_clusters": G if ok else 0,
                        "n_comparisons_used": sw["group_id"].nunique(), "lnRR_normal": np.nan,
                        "delta": delta, "delta_se": se[1] if ok else np.nan, "delta_low": lo, "delta_high": hi,
                        "L_C_streamB": lc, "m_implied": implied_m(delta, lc),
                        "m_implied_low": implied_m(lo, lc), "m_implied_high": implied_m(hi, lc),
                        "pooled": bool(ok and n_st >= E.POOL_MIN_STUDIES), "model": "wls_study_fixed_effects_cr1",
                        "bundle_share": float((sw["bundle"].fillna("") != "").mean()),
                        "gm_bundle_share": float(sw["gm_bundle"].fillna(False).astype(bool).mean()),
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
                tau2 = s2 = np.nan
                if ok:
                    b, se, G, tau2, s2 = reml_ri(sub["lnRR"].to_numpy(float), X, sub["w"].to_numpy(float),
                                                 sub["Code"].to_numpy())
                for j, lv in enumerate(names, start=1):
                    s = stress if lv == "any" else stress[stress["tier"].eq(lv)]
                    n_st = s["Code"].nunique()
                    pooled = ok and n_st >= E.POOL_MIN_STUDIES and n_norm_st >= E.POOL_MIN_STUDIES
                    delta = b[j] if ok else np.nan
                    sej = se[j] if ok else np.nan
                    tq = st.t.ppf(0.975, G - 1) if ok and G > 1 else np.nan
                    lc = lpred(hz, s)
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
                        "pooled": bool(pooled), "model": "reml_study_random_intercept",
                        "tau2_study": tau2, "sigma2_resid": s2,
                        "bundle_share": float((sub["bundle"].fillna("") != "").mean()),
                        "gm_bundle_share": float(sub["gm_bundle"].fillna(False).astype(bool).mean()),
                    })
    out = pd.DataFrame(rows)
    out.to_csv(folder / f"pooled_estimates_{scope}.csv", index=False)
    show = out[out["pooled"]][["practice_id", "crop", "hazard", "tier", "n_studies_stress", "n_studies_normal",
                               "delta", "delta_low", "delta_high", "L_C_streamB", "m_implied"]]
    print(show.round(3).to_string(index=False))


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0] if a else "single", a[1] if len(a) > 1 else "")
