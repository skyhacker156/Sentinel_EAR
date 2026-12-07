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
print("fixtures OK:", len(D["reconcile"]), "reconcile,", len(D["executable"]), "executable,", len(D["unknown"]), "unknown (behavioural)")
