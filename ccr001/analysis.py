"""CCR-001-B-C2 offline statistics. No file, network or execution entry point."""
from collections import Counter
from dataclasses import dataclass
from math import log
from time import gmtime

import numpy as np

from integrity import Stop, require

H = 3600
Q = 900
FIRST, CONF, END = 1483228800, 1640995200, 1767225600
HORIZONS = (Q, H, 4*H, 24*H)
SPARSE = 'UNDEFINED (sparse)'


@dataclass(frozen=True)
class Event:
    t: int
    kind: str
    d: int
    sigma: float


def hourly(prices, t):
    a, b = prices.get(t-H-Q), prices.get(t-Q)
    return log(b[1]/a[1]) if a and b else np.nan


def signals(prices):
    # Chronological ring. Replace the oldest return only after testing this hour.
    past = np.array([hourly(prices, t) for t in range(FIRST-720*H, FIRST, H)])
    for i, t in enumerate(range(FIRST, END, H)):
        r = hourly(prices, t)
        defined = past[np.isfinite(past)]
        sigma = (float(defined.std(ddof=1)) if len(defined) >= 648
                 and defined.max() > defined.min() else 0.)
        yield t, r, sigma
        past[i % 720] = r


def select(stream):
    selected, blocked, excluded = [], set(), Counter()
    last = {'E': -10**12, 'O': -10**12}
    for t, r, sd in stream:
        if not np.isfinite(r):
            reason = 'missing return'
        elif sd <= 0:
            reason = 'undefined scale'
        elif abs(r) >= 3*sd:
            blocked.update(range(t, t+25*H, H))
            reason = 'E'
        elif sd <= abs(r) < 2*sd:
            reason = 'O aftermath' if t in blocked else 'O'
        else:
            reason = 'buffer' if abs(r) >= 2*sd else 'below band'
        if reason in last:
            if t - last[reason] > 24*H:
                last[reason] = t
                selected.append(Event(t, reason, 1 if r > 0 else -1, sd))
                continue
            reason += ' cooldown'
        excluded[f'{gmtime(t).tm_year} {reason}'] += 1
    return selected, blocked, dict(sorted(excluded.items()))


def gross(prices, t, horizon=24*H):
    a, b = prices.get(t+Q), prices.get(t+Q+horizon)
    return 10000*log(b[0]/a[0]) if a and b else None


def measure(prices, events):
    measured, counts = {}, Counter()
    for e in events:
        g = gross(prices, e.t)
        key = f'{gmtime(e.t).tm_year} {e.kind} {e.d:+}'
        counts[key+' selected'] += 1
        if g is None:
            counts[key+' unmeasured'] += 1
            continue
        counts[key+' measured'] += 1
        measured[e] = {24*H: g, **{h: gross(prices, e.t, h) for h in HORIZONS[:-1]}}
    return measured, dict(sorted(counts.items()))


def coverage(events, measured):
    for kind in 'EO':
        group = [e for e in events if e.kind == kind]
        signs = Counter(e.d for e in group if e in measured)
        n = sum(signs.values())
        require(n >= 100, kind+' measured <100')
        require(20*(len(group)-n) <= len(group), kind+' unmeasured >5%')
        require(min(signs[1], signs[-1]) >= 20, kind+' sign <20')


def placebo(prices, events, blocked, span):
    lo, hi = span
    for e in events:
        if e.kind != 'E' or not lo <= e.t < hi:
            continue
        retained = []
        for k in range(-6, 7):
            t = e.t + k*168*H
            if k and lo <= t < hi and t not in blocked:
                value = gross(prices, t)
                if value is not None:
                    retained.append((t, value))
        for t, value in retained:
            yield t, e.d, e.d*value, 1/len(retained)


def month(t):
    dt = gmtime(t)
    return 12*dt.tm_year + dt.tm_mon - 1


