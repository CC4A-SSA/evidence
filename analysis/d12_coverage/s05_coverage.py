"""Step 5: coverage map of practice x crop x hazard x tier.

Layers, best first:
  measured     - m estimated from ERA paired seasons (D12), n trials
  seasons_only - ERA stress seasons exist but m is not estimable (too few seasons, L_C < 10 %)
  reported     - evidence_register hazard_mitigation rows (A1/A2), tier mostly unclassified
  candidate    - LTE register candidate, data not in hand
"""

import io
import re
import subprocess

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import config as C

HAZ = ["drought", "heat", "hot_dry"]
TIERS = ["moderate", "severe", "extreme", "unclassified"]
CROPS = ["maize", "rice", "sorghum", "pearl_millet", "millet", "wheat", "cassava", "cocoa", "coffee",
         "tea", "soybean", "groundnut", "cowpea", "bean", "pigeonpea", "cattle", "livestock", "rangeland",
         "pasture", "cereal", "general"]
IDX = {"empty": 0, "candidate": 1, "reported": 2, "era5land_pre1981": 3, "seasons_only": 4, "measured": 5, "held": 6}
RANK = {"measured": 4, "seasons_only": 3, "held": 3, "era5land_pre1981": 2.5, "reported": 2, "candidate": 1,
        "empty": 0}


def crop_of(text):
    s = str(text).lower()
    for c in CROPS:
        if c.replace("_", " ") in s or c in s:
            return {"millet": "pearl_millet", "rangeland": "livestock", "pasture": "livestock",
                    "cattle": "livestock"}.get(c, c)
    return s.split()[0] if s.strip() else "general"


