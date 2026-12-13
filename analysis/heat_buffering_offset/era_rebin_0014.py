"""Re-bin the ERA heat and hot_dry trial seasons of decision 0012 under the loss bands of draft 0014.

Indicative, Pending expert review. Proposal only: changes no 0012 output, no hazard_mitigation row.
Holds no data. Reads the 0012 outputs (OneDrive `Adaptation & Production Benefits/d12_era_all/`)
read only:

    python3 era_rebin_0014.py <d12_era_all folder> <out.csv> > <out.txt>

For every season of a C/G practice comparison that 0012 classed as heat or hot_dry:

- heat loss Lh = 1 - exp(-k DD) with each crop's own exp_dd function (data/loss_functions.csv,
  9 Dec 2026): maize base 30 C, sorghum 32.5 C, pearl millet 36 C, k 0.01 central, 0.017 high.
  Crops with no heat function (cowpea, soybean, groundnut, common bean) get "no estimate" (0014 point 5).
- drought loss Ld = ky (1 - rain_ratio), crop ky central (maize 1.25, sorghum 0.9, pearl millet 0.7);
  0 for irrigated seasons. Combined L = 1 - (1 - Ld)(1 - Lh) (0002 point 7).
- class: heat if Lh >= floor and Ld < floor; hot_dry if both >= floor; drought if only Ld; else none.
  Tier from L: none < floor, moderate < 25 %, severe < 50 %, extreme >= 50 %.
  B2 (Pete, 9 Dec 2026): floor 10 %. B1 (earlier option) floor 0.5 %, shown for reference.

Degree days, from the 0012 climate files (CHIRTS-ERA5 Tmax with the 0010 offset, CHIRTS Tmin):
- "rule" (main from 13 Dec 2026): each crop on its loss_functions row of 10 Dec 2026, Tmin and Tmax both
  corrected by the cell offset, crop's own rate (central k / high k):
  maize as "peteT" (sine day above 30 C, sowing to +149 days; k 0.01 / 0.017);
  sorghum: sine day above 32.5 C over 0.5-0.9 of the cycle in whole dekads from sowing (C = rint(cycle / 10),
  start floor(0.5 C), end ceil(0.9 C), as F3 in ../loss_defined_tiers/sorghum_wide_window.py); the cycle is the
  0012 season, sowing (window_central_start) to window_central_end, not the cc4a-hazards calendar cycle
  (trial points are not calendar cells); k 0.025 / 0.0425 (Pete, 10 Dec 2026: "Curve, scaled rate",
  "Yes, 0.5 to 0.9");
  pearl millet: sine day above 36 C over the crop cycle from sowing, the row's stopgap of a fixed 110 days;
  k 0.01 / 0.017 (Pete, 10 Dec 2026: "Crop cycle").
- "ruleM" (sensitivity): as "rule", pearl millet summed to the 0012 season end instead of 110 days.
- "peteT" (main, interim): as "pete" below, with the cell Tmax offset also subtracted from CHIRTS Tmin (Pete,
  9 Dec 2026: "same offset"; the cc4a-hazards convention).
- "pete" (sensitivity: Tmax-only correction): maize on Pete's basis (0014 point 9, 9 Dec 2026), single-sine day between Tmin and
  Tmax above 30 C, from sowing (0012 window_central_start) to +149 days; sorghum and pearl millet (basis not
  ruled) on the heat-window sine sum.
- "s150" / "smat" (sensitivity): season-long sine sum for every crop, to +150 days / to 0012's harvest date.
- "sine" (sensitivity): single-sine day over the 0012 heat window (0012's dd_main for maize).
  0012 computed dd_main for sorghum and pearl millet at its then thresholds (28 and 29 C), so they are
  recomputed here at the function bases.
- "tmax" (sensitivity, 0014 point 9 open): sum of (Tmax - base), the pipeline's construction.
"""

from __future__ import annotations

import math
import sys

import numpy as np
import pandas as pd

HW = {"maize": (52, 57), "sorghum": (42, 55), "pearl_millet": (63, 52)}  # 0012 config, days from planting
BASE = {"maize": 30.0, "sorghum": 32.5, "pearl_millet": 36.0}
# crop's own exp_dd rate, data/loss_functions.csv of 10 Dec 2026 (param_central, param_high); "central"/"high" in VARIANTS
K = {"central": {"maize": 0.01, "sorghum": 0.025, "pearl_millet": 0.01},
     "high": {"maize": 0.017, "sorghum": 0.0425, "pearl_millet": 0.017}}
