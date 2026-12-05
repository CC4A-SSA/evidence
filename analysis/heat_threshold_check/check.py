"""0009 section 5 test: option A heat thresholds for pearl millet and sorghum on D12 seasons.

Usage: python3 check.py <D12 folder>

Inputs are read-only: the D12 folder (season_tiers.csv, paired_seasons_classified.csv, climate/*.csv).
The input data are internal (ERA LTE); this script holds no data, writes nothing and prints its results.
Heat windows: pearl millet uses D12's fixed window (days 63-89 after sowing); sorghum's 55-day window is
placed to match D12's day counts and mean Tmax, because D12 does not store its start. Degree days are
single-sine (Baskerville and Emin 1969) from daily Tmax and Tmin with the site's 0010 offset.
Thresholds now in use are cc4a-hazards commit d4ab311; option A is 0009 section 5. Pending expert review."""
import csv, math, sys, statistics as st
from datetime import date, timedelta
from pathlib import Path
D = Path(sys.argv[1])
OLD = {'pearl_millet': (29.0, 36.0, 43.0), 'sorghum': (28.0, 32.5, 37.0)}
NEW = {'pearl_millet': (36.0, 39.5, 43.0), 'sorghum': (32.5, 34.75, 37.0)}
T = [r for r in csv.DictReader(open(D / 'season_tiers.csv')) if r['crop'] in OLD]
P = list(csv.DictReader(open(D / 'paired_seasons_classified.csv')))

def clim(lat, lon):
    best = None
    for f in (D / 'climate').glob('*.csv'):
        a, b = f.stem.split('_'); d = abs(float(a) - lat) + abs(float(b) - lon)
        if best is None or d < best[0]: best = (d, f)
    out = {}
    for r in csv.DictReader(open(best[1])):
        t = r['tmax_chirts'] or r['tmax_era5l']; n = r['tmin_chirts'] or r['tmin_era5l']
        out[r['date']] = (float(t), float(n)) if t and n else None
    return out

def sdd(tx, tn, b):
    # single-sine degree days above b (Baskerville and Emin 1969), one value per day
    tot = 0.0
    for M, m in zip(tx, tn):
        if m >= b: tot += (M + m) / 2 - b
        elif M > b:
            a = (M - m) / 2; mu = (M + m) / 2; th = math.asin((b - mu) / a)
            tot += ((mu - b) * (math.pi / 2 - th) + a * math.cos(th)) / math.pi
    return tot

def tier(tx, th):
    n = len(tx); m = max(3, math.ceil(0.1 * n))
    if sum(t > th[2] for t in tx) >= 5: return 'extreme'
    if sum(t > th[1] for t in tx) >= 5: return 'severe'
    if sum(t > th[0] for t in tx) >= m: return 'moderate'
    return 'none'

cache = {}; rows = []
for r in T:
    lat, lon = float(r['lat']), float(r['lon'])
    if (lat, lon) not in cache: cache[(lat, lon)] = clim(lat, lon)
    C = cache[(lat, lon)]
    off, se = float(r['tmax_offset_c'] or 0), float(r['tmax_offset_se_c'] or 0)
    ws, we = date.fromisoformat(r['window_start']), date.fromisoformat(r['window_end'])
    days = [(ws + timedelta(i)).isoformat() for i in range((we - ws).days + 1)]
    hw = int(r['heat_window_days']); target = float(r['tmax_mean_main'])
    o0 = OLD[r['crop']]; tgt = (int(r['days_moderate_main']), int(r['days_severe_main']), int(r['days_extreme_main']))
    best = None
    ks = [62] if r['crop'] == 'pearl_millet' else range(0, len(days) - hw + 1)
    for k in ks:
        v = [C.get(d) for d in days[k:k + hw]]
        if None in v: continue
        tx = [a + off for a, b in v]
        cnt = (sum(t > o0[0] for t in tx), sum(t > o0[1] for t in tx), sum(t > o0[2] for t in tx))
        e = abs(st.mean(tx) - target) + sum(abs(a - b) for a, b in zip(cnt, tgt))
        if best is None or e < best[0]: best = (e, k, v)
    err, k, v = best
    raw = [a for a, b in v]; rawn = [b for a, b in v]
    o, n = OLD[r['crop']], NEW[r['crop']]
    rec = dict(key=r['season_key'], site=r['site'], crop=r['crop'], k=k, err=round(err, 3),
               d12_tier=r['heat_tier_main'], d12_dd=float(r['dd_main']))
    for lab, d in (('main', 0), ('plus', se), ('minus', -se)):
        tx = [t + off + d for t in raw]
        rec[f'old_{lab}'] = tier(tx, o); rec[f'new_{lab}'] = tier(tx, n)
        if lab == 'main':
            tn = [b + off for b in rawn]
            rec['dd_old'] = sdd(tx, tn, o[0]); rec['dd_new'] = sdd(tx, tn, n[0])
            rec['dd_new_p1'] = sdd([t + 1 for t in tx], [t + 1 for t in tn], n[0])
            rec['dd_old_p1'] = sdd([t + 1 for t in tx], [t + 1 for t in tn], o[0])
            rec['n_new_mod'] = sum(t > n[0] for t in tx); rec['n_new_sev'] = sum(t > n[1] for t in tx)
            rec['tmean'] = st.mean(tx); rec['hw'] = hw
    ys = [float(p['yield_c']) for p in P if p['season_key'] == r['season_key'] and p['yield_c']]
    rec['yc'] = st.mean(ys) if ys else None
    rows.append(rec)