def main(out=None, held=None, title_note="", flag_cols=None, footnote=None, held_out_cols=None):
    """out: folder with trial_estimates.csv and cell_stability.csv (default C.OUT); writes there.
    held: {(practice_id, crop): reason} for cells whose tiers wait on new bands (step 4 left them out).
    flag_cols: {boolean column of trial_estimates: its reason column}; a trial row with the flag set is
    listed as provisional for its cell (as the Sadore trial is), with that row's reason.
    footnote: replaces the map's footnote.
    held_out_cols: {boolean column of trial_estimates: its reason column}; a trial row with the flag set
    gives no m to its cell: it counts as seasons only, and its m and reason are listed in m_held_out."""
    out = out or C.OUT
    held = held or {}
    flag_cols = flag_cols or {}
    held_out_cols = held_out_cols or {}
    practices = pd.read_csv(io.StringIO(subprocess.run(
        ["git", "-C", str(C.REPO), "show", "main:data/practices_in_scope.csv"],
        capture_output=True, text=True, check=True).stdout))
    reg = pd.read_csv(io.StringIO(subprocess.run(
        ["git", "-C", str(C.REPO), "show", "main:data/evidence_register.csv"],
        capture_output=True, text=True, check=True).stdout), dtype=str, keep_default_na=False)
    tr = pd.read_csv(out / "trial_estimates.csv")
    cand = pd.read_csv(C.LTE_DIR / "lte_candidates.csv", dtype=str, keep_default_na=False)

    cells = {}

    def add(pid, crop, hz, tier, status, **kw):
        k = (pid, crop, hz, tier)
        c = cells.setdefault(k, {"status": "empty", "trials_measured": set(), "trials_seasons": set(),
                                 "m_values": [], "evidence_ids": set(), "candidates": set(),
                                 "trials_pre1981": set(), "m_pre1981": [], "unstable": set(),
                                 "provisional": set(), "held": set(), "held_out": set()})
        if RANK[status] > RANK[c["status"]]:
            c["status"] = status
        if kw.get("m_pre1981") is not None and np.isfinite(kw["m_pre1981"]):
            c["m_pre1981"].append(kw["m_pre1981"])
        for f in ("trials_measured", "trials_seasons", "evidence_ids", "candidates", "trials_pre1981", "unstable",
                  "provisional", "held", "held_out"):
            if kw.get(f):
                c[f].add(kw[f])
        if kw.get("m") is not None and np.isfinite(kw["m"]):
            c["m_values"].append(kw["m"])

    tr["climate_flag"] = tr["climate_flag"].fillna("")

    def prov(r):
        if r.trial_id in C.PROVISIONAL_TRIALS:
            return f"{r.trial_id}: {C.PROVISIONAL_TRIALS[r.trial_id]}"
        for f, why in flag_cols.items():
            if getattr(r, f) is True or getattr(r, f) == "True":
                return f"{r.trial_id}: {getattr(r, why)}"
        return None

    def held_out(r):
        for f, why in held_out_cols.items():
            if getattr(r, f) is True or getattr(r, f) == "True":
                return f"{r.trial_id} m={r.m:.2f}: {getattr(r, why)}"
        return None

    for r in tr[tr["tier"].isin(TIERS[:3])].itertuples():
        if r.climate_flag and r.hazard != "drought":
            # Heat tiers from uncorrected ERA5-Land (pre-1981): reported apart, not comparable.
            add(r.practice_id, r.crop, r.hazard, r.tier, "era5land_pre1981", trials_pre1981=r.trial_id,
                m_pre1981=r.m)
        elif r.n_estimable > 0 and pd.notna(r.m) and held_out(r):
            add(r.practice_id, r.crop, r.hazard, r.tier, "seasons_only", trials_seasons=r.trial_id,
                held_out=held_out(r), provisional=prov(r))
        elif r.n_estimable > 0 and pd.notna(r.m):
            stable = r.L_C >= C.MIN_LC_POOL
            add(r.practice_id, r.crop, r.hazard, r.tier, "measured", trials_measured=r.trial_id,
                trials_seasons=r.trial_id, m=r.m if stable else None,
                unstable=None if stable else f"{r.trial_id} m={r.m:.2f} (L_C={r.L_C:.2f})",
                provisional=prov(r))
        else:
            add(r.practice_id, r.crop, r.hazard, r.tier, "seasons_only", trials_seasons=r.trial_id,
                provisional=prov(r))

    for (pid, crop), why in held.items():
        for hz in HAZ:
            for tier in TIERS[:3]:
                add(pid, crop, hz, tier, "held", held=why)

    hm = reg[reg["supports"] == "hazard_mitigation"]
    for r in hm.itertuples():
        hz = r.hazard if r.hazard in ("drought", "heat") else ""
        if not hz or not re.match(r"^[CG]\d", r.practice_id):
            continue
        tier = r.stress_level if r.stress_level in TIERS[:3] else "unclassified"
        add(r.practice_id, crop_of(r.commodity), hz, tier, "reported", evidence_ids=r.evidence_id)

    for r in cand.itertuples():
        txt = str(r.stress_seasons_likely).lower()
        if (not re.match(r"^[CG]\d", r.practice_id) or txt.startswith("no")
                or str(r.site).startswith(C.CANDIDATES_IN_PIPELINE)):
            continue
        hz = "heat" if "heat" in txt and "drought" not in txt and "dry" not in txt else "drought"
        add(r.practice_id, crop_of(r.crop_or_livestock), hz, "unclassified", "candidate",
            candidates=str(r.site).split(",")[0])

    rows = []
    for (pid, crop, hz, tier), c in sorted(cells.items()):
        mv = c["m_values"]
        rows.append({"practice_id": pid, "commodity": crop, "hazard": hz, "tier": tier, "status": c["status"],
                     "n_trials_measured": len(c["trials_measured"]),
                     "descriptive_only": 0 < len(c["trials_measured"]) < C.DESCRIPTIVE_BELOW_TRIALS,
                     "m_median_across_trials": round(float(np.median(mv)), 3) if mv else np.nan,
                     "m_range": f"{min(mv):.2f} to {max(mv):.2f}" if mv else "",
                     "trials": "|".join(sorted(c["trials_measured"] | c["trials_seasons"])),
                     "evidence_ids": "|".join(sorted(c["evidence_ids"])),
                     "candidate_sites": "|".join(sorted(c["candidates"])),
                     "trials_era5land_pre1981_heat": "|".join(sorted(c["trials_pre1981"])),
                     "m_era5land_pre1981": "|".join(f"{v:.2f}" for v in c["m_pre1981"]),
                     "m_unstable_low_LC": "|".join(sorted(c["unstable"])),
                     "provisional_trials": "|".join(sorted(c["provisional"])),
                     "held": "|".join(sorted(c["held"])),
                     **({"m_held_out": "|".join(sorted(c["held_out"]))} if held_out_cols else {})})
    cov = pd.DataFrame(rows)
    st = pd.read_csv(out / "cell_stability.csv")
    unstable = {(r.practice_id, r.crop, r.hazard, r.tier) for r in st.itertuples() if r.unstable_1se}
    cov["unstable_1se"] = [(a, b, c, d) in unstable for a, b, c, d in
                           zip(cov["practice_id"], cov["commodity"], cov["hazard"], cov["tier"])]
    # Practices with nothing at all get one empty row so the gap shows.
    for pid in practices["practice_id"]:
        if pid not in set(cov["practice_id"]):
            cov = pd.concat([cov, pd.DataFrame([{"practice_id": pid, "commodity": "(none)", "hazard": "",
                                                 "tier": "", "status": "empty", "n_trials_measured": 0}])])
    cov = cov.sort_values(["practice_id", "commodity", "hazard", "tier"])
    cov.to_csv(out / "coverage_map.csv", index=False)
    plot(cov, practices, out, title_note, footnote)
    print(cov.groupby(["status"]).size())


