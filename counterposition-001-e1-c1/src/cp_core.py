"""Protocol sections 2 and 3: event scan, failure flag and returns."""
from collections import namedtuple

import cp_const as C

# s = index of the session in S. up = rho(o[k+7], c[k+15], +1), the unsigned-direction return.
Event = namedtuple("Event", "s k d lvl F A B6 up I0 I1 MAE")
Scan = namedtuple("Scan", "usable events excluded")


def rho(entry, exit_, sign):
    return sign * (exit_ - entry) / entry * 1e4


def usable(bars):
    """bars: list of 390 entries, each (o, h, l, c) or None."""
    missing = sum(b is None for b in bars)
    return missing <= C.MAX_MISSING and any(b is not None for b in bars[C.LATE_BAR_M:])


def scan_session(s, bars):
    events, excluded = [], 0
    gap = [0]                                  # gap[i] = missing bars before minute i
    for b in bars:
        gap.append(gap[-1] + (b is None))
    k = C.K_FIRST
    while k <= C.K_LAST:
        if gap[k + 1] - gap[k - C.LOOKBACK]:   # any of k-30 .. k missing
            k += 1
            continue
        prior = bars[k - C.LOOKBACK:k]
        upper, lower = max(b[1] for b in prior), min(b[2] for b in prior)
        close = bars[k][3]
        if close > upper:
            d, lvl = 1, upper
        elif close < lower:
            d, lvl = -1, lower
        else:
            k += 1
            continue
        if gap[k + C.EXIT + 1] - gap[k + 1]:   # any of k+1 .. k+15 missing
            excluded += 1
            k += C.STRIDE
            continue
        events.append(measure(s, k, d, lvl, bars))
        k += C.STRIDE                          # no overlap
    return events, excluded


def measure(s, k, d, lvl, bars):
    fail = d * (bars[k + C.CONFIRM][3] - lvl) < 0
    entry, last = bars[k + C.ENTRY][0], bars[k + C.EXIT][3]
    window = bars[k:k + C.CONFIRM + 1]
    held = bars[k + C.ENTRY:k + C.EXIT + 1]
    extreme = max(b[1] for b in window) if d == 1 else min(b[2] for b in window)
    worst = max(b[1] for b in held) if d == 1 else min(b[2] for b in held)
    return Event(s, k, d, lvl, fail,
                 rho(bars[k + 2][0], last, d),
                 rho(entry, last, -d),
                 rho(entry, last, 1),
                 rho(bars[k][3], last, -d),
                 rho(extreme, last, -d),
                 rho(entry, worst, d))         # adverse to a position of sign -d, so never negative


def scan_all(sessions):
    """sessions: one 390-entry list per member of S, in date order."""
    n_usable, events, excluded = 0, [], 0
    for s, bars in enumerate(sessions):
        if not usable(bars):
            continue
        n_usable += 1
        ev, ex = scan_session(s, bars)
        events += ev
        excluded += ex
    return Scan(n_usable, events, excluded)