PM_CYCLE = 110  # pearl millet stopgap cycle, days (loss_functions row, 10 Dec 2026)
KY = {"maize": 1.25, "sorghum": 0.9, "pearl_millet": 0.7}
# Main (interim): "peteT", Pete's basis for maize (0014 point 9, 9 Dec 2026): sine day, sowing to +150 days,
# Tmax and Tmin both corrected by the cell offset (Pete, 9 Dec 2026). "pete" = Tmax-only correction (sensitivity).
# Sorghum and pearl millet keep the heat-window sine sum (their basis is not ruled).
# Tmin correction: CHIRTS Tmin is Tmax less ERA5's daily range, so the Tmax offset is already in Tmin.
VARIANTS = {"rule_kc_B2": ("rule", "central", 0.10), "rule_kh_B2": ("rule", "high", 0.10),
            "ruleM_kc_B2": ("ruleM", "central", 0.10),
            "pete_k0.01_B2": ("pete", 0.01, 0.10), "pete_k0.017_B2": ("pete", 0.017, 0.10),
            "peteT_k0.01_B2": ("peteT", 0.01, 0.10), "peteT_k0.017_B2": ("peteT", 0.017, 0.10),
            "s150all_k0.01_B2": ("s150", 0.01, 0.10), "smat_k0.01_B2": ("smat", 0.01, 0.10),
            "sine_k0.01_B2": ("sine", 0.01, 0.10), "sine_k0.017_B2": ("sine", 0.017, 0.10),
            "tmax_k0.01_B2": ("tmax", 0.01, 0.10), "sine_k0.01_B1": ("sine", 0.01, 0.005)}
NAN4 = (np.nan,) * 14


def sine_dd(tmin, tmax, base):
    """Single-sine degree days above base (Baskerville and Emin 1969), per day; as 0012 s03."""
    m, w = (tmax + tmin) / 2, (tmax - tmin) / 2
    out = np.where(tmin >= base, m - base, 0.0)
    part = (tmax > base) & (tmin < base) & (w > 0)
    th = np.arcsin(np.clip((base - m[part]) / w[part], -1, 1))
    out[part] = ((m[part] - base) * (math.pi / 2 - th) + w[part] * np.cos(th)) / math.pi
    return out


def degree_days(d: str, keys) -> dict:
    st = pd.read_csv(f"{d}/season_tiers.csv", parse_dates=["window_central_start", "window_central_end"]).set_index("season_key")
    res = {}
    for key in keys:
        r = st.loc[key]
        if r.window_central_start < pd.Timestamp("1981-01-01"):
            res[key] = NAN4  # pre-1981: no CHIRTS in the climate file
            continue
        clim = pd.read_csv(f"{d}/climate/{r.lat:.4f}_{r.lon:.4f}.csv", parse_dates=["date"]).set_index("date")
        w = clim.loc[r.window_central_start:r.window_central_end]
        a = r.window_central_start + pd.Timedelta(days=HW[r.crop][0])
        hw = w.loc[a:min(a + pd.Timedelta(days=HW[r.crop][1] - 1), r.window_central_end)]
        tx, tn, b = (hw.tmax_chirts - r.tmax_offset_c).to_numpy(), hw.tmin_chirts.to_numpy(), BASE[r.crop]
        def sine_sum(a0, a1, tmin_off=0.0):
            s = clim.loc[a0:a1]
            return float(np.nansum(sine_dd((s.tmin_chirts - tmin_off).to_numpy(), (s.tmax_chirts - r.tmax_offset_c).to_numpy(), b))), len(s)
        s150, n150 = sine_sum(r.window_central_start, r.window_central_start + pd.Timedelta(days=149))
        smat, _ = sine_sum(r.window_central_start, r.window_central_end)
        s150t, _ = sine_sum(r.window_central_start, r.window_central_start + pd.Timedelta(days=149), r.tmax_offset_c)
        sinet = float(np.nansum(sine_dd(tn - r.tmax_offset_c, tx, b)))
        off = r.tmax_offset_c
        cyc = (r.window_central_end - r.window_central_start).days
        C = int(np.rint(cyc / 10))
        f0, f1 = int(np.floor(0.5 * C + 1e-9)), int(np.ceil(0.9 * C - 1e-9))
        f1 = max(f1, f0 + 1)
        a0 = r.window_central_start + pd.Timedelta(days=10 * f0)
        f3t, nf3 = sine_sum(a0, a0 + pd.Timedelta(days=10 * (f1 - f0) - 1), off)
        pmt, npm = sine_sum(r.window_central_start, r.window_central_start + pd.Timedelta(days=PM_CYCLE - 1), off)
        smatt, _ = sine_sum(r.window_central_start, r.window_central_end, off)
        res[key] = (float(np.nansum(sine_dd(tn, tx, b))), float(np.nansum(np.clip(tx - b, 0, None))), s150, smat, n150, s150t, sinet,
                    f3t, pmt, smatt, 10 * (f1 - f0) - nf3, PM_CYCLE - npm, 10 * f0, 10 * f1 - 1)
    return res


