"""Step 1: ERA paired seasons -> CC4A practice, trial_id and unique site-season windows.

Reads the ERA LTE package (read-only). Writes OUT/paired_seasons.csv and OUT/site_seasons.csv.
"""

import pandas as pd

import config as C


def main():
    r = pd.read_csv(C.ERA_PKG, dtype=str, keep_default_na=False)
    assert len(r) == 500, len(r)
    d = pd.DataFrame({
        "lte_id": r["LTE.ID"],
        "group_id": r["michel_analysis_group_id"],
        "group_suffix": r["michel_analysis_group_id"].str[-6:],
        "site": r["Site.ID"],
        "crop": r["Product.Simple"].map(C.CROP),
        "season_label": r["M.Year"],
        "pr_name": r["PrName"],
        "treatment": r["T.Descrip"],
        "control": r["C.Descrip"],
        "control_arm": r["CID"],
        "yield_t": pd.to_numeric(r["pipeline_treatment_yield_t_ha"]),
        "yield_c": pd.to_numeric(r["pipeline_control_yield_t_ha"]),
        "lat": pd.to_numeric(r["toolkit_query_latitude"]),
        "lon": pd.to_numeric(r["toolkit_query_longitude"]),
        "window_start": pd.to_datetime(r["toolkit_window_start"]),
        "window_end": pd.to_datetime(r["toolkit_window_end"]),
        "era_rain_mm": pd.to_numeric(r["toolkit_rainfall_mm"]),
        "era_rain_source": r["toolkit_climate_source"],
        "era_band": r["toolkit_hazard_status"],
        "era_date_kind": r["toolkit_date_kind"],
    })
    assert d["crop"].notna().all()
    pm = d["group_suffix"].map(C.PRACTICE)
    d["practice_id"] = pm.map(lambda v: v[0] if isinstance(v, tuple) else "none")
    d["practice_note"] = pm.map(lambda v: v[1] if isinstance(v, tuple) else "")
    d["trial_id"] = d["lte_id"].map(C.TRIAL)
    assert d["trial_id"].notna().all(), d.loc[d["trial_id"].isna(), "lte_id"].unique()
    d["region"] = d["lte_id"].map(lambda x: "India" if x in C.INDIA else "SSA")
    d["irrigated_no_drought"] = d["lte_id"].isin(C.IRRIGATED_NO_DROUGHT)
    d["season_key"] = (
        d["lte_id"] + "|" + d["lat"].round(4).astype(str) + "|" + d["lon"].round(4).astype(str)
        + "|" + d["window_start"].dt.date.astype(str) + "|" + d["window_end"].dt.date.astype(str)
    )
    C.OUT.mkdir(parents=True, exist_ok=True)
    d.to_csv(C.OUT / "paired_seasons.csv", index=False)

    s = (d.groupby("season_key")
          .agg(lte_id=("lte_id", "first"), site=("site", "first"), crop=("crop", "first"),
               lat=("lat", "first"), lon=("lon", "first"),
               window_start=("window_start", "first"), window_end=("window_end", "first"),
               era_rain_mm=("era_rain_mm", "first"), era_rain_source=("era_rain_source", "first"),
               era_band=("era_band", "first"), region=("region", "first"),
               irrigated_no_drought=("irrigated_no_drought", "first"))
          .reset_index())
    s.to_csv(C.OUT / "site_seasons.csv", index=False)
    print(len(d), "paired seasons;", len(s), "site-season windows;",
          s.groupby(["lat", "lon"]).ngroups, "points")
    print(d.groupby("practice_id")["group_id"].nunique())


if __name__ == "__main__":
    main()
