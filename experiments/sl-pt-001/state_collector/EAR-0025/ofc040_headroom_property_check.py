"""OFC-040 Claude non-author check: randomized property test of the OFC-038 proposal-to-send headroom.

Claim tested: for a HeadroomPolicy with h in {5, 10, 20} bp, any send-time bid >= proposal_bid * (1 - h)
passes the pre-existing modeled post-fee EXIT-floor guard at the immutable approved quantity, across
varied price/quantity grids. Also reports the minimum effective old-guard headroom implied by the sizing.

Usage (offline, no credentials), from any directory:
    python3 -I ofc040_headroom_property_check.py <path to candidate 7ab4159 harness/>
Expected: "checks 240000 violations 0" and minimum effective headroom equal to 5.00 / 10.00 / 20.00 bp.
"""
import random
import sys
from dataclasses import asdict
from fractions import Fraction as F

sys.path.insert(0, sys.argv[1])
import sl_pt_001i.lifecycle as lc  # noqa: E402

random.seed(1)
base = lc.freeze_policy_from_account(
    "3000", "3000",
    {"min_order_size": "0.0001", "min_trade_increment": "0.000000001", "price_increment": "0.1"},
    minimum_profile=lc.CONSERVATIVE_PROFILE)

violations, checks, effective = 0, 0, {}
for bps in lc.PROPOSAL_BID_HEADROOM_BPS:
    pol = lc.HeadroomPolicy(**asdict(base), proposal_bid_headroom_bps=bps)
    for _ in range(20000):
        pt = random.choice([F("0.01"), F("0.1"), F("1")])
        qt = random.choice([F("0.000000001"), F("0.00000001"), F("0.0001")])
        p = lc.HeadroomPolicy(**{**asdict(pol), "price_increment": pt, "qty_increment": qt})
        bid = F(random.randint(2_000_000, 20_000_000)) / 100
        ask = bid + F(random.randint(1, 5000)) / 100
        L = lc.marketable_limit(lc.Quote(bid, ask, 0), "BUY", pt)
        q = lc.first_contact_quantity(lc.Quote(bid, ask, 0), L, p)
        net = lc.floor_to(q * (1 - p.f_res), p.qty_increment)
        m = p.minimum_send_bid(bid)
        for b in (m, m + pt / 7, lc.ceil_to(m, pt), bid):
            checks += 1
            if net < lc.modeled_exit_minimum(b, p):
                violations += 1
                print("VIOLATION", bps, bid, b, q)
        threshold = lc.ceil_to(p.exit_cost_floor / net, pt) / (1 - p.adverse_bid_fraction)
        effective.setdefault(bps, []).append(float((bid - threshold) / bid * 10_000))

print("checks", checks, "violations", violations)
for k, v in effective.items():
    print(f"{k} bp: minimum effective old-guard headroom {min(v):.2f} bp")
