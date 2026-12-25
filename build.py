#!/usr/bin/env python3
"""Build and check the CC4A evidence tables.

    python3 build.py           rebuild tables/ from data/ and check them
    python3 build.py --check   rebuild into a temporary folder, check, and fail if tables/ is out of date

Everything a person edits is a CSV file in data/. This script only copies, derives and checks:
  - copies the hand-edited tables from data/ to tables/
  - derives hazard_loss (per commodity, hazard and stress level) from the loss functions in
    data/loss_functions.csv and the tier bands (decision 0002): drought bands derived from each crop's ky
    and the loss band set in data/rule_parameters.csv (decision 0014), heat bands from data/hazard_loss_rule.csv
  - derives the drought thresholds in crop_thresholds from data/crop_thresholds_inputs.csv and the same ky
    (heat thresholds are copied from there; they come from cc4a-hazards)
  - writes data_dictionary.csv with the allowed values spelt out
  - checks every table in tables/ against the dictionary and a few consistency rules
Standard library only.
"""
import csv
import re
import math
import filecmp
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
TABLES = os.path.join(HERE, "tables")

COPIED = ["yield_benefit", "hazard_mitigation", "applicability", "evidence_register", "sources",
          "deep_dive_log", "definitions", "commodities", "practices_in_scope", "loss_functions",
          "search_log", "source_licences", "time_to_effect"]
CHECKED = ["yield_benefit", "hazard_mitigation", "hazard_loss", "applicability", "evidence_register",
           "sources", "crop_thresholds", "deep_dive_log", "loss_functions", "search_log", "source_licences",
           "time_to_effect"]
KEYS = {"yield_benefit": ["practice_id", "sub_practice", "commodity"],
        "hazard_mitigation": ["practice_id", "sub_practice", "commodity", "hazard", "stress_level"],
        "hazard_loss": ["commodity", "hazard", "stress_level"],
        "loss_functions": ["commodity", "hazard"],
        "applicability": ["practice_id", "commodity_group"],
        "evidence_register": ["evidence_id"],
        "sources": ["source_id"],
        "crop_thresholds": ["commodity"],
        "search_log": ["search_id", "practice_id", "commodity", "hazard", "source"],
        "source_licences": ["source_id"],
        "time_to_effect": ["practice_id", "commodity_group", "outcome"]}


