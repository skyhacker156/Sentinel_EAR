"""Second implementation, written from the protocol text with different methods. Same author, so not independent review."""
from decimal import Decimal, getcontext
from fractions import Fraction as Fr

import numpy as np

getcontext().prec = 50


def scan(table):
    n_u, ev, excl = 0, [], 0
    for s, bars in enumerate(table):
        have = {m for m, b in enumerate(bars) if b is not None}
        if 390 - len(have) > 7 or not have & set(range(385, 390)):
            continue
        n_u += 1
        free = 30
        for k in range(30, 375):                       # candidate minutes first, spacing second
            if k < free or not set(range(k - 30, k + 1)) <= have:
                continue
            hi = np.max([bars[j][1] for j in range(k - 30, k)])
            lo = np.min([bars[j][2] for j in range(k - 30, k)])
            c = bars[k][3]
            d = int(c > hi) - int(c < lo)
            if not d:
                continue
            free = k + 16
            if not set(range(k + 1, k + 16)) <= have:
                excl += 1
                continue
            lvl = hi if d > 0 else lo
            f5 = bars[k + 5][3]
            fail = f5 < lvl if d > 0 else f5 > lvl
            ev.append((s, k, d, bool(fail), bars[k + 7][0], bars[k + 15][3]))
    return n_u, ev, excl


def b6(e):
    return Fr(-e[2]) * (Fr(e[5]) - Fr(e[4])) / Fr(e[4]) * 10000


def mean(ys):
    return sum(ys, Fr(0)) / len(ys)


def se(groups):
    """groups: list of (sign, [(session, y)])."""
    tot = {}
    for sign, items in groups:
        m, n = mean([y for _, y in items]), len(items)
        for s, y in items:
            tot[s] = tot.get(s, 0) + sign * (y - m) / n
    v = sum(x * x for x in tot.values())
    return float((Decimal(v.numerator) / Decimal(v.denominator)).sqrt())


def statistics(ev, n_s):
    y = [(e[0], b6(e)) for e in ev]
    c = [v for v, e in zip(y, ev) if e[3]]
    h = [v for v, e in zip(y, ev) if not e[3]]
    vals = [v for _, v in c]
    out = {"C": float(mean(vals)), "C_se": se([(1, c)]), "X": float(mean(vals) - mean([v for _, v in h])),
           "X_se": se([(1, c), (-1, h)])}
    cut = -(-n_s // 2)
    out["h1"], out["h2"] = (float(mean([v for s, v in c if (s < cut) == w])) for w in (True, False))
    for kappa in (0, "0.6", "1.0", "2.0"):
        per = {}
        for s, v in c:
            per[s] = per.get(s, 0) + v - Fr(kappa)
        rank = sorted(per.items(), key=lambda kv: (-kv[1], kv[0]))
        drop = {s for s, _ in rank[:-(-len(rank) // 100)]}
        out["trim" + str(kappa)] = float(mean([v - Fr(kappa) for s, v in c if s not in drop]))
    up = np.array([float(-e[2] * v) for e, (_, v) in zip([e for e in ev if e[3]], c)])
    r = np.random.default_rng(20261224).integers(0, 2, size=(10000, len(up)), dtype=np.int64)
    draws = np.where(r == 1, 1.0, -1.0) @ up / len(up)
    out["p975"] = float(np.percentile(draws, 97.5))
    out["rank"] = int((draws < out["C"]).sum())
    return out


ROWS = (  # (row, condition on the symbolic state), in the order of 5_STOPPING_CRITERIA.md
    ("B1", lambda s: s["cover"] == "bad" or s["count"] == "bad" or s["se"] != "ok"),
    ("B2", lambda s: s["mean"] != "+" or s["t"] == "low"),
    ("B3-V", lambda s: s["holds"] == "none" or s["x"] == "undef"),
    ("B3", lambda s: s["x"] in ("zero", "low")),
    ("B4-V", lambda s: s["p"] == "undef"),
    ("B4", lambda s: s["p"] == "equal"),
    ("B5-V", lambda s: "undef" in (s["h1"], s["h2"], s["trim"])),
    ("B5", lambda s: "zero" in (s["h1"], s["h2"], s["trim"])),
    ("B6", lambda s: True),
)


def expected_row(state):
    return next(row for row, cond in ROWS if cond(state))