def plot(cov, practices, out=None, title_note="", footnote=None):
    out = out or C.OUT
    cols = [(h, t) for h in HAZ for t in TIERS]
    rowkeys = sorted({(r.practice_id, r.commodity) for r in cov.itertuples()})
    grid = np.zeros((len(rowkeys), len(cols)))
    labels = [["" for _ in cols] for _ in rowkeys]
    look = {(r.practice_id, r.commodity, r.hazard, r.tier): r for r in cov.itertuples()}
    for i, (pid, crop) in enumerate(rowkeys):
        for j, (h, t) in enumerate(cols):
            r = look.get((pid, crop, h, t))
            if r is None:
                continue
            grid[i, j] = IDX[r.status]
            if r.status == "measured":
                mm = "n/a" if pd.isna(r.m_median_across_trials) else f"{r.m_median_across_trials:.2f}"
                labels[i][j] = f"{int(r.n_trials_measured)}\nm={mm}"
            elif r.status == "reported":
                labels[i][j] = str(len(str(r.evidence_ids).split("|")))
            if isinstance(getattr(r, "trials_era5land_pre1981_heat", ""), str) and r.trials_era5land_pre1981_heat:
                labels[i][j] = (labels[i][j] + "\n" if labels[i][j] else "") + "+pre-81"
            if pd.notna(getattr(r, "unstable_1se", False)) and bool(getattr(r, "unstable_1se", False)):
                labels[i][j] = (labels[i][j] + "\n" if labels[i][j] else "") + "~1SE"
            if isinstance(getattr(r, "provisional_trials", ""), str) and r.provisional_trials:
                labels[i][j] = (labels[i][j] + "\n" if labels[i][j] else "") + "+prov"
            if isinstance(getattr(r, "m_held_out", ""), str) and getattr(r, "m_held_out", ""):
                labels[i][j] = (labels[i][j] + "\n" if labels[i][j] else "") + "m held out"
            if r.status == "era5land_pre1981":
                labels[i][j] = "pre-81"
            elif r.status == "candidate":
                labels[i][j] = str(len(str(r.candidate_sites).split("|")))
            elif r.status == "held":
                labels[i][j] = "held"
    names = dict(zip(practices["practice_id"], practices["practice_name"]))
    from matplotlib.colors import ListedColormap
    cmap = ListedColormap(["#f4f3ef", "#d9d2bf", "#9fb7d6", "#c9a3d6", "#f2c46d", "#2f7d4f", "#bdbdb8"])
    fig, ax = plt.subplots(figsize=(13, 0.34 * len(rowkeys) + 2.2))
    ax.imshow(grid, cmap=cmap, vmin=-0.5, vmax=6.5, aspect="auto")
    for i in range(len(rowkeys)):
        for j in range(len(cols)):
            if labels[i][j]:
                ax.text(j, i, labels[i][j], ha="center", va="center", fontsize=6.5,
                        color="white" if grid[i, j] == 5 else "#1f1f1e")
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels([f"{h.replace('_', ' ')}\n{t}" for h, t in cols], fontsize=7, rotation=0)
    ax.set_yticks(range(len(rowkeys)))
    ax.set_yticklabels([f"{p} {names.get(p, '').split(' (')[0].split(':')[-1].strip()[:34]} | {c}"
                        for p, c in rowkeys], fontsize=7)
    for x in (3.5, 7.5):
        ax.axvline(x, color="white", lw=3)
    from matplotlib.patches import Patch
    leg = [Patch(color=cmap((k + 0.5) / 7), label=l) for k, l in
           [(5, "measured m (n trials, median m)"), (4, "ERA stress seasons, m not estimable"),
            (3, "heat tier from uncorrected ERA5-Land, pre-1981 (not comparable)"),
            (2, "reported in register (n rows)"), (1, "LTE candidate, no data yet (n sites)"),
            (0, "empty")] + ([(6, "held: tiers wait for new bands")] if (cov["status"] == "held").any() else [])]
    fig.legend(handles=leg, loc="lower center", bbox_to_anchor=(0.5, 0.012), ncol=3, fontsize=7, frameon=False)
    ax.set_title("CC4A adaptation evidence coverage: practice x crop x hazard x tier (D12, internal, "
                 "Pending expert review)" + title_note, fontsize=9, loc="left")
    fig.text(0.01, 0.002, footnote or (
             "+pre-81: the cell also holds heat-tier seasons from uncorrected ERA5-Land "
             "(before 1981), kept apart and not comparable. ~1SE: seasons enter or leave the cell when the Tmax "
             "offset moves by 1 SE (cc4a-hazards 0010). +prov: includes a trial with inferred treatment codes "
             "(Sadore) or brought-in shrub mulch (Gampela). 'unclassified' = tier not known."),
             fontsize=6.5, color="#6b6b68")
    fig.tight_layout(rect=(0, 0.045, 1, 1))
    fig.savefig(out / "coverage_map.png", dpi=170)


if __name__ == "__main__":
    main()
