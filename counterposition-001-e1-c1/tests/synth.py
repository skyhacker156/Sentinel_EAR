"""Synthetic fixtures only. No price here comes from any market."""
import bisect
import json
import math
import os
import random
import socket
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(ROOT, "src"), os.path.join(ROOT, "vendor"), HERE]

import numpy as np  # noqa: E402

import cp_calendar as K  # noqa: E402
import cp_core as X  # noqa: E402
import cp_integrity as I  # noqa: E402


def block_network():
    def refuse(*_a, **_k):
        raise AssertionError("network use attempted in a test")
    socket.socket.connect = refuse
    socket.create_connection = refuse
    socket.getaddrinfo = refuse


def flat(n=390, price=100.0, half=0.5):
    return [(price, price + half, price - half, price) for _ in range(n)]


def put(bars, m, o=None, h=None, l=None, c=None):
    b = bars[m]
    o, c = b[0] if o is None else o, b[3] if c is None else c
    h = max(b[1], o, c) if h is None else h
    l = min(b[2], o, c) if l is None else l
    bars[m] = (o, h, l, c)


def walk(rng, sigma_bp=2.5, steps=6):
    """One driftless session: 390 bars from a finer random walk, so highs and lows are real extremes."""
    x = np.cumsum(rng.normal(0, sigma_bp / 1e4 / math.sqrt(steps), 390 * steps)).reshape(390, steps)
    first = np.concatenate([[0.0], x[:-1, -1]])
    full = np.column_stack([first, x])
    p = 400 * np.exp(full)
    return list(zip(p[:, 0].tolist(), p.max(1).tolist(), p.min(1).tolist(), p[:, -1].tolist()))


def cents(seed):
    """Random walk in whole cents, divided by 100: identical doubles on every platform."""
    rnd, p, out = random.Random(seed), 40000, []
    for _ in range(390):
        path = [p]
        for _ in range(6):
            path.append(path[-1] + rnd.randrange(-4, 5))
        out.append((path[0] / 100, max(path) / 100, min(path) / 100, path[-1] / 100))
        p = path[-1]
    return out


def plant(bars, bp_fail, bp_hold=0.0):
    """Add drift against the breakout over minutes 6-15, after the entry price is fixed."""
    bars, k = list(bars), 30
    while k <= 374:
        prior = bars[k - 30:k]
        up, lo, c = max(b[1] for b in prior), min(b[2] for b in prior), bars[k][3]
        if lo <= c <= up:
            k += 1
            continue
        d, lvl = (1, up) if c > up else (-1, lo)
        bp = bp_fail if d * (bars[k + 5][3] - lvl) < 0 else bp_hold
        if bp:
            for m in range(k + 7, 390):
                a, b = (1 - d * bp / 1e4 * min(max(m - k - 7 + j, 0), 9) / 9 for j in (0, 1))
                o, h, l, c = bars[m]
                o, c = o * a, c * b
                bars[m] = (o, max(h * min(a, b), o, c), min(l * max(a, b), o, c), c)
        k += 16
    return bars


def events(spec):
    """Event list from (session, F, reversal return) triples, with d = +1 throughout."""
    out, k, last = [], 30, None
    for s, f, y in spec:
        k = 30 if s != last else k + 16
        last = s
        out.append(X.Event(s, k, 1, 0.0, f, -y, y, -y, y, y, abs(y)))
    return out


class Venue:
    """Stands in for http_get. rows: sorted (epoch, bar dict). pages(label) pages per interval."""

    def __init__(self, rows, pages=lambda label: 1, faults=None):
        self.rows, self.pages, self.faults, self.calls = rows, pages, faults or {}, 0
        self.times = [t for t, _ in rows]

    def __call__(self, url, creds):
        self.calls += 1
        if self.calls in self.faults:
            f = self.faults[self.calls]
            if isinstance(f, BaseException):
                raise f
            if isinstance(f, tuple):
                return f[0], f[1], {}, 0.0
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
        lo, hi = (I.parse_ts(q[k])[0] for k in ("start", "end"))
        inside = [dict(b) for _, b in self.rows[bisect.bisect_left(self.times, lo):bisect.bisect_right(self.times, hi)]]
        n, i = self.pages(q["start"][:7]), int(q.get("page_token", "p0")[1:])
        size = -(-len(inside) // n)
        doc = {"bars": {"SPY": inside[i * size:(i + 1) * size]}, "next_page_token": "p%d" % (i + 1) if i + 1 < n else None}
        if self.calls in self.faults:
            f(doc)
        return 200, json.dumps(doc).encode(), {}, 0.0


def bar(epoch, b):
    return {"t": K.iso(epoch), "o": b[0], "h": b[1], "l": b[2], "c": b[3], "v": 100, "n": 5, "vw": b[3]}


def rows_from(table, sessions, clock):
    out = []
    for date, bars in zip(sessions, table):
        t0 = clock.epoch(date, 9, 30)
        out += [(t0 + 60 * m, bar(t0 + 60 * m, b)) for m, b in enumerate(bars) if b is not None]
    return out