def main(d: str, out: str) -> None:
    p = pd.read_csv(f"{d}/paired_seasons_classified.csv", low_memory=False)
    p = p[p.practice_id.astype(str).str.match(r"^[CG]\d")]
    h = p[p.hazard.isin(["heat", "hot_dry"])].copy()
    fn = h.crop.isin(list(BASE))
    dd = degree_days(d, h.loc[fn, "season_key"].unique())
    for i, c in enumerate(("dd_sine", "dd_tmax", "dd_s150", "dd_smat", "days_s150", "dd_s150T", "dd_sineT",
                           "dd_f3T", "dd_pm110T", "dd_smatT", "short_f3", "short_pm110", "f3_from_day", "f3_to_day")):
        h[c] = h.season_key.map(lambda k, i=i: dd.get(k, NAN4)[i])
    h["dd_pete"] = np.where(h.crop == "maize", h.dd_s150, h.dd_sine)
    h["dd_peteT"] = np.where(h.crop == "maize", h.dd_s150T, h.dd_sineT)
    h["dd_s150all"] = h.dd_s150
    h["dd_rule"] = np.select([h.crop == "maize", h.crop == "sorghum", h.crop == "pearl_millet"], [h.dd_s150T, h.dd_f3T, h.dd_pm110T], np.nan)
    h["dd_ruleM"] = np.where(h.crop == "pearl_millet", h.dd_smatT, h.dd_rule)
    u0 = h.drop_duplicates("season_key")
    print("rule basis, climate days missing in window (seasons with any): sorghum 0.5-0.9",
          int((u0[u0.crop == "sorghum"].short_f3 > 0).sum()), "of", int((u0.crop == "sorghum").sum()),
          "; pearl millet 110 d", int((u0[u0.crop == "pearl_millet"].short_pm110 > 0).sum()), "of", int((u0.crop == "pearl_millet").sum()))
    print("sorghum 0.5-0.9 window, days after sowing (from-to, seasons):",
          u0[u0.crop == "sorghum"].groupby(["f3_from_day", "f3_to_day"]).size().to_dict())
    print("seasons with fewer than 150 climate days after sowing:", int((h.drop_duplicates("season_key").days_s150 < 150).sum()))
    mz = h.crop == "maize"
    print("check: maize sine recompute vs 0012 dd_main, max abs diff",
          round(float((h.loc[mz, "dd_sine"] - h.loc[mz, "dd_main"]).abs().max()), 3))
    irr = h.irrigated_no_drought.astype(str) == "True"
    h["Ld"] = np.where(irr, 0.0, np.clip(h.crop.map(KY) * (1 - h.rain_ratio), 0, 1))
    for v, (basis, k, fl) in VARIANTS.items():
        kk = h.crop.map(K[k]) if isinstance(k, str) else k
        lh = 1 - np.exp(-kk * h[f"dd_{basis}all" if basis == "s150" else f"dd_{basis}"])
        L = 1 - (1 - h.Ld) * (1 - lh)
        h[f"Lh_{v}"] = lh
        h[f"class_{v}"] = np.select([lh.isna(), (lh >= fl) & (h.Ld >= fl), lh >= fl, h.Ld >= fl],
                                    ["no estimate", "hot_dry", "heat", "drought"], "none")
        h[f"tier_{v}"] = np.select([L.isna(), L < fl, L < .25, L < .5], ["no estimate", "none", "moderate", "severe"], "extreme")
    h.to_csv(out, index=False)

    pd.set_option("display.width", 250)
    print("before (0012 heat or hot_dry, C/G practices): seasons", h.season_key.nunique(), "comparisons", h.group_id.nunique(),
          "trials", h.trial_id.nunique(), "practice x crop cells", h.groupby(["practice_id", "crop"]).ngroups)
    print("  no heat function:", h[~fn].group_id.nunique(), "comparisons,", h[~fn].trial_id.nunique(), "trials")
    u = h[fn].drop_duplicates("season_key")
    for v in ("rule_kc_B2", "rule_kh_B2", "ruleM_kc_B2", "peteT_k0.01_B2", "pete_k0.01_B2", "s150all_k0.01_B2", "sine_k0.01_B2"):
        print(f"\nseason Lh, {v}, function base:")
        print(u.groupby(["hazard", "crop"]).agg(n=("season_key", "size"), median=(f"Lh_{v}", "median"),
              p90=(f"Lh_{v}", lambda x: x.quantile(.9)), max=(f"Lh_{v}", "max"),
              n_ge_10pc=(f"Lh_{v}", lambda x: int((x >= .1).sum()))).round(3).to_string())
    c = pd.read_csv(f"{d}/comparison_estimates.csv")
    e = c[c.hazard.isin(["heat", "hot_dry"]) & (c.estimable == True) & (c.tier != "any")]  # noqa: E712
    for v in VARIANTS:
        k = h[h[f"class_{v}"].isin(["heat", "hot_dry"])]
        print(f"\n== {v}: keep a heat class: seasons {k.season_key.nunique()}, comparisons {k.group_id.nunique()}, "
              f"trials {k.trial_id.nunique()}, cells {k.groupby(['practice_id', 'crop']).ngroups}; "
              f"estimable 0012 comparisons kept {len(set(e.group_id) & set(k.group_id))} of {e.group_id.nunique()}")
        print(k.groupby(["practice_id", "crop", f"class_{v}", f"tier_{v}"]).agg(
            comparisons=("group_id", "nunique"), trials=("trial_id", "nunique"), seasons=("season_key", "nunique")).to_string())
        print(" 0012 class -> new class (comparisons):", h.groupby(["hazard", f"class_{v}"]).group_id.nunique().to_dict())
    print("\n== estimable 0012 comparisons, season by season")
    seen = set()
    for _, r in e.iterrows():
        ss = [s.strip() for s in str(r.stress_seasons).split("|")]
        sub = h[(h.group_id == r.group_id) & (h.hazard == r.hazard) & (h.tier == r.tier)
                & h.season.astype(str).str.split(".").str[0].isin(ss)]
        for s in sub.itertuples():
            if (s.trial_id, s.season_key) in seen:
                continue
            seen.add((s.trial_id, s.season_key))
            print(f"{s.practice_id} {s.crop} {s.trial_id} {s.season} (0012 {s.hazard}/{s.tier}): RULE DD {s.dd_rule:.1f} -> Lh "
                  f"{100 * h.at[s.Index, 'Lh_rule_kc_B2']:.1f} % (high k {100 * h.at[s.Index, 'Lh_rule_kh_B2']:.1f} %), "
                  f"{h.at[s.Index, 'class_rule_kc_B2']}/{h.at[s.Index, 'tier_rule_kc_B2']} "
                  f"(high k {h.at[s.Index, 'class_rule_kh_B2']}/{h.at[s.Index, 'tier_rule_kh_B2']}); "
                  f"before (peteT): DD {s.dd_peteT:.1f} -> Lh "
                  f"{100 * h.at[s.Index, 'Lh_peteT_k0.01_B2']:.1f} % (k 0.017 {100 * h.at[s.Index, 'Lh_peteT_k0.017_B2']:.1f} %), "
                  f"{h.at[s.Index, 'class_peteT_k0.01_B2']}/{h.at[s.Index, 'tier_peteT_k0.01_B2']} "
                  f"(k 0.017 {h.at[s.Index, 'class_peteT_k0.017_B2']}/{h.at[s.Index, 'tier_peteT_k0.017_B2']}); raw Tmin: DD sine150 {s.dd_s150:.1f} -> Lh "
                  f"{100 * h.at[s.Index, 'Lh_pete_k0.01_B2']:.1f} % (k 0.017 {100 * h.at[s.Index, 'Lh_pete_k0.017_B2']:.1f} %), "
                  f"Pete basis B2 {h.at[s.Index, 'class_pete_k0.01_B2']}/{h.at[s.Index, 'tier_pete_k0.01_B2']} "
                  f"(k 0.017 {h.at[s.Index, 'class_pete_k0.017_B2']}/{h.at[s.Index, 'tier_pete_k0.017_B2']}); "
                  f"DD to maturity {s.dd_smat:.1f}; window sine {s.dd_sine:.1f}, Tmax {s.dd_tmax:.1f}; "
                  f"Lh {100 * h.at[s.Index, 'Lh_sine_k0.01_B2']:.1f} %, "
                  f"Lh Tmax {100 * (1 - math.exp(-0.01 * s.dd_tmax)):.1f} %, Ld {100 * s.Ld:.0f} % -> B2 "
                  f"{h.at[s.Index, 'class_sine_k0.01_B2']}/{h.at[s.Index, 'tier_sine_k0.01_B2']}; Tmax basis "
                  f"{h.at[s.Index, 'class_tmax_k0.01_B2']}/{h.at[s.Index, 'tier_tmax_k0.01_B2']}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
