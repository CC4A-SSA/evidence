"""Step 1b: add the ICRISAT Sadore long-term millet trial (open data) to the paired seasons.

Run after s01_seasons.py (which rewrites paired_seasons.csv and site_seasons.csv) and before
s02. Reads the open table as data only (pandas; nothing in that folder is executed) and
CHIRPS v3 for the sowing-date onset rule (config.SADORE; decision 0008 point 10).

Comparison: residue mulch CR1 vs CR0 (split-plot from 1989) within each of the 10
Treatment codes x 2 N levels: 20 comparisons, pooled to one trial in s04. Yields are
plot means over the 4 replicates (t/ha). The column codes are inferred, Pending expert
review, and every row carries that note.

    PYTHONPATH=../../../climate-toolkit $PY s01b_sadore.py CACHE_DIR
"""

import datetime as dt
import hashlib
import sys

import pandas as pd

import config as C
from climate_toolkit.fetch_data.direct_cloud import fetch_direct

S = C.SADORE
FLAG = "inferred codes (Croprotation = residue split, NApplication 2 = N1): Pending expert review"


def onset_dates(rain, years):
    """First day from S['onset_from'] whose trailing S['onset_days']-day rain reaches S['onset_mm']."""
    roll = rain.rolling(S["onset_days"], min_periods=S["onset_days"]).sum()
    out = {}
    for y in years:
        start = pd.Timestamp(dt.date(y, *S["onset_from"])) + pd.Timedelta(days=S["onset_days"] - 1)
        hit = roll.loc[start:pd.Timestamp(dt.date(y, 9, 30))]
        hit = hit[hit >= S["onset_mm"]]
        out[y] = hit.index[0] if len(hit) else pd.NaT
    return out


def main(cache):
    digest = hashlib.sha256(S["table"].read_bytes()).hexdigest()
    assert digest == S["sha256"], f"Sadore table {digest} is not the downloaded {S['sha256']}"
    t = pd.read_csv(S["table"], sep="\t")
    t = t.astype({"Years": int, "Treatment": int, S["residue_col"]: int, "NApplication": int})
    years = sorted(t["Years"].unique())

    r = fetch_direct("chirps_v3_daily_rnl", location_coord=(S["lat"], S["lon"]),
                     date_from=dt.date(min(years), 1, 1), date_to=dt.date(max(years), 12, 31),
                     cache_dir=cache, verbose=False)
    rain = r.set_index(pd.to_datetime(r["date"]))["precipitation"]
    sow = onset_dates(rain, years)
    assert all(pd.notna(v) for v in sow.values()), sow

    m = (t.groupby(["Years", "Treatment", "NApplication", S["residue_col"]])["Grainweight"]
         .mean().unstack(S["residue_col"]) / 1000.0)
    rows = []
    for (y, trt, nn), v in m.iterrows():
        a = sow[y]
        b = a + pd.Timedelta(days=S["cycle_days"] - 1)
        n_lab = S["n_codes"][nn]
        gid = f"SADORE-T{trt:02d}-{n_lab}"
        rows.append({
            "lte_id": S["lte_id"], "group_id": gid, "group_suffix": gid, "site": "Sadore",
            "crop": S["crop"], "season_label": str(y), "pr_name": "residue mulch",
            "treatment": f"CR1 ({S['residue_col']}={S['residue_codes']['CR1']}), Treatment {trt}, {n_lab}",
            "control": f"CR0 ({S['residue_col']}={S['residue_codes']['CR0']}), Treatment {trt}, {n_lab}",
            "control_arm": f"T{trt}-{n_lab}-CR0",
            "yield_t": round(float(v[S["residue_codes"]["CR1"]]), 4),
            "yield_c": round(float(v[S["residue_codes"]["CR0"]]), 4),
            "lat": S["lat"], "lon": S["lon"], "window_start": a, "window_end": b,
            "era_rain_mm": float("nan"), "era_rain_source": "", "era_band": "",
            "era_date_kind": "onset_rule_20mm_3d",
            "practice_id": S["practice_id"],
            "practice_note": f"residue mulch vs none, same plot (system code {trt}, {n_lab}); {FLAG}",
            "trial_id": S["trial_id"], "region": "SSA", "irrigated_no_drought": False,
        })
    d = pd.DataFrame(rows)
    d["season_key"] = (d["lte_id"] + "|" + d["lat"].round(4).astype(str) + "|" + d["lon"].round(4).astype(str)
                       + "|" + d["window_start"].dt.date.astype(str) + "|" + d["window_end"].dt.date.astype(str))

    for k in ("window_start", "window_end"):  # same text format as s01 writes
        d[k] = d[k].dt.strftime("%Y-%m-%d")
    p = pd.read_csv(C.OUT / "paired_seasons.csv")
    p = p[p["lte_id"] != S["lte_id"]]
    p = pd.concat([p, d[p.columns]], ignore_index=True)
    p.to_csv(C.OUT / "paired_seasons.csv", index=False)

    s = pd.read_csv(C.OUT / "site_seasons.csv")
    s = s[s["lte_id"] != S["lte_id"]]
    ss = (d.groupby("season_key").first().reset_index())
    s = pd.concat([s, ss[s.columns]], ignore_index=True)
    s.to_csv(C.OUT / "site_seasons.csv", index=False)
    pd.Series({y: v.date() for y, v in sow.items()}, name="sowing_onset").to_csv(C.OUT / "sadore_sowing_onset.csv",
                                                                               index_label="year")
    print(len(d), "Sadore paired seasons;", d["group_id"].nunique(), "comparisons;", len(ss), "seasons")
    print({y: v.strftime("%m-%d") for y, v in sow.items()})


if __name__ == "__main__":
    main(sys.argv[1])
