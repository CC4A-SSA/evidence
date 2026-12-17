"""Step 4: g_norm, L_C, L_T and m per comparison x hazard class x tier; F1 and F3
avoided loss; pooling to trial_id; control-arm loss check against Stream B's drought loss.

Hazard classes are exclusive: drought (drought tier, no heat tier), heat (heat tier,
no drought tier), hot_dry (both, decision 0009 draft). "any" pools moderate and above.
"""

import numpy as np
import pandas as pd

import config as C

KY = 1.25  # Stream B general drought ky (loss_functions.csv, central)
K_HEAT = 0.01  # Stream B general heat exp_dd k (central)
K_HEAT_DRY = 0.017  # steeper heat slope in drought seasons (decision 0009 draft)
TIERS = ["moderate", "severe", "extreme"]


def hazard_class(row):
    d, h = row["drought_tier"], row["heat_tier_main"]
    dz = d in ("none", "unclassified")
    hz = h in ("none", "unclassified")
    if row["normal"]:
        return "normal", "none"
    if not dz and hz:
        return "drought", d
    if dz and not hz:
        return ("heat", h) if not row["excess"] else ("excess", "none")
    if not dz and not hz:
        return "hot_dry", row["compound_tier"]
    return ("excess", "none") if row["excess"] else ("other", "none")


def stats(n, s):
    an, bn = n["yield_t"].mean(), n["yield_c"].mean()
    as_, bs = s["yield_t"].mean(), s["yield_c"].mean()
    if bn <= 0 or an <= 0:
        return dict(g_norm=np.nan, L_C=np.nan, L_T=np.nan, m=np.nan, A=an, B=bn)
    lc, lt = 1 - bs / bn, 1 - as_ / an
    m = 1 - lt / lc if lc >= C.MIN_LC else np.nan
    return dict(g_norm=an / bn - 1, L_C=lc, L_T=lt, m=m, A=an, B=bn)


def predicted_loss(hz, s):
    if hz == "drought":
        return float(np.clip(KY * (1 - s["rain_ratio"].mean()), 0, 1))
    if hz == "heat":
        return float(1 - np.exp(-K_HEAT * s["dd_main"].mean()))
    if hz == "hot_dry":
        ld = np.clip(KY * (1 - s["rain_ratio"].mean()), 0, 1)
        return float(1 - (1 - ld) * np.exp(-K_HEAT_DRY * s["dd_main"].mean()))  # product rule
    return np.nan


def cell_stability(p, t):
    """Cells whose season membership changes when the Tmax offset moves by +/- 1 SE."""
    classed = {}
    for variant in ("main", "off_plus_se", "off_minus_se"):
        tv = t.copy()
        if variant != "main":
            tv["heat_tier_main"] = tv[f"heat_tier_{variant}"]
            tv["compound_tier"] = tv[f"compound_tier_{variant}"]
            hn = tv["heat_tier_main"].isin(["none", "unclassified"])
            tv["normal"] = np.where(tv["irrigated_no_drought"], hn,
                                    (tv["drought_tier"] == "none") & ~tv["excess"] & hn)
        hc = tv.apply(hazard_class, axis=1, result_type="expand")
        tv["hazard"], tv["tier"] = hc[0], hc[1]
        classed[{"off_plus_se": "plus", "off_minus_se": "minus"}.get(variant, variant)] = tv
    stability_table(p, classed, C.OUT)


def stability_table(p, classed, out):
    """classed: {"main"|"plus"|"minus": seasons with hazard and tier}. Writes out/cell_stability.csv."""
    members = {}
    for variant, tv in classed.items():
        dv = p.merge(tv[["season_key", "hazard", "tier"]], on="season_key")
        dv = dv[dv["practice_id"].str.match(r"^[CG]\d")]
        for (pid, crop, hz, tier), g in dv.groupby(["practice_id", "crop", "hazard", "tier"]):
            members.setdefault((pid, crop, hz, tier), {})[variant] = set(g["season_key"])
    rows = []
    for (pid, crop, hz, tier), v in members.items():
        if hz not in ("drought", "heat", "hot_dry", "normal"):
            continue
        base = v.get("main", set())
        moved = sorted(set().union(*v.values()) - (base & v.get("plus", set()) & v.get("minus", set())))
        rows.append({"practice_id": pid, "crop": crop, "hazard": hz, "tier": tier,
                     "n_seasons_main": len(base), "n_seasons_plus_se": len(v.get("plus", set())),
                     "n_seasons_minus_se": len(v.get("minus", set())),
                     "unstable_1se": bool(moved), "seasons_moving": "|".join(k.split("|")[0] + ":" + k.split("|")[3][:4]
                                                                             for k in moved)})
    pd.DataFrame(rows).to_csv(out / "cell_stability.csv", index=False)