def read(folder, name):
    with open(os.path.join(folder, name + ".csv"), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(folder, name, header, rows):
    with open(os.path.join(folder, name + ".csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def levels(definitions, variable):
    return [d["level"] for d in definitions if d["variable"] == variable]


# ------------------------------------------------------------------ derived tables
def loss_at(form, param, x, param2=None, brk=None, vmax=None, base=None):
    """Percent yield loss for one season's hazard value x under a loss function (decision 0002).

    vpd_threshold (arabica heat, Kath et al. 2022; Pete, 21 Dec 2026, "Offer now, flagged"): x is the
    season's growing-season mean VPD in kPa, brk the threshold, param and param2 the relative-yield slopes
    per kPa below and above it. Relative yield = 1 - param x (x - brk) below the break and
    1 - param2 x (x - brk) above it, against the yield at the threshold, with x held at vmax (the row's
    valid_metric_max, where the paper's data end). The loss is relative to the yield at the threshold, not
    to today's mean yield, so it is negative below the threshold (yield above the threshold yield)."""
    if form == "ky_shortfall":      # x = season supply as a fraction of the requirement
        return min(100.0, max(0.0, param * (1 - x) * 100))
    if form == "exp_dd":            # x = degree days above the base; log-yield fit (Lobell 2011, Dong 2023)
        return (1 - math.exp(-param * x)) * 100
    if form == "exp_dd_two_slope":  # exp_dd with a steeper rate param2 above the break brk (Pete, 15 Dec 2026)
        if param2 is None or brk is None:
            raise SystemExit("loss_functions: an exp_dd_two_slope row needs metric_break and param2_central, param2_low, param2_high")
        return (1 - math.exp(-(param * min(x, brk) + param2 * max(x - brk, 0.0)))) * 100
    if form == "vpd_threshold":     # x = growing-season mean VPD (kPa); two lines meeting at brk (see docstring)
        if param2 is None or brk is None or vmax is None:
            raise SystemExit("loss_functions: a vpd_threshold row needs metric_break, param2_central, param2_low, param2_high and valid_metric_max")
        v = min(x, vmax)
        return min(100.0, (param if v < brk else param2) * (v - brk) * 100)
    if form == "linear_dd":         # x = degree days above the base; param = fraction lost per degree day
        return min(100.0, max(0.0, param * x * 100))
    if form == "none":
        return 0.0
    if form == "piecewise":         # x = window mean temperature (C); base = metric_base_c, the break (decision 0005)
        # first used for common bean heat, 23 Dec 2026 (decision 0013 amendment of that date)
        if base is None:
            raise SystemExit("loss_functions: a piecewise row needs metric_base_c (the break point)")
        return min(100.0, max(0.0, param * (x - base) * 100))
    if form == "exposure_days":
        # Defined in decision 0005 but needs a parameter per bin; no row uses it yet.
        raise SystemExit(f"loss_functions: form {form!r} is defined but build.py does not evaluate it yet")
    raise SystemExit(f"loss_functions: no rule for form {form!r}")


CONFIDENCE_ORDER = ("low", "medium", "high")


def tier_confidence(row_conf, band_conf):
    """Confidence of one derived tier (Pete, 13 Dec 2026, "Fix all crops"): the lower of the loss
    function's confidence and the confidence of the band the tier is taken from (the crop's own band,
    or the general band it falls back to). A band with no confidence keeps the function's."""
    if band_conf not in CONFIDENCE_ORDER:
        return row_conf
    return min(row_conf, band_conf, key=CONFIDENCE_ORDER.index)


TIERS = ("moderate", "severe", "extreme")     # the stress levels with a hazard_loss row; none and no_estimate have none


def loss_bands(params):
    """The loss band set of decision 0014 (Pete, 9 Dec 2026; accepted 18 Dec 2026), read from rule_parameters:
    the lowest predicted loss of each tier, as a share of expected yield, and the band-set name."""
    p = {r["parameter"]: r["value"] for r in params}
    missing = [k for k in [f"loss_band_{t}" for t in TIERS] + ["loss_band_set"] if k not in p]
    if missing:
        raise SystemExit(f"rule_parameters: missing {', '.join(missing)} (decision 0014)")
    return {t: float(p[f"loss_band_{t}"]) for t in TIERS}, p["loss_band_set"]


def drought_edges(ky, edges):
    """Season rainfall fraction at each tier's loss edge, inverting the ky_shortfall function at the central ky:
    f = 1 - L / ky (decision 0014 point 3; Pete, 18 Dec 2026, "Drought now, heat later"). None where L / ky >= 1:
    the tier cannot be reached even with no rain."""
    return {t: round(1 - edges[t] / ky, 3) if edges[t] / ky < 1 else None for t in TIERS}


def drought_extreme_point(params):
    """Rainfall fraction the extreme drought tier's central loss is taken at, where it lies inside the crop's
    extreme band (rule_parameters drought_extreme_central_at; Pete, 18 Dec 2026, "Half the need, as before";
    provisional until the pipeline gives the observed spread of extreme seasons)."""
    v = next((r["value"] for r in params if r["parameter"] == "drought_extreme_central_at"), "")
    if v == "":
        raise SystemExit("rule_parameters: missing drought_extreme_central_at (decision 0014, 18 Dec 2026)")
    return float(v)


def drought_bands(ky, edges, extreme_at):
    """Loss-defined drought bands for one crop: (tier, band_low, band_high, central_at). A tier runs from its own
    edge down to the next reachable tier's edge, or to 0; unreachable tiers are left out. Moderate and severe take
    the central value at the band centre. Extreme takes it at extreme_at (half the need) where that lies inside
    the band (ky >= 1), else at the band centre (Pete, 18 Dec 2026, "Half the need, as before (Recommended)";
    provisional)."""
    f = drought_edges(ky, edges)
    out = []
    for i, t in enumerate(TIERS):
        if f[t] is None:
            continue
        lower = next((f[u] for u in TIERS[i + 1:] if f[u] is not None), 0.0)
        at = round((lower + f[t]) / 2, 4)
        if t == "extreme" and lower <= extreme_at <= f[t]:
            at = extreme_at
        out.append((t, lower, f[t], at))
    return out


def drought_kys(functions):
    """Central ky of each crop's ky_shortfall drought function, with the general one under 'general'."""
    return {f["commodity"]: float(f["param_central"]) for f in functions
            if f["hazard"] == "drought" and f["form"] == "ky_shortfall"}


def untiered(f, heat_moderate):
    """A heat function whose crop has no tier thresholds in crop_thresholds_inputs and no bands of its own
    (sugarcane from 16 to 17 Dec 2026, until it got loss-defined bands of its own). The function is in the
    table and the pipeline can apply it to season degree days; it gets no hazard_loss tier rows until the crop
    has thresholds or its own bands. Listed in the check summary as a gap."""
    if f["hazard"] == "heat" and f["commodity"] in MODEL_ONLY_UNTIERED:
        return True
    return f["hazard"] == "heat" and f["commodity"] not in (heat_moderate or {})


# Heat rows from crop models only, kept without tier bands until they are field-checked although the crop
# has heat thresholds (Pete, 24 Dec 2026, "Yes, drop tiers"; decision 0028). Cotton and tomato have no
# thresholds, so untiered() already leaves them out. Cowpea left the set when its row went back to a deferred
# placeholder (Pete, 24 Dec 2026, "Yes, hold and refit") and came back with the threshold row (Pete, 24 Dec
# 2026, "Yes, option A"). Sugarcane is left out on purpose, not by oversight: its heat row is also model only
# (label added 24 Dec 2026, Pete "Yes, add label"), but it keeps its loss-defined tiers by Pete's rulings of
# 17 and 18 Dec 2026 ("Same rule (Recommended)", "Same as other crops (Recommended)"; decision 0017).
# Sunflower joined on 25 Dec 2026 with its model-only OILCROP row (Pete, "Yes, OILCROP row"; decision 0028):
# it has a Concern heat threshold (25 C) but, like cowpea and potato, no tiers until field-checked.
MODEL_ONLY_UNTIERED = {"cowpea", "potato", "sunflower"}


def hazard_loss(functions, bands, heat_moderate=None, edges=None, band_set="B2", extreme_at=None):
    """Tier losses derived from each crop's loss function (decision 0002), evaluated at the hazard
    values of seasons in each tier. A crop without its own bands uses the general bands.
    Drought (Pete, 18 Dec 2026, "Drought now, heat later (Recommended)"; decision 0014): the bands of every
    ky_shortfall function are loss-defined, derived here from its central ky and the loss edges in
    rule_parameters (drought_bands()); evidence, confidence and note still come from the crop's own band
    rows, or the general ones. Heat keeps the bands in hazard_loss_rule. Per form:
      ky_shortfall:          low at the wetter band edge, central at central_at (the band centre), high at the band middle
      exp_dd, linear_dd:     low at the 25th percentile, central at the median, high at the 75th
    A function with its own metric_base_c (decision 0005, option B) counts exposure from that base,
    so it needs its own bands in that base; it falls back to the general bands (counted from each
    crop's heat_moderate_c) only when metric_base_c is empty or equals the crop's heat_moderate_c
    (for a proxy row: the proxy crop's heat_moderate_c, since the row counts from the proxy's base).
    Deferred functions (perennials; non-cereal heat rows with no function, decision 0013) produce no rows. Formulas: docs/hazard_loss_rule.md."""
    by = {}
    for b in bands:
        by.setdefault((b["commodity"], b["hazard"]), []).append(b)
    rows = []
    for f in functions:
        if f["form"] in ("deferred_perennial", "deferred_evidence"):   # decision 0013
            continue
        tiers = by.get((f["commodity"], f["hazard"]))
        base = f.get("metric_base_c", "")
        same_base = base == "" or (heat_moderate or {}).get(f["commodity"]) == float(base)
        if not same_base and f.get("basis") == "proxy" and f.get("proxy_commodity"):
            # a proxy row counts exposure from the proxy crop's base (decision 0013, pigeon pea by sorghum)
            same_base = (heat_moderate or {}).get(f["proxy_commodity"]) == float(base)
        if not tiers and same_base and f["form"] != "vpd_threshold":
            # the general heat bands are degree days; a VPD function never falls back to them (21 Dec 2026)
            tiers = by.get(("general", f["hazard"]))
        if not tiers and untiered(f, heat_moderate):
            continue      # a heat function for a crop with no tier thresholds: no tier rows yet (16 Dec 2026)
        if not tiers:
            raise SystemExit(f"hazard_loss_rule: no bands for {f['commodity']} {f['hazard']}")
        loss_defined = f["hazard"] == "drought" and f["form"] == "ky_shortfall"
        if loss_defined:
            if edges is None or extreme_at is None:
                raise SystemExit("hazard_loss: drought bands need the loss band set from rule_parameters (decision 0014)")
            meta = {b["stress_level"]: b for b in tiers}
            tiers = [dict(meta[t], band_low=lo, band_high=hi, central_at=at)
                     for t, lo, hi, at in drought_bands(float(f["param_central"]), edges, extreme_at)]
        pc, pl, ph = (float(f[k]) if f[k] != "" else 0.0 for k in ("param_central", "param_low", "param_high"))
        qc, ql, qh = (float(f[k]) if f.get(k, "") != "" else None for k in ("param2_central", "param2_low", "param2_high"))
        brk = float(f["metric_break"]) if f.get("metric_break", "") != "" else None
        vmax = float(f["valid_metric_max"]) if f.get("valid_metric_max", "") != "" else None
        mbase = float(f["metric_base_c"]) if f.get("metric_base_c", "") != "" else None
        for b in tiers:
            lo, hi, at = float(b["band_low"]), float(b["band_high"]), float(b["central_at"])
            x_low, x_high = (hi, (lo + hi) / 2) if f["form"] == "ky_shortfall" else (lo, hi)
            ev = "|".join(dict.fromkeys(e for e in f["evidence_ids"].split("|") + b["evidence_ids"].split("|") if e))
            note = b["note"] if f["commodity"] == "general" else f["note"]
            g = lambda x: f"{x:g}"
            rows.append([f["commodity"], f["hazard"], b["stress_level"], g(x_low), g(at), g(x_high),
                         round(loss_at(f["form"], pc, at, qc, brk, vmax, mbase)), round(loss_at(f["form"], pl, x_low, ql, brk, vmax, mbase)),
                         round(loss_at(f["form"], ph, x_high, qh, brk, vmax, mbase)),
                         ev, tier_confidence(f["confidence"], b.get("confidence", "")),
                         band_set if loss_defined or "loss-defined" in b["unit"] else "0001", note])
    return rows


def crop_thresholds(inputs, functions, edges):
    """Requirement = Concern lower figure (per cycle) or EcoCrop optimum minimum; drought levels are the
    loss-defined band tops f = 1 - L / ky (decision 0014; Pete, 18 Dec 2026) times the requirement, at the
    crop's own central ky, or the general ky where the crop has no ky_shortfall drought function. Heat
    thresholds are copied from the inputs (cc4a-hazards window_thresholds)."""
    kys = drought_kys(functions)
    heat = ["heat_moderate_c", "heat_severe_c", "heat_extreme_c"]
    out = []
    for r in inputs:
        base = [r[k] for k in r if k not in heat + ["preferred", "note"]]
        if r["preferred"] == "concern" and r["ccw_rain_basis"] == "cycle" and r["ccw_rain_low_mm"] != "":
            req = r["ccw_rain_low_mm"]
        elif r["preferred"] == "ecocrop":
            req = r["ecocrop_rain_opt_min_mm"]
        else:
            req = ""
        fr = drought_edges(kys.get(r["commodity"], kys["general"]), edges)
        lev = [round(float(req) * fr[s]) if fr[s] is not None else "" for s in TIERS] if req else ["", "", ""]
        out.append(base + [req, *lev] + [r[k] for k in heat] + [r["preferred"], r["note"]])
    return out


# ------------------------------------------------------------------ build
def build(out):
    os.makedirs(out, exist_ok=True)
    for name in COPIED:
        shutil.copyfile(os.path.join(DATA, name + ".csv"), os.path.join(out, name + ".csv"))
    dictionary = read(DATA, "dictionary")
    definitions = read(DATA, "definitions")
    bands = read(DATA, "hazard_loss_rule")
    functions = read(DATA, "loss_functions")
    edges, band_set = loss_bands(read(DATA, "rule_parameters"))
    extreme_at = drought_extreme_point(read(DATA, "rule_parameters"))
    cols = lambda t: [d["field"] for d in dictionary if d["table"] == t]
    write(out, "hazard_loss", cols("hazard_loss"), hazard_loss(functions, bands,
        {r["commodity"]: float(r["heat_moderate_c"]) for r in read(DATA, "crop_thresholds_inputs") if r["heat_moderate_c"]},
        edges, band_set, extreme_at))
    write(out, "crop_thresholds", cols("crop_thresholds"), crop_thresholds(read(DATA, "crop_thresholds_inputs"), functions, edges))
    write(out, "data_dictionary", ["table", "field", "type", "required", "allowed_values", "description"],
          [[d["table"], d["field"], d["type"], d["required"],
            " | ".join(levels(definitions, d["allowed"])) or d["allowed"], d["description"]] for d in dictionary])


# ------------------------------------------------------------------ practices that make a loss worse (decision 0016)
M_FLOOR = -0.75            # lowest m allowed unless at least two independent sites support more
HARM_BINS = [("harm_high", -float("inf"), -0.625), ("harm_medium", -0.625, -0.375),
             ("harm_low", -0.375, -0.125), ("none", -0.125, 0.0)]   # m in (lo, hi]; harm_high also takes the floor
WITH_WITHOUT_BASIS = {"stress_seasons", "split_by_condition"}       # a with/without contrast under the hazard
NOT_A_COMPARISON = {"expert_judgement"}


def practice_loss(loss_pct, m):
    """Loss with the practice (decision 0016): loss x (1 - m), between 0 and 100 %. A negative m (harm)
    raises the loss but never above 100 %. In a hot_dry season each hazard's own m is applied first, then
    the hazards combine as 1 - (1 - drought) x (1 - heat) (decision 0002 point 7; docs/hazard_loss_rule.md)."""
    return min(100.0, max(0.0, loss_pct * (1 - m)))


def harm_bin(m):
    """The level a negative m bins to (decision 0016)."""
    for level, lo, hi in HARM_BINS:
        if lo < m <= hi:
            return level
    return None


def harm_checks(t, definitions):
    errs = []
    harm_levels = {d["level"] for d in definitions if d["variable"] == "mitigation_potential" and d["level"].startswith("harm_")}
    pct = {d["level"]: float(d["converts_to"].replace("%", "").strip()) for d in definitions
           if d["variable"] == "mitigation_potential" and d["converts_to"]}
    if any(pct[lv] / 100 < M_FLOOR for lv in harm_levels):
        errs.append("definitions: a harm level converts below the floor of -75 % (decision 0016)")
    ev = {r["evidence_id"]: r for r in t["evidence_register"]}
    for i, r in enumerate(t["hazard_mitigation"], 2):
        where = f"hazard_mitigation row {i} ({r['practice_id']} {r['commodity']} {r['hazard']} {r['stress_level']})"
        level, harm = r["mitigation_potential"], r["mitigation_potential"] in harm_levels
        m = float(r["m_value"]) if r.get("m_value", "") != "" else None
        dt = float(r["delta_t_c"]) if r.get("delta_t_c", "") != "" else None
        comparisons = [ev[e] for e in r["evidence_ids"].split("|") if e in ev
                       and ev[e]["supports"] == "hazard_mitigation" and ev[e]["hazard"] == r["hazard"]
                       and ev[e]["practice_id"] in ("", r["practice_id"])
                       and ev[e]["season_basis"] in WITH_WITHOUT_BASIS and ev[e]["evidence_type"] not in NOT_A_COMPARISON]
        if harm:
            # check 1: with/without evidence under the hazard
            if not comparisons:
                errs.append(f"{where}: a harm level needs evidence with a with/without comparison under the hazard "
                            f"(supports hazard_mitigation, same hazard and practice, season_basis stress_seasons or split_by_condition)")
            # check 2: the condition is named
            if "condition:" not in r["note"].lower():
                errs.append(f"{where}: a harm level needs a note naming the condition, written 'Condition: ...'")
            if dt is not None and dt <= 0:
                errs.append(f"{where}: delta_t_c on a harm row must be above 0 (warmer)")
        # check 3: a filled m below 0 bins to the stated level; a harm level needs m below 0 when m is filled
        if m is not None:
            if harm and m >= 0:
                errs.append(f"{where}: m_value {m:g} must be below 0 on a harm row")
            if m < 0 and harm_bin(max(m, M_FLOOR)) != level:
                errs.append(f"{where}: m_value {m:g} bins to {harm_bin(max(m, M_FLOOR))}, not {level}")
            sites = {e.get("trial_id") or e["source_id"] for e in comparisons}
            if m < M_FLOOR and len(sites) < 2:
                errs.append(f"{where}: m_value {m:g} is below the floor of {M_FLOOR} with fewer than two independent sites")
    return errs


# ------------------------------------------------------------------ checks
def shape_errors(folder, label):
    """Every record of every CSV in folder has exactly the header's field count, and DictReader files no
    overflow under a None key (Pete, 15 Dec 2026: an unescaped quote in a note split a loss_functions row,
    which DictReader read without complaint)."""
    errs = []
    for fn in sorted(f for f in os.listdir(folder) if f.endswith(".csv")):
        with open(os.path.join(folder, fn), encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))
        if not rows:
            continue
        n = len(rows[0])
        errs += [f"{label}/{fn} line {i}: {len(r)} fields, header has {n}" for i, r in enumerate(rows[1:], 2) if len(r) != n]
        with open(os.path.join(folder, fn), encoding="utf-8", newline="") as f:
            errs += [f"{label}/{fn} record {i}: overflow fields read under a None key"
                     for i, r in enumerate(csv.DictReader(f), 2) if None in r or None in r.values()]
    return errs


def check(folder):
    errs = shape_errors(DATA, "data") + (shape_errors(folder, "tables") if os.path.abspath(folder) != os.path.abspath(DATA) else [])
    heat_moderate = {r["commodity"]: float(r["heat_moderate_c"]) for r in read(DATA, "crop_thresholds_inputs") if r["heat_moderate_c"]}
    dictionary = read(DATA, "dictionary")
    definitions = read(DATA, "definitions")
    t = {name: read(folder, name) for name in CHECKED + ["commodities", "practices_in_scope"]}
    practices = {r["practice_id"] for r in t["practices_in_scope"]}
    groups = {r["commodity"] for r in t["commodities"] if r["kind"] == "group"}
    allowed = {"practice register ID": practices,
               "practice register ID or hazard_loss": practices | {"hazard_loss"},   # search_log: hazard-loss searches have no practice
               "commodity list": {r["commodity"] for r in t["commodities"]},
               "commodity group": groups,
               **{v: set(levels(definitions, v)) for v in {d["variable"] for d in definitions}}}
    eids = [r["evidence_id"] for r in t["evidence_register"]]
    sids = {r["source_id"] for r in t["sources"]}

    for name in CHECKED:
        fields = [d for d in dictionary if d["table"] == name]
        rows = t[name]
        if rows and list(rows[0]) != [d["field"] for d in fields]:
            errs.append(f"{name}: columns differ from the dictionary")
        for i, r in enumerate(rows, 2):
            for d in fields:
                f, v = d["field"], r.get(d["field"], "")
                if v == "":
                    if d["required"] == "yes":
                        errs.append(f"{name} row {i}: {f} is empty")
                    continue
                if d["type"] == "number":
                    try:
                        float(v)
                    except ValueError:
                        errs.append(f"{name} row {i}: {f}={v!r} is not a number")
                if d["type"] == "integer" and not v.isdigit():
                    errs.append(f"{name} row {i}: {f}={v!r} is not a whole number")
                if d["allowed"] in allowed and v not in allowed[d["allowed"]]:
                    errs.append(f"{name} row {i}: {f}={v!r} is not an allowed value")
                if d["allowed"] == "evidence register":
                    errs += [f"{name} row {i}: evidence {e} is not in the evidence register" for e in v.split("|") if e not in eids]
                if d["allowed"] == "sources" and v not in sids:
                    errs.append(f"{name} row {i}: source {v} is not in sources")
        if name in KEYS:
            keys = [tuple(r[k] for k in KEYS[name]) for r in rows]
            errs += [f"{name}: {k} appears more than once" for k in sorted({k for k in keys if keys.count(k) > 1})]

    # C2.1 sub-practices (decision 0020): only C2.1 rows carry one; table rows name an off-season or in-season
    # cover (or both), never a finding kept only as a search record.
    for name in ("yield_benefit", "hazard_mitigation", "evidence_register"):
        for i, r in enumerate(t[name], 2):
            sp = r.get("sub_practice", "")
            if sp and r["practice_id"] != "C2.1":
                errs.append(f"{name} row {i}: sub_practice {sp!r} is set on a {r['practice_id'] or 'blank'} row (C2.1 only)")
            if name != "evidence_register" and sp in ("excluded", "unclear"):
                errs.append(f"{name} row {i}: sub_practice {sp!r} is for evidence rows only")

    # time_to_effect (session [T], Pete's standing go of 23 Dec 2026): the group is general or one the practice
    # applies to; yield rows have no hazard and adaptation rows have one; a multiplier needs its basis; every
    # row is Pending expert review.
    applies = {(r["practice_id"], r["commodity_group"]): r["applies"] for r in t["applicability"]}
    for i, r in enumerate(t["time_to_effect"], 2):
        g = r["commodity_group"]
        if g != "general" and applies.get((r["practice_id"], g)) not in ("yes", "conditional"):
            errs.append(f"time_to_effect row {i}: {r['practice_id']} does not apply to {g}")
        if (r["outcome"] == "yield") != (r["hazard"] == "n/a"):
            errs.append(f"time_to_effect row {i}: hazard {r['hazard']!r} does not fit outcome {r['outcome']!r}")
        if (r["multiplier_y3_4"] or r["multiplier_y8_9"]) and not r["multiplier_basis"]:
            errs.append(f"time_to_effect row {i}: a multiplier is given without multiplier_basis")
        if not r["note"].startswith("Pending expert review"):
            errs.append(f"time_to_effect row {i}: note does not start 'Pending expert review'")
        for lo, hi in (("lag_years_low", "lag_years_high"), ("maturity_years_low", "maturity_years_high")):
            if r[lo] and r[hi] and float(r[lo]) > float(r[hi]):
                errs.append(f"time_to_effect row {i}: {lo} is above {hi}")
        # Labelled assumed ramp (decision 0025 point 9): an assumed multiplier exactly where the state is partial
        # or unknown and no evidence multiplier exists; its shape is stated, it is labelled, and it matches the shape.
        need = [h for h in ("y3_4", "y8_9") if r["state_" + h] in ("partial", "unknown") and not r["multiplier_" + h]]
        have = [h for h in ("y3_4", "y8_9") if r["assumed_multiplier_" + h]]
        if need != have:
            errs.append(f"time_to_effect row {i}: assumed multipliers given for {have}, needed for {need}")
        if have:
            f, lag, full, nil = r["assumed_form"], r["assumed_lag_years"], r["assumed_years_to_full"], r["assumed_years_to_nil"]
            if not (f and lag and full and r["multiplier_basis"] and r["assumed_basis"].startswith("Assumed, not evidence")):
                errs.append(f"time_to_effect row {i}: an assumed multiplier needs assumed_form, assumed_lag_years, "
                            f"assumed_years_to_full, multiplier_basis and an assumed_basis starting 'Assumed, not evidence'")
            elif (f == "ramp_then_fade") != bool(nil) or float(lag) > float(full) or (nil and float(nil) <= float(full)):
                errs.append(f"time_to_effect row {i}: assumed years do not fit assumed_form {f!r}")
            else:
                lag, full = float(lag), float(full)
                for h, t_ in (("y3_4", 3.5), ("y8_9", 8.5)):
                    if not r["assumed_multiplier_" + h]:
                        continue
                    m = 1.0 if f == "flat" or t_ >= full and f == "linear_ramp" else (
                        max(0.0, (t_ - lag) / (full - lag)) if t_ < full else max(0.0, 1 - (t_ - full) / (float(nil) - full)))
                    if abs(m - float(r["assumed_multiplier_" + h])) > 0.006:
                        errs.append(f"time_to_effect row {i}: assumed_multiplier_{h} is not {m:.2f}, as its shape gives")
        elif any(r[c] for c in ("assumed_form", "assumed_lag_years", "assumed_years_to_full", "assumed_years_to_nil", "assumed_basis")):
            errs.append(f"time_to_effect row {i}: assumed shape given with no assumed multiplier")

    # Age of each table value in years since adoption (decision 0025 point 11): both bounds or neither, low not
    # above high, and 'Not stated' when there are none.
    for name in ("yield_benefit", "hazard_mitigation"):
        for i, r in enumerate(t[name], 2):
            lo, hi = r["age_years_low"], r["age_years_high"]
            if bool(lo) != bool(hi):
                errs.append(f"{name} row {i}: give both age_years_low and age_years_high, or neither")
            elif lo and float(lo) > float(hi):
                errs.append(f"{name} row {i}: age_years_low is above age_years_high")
            elif not lo and not r["age_basis"].startswith("Not stated"):
                errs.append(f"{name} row {i}: no age given, so age_basis should start 'Not stated'")

    num = lambda v: float(v) if v != "" else None
    for r in t["yield_benefit"]:
        v, lo, hi = num(r["yield_change_pct"]), num(r["low_pct"]), num(r["high_pct"])
        if (lo is not None and lo > v) or (hi is not None and hi < v):
            errs.append(f"yield_benefit: range does not contain the value for {r['practice_id']} {r['commodity']}")
        # decision 0019: a normal_season row must rest on evidence that reports normal seasons
        if r["basis"] == "normal_season":
            bases = {e["season_basis"] for e in t["evidence_register"] if e["evidence_id"] in r["evidence_ids"].split("|")}
            if not bases & {"normal_seasons", "split_by_condition"}:
                errs.append(f"yield_benefit: {r['practice_id']} {r['commodity']} is basis normal_season but cites no normal-season evidence")
        # not_stated: the source gives no season basis; pooled: the source says it pools all seasons
        cited = {e["season_basis"] for e in t["evidence_register"] if e["evidence_id"] in r["evidence_ids"].split("|")}
        if r["basis"] == "pooled" and "all_seasons" not in cited:
            errs.append(f"yield_benefit: {r['practice_id']} {r['commodity']} is basis pooled but cites no evidence stated as all seasons (use not_stated)")
        if r["basis"] == "not_stated" and "all_seasons" in cited:
            errs.append(f"yield_benefit: {r['practice_id']} {r['commodity']} is basis not_stated but cites evidence stated as all seasons (use pooled)")
    grid = {(r["practice_id"], r["commodity_group"]) for r in t["applicability"]}
    missing = sorted({(p, g) for p in practices for g in groups} - grid)
    errs += [f"applicability: no row for {p} x {g}" for p, g in missing]
    # stress levels with a loss row: moderate, severe, extreme. none (loss under 10 %) and no_estimate (no
    # function) are levels of the tiering, not rows of hazard_loss or hazard_mitigation (decision 0014).
    order = {lv: i for i, lv in enumerate(TIERS)}
    for name in ("hazard_loss", "hazard_mitigation"):
        errs += [f"{name} row {i}: stress_level {r['stress_level']!r} has no loss row; use moderate, severe or extreme"
                 for i, r in enumerate(t[name], 2) if r["stress_level"] not in order]
    for r in t["hazard_loss"]:
        if not num(r["yield_loss_low_pct"]) <= num(r["yield_loss_pct"]) <= num(r["yield_loss_high_pct"]):
            errs.append(f"hazard_loss: range does not contain the value for {r['commodity']} {r['hazard']} {r['stress_level']}")
    # loss band set (decision 0014): bands increasing and inside (0, 1); drought tiers a crop cannot reach
    edges, band_set = loss_bands(read(DATA, "rule_parameters"))
    extreme_at = drought_extreme_point(read(DATA, "rule_parameters"))
    if not 0 < edges["moderate"] < edges["severe"] < edges["extreme"] < 1:
        errs.append("rule_parameters: loss bands must rise and lie between 0 and 1 (decision 0014)")
    kys = drought_kys(t["loss_functions"])
    unreachable = {c: [tr for tr, x in drought_edges(ky, edges).items() if x is None] for c, ky in kys.items()}
    # an explicit drought band row must equal the edges derived from its crop's function (general ky if none)
    for b in read(DATA, "hazard_loss_rule"):
        if b["hazard"] != "drought":
            continue
        derived = {tr: (lo, hi, at) for tr, lo, hi, at in drought_bands(kys.get(b["commodity"], kys["general"]), edges, extreme_at)}
        got = tuple(num(b[k]) for k in ("band_low", "band_high", "central_at"))
        want = derived.get(b["stress_level"])
        if want is None or any(abs(g - w) > 1e-9 for g, w in zip(got, want)):
            errs.append(f"hazard_loss_rule: {b['commodity']} drought {b['stress_level']} band {got} differs from the "
                        f"loss-defined band {want} (decision 0014; Pete, 18 Dec 2026)")
    # band_set provenance: every drought row is loss-defined; heat rows are loss-defined or on decision 0001 bands
    for i, r in enumerate(t["hazard_loss"], 2):
        ok = {band_set} if r["hazard"] == "drought" else {band_set, "0001"}
        if r["band_set"] not in ok:
            errs.append(f"hazard_loss row {i}: band_set {r['band_set']!r} should be {' or '.join(sorted(ok))}")
    series = {}
    for r in t["hazard_loss"]:
        series.setdefault((r["commodity"], r["hazard"]), []).append((order[r["stress_level"]], num(r["yield_loss_pct"])))
    for (c, h), v in sorted(series.items()):
        v = [x for _, x in sorted(v)]
        if v != sorted(v):
            errs.append(f"hazard_loss: loss does not rise with stress level for {c} {h}")
        expected = len(order) - (len(unreachable.get(c, [])) if h == "drought" else 0)
        if len(v) != expected:
            errs.append(f"hazard_loss: {c} {h} should have one row per reachable stress level ({expected})")
    for h in ("drought", "heat"):
        if ("general", h) not in series:
            errs.append(f"hazard_loss: the general {h} rows are missing")
    # decision 0013: the maize-based general heat rule is for cereals only; a deferred_evidence row carries no values
    group_by_commodity = {r["commodity"]: r["commodity_group"] for r in t["commodities"]}
    for f in t["loss_functions"]:
        if (f["hazard"] == "heat" and f["basis"] == "general"
                and f["commodity"] != "general" and group_by_commodity.get(f["commodity"]) != "cereal"):
            errs.append(f"loss_functions: {f['commodity']} heat uses basis general, which is for cereals only (decision 0013)")
        if f["form"] == "deferred_evidence" and (f["basis"] != "deferred" or f["proxy_commodity"]
                                                 or f["param_low"] or f["param_central"] or f["param_high"]):
            errs.append(f"loss_functions: {f['commodity']} {f['hazard']} is deferred_evidence, so basis must be deferred and parameters and proxy empty (decision 0013)")
    # two-slope forms (Pete, 15 Dec 2026; vpd_threshold 21 Dec 2026): break and second rates only on
    # exp_dd_two_slope and vpd_threshold, all filled there; second rates low <= central <= high, each at least
    # the first rate; break inside the valid range; vpd_threshold also needs valid_metric_max (VPD held there)
    two = ("metric_break", "param2_central", "param2_low", "param2_high")
    for f in t["loss_functions"]:
        filled = [f[k] != "" for k in two]
        if f["form"] in ("exp_dd_two_slope", "vpd_threshold"):
            if not all(filled):
                errs.append(f"loss_functions: {f['commodity']} {f['hazard']} is {f['form']} but metric_break or param2 is empty")
                continue
            if f["form"] == "vpd_threshold" and f["valid_metric_max"] == "":
                errs.append(f"loss_functions: {f['commodity']} {f['hazard']} is vpd_threshold but valid_metric_max is empty")
            k1 = [num(f[k]) for k in ("param_low", "param_central", "param_high")]
            k2 = [num(f[k]) for k in ("param2_low", "param2_central", "param2_high")]
            if not k2[0] <= k2[1] <= k2[2]:
                errs.append(f"loss_functions: param2 is not low <= central <= high for {f['commodity']} {f['hazard']}")
            if any(b < a for a, b in zip(k1, k2)):
                errs.append(f"loss_functions: {f['commodity']} {f['hazard']} param2 is below param (the second slope must be steeper)")
            vmax = num(f["valid_metric_max"])
            if num(f["metric_break"]) <= 0 or (vmax is not None and num(f["metric_break"]) >= vmax):
                errs.append(f"loss_functions: {f['commodity']} {f['hazard']} metric_break must be above 0 and below valid_metric_max")
        elif any(filled):
            errs.append(f"loss_functions: {f['commodity']} {f['hazard']} has metric_break or param2 but form {f['form']} has no second slope")
    # metric window as fractions of the calendar cycle (Pete, 13-14 Dec 2026): both or neither, 0 <= start < end <= 1
    for f in t["loss_functions"]:
        ws, we = num(f["window_start_frac"]), num(f["window_end_frac"])
        if (ws is None) != (we is None):
            errs.append(f"loss_functions: {f['commodity']} {f['hazard']} fills only one of window_start_frac and window_end_frac")
        elif ws is not None and not 0 <= ws < we <= 1:
            errs.append(f"loss_functions: {f['commodity']} {f['hazard']} window fractions are not 0 <= start < end <= 1")
        # window in whole days from sowing, cut at maturity (Pete, 17 Dec 2026, "Cap at cycle"; agreed with the
        # hazards pipeline): both or neither, never with the fraction pair, start >= 0, 0 < length <= 365
        ds, dl = f["window_start_days"], f["window_length_days"]
        if (ds == "") != (dl == ""):
            errs.append(f"loss_functions: {f['commodity']} {f['hazard']} fills only one of window_start_days and window_length_days")
        elif ds != "":
            if ws is not None or we is not None:
                errs.append(f"loss_functions: {f['commodity']} {f['hazard']} fills both the day window and the fraction window")
            if not (ds.isdigit() and dl.isdigit() and 0 < int(dl) <= 365):
                errs.append(f"loss_functions: {f['commodity']} {f['hazard']} day window is not whole days with start >= 0 and 0 < length <= 365")
    # range of validity (Pete, 13 Dec 2026): a stated limit needs a cycle class and a basis; min not above max
    for f in t["loss_functions"]:
        vmin, vmax = num(f["valid_metric_min"]), num(f["valid_metric_max"])
        stated = f["valid_metric_min"] != "" or f["valid_metric_max"] != ""
        if stated and not (f["valid_cycle_class"] and f["valid_basis"]):
            errs.append(f"loss_functions: {f['commodity']} {f['hazard']} states a valid range but no valid_cycle_class or valid_basis")
        if not stated and (f["valid_cycle_class"] or f["valid_basis"]):
            errs.append(f"loss_functions: {f['commodity']} {f['hazard']} has valid_cycle_class or valid_basis but no valid range")
        if vmin is not None and vmax is not None and vmin > vmax:
            errs.append(f"loss_functions: {f['commodity']} {f['hazard']} valid_metric_min is above valid_metric_max")
    for f in t["loss_functions"]:
        if f["form"] in ("deferred_perennial", "deferred_evidence", "none"):
            continue
        lo, c, hi = num(f["param_low"]), num(f["param_central"]), num(f["param_high"])
        if None in (lo, c, hi) or not lo <= c <= hi:
            errs.append(f"loss_functions: parameters are not low <= central <= high for {f['commodity']} {f['hazard']}")
        if (f["commodity"], f["hazard"]) not in series and not (untiered(f, heat_moderate) and not any(
                b["commodity"] == f["commodity"] and b["hazard"] == f["hazard"] for b in read(DATA, "hazard_loss_rule"))):
            errs.append(f"hazard_loss: no rows derived for {f['commodity']} {f['hazard']}")
    zero = next((num(r["value"]) for r in read(DATA, "rule_parameters") if r["parameter"] == "drought_zero_yield_at"), None)
    if zero is not None:
        for f in t["loss_functions"]:
            if f["hazard"] == "drought" and f["form"] == "ky_shortfall" and abs(num(f["param_high"]) - 1 / (1 - zero)) > 1e-9:
                errs.append(f"loss_functions: {f['commodity']} drought param_high should be 1 / (1 - drought_zero_yield_at) (decision 0002, 25 Nov amendment)")

    errs += harm_checks(t, definitions)

    # decision 0010: an applicable cell with no hazard_mitigation row must have a search_log row
    group_of = {r["commodity"]: (r["commodity_group"] or r["commodity"]) for r in t["commodities"]}
    with_m = {(r["practice_id"], group_of.get(r["commodity"], r["commodity"]), r["hazard"]) for r in t["hazard_mitigation"]}
    rerunnable = set(levels(definitions, "search_source")) - {"web_search", "rural_scan"}
    cells = {"with_mitigation_row": 0, "database_search": 0, "only_non_rerunnable_search": 0}
    for a in t["applicability"]:
        if a["applies"] != "yes":
            continue
        for h in ("drought", "heat"):
            p, g = a["practice_id"], a["commodity_group"]
            logs = [s for s in t["search_log"] if s["practice_id"] == p and s["hazard"] == h and s["commodity"] in (g, "general")]
            if (p, g, h) in with_m:
                cells["with_mitigation_row"] += 1
            elif not logs:
                errs.append(f"search_log: {p} x {g} x {h} has no hazard_mitigation row and no search on record (decision 0010)")
            elif any(s["source"] in rerunnable for s in logs):
                cells["database_search"] += 1
            else:
                cells["only_non_rerunnable_search"] += 1

    # ND sources (Pete, 5 Dec 2026): numbers and study facts may be published, verbatim quotes may not.
    # A register row from a source whose licence carries ND must hold no quoted text in finding or note;
    # the quote is kept in the internal export only.
    nd = {r["source_id"] for r in t["source_licences"] if re.search(r"(^|-)nd(-|$)", r["licence"].lower().replace(" ", "-"))}
    for r in t["evidence_register"]:
        if r["source_id"] in nd and any(q in r["finding"] + r["note"] for q in '"\u201c\u201d'):
            errs.append(f"evidence_register: {r['evidence_id']} quotes an ND source ({r['source_id']}); keep the quote internal (ND rule, 5 Dec 2026)")

    used = {e for name in ("yield_benefit", "hazard_mitigation", "hazard_loss", "loss_functions") for r in t[name] for e in r["evidence_ids"].split("|")}
    summary = {"rows": {name: len(t[name]) for name in CHECKED},
               "cells_drought_heat (decision 0010)": cells,
               "loss_functions_without_tier_rows (no tier thresholds)": sorted(
                   f"{f['commodity']} {f['hazard']}" for f in t["loss_functions"]
                   if f["form"] not in ("deferred_perennial", "deferred_evidence", "none") and untiered(f, heat_moderate)
                   and (f["commodity"], f["hazard"]) not in series),
               "drought_tiers_not_reachable": sorted(
                   f"{c} {tr}" for c, trs in unreachable.items() for tr in trs),
               "evidence_not_yet_used_in_a_table": sorted(set(eids) - used)}
    return errs, summary


def main():
    if "--check" in sys.argv[1:]:
        tmp = tempfile.mkdtemp()
        build(tmp)
        errs, summary = check(tmp)
        errs += shape_errors(TABLES, "tables (committed)")
        stale = [f for f in sorted(os.listdir(tmp))
                 if not os.path.exists(os.path.join(TABLES, f)) or not filecmp.cmp(os.path.join(tmp, f), os.path.join(TABLES, f), shallow=False)]
        extra = sorted(set(f for f in os.listdir(TABLES) if f.endswith(".csv")) - set(os.listdir(tmp)))
        errs += [f"tables/{f} is out of date: run python3 build.py" for f in stale]
        errs += [f"tables/{f} is not built from data/" for f in extra]
        shutil.rmtree(tmp)
    else:
        build(TABLES)
        errs, summary = check(TABLES)
    print(summary)
    for e in errs:
        print("ERROR:", e)
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
