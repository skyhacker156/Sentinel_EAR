"""BD-001: arithmetic check of the proposed fixtures. Reference oracle only; not production code and imported by nothing."""
import json
import os
from fractions import Fraction as F

D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rt04_reality_fixtures.json")))
P = {k: F(v) for k, v in D["profile"].items()}


def kernel(du, db, buy, gross):
    if du == db == 0:
        return "EXACT"
    btc_cap = P["rate"] * buy + P["btc_step"] if buy else 0
    ok = 0 <= db <= btc_cap and (-P["usd_step"] < du < P["rate"] * gross + P["usd_step"])
    return "BOUNDED" if ok and (buy or gross) else "BREACH"          # no fill since the checkpoint: no allowance


def v1(du, db, buy, gross):                                           # p21_paper.py:352-369 at 760790b
    return "PASS" if 0 <= du <= P["rate"] * gross and 0 <= db <= P["rate"] * buy else "REFUSE"


for c in D["reconcile"]:
    (eu, eb), (ou, ob) = (map(F, c[k]) for k in ("expected", "observed"))
    a = (eu - ou, eb - ob, F(c["buy"]), F(c["sell_gross"]))
    assert (kernel(*a), v1(*a)) == (c["want"], c["v1"]), (c["id"], kernel(*a), v1(*a))
for c in D["executable"]:
    q, cap = F(c["observed_btc"]), F(c["expected_btc"])
    limit = F(c["bid"]) * (1 - F(c["headroom_bps"], 10000))
    ok = 0 < q <= cap and q * limit >= P["exit_floor_usd"]
    assert (q if ok else None) == (F(c["want_q"]) if c["want_q"] else None), c["id"]


def window(w, trip):
    """One window of a round trip under PD-2 Rev 2. Returns (verdict, new trip totals)."""
    seen, orders, B, G, U, X = trip
    ids = [f[0] for f in w["fills"]]
    if len(set(ids)) != len(ids) or set(ids) & seen or w["order"] in orders:
        return "REJECT", trip
    b = sum((F(q) for _, s, q, _ in w["fills"] if s == "buy"), F(0))
    g = sum((F(q) * F(p) for _, s, q, p in w["fills"] if s == "sell"), F(0))
    du, db = F(w["usd_diff"]), F(w["btc_diff"])
    v = kernel(du, db, b, g)
    new = (seen | set(ids), orders | {w["order"]}, B + b, G + g, U + du, X + db)
    _, _, B, G, U, X = new
    if v == "BOUNDED" and not (0 <= X <= (P["rate"] * B + P["btc_step"] if B else 0)
                               and -2 * P["usd_step"] < U < P["rate"] * G + 2 * P["usd_step"]):
        v = "BREACH"
    return v, new if v in ("EXACT", "BOUNDED") else trip


for c in D["trips"]:
    trip, got = (frozenset(), frozenset(), F(0), F(0), F(0), F(0)), []
    for w in c["windows"]:
        v, trip = window(w, trip)
        got.append(v)
    assert got == c["want"], (c["id"], got)
for c in D["precedence"]:
    assert ("UNKNOWN" if c["bad"] else kernel(F(0), F(0), F(0), F(0))) == c["want"], c["id"]
for c in D["restart"]:
    ok = c["last"] is None or (c["last_ok"] and list(map(F, c["last"])) == list(map(F, c["observed"])))
    assert ("START" if ok else "REFUSE") == c["want"], c["id"]
print("fixtures OK:", {k: len(v) for k, v in D.items() if isinstance(v, list)}, "total", sum(len(v) for v in D.values() if isinstance(v, list)))