def main(heat_col="heat_tier_main", tag=""):
    """heat_col='heat_tier_era5l', tag='_sens_era5l' runs the ERA5-Land temperature sensitivity."""
    rng = np.random.default_rng(C.SEED)
    p = pd.read_csv(C.OUT / "paired_seasons.csv")
    t = pd.read_csv(C.OUT / "season_tiers.csv")
    if heat_col != "heat_tier_main":
        from s03_classify import compound
        t["heat_tier_main"] = t[heat_col]
        t["compound_tier"] = [compound(a, b) for a, b in zip(t["drought_tier"], t["heat_tier_main"])]
        hn = t["heat_tier_main"].isin(["none", "unclassified"])
        t["normal"] = np.where(t["irrigated_no_drought"], hn, (t["drought_tier"] == "none") & ~t["excess"] & hn)
    cols = ["season_key", "drought_tier", "heat_tier_main", "compound_tier", "normal", "excess",
            "rain_ratio", "dd_main", "rain_mm", "climate_flag"]
    d = p.merge(t[cols], on="season_key", how="left")
    d["climate_flag"] = d["climate_flag"].fillna("")
    hc = d.apply(hazard_class, axis=1, result_type="expand")
    d["hazard"], d["tier"] = hc[0], hc[1]
    d.to_csv(C.OUT / f"paired_seasons_classified{tag}.csv", index=False)
    if not tag:
        cell_stability(p, t)
    estimate(d, C.OUT, tag, predicted_loss, lambda r: float(np.clip(KY * (1 - r.rain_ratio), 0, 1)), rng)