def corr(x, y):
    mx, my = st.mean(x), st.mean(y); sx = math.sqrt(sum((a - mx) ** 2 for a in x)); sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy) if sx and sy else float('nan')

L = lambda dd: 1 - math.exp(-0.01 * dd)
print('window match: max error (mean Tmax plus day counts) =', round(max(r['err'] for r in rows), 2), '; dd_old vs D12 dd max diff =', round(max(abs(r['dd_old'] - r['d12_dd']) for r in rows), 2))
print('old tier reproduces D12:', sum(r['old_main'] == r['d12_tier'] for r in rows), 'of', len(rows))
for s in sorted({r['site'] for r in rows}):
    R = [r for r in rows if r['site'] == s]
    print(f"\n== {s} ({R[0]['crop']}, {len(R)} seasons, window {R[0]['hw']} d)")
    for lab in ('main', 'plus', 'minus'):
        from collections import Counter
        co, cn = Counter(r[f'old_{lab}'] for r in R), Counter(r[f'new_{lab}'] for r in R)
        print(f"  {lab:5s} old {dict(co)}  new {dict(cn)}  new constant: {len(cn) == 1}")
    print('  exp_dd loss old base: mean %.2f range %.2f-%.2f | new base: mean %.2f range %.2f-%.2f' % (
        st.mean(L(r['dd_old']) for r in R), min(L(r['dd_old']) for r in R), max(L(r['dd_old']) for r in R),
        st.mean(L(r['dd_new']) for r in R), min(L(r['dd_new']) for r in R), max(L(r['dd_new']) for r in R)))
    d_old = st.mean(L(r['dd_old_p1']) - L(r['dd_old']) for r in R); d_new = st.mean(L(r['dd_new_p1']) - L(r['dd_new']) for r in R)
    print('  extra loss per +1 C (whole window): old base %.3f, new base %.3f' % (d_old, d_new))
    Y = [r for r in R if r['yc'] is not None]
    if len(Y) >= 4:
        yrs = [int(r['key'].split('|')[3][:4]) for r in Y]; y = [r['yc'] for r in Y]
        b = sum((a - st.mean(yrs)) * (v - st.mean(y)) for a, v in zip(yrs, y)) / sum((a - st.mean(yrs)) ** 2 for a in yrs)
        yd = [v - b * (a - st.mean(yrs)) for a, v in zip(yrs, y)]
        for nm in ('n_new_mod', 'n_new_sev', 'dd_new', 'dd_old', 'tmean'):
            x = [r[nm] for r in Y]
            print(f'  r(yield, {nm}) = {corr(x, y):.2f}; detrended {corr(x, yd):.2f}')
        lny = [math.log(v) for v in y]; x = [r['tmean'] for r in Y]
        bx = sum((a - st.mean(x)) * (v - st.mean(lny)) for a, v in zip(x, lny)) / sum((a - st.mean(x)) ** 2 for a in x)
        print(f'  d ln(yield) / d window mean Tmax = {bx:.3f} per C (n={len(Y)}, mean yield {st.mean(y):.2f} t/ha)')

print('\n== fitted k: ln(yield) on degree days (OLS, with year trend), by site')
for s in sorted({r['site'] for r in rows}):
    Y = [r for r in rows if r['site'] == s and r['yc']]
    if len(Y) < 6: print(' ', s[:20], 'n =', len(Y), '(too few)'); continue
    yrs = [int(r['key'].split('|')[3][:4]) for r in Y]; ly = [math.log(r['yc']) for r in Y]
    for nm in ('dd_old', 'dd_new'):
        x = [r[nm] for r in Y]
        # two-regressor OLS: ly = a + k*x + g*yr
        import itertools
        n = len(Y); mx, my, mt = st.mean(x), st.mean(ly), st.mean(yrs)
        Sxx = sum((a-mx)**2 for a in x); Stt = sum((t-mt)**2 for t in yrs); Sxt = sum((a-mx)*(t-mt) for a,t in zip(x,yrs))
        Sxy = sum((a-mx)*(v-my) for a,v in zip(x,ly)); Sty = sum((t-mt)*(v-my) for t,v in zip(yrs,ly))
        det = Sxx*Stt - Sxt**2; k = (Sxy*Stt - Sty*Sxt)/det; g = (Sty*Sxx - Sxy*Sxt)/det
        res = [v-my-k*(a-mx)-g*(t-mt) for a,t,v in zip(x,yrs,ly)]; s2 = sum(e*e for e in res)/(n-3)
        se = math.sqrt(s2*Stt/det)
        print(f'  {s[:20]:20s} {nm}: k = {-k:.4f} per DD (SE {se:.4f}), DD range {min(x):.0f}-{max(x):.0f}, n={n}')