class Pool:
    """Row 0 is the point estimate. Remaining rows are fixed month multiplicities."""
    def __init__(self, span):
        self.first = month(span[0])
        n = month(span[1])-self.first
        rng = np.random.Generator(np.random.PCG64(20261213))
        idx = rng.integers(n, size=(10000, n))
        self.w = np.ones((10001, n))
        self.w[1:] = np.bincount((idx + n*np.arange(10000)[:, None]).ravel(),
                                  minlength=n*10000).reshape(-1, n)

    def totals(self, points):
        sums = np.zeros((self.w.shape[1], 2))
        for t, value, weight in points:
            i = month(t)-self.first
            require(0 <= i < len(sums), 'month outside pool')
            sums[i, 0] += value*weight
            sums[i, 1] += weight
        return np.einsum('ij,jk->ki', self.w, sums)

    def mean(self, points):
        return ratio(*self.totals(points))


def ratio(a, b):
    return np.divide(a, b, out=np.full_like(a, np.nan, dtype=float), where=b > 0)


def describe(series, critical=None, p=True):
    draws = series[1:]
    valid = draws[np.isfinite(draws)]
    bad = len(draws)-len(valid)
    point = float(series[0]) if np.isfinite(series[0]) else None
    if critical:
        require(point is not None and bad <= 50, f'{critical} coverage STOP invalid={bad}')
    out = dict(mean_bp=point, invalid=bad, ci95=None)
    if p:
        out['p'] = None
    if bad > 50:
        out['ci95'] = SPARSE
    elif point is not None:
        out['ci95'] = np.percentile(valid, [2.5, 97.5], method='linear').tolist()
        if p:
            out['p'] = float(2*min(np.mean(valid <= 0), np.mean(valid >= 0)))
    return out


def balance(pool, rows):
    return sum(pool.mean((t, g, w) for t, sign, g, w in rows if sign == d)
               for d in (1, -1))/2


def stats(pool, measured, h=24*H, primary=False):
    groups = {}
    counts = Counter()
    for kind in 'EO':
        rows = []
        for e, values in measured.items():
            if e.kind == kind and values[h] is not None:
                rows.append((e.t, e.d, e.d*values[h], 1))
                counts[f'{kind}{e.d:+}'] += 1
        groups[kind] = balance(pool, rows)
    return dict(n=dict(counts), E=describe(groups['E']), O=describe(groups['O']),
                delta=describe(groups['E']-groups['O'], 'delta' if primary else None))


def excludes(ci):
    return ci[0] > 0 or ci[1] < 0


def decision(delta, years):
    ci = delta['ci95']
    agrees = 0
    for year in range(2022, 2026):
        cell = years[year]
        y = cell['delta']['mean_bp']
        if (sum(n for k, n in cell['n'].items() if k.startswith('E')) >= 10
                and y is not None and y*delta['mean_bp'] > 0):
            agrees += 1
    if excludes(ci):
        label = 'CONFIRMED' if agrees >= 3 else 'REGIME-DEPENDENT (not confirmed)'
    else:
        label = 'BOUNDED NULL' if -50 <= ci[0] and ci[1] <= 50 else 'INCONCLUSIVE'
    return dict(label=label, agreeing_years=agrees, denominator=4)


def holm(results):
    for key in ('E', 'O', 'delta'):
        cells = [r[key] for r in results.values()]
        running = 0.
        for i, cell in enumerate(sorted(cells, key=lambda c: c['p'] if c['p'] is not None else 3)):
            v = cell['p']
            if v is not None:
                running = max(running, min(1., (3-i)*v))
            cell['holm_p'] = None if v is None else running