def estimate(d, out, tag, lpred, ctl_pred, rng):
    """m, F1 and F3 per comparison x hazard x tier, trial pooling and the control-arm check.

    d: paired seasons with hazard ("normal", "drought", "heat", "hot_dry", ...), tier and climate_flag.
    lpred(hz, stress_seasons): stream B's predicted loss for the cell. ctl_pred(row): predicted drought
    loss of one season, for the control-arm check. Writes to out.
    """
    rows = []
    for gid, g in d.groupby("group_id"):
        n = g[g["hazard"] == "normal"]
        meta = g.iloc[0]
        for hz in ("drought", "heat", "hot_dry"):
            gh_all = g[g["hazard"] == hz]
            # Heat-based classes: seasons with uncorrected ERA5-Land Tmax are kept apart.
            flags = sorted(gh_all["climate_flag"].unique()) if hz != "drought" else [None]
            for flag, tier in [(f, t) for f in flags for t in TIERS + ["any"]]:
                gh = gh_all if flag is None else gh_all[gh_all["climate_flag"] == flag]
                s = gh if tier == "any" else gh[gh["tier"] == tier]
                if len(s) == 0:
                    continue
                ok = len(n) >= C.MIN_NORMAL and len(s) >= C.MIN_TIER
                est = stats(n, s) if ok else dict(g_norm=np.nan, L_C=np.nan, L_T=np.nan, m=np.nan,
                                                  A=np.nan, B=np.nan)
                lo = hi = np.nan
                if ok and pd.notna(est["m"]):
                    bs = []
                    for _ in range(C.N_BOOT):
                        nb = n.iloc[rng.integers(0, len(n), len(n))]
                        sb = s.iloc[rng.integers(0, len(s), len(s))]
                        bs.append(stats(nb, sb)["m"])
                    bs = np.array(bs, float)
                    if np.isfinite(bs).sum() >= C.N_BOOT * 0.5:
                        lo, hi = np.nanpercentile(bs, [2.5, 97.5])
                lp = lpred(hz, s)
                A, B, L, m = est["A"], est["B"], est["L_C"], est["m"]
                rows.append({
                    "group_id": gid, "lte_id": meta["lte_id"], "trial_id": meta["trial_id"],
                    "practice_id": meta["practice_id"], "practice_note": meta["practice_note"],
                    "crop": meta["crop"], "region": meta["region"], "treatment": meta["treatment"],
                    "control": meta["control"], "hazard": hz, "tier": tier,
                    "climate_flag": "|".join(sorted(set(s["climate_flag"]) - {""})),
                    "n_normal": len(n), "n_stress": len(s),
                    "stress_seasons": "|".join(s["season_label"].astype(str)),
                    "estimable": ok and pd.notna(m),
                    "g_norm": est["g_norm"], "L_C": L, "L_T": est["L_T"], "m": m, "m_low": lo, "m_high": hi,
                    "A_normal_t_ha": A, "B_normal_t_ha": B,
                    "F3_avoided_t_ha": A * L * m if pd.notna(m) else np.nan,
                    "F1_avoided_t_ha": L * (B - (1 - m) * A) if pd.notna(m) else np.nan,
                    "L_pred_streamB": lp,
                    "F3_avoided_at_Lpred_t_ha": A * lp * m if pd.notna(m) else np.nan,
                    "F1_avoided_at_Lpred_t_ha": lp * (B - (1 - m) * A) if pd.notna(m) else np.nan,
                })
    e = pd.DataFrame(rows)
    e.to_csv(out / f"comparison_estimates{tag}.csv", index=False)

    # Pool to one value per trial (comparisons share controls and plots).
    cc = e[e["practice_id"].str.match(r"^[CG]\d")]
    tr = (cc.groupby(["practice_id", "crop", "hazard", "tier", "trial_id", "region", "climate_flag"])
            .agg(n_comparisons=("group_id", "nunique"), n_estimable=("estimable", "sum"),
                 n_stress_seasons=("n_stress", "max"), n_normal_seasons=("n_normal", "max"),
                 g_norm=("g_norm", "median"), L_C=("L_C", "median"), m=("m", "median"),
                 m_min=("m", "min"), m_max=("m", "max"),
                 F3_avoided_t_ha=("F3_avoided_t_ha", "median"), F1_avoided_t_ha=("F1_avoided_t_ha", "median"),
                 L_pred_streamB=("L_pred_streamB", "median"))
            .reset_index())
    tr.to_csv(out / f"trial_estimates{tag}.csv", index=False)

    # Control-arm check: observed season loss vs Stream B's ky drought loss.
    ctl = d.drop_duplicates(["trial_id", "control", "season_key"])
    chk = []
    for (tid, c), g in ctl.groupby(["trial_id", "control"]):
        n = g[g["hazard"] == "normal"]
        if len(n) < C.MIN_NORMAL:
            continue
        bn = n["yield_c"].mean()
        for r in g[g["hazard"] == "drought"].itertuples():
            chk.append({"trial_id": tid, "control": c, "season": r.season_label, "tier": r.tier,
                        "rain_ratio": r.rain_ratio, "B_normal": bn, "B_season": r.yield_c,
                        "L_obs": 1 - r.yield_c / bn if bn > 0 else np.nan,
                        "L_pred_ky": ctl_pred(r)})
    ck = pd.DataFrame(chk)
    ck.to_csv(out / f"control_loss_check{tag}.csv", index=False)
    print(e.groupby(["practice_id", "hazard"])["estimable"].sum())
    if len(ck):
        print("control check n=", len(ck), "mean obs", round(ck["L_obs"].mean(), 3),
              "mean pred", round(ck["L_pred_ky"].mean(), 3),
              "r", round(ck[["L_obs", "L_pred_ky"]].corr().iloc[0, 1], 2))


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "sens":
        main("heat_tier_era5l", "_sens_era5l")
    else:
        main()
