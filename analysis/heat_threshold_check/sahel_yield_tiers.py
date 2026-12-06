"""Sahel check, pass tests 4 and 5 (decision 0009, section 5): do the heat tiers order
subnational yields?

    python3 -I sahel_yield_tiers.py <hvstat_africa_data_v1.2.csv> <tier_table.csv> [--min-years 15]

Reads two files and writes nothing; it prints a report. Both inputs are treated as untrusted
data, so run it with `python3 -I` from this folder and pass the files as arguments.

Yields: HarvestStat Africa v1.2 (Lee et al. 2025; Dryad doi:10.5061/dryad.vq83bk42w, CC0).
Rows are summed per FEWS NET admin unit (`fnid`), crop, season and harvest year: production
over area. Rows with a non-zero `qc_flag` are dropped and counted.

Tier table, from the pipeline session (cc4a-hazards), one row per admin unit, crop, season and
year. Required columns:
    fnid         FEWS NET admin unit id, as in the HarvestStat boundary file
    crop         pearl_millet or sorghum
    year         harvest year, to match HarvestStat `harvest_year`
    tier_old     none, moderate, severe or extreme, under the old thresholds
    tier_new     the same, under T2
Optional columns:
    season_name  to match HarvestStat seasons where a country has two
    dd_new       degree days above the T2 moderate threshold, crop-area mean (test 5)
    tier_new_plus_se, tier_new_minus_se   tiers at the Tmax offset +/- 1 SE

Test 4: in each country and crop, the log yield of each admin unit is detrended linearly over
its own years. The mean anomaly per tier should fall from none to moderate to severe. A tier
with fewer than 10 unit-years is reported but not judged. A 95 % interval comes from 1000
bootstrap draws over admin units.
Test 5: the mean dd_new rises by tier.
"""
import csv, math, random, statistics as st, sys
from collections import defaultdict

TIERS = ["none", "moderate", "severe", "extreme"]
NEED_Y = ["fnid", "country", "product", "harvest_year", "area", "production", "qc_flag"]
NEED_T = ["fnid", "crop", "year", "tier_old", "tier_new"]
# The tiers are for the main rain-fed season. HarvestStat calls it "Main" (Nigeria: "Wet").
# Off-season and non-rain-fed rows are dropped: Chad "Cold-off", Niger "Dry" (irrigated),
# Mauritania "Bas-fond", "Walo", "Decrue controlee", "Dam retention" and "Annual", Cameroon's
# two northern seasons and "Annual", and irrigated or recessional systems within "Main".
MAIN_SEASONS = {"main", "wet"}
OFF_SYSTEMS = {"irrigated", "recessional (ps)", "surface water", "dam irrigation", "parastatal recessional"}


def crop_of(product):
    # Plain product names only. Burkina Faso adds "Sorghum (Red)" rows from 2008 beside "Sorghum",
    # whose area runs on unchanged across 2008, so the sub-type looks like a subset; summing both
    # would double count. Sahel "Millet" is mostly pearl millet; finger millet, fonio etc. are left out.
    p = product.strip().lower()
    if p == "sorghum":
        return "sorghum"
    if p in ("millet", "millet (pearl)", "pearl millet"):
        return "pearl_millet"
    return None


def num(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def load_yields(path):
    rows = csv.DictReader(open(path, newline="", encoding="utf-8"))
    miss = [c for c in NEED_Y if c not in (rows.fieldnames or [])]
    if miss:
        raise SystemExit(f"yield file: missing columns {miss}; found {rows.fieldnames}")
    # agg[(fnid, crop, season, year)][production system] = [production, area]
    agg = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0]))
    country, dropped, products, skipped = {}, 0, defaultdict(int), defaultdict(int)
    for r in rows:
        c = crop_of(r["product"])
        if not c:
            continue
        products[(c, r["product"])] += 1
        if r["qc_flag"] not in ("", "0", "0.0"):
            dropped += 1
            continue
        season = r.get("season_name", "").strip().lower()
        ps = r.get("crop_production_system", "").strip().lower()
        if season not in MAIN_SEASONS or ps in OFF_SYSTEMS:
            skipped[(r["country"], r.get("season_name", ""), r.get("crop_production_system", ""))] += 1
            continue
        a, p, y = num(r["area"]), num(r["production"]), num(r["harvest_year"])
        if not a or p is None or y is None or a <= 0:
            continue
        k = (r["fnid"], c, "main", int(y))
        agg[k][ps][0] += p
        agg[k][ps][1] += a
        country[r["fnid"]] = r["country"]
    out, dup = {}, 0
    for k, by_ps in agg.items():
        # Burkina Faso reports some unit-years twice, as "All (PS)" and as "Rainfed (PS)" with
        # near-identical area and production: keep "All (PS)" and drop the duplicate.
        if "all (ps)" in by_ps and "rainfed (ps)" in by_ps:
            del by_ps["rainfed (ps)"]
            dup += 1
        p = sum(v[0] for v in by_ps.values())
        a = sum(v[1] for v in by_ps.values())
        if p > 0:
            out[k] = p / a
    return out, country, dropped, products, skipped, dup


