"""Site-level check of the 12 C daily-range assumption (decision 0014 point 9).

Holds no data. Reads, read only, the decision-0012 ERA climate files (d12_era_all/climate,
daily CHIRPS v3 rain and CHIRTS-ERA5 Tmax and Tmin per trial site) and site_seasons.csv:

    python3 -I era_range_check.py <d12_era_all folder>

For each maize site-season it takes planting (the middle of plant_lo and plant_hi), and two
windows: planting to +149 days (Lobell's 150-day season) and the maize heat window of 0012
(planting +52 days, 57 days long). Tmax is corrected by the site's decision-0010 offset, as in
0012. Tmin is taken two ways: raw (convention A, as 0012) and corrected by the same offset
(convention B, the main one: Pete ruled on 9 Dec 2026, "Yes, same offset", cc4a-hazards decision
0015 point 5; CHIRTS-ERA5 Tmin is Tmax less the ERA5 daily range, so the Tmax offset is in Tmin too,
and the range stays the source's raw range). A and the assumed 12 C range are sensitivities. It
reports, per window:
- the mean daily range, corrected Tmax minus raw Tmin (and raw Tmax minus raw Tmin);
- degree days above 30 C four ways: daily Tmax minus 30; single sine between corrected Tmax and
  raw Tmin (A; Baskerville and Emin 1969, as 0012's dd_main); single sine between corrected Tmax
  and corrected Tmin (B, raw range); single sine with Tmin = Tmax - 12;
- the mean loss 1 - exp(-0.01 DD) for each.
All SSA maize site-seasons, then those inside a Kenya bounding box (lat -4.7 to 5.0, lon 33.9 to
41.9; approximate, it also takes in border areas of neighbours). Unweighted means over
site-seasons. A site-level check, not a cube result.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

BASE, K, ASSUMED = 30.0, 0.01, 12.0
HEAT_WINDOW = (52, 57)  # maize, analysis/d12_coverage/config.py


def sine_dd(tmin, tmax, base):
    tmin, tmax = np.asarray(tmin, float), np.asarray(tmax, float)
    m, w = (tmax + tmin) / 2, (tmax - tmin) / 2
    out = np.where(tmin >= base, m - base, 0.0)
    part = (tmax > base) & (tmin < base) & (w > 0)
    th = np.arcsin(np.clip((base - m[part]) / w[part], -1, 1))
    out[part] = ((m[part] - base) * (math.pi / 2 - th) + w[part] * np.cos(th)) / math.pi
    return np.where(np.isnan(tmin) | np.isnan(tmax), np.nan, out)


def main(folder: Path) -> None:
    s = pd.read_csv(folder / "site_seasons.csv", parse_dates=["plant_lo", "plant_hi"])
    s = s[(s.crop == "maize") & (s.region == "SSA")]
    off = pd.read_csv(folder / "site_tmax_offsets_0010.csv")
    offd = {(round(a, 4), round(b, 4)): o for a, b, o in zip(off.lat, off.lon, off.tmax_offset_c)}
    rows = []
    for r in s.itertuples():
        f = folder / "climate" / f"{r.lat:.4f}_{r.lon:.4f}.csv"
        key = (round(r.lat, 4), round(r.lon, 4))
        if not f.exists() or key not in offd:
            continue
        c = pd.read_csv(f, parse_dates=["date"]).set_index("date")
        p = r.plant_lo + (r.plant_hi - r.plant_lo) / 2
        p = p.normalize()
        for name, (a, n) in (("season150", (0, 150)), ("heat_window", HEAT_WINDOW)):
            w = c.loc[p + pd.Timedelta(days=a): p + pd.Timedelta(days=a + n - 1)]
            if len(w) < n * 0.9 or w[["tmax_chirts", "tmin_chirts"]].isna().mean().max() > 0.1:
                continue
            tx = w.tmax_chirts.to_numpy() - offd[key]
            tn = w.tmin_chirts.to_numpy()
            rows.append({"season_key": r.season_key, "lat": r.lat, "lon": r.lon, "window": name,
                         "range_corr": np.nanmean(tx - tn), "range_raw": np.nanmean(w.tmax_chirts - tn),
                         "dd_tmax": np.nansum(np.clip(tx - BASE, 0, None)),
                         "dd_sine_obs": np.nansum(sine_dd(tn, tx, BASE)),
                         "dd_sine_raw_range": np.nansum(sine_dd(tn - offd[key], tx, BASE)),
                         "dd_sine_12": np.nansum(sine_dd(tx - ASSUMED, tx, BASE))})
    d = pd.DataFrame(rows)
    d["kenya_box"] = d.lat.between(-4.7, 5.0) & d.lon.between(33.9, 41.9)
    for label, sub in (("all SSA maize", d), ("Kenya box", d[d.kenya_box])):
        print(f"== {label}")
        for name, g in sub.groupby("window"):
            q = g.range_corr.quantile([0.25, 0.5, 0.75]).round(1).tolist()
            print(f"  {name}: {len(g)} site-seasons at {g[['lat', 'lon']].drop_duplicates().shape[0]} sites; "
                  f"range corrected Tmax - Tmin mean {g.range_corr.mean():.1f} C (quartiles {q}), raw {g.range_raw.mean():.1f} C")
            for col, lab in (("dd_tmax", "Tmax minus 30"), ("dd_sine_raw_range", "sine, MAIN (B): both corrected, raw range"),
                             ("dd_sine_obs", "sine, sensitivity A: corrected Tmax, raw Tmin"),
                             ("dd_sine_12", "sine, sensitivity: 12 C range")):
                print(f"    DD30 {lab}: mean {g[col].mean():.1f}; mean loss {100 * (1 - np.exp(-K * g[col])).mean():.1f} %")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