def secondary(pool, measured, span, cuts):
    other = {h: stats(pool, measured, h) for h in HORIZONS[:-1]}
    holm(other)
    years = {y: stats(pool, {e: v for e, v in measured.items() if gmtime(e.t).tm_year == y})
             for y in range(gmtime(span[0]).tm_year, gmtime(span[1]).tm_year)}
    terciles = {i+1: stats(pool, {e: v for e, v in measured.items()
                                 if np.searchsorted(cuts, e.sigma, side='left') == i})
                for i in range(3)}
    by_sign = {}
    for d in (1, -1):
        subset = {e: v for e, v in measured.items() if e.d == d}
        cell = stats(pool, subset)
        # B is undefined inside one sign. Show the constituent aligned means separately.
        means = [pool.mean((e.t, d*v[24*H], 1) for e, v in subset.items() if e.kind == k)
                 for k in 'EO']
        cell['conditional'] = dict(E=describe(means[0]), O=describe(means[1]),
                                   difference=describe(means[0]-means[1]))
        by_sign[d] = cell
    return dict(exploratory=True, horizons_seconds=other, years=years,
                cuts=cuts, terciles=terciles, by_sign=by_sign)


def economic(pool, prices, measured, span):
    """Unconditional hour means are recomputed in the same resampled months."""
    baseline = {}
    for hour in range(24):
        points = []
        for t in range(span[0]+hour*H, span[1], 24*H):
            value = gross(prices, t)
            if value is not None:
                points.append((t, value, 1))
        baseline[hour] = pool.mean(points)

    out = {'scope': 'descriptive only, HFX-001 economic STOP'}
    for d, rule in ((1, 'L-cont'), (-1, 'L-rev')):
        rows = [(e.t, v[24*H]) for e, v in measured.items() if e.kind == 'E' and e.d == d]
        total, count = pool.totals((t, g, 1) for t, g in rows)
        reference = np.zeros_like(total)
        for hour in sorted({t//H % 24 for t, _ in rows}):
            _, n = pool.totals((t, 0, 1) for t, _ in rows if t//H % 24 == hour)
            reference += np.where(n > 0, n*baseline[hour], 0.)
        absolute = ratio(total, count)
        excess = ratio(total-reference, count)
        out[rule] = {}
        for cost in (60, 40):
            net = [g-cost for _, g in rows]
            diff = [g-baseline[t//H % 24][0] for t, g in rows]
            result = {}
            for key, values, series in [('net', net, absolute-cost), ('excess', diff, excess)]:
                info = describe(series, p=False)
                info.update(n=len(rows), median_bp=None, hit_rate=None)
                if rows and info['mean_bp'] is not None:
                    info.update(median_bp=float(np.median(values)),
                                hit_rate=float(np.mean(np.array(values) > 0)))
                result[key] = info
            out[rule][cost] = result
    return out


def analyze(prices):
    """Only for integrity-cleared inputs after G3. Exceptions terminate processing."""
    selected, blocked, exclusions = select(signals(prices))
    measured, counts = measure(prices, selected)
    report = dict(protocol='CCR-001-B-C2', activation='NONE', economic='HFX-001 STOP',
                  counts=counts, eligibility_exclusions=exclusions)
    current = [e for e in selected if e.t >= CONF]
    actual = {e: measured[e] for e in current if e in measured}
    try:
        coverage(current, actual)
        pool = Pool((CONF, END))
        points = list(placebo(prices, current, blocked, (CONF, END)))
        report['placebo'] = describe(balance(pool, points), 'placebo')
        require(not excludes(report['placebo']['ci95']), 'placebo CI excludes zero')
        primary = stats(pool, actual, primary=True)
        cuts = np.quantile([e.sigma for e in actual if e.kind == 'E'], [1/3, 2/3]).tolist()
        extra = secondary(pool, actual, (CONF, END), cuts)
        report['primary'] = dict(primary, decision=decision(primary['delta'], extra['years']))
        report['secondary'] = extra
        report['part_II'] = economic(pool, prices, actual, (CONF, END))
        span = (FIRST, CONF)
        old = {e: v for e, v in measured.items() if e.t < CONF}
        rep = Pool(span)
        pl = list(placebo(prices, selected, blocked, span))
        report['replication_descriptive'] = dict(placebo=describe(balance(rep, pl)),
            statistics=stats(rep, old), secondary=secondary(rep, old, span, cuts),
            part_II=economic(rep, prices, old, span))
    except Stop as error:
        report['status'] = 'STOP'
        report['reason'] = str(error)
        return report
    report['status'] = 'COMPLETE'
    return report