def detrend(yields, min_years):
    by = defaultdict(list)
    for (f, c, s, y), v in yields.items():
        by[(f, c, s)].append((y, math.log(v)))
    anom = {}
    for (f, c, s), pts in by.items():
        if len(pts) < min_years:
            continue
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        mx, my = st.mean(xs), st.mean(ys)
        sxx = sum((x - mx) ** 2 for x in xs)
        b = sum((x - mx) * (v - my) for x, v in pts) / sxx if sxx else 0.0
        for x, v in pts:
            anom[(f, c, s, x)] = v - my - b * (x - mx)
    return anom


def by_tier(pairs):
    d = defaultdict(list)
    for t, a, _ in pairs:
        d[t].append(a)
    return d


def boot(pairs, reps=1000, seed=1):
    units = sorted({u for _, _, u in pairs})
    per = defaultdict(list)
    for t, a, u in pairs:
        per[u].append((t, a))
    rnd = random.Random(seed)
    draws = defaultdict(list)
    for _ in range(reps):
        d = defaultdict(list)
        for u in (rnd.choice(units) for _ in units):
            for t, a in per[u]:
                d[t].append(a)
        for t, v in d.items():
            draws[t].append(st.mean(v))
    ci = {}
    for t, v in draws.items():
        v.sort()
        ci[t] = (v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1])
    return ci


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    min_years = int(sys.argv[sys.argv.index("--min-years") + 1]) if "--min-years" in sys.argv else 15
    # Units cut by the pipeline's box are summarised over the inside part only; by default keep
    # units lying wholly inside (unit_share_in_box >= 0.999).
    min_share = float(sys.argv[sys.argv.index("--min-share") + 1]) if "--min-share" in sys.argv else 0.999
    yields, country, dropped, products, skipped, dup = load_yields(sys.argv[1])
    anom = detrend(yields, min_years)
    rows = csv.DictReader(open(sys.argv[2], newline="", encoding="utf-8"))
    miss = [c for c in NEED_T if c not in (rows.fieldnames or [])]
    if miss:
        raise SystemExit(f"tier table: missing columns {miss}; found {rows.fieldnames}")
    tiers = list(rows)
    if "unit_share_in_box" in tiers[0]:
        n0 = len({r["fnid"] for r in tiers})
        tiers = [r for r in tiers if (num(r["unit_share_in_box"]) or 0) >= min_share]
        print(f"tier units kept at unit_share_in_box >= {min_share}: {len({r['fnid'] for r in tiers})} of {n0}")
    print(f"yield rows kept per unit-season-year: {len(yields)}; dropped for qc_flag: {dropped}; "
          f"All/Rainfed duplicates removed: {dup}; detrended (>= {min_years} years): {len(anom)}")
    print("products mapped:", dict(products))
    print("rows skipped as off-season or not rain-fed:", dict(skipped))
    seasonal = "season_name" in tiers[0]
    idx = defaultdict(list)
    for k in anom:
        idx[(k[0], k[1], k[3])].append(k)
    for col in ("tier_old", "tier_new", "tier_new_plus_se", "tier_new_minus_se"):
        if col not in tiers[0]:
            continue
        print(f"\n== {col}")
        groups = defaultdict(list)
        for r in tiers:
            s = r["season_name"].strip().lower() if seasonal else ""
            keys = [(r["fnid"], r["crop"], s, int(float(r["year"])))]
            if not seasonal:
                keys = idx[(r["fnid"], r["crop"], int(float(r["year"])))]
            for k in keys:
                if k in anom and r[col] in TIERS:
                    groups[(country.get(r["fnid"], "?"), r["crop"])].append((r[col], anom[k], r["fnid"]))
        for crop in sorted({c for _, c in groups}):
            groups[("ALL", crop)] = [p for (cty, c), v in list(groups.items()) if c == crop and cty != "ALL" for p in v]
        for (cty, crop), pairs in sorted(groups.items()):
            d, ci = by_tier(pairs), boot(pairs)
            line = []
            for t in TIERS:
                if t in d:
                    lo, hi = ci.get(t, (float("nan"),) * 2)
                    line.append(f"{t} n={len(d[t])} mean {100 * st.mean(d[t]):+.1f} % ({100 * lo:+.1f} to {100 * hi:+.1f})")
            judged = [t for t in ("none", "moderate", "severe") if len(d.get(t, [])) >= 10]
            means = [st.mean(d[t]) for t in judged]
            ok = len(judged) >= 2 and all(a > b for a, b in zip(means, means[1:]))
            print(f"  {cty} {crop}: " + "; ".join(line) + f"  | test 4 on {judged}: {'pass' if ok else 'FAIL or not testable'}")
    if "dd_new" in tiers[0]:
        print("\n== test 5: mean dd_new by tier_new")
        d = defaultdict(list)
        for r in tiers:
            v = num(r["dd_new"])
            if v is not None and r["tier_new"] in TIERS:
                d[(r["crop"], r["tier_new"])].append(v)
        for crop in sorted({k[0] for k in d}):
            m = [(t, st.mean(d[(crop, t)])) for t in TIERS if (crop, t) in d]
            ok = all(a[1] < b[1] for a, b in zip(m, m[1:]))
            print(f"  {crop}: " + ", ".join(f"{t} {v:.1f}" for t, v in m) + f"  | {'pass' if ok else 'FAIL'}")


if __name__ == "__main__":
    main()
