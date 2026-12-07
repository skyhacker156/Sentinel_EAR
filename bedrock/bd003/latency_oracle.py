"""BD-003-PRE research oracle for the proposed UNREFLECTED rule. Synthetic; not production; imported by nothing.

base = balances before the window's one order; fills in journal order. Each asset must match, within PD-2's bound, the balance after some
prefix of those fills. All at the last prefix: reflected (EXACT/BOUNDED). Otherwise UNREFLECTED until the deadline. No match: BREACH.
"""
from fractions import Fraction as F

RATE, CENT, STEP = F(25, 10000), F(1, 100), F(1, 10**9)


def classify(base, fills, seen, late=False):
    usd, btc, bought, gross = F(base[0]), F(base[1]), F(0), F(0)
    hits = []
    for side, q, px in [(None, 0, 0)] + list(fills):
        q, px = F(q), F(px)
        if side == "buy":
            usd, btc, bought = usd - q * px, btc + q, bought + q
        elif side == "sell":
            usd, btc, gross = usd + q * px, btc - q, gross + q * px
        du, db = usd - F(seen[0]), btc - F(seen[1])
        traded = bought or gross
        hits.append((du == 0 or (bool(traded) and -CENT < du < RATE * gross + CENT), db == 0 or (bool(bought) and 0 <= db <= RATE * bought + STEP)))
    if all(hits[-1]):
        return "REFLECTED"
    waiting = len(fills) and any(h[0] for h in hits) and any(h[1] for h in hits)
    return "UNREFLECTED" if waiting and not late else "BREACH"


BUY = [("buy", "0.000220568", "46169.75")]
TWO = [("buy", "0.000110284", "46169.75"), ("buy", "0.000110284", "46169.75")]
SELL = [("sell", "0.000220016", "46581.72")]
A, H = ("3000", "0"), ("2989.82", "0.000220016")
CASES = [
    ("L01 BUY not shown at all", A, BUY, ("3000", "0"), False, "UNREFLECTED"),
    ("L02 cash shown, BTC not", A, BUY, ("2989.82", "0"), False, "UNREFLECTED"),
    ("L03 BTC shown, cash not", A, BUY, ("3000", "0.000220016"), False, "UNREFLECTED"),
    ("L04 first of two child fills shown", A, TWO, ("2994.91", "0.000110009"), False, "UNREFLECTED"),
    ("L05 SELL not shown at all", H, SELL, H, False, "UNREFLECTED"),
    ("L06 real RT04 after BUY", A, BUY, H, False, "REFLECTED"),
    ("L07 real RT04-X after SELL", H, SELL, ("3000.04", "0"), False, "REFLECTED"),
    ("L08 L01 past the deadline", A, BUY, ("3000", "0"), True, "BREACH"),
    ("L09 cash a dollar short: no prefix explains it", A, BUY, ("2988.82", "0.000220016"), False, "BREACH"),
    ("L10 BTC one step past the bound", A, BUY, ("2989.82", "0.000220015"), False, "BREACH"),
    ("L11 BTC between fill boundaries", A, TWO, ("2994.91", "0.00015"), False, "BREACH"),
    ("L12 more BTC than was ever bought", A, BUY, ("2989.82", "0.000220569"), False, "BREACH"),
    ("L13 no order in the window", H, [], ("2989.81", "0.000220016"), False, "BREACH"),
    ("L14 unrelated cash loss on top of an unshown BUY", A, BUY, ("2999", "0"), False, "BREACH"),
    ("L15 venue cancels the trade: waits, grants nothing, then BREACH", A, BUY, ("3000", "0"), True, "BREACH"),
]
if __name__ == "__main__":
    for name, base, fills, seen, late, want in CASES:
        assert classify(base, fills, seen, late) == want, (name, classify(base, fills, seen, late))
    print("latency oracle:", len(CASES), "cases OK")
