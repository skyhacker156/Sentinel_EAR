"""OFC-087 full Stage D: independent engine-route reconstruction (Claude, non-author). Offline; no network.

Rebuilds the policy from a sanitized Tier 2 export with the pinned engine's own
`freeze_policy_from_account`. It reports every policy field that differs from a reference export and explains each
change from its inputs (equity or asset metadata). It checks the digest, then recomputes all quote-dependent
modeled sizing.

    python3.12 -I -B ofc087_stage_d_engine_route.py <P2 harness> <new RUN03_D11_TIER2.json> <new SHA256SUMS_RUN03_D11.txt> <reference RUN03_D11_TIER2.json>

Exit 0 prints STAGE D ENGINE ROUTE PASS. Exit 1 prints STAGE D ENGINE ROUTE FAIL: <reason>.
"""
import hashlib, json, re, sys
from fractions import Fraction as F
from pathlib import Path

DERIVED = {  # field -> its source in freeze_policy_from_account
    "max_buy_reservation": "min(150, 5% equity)", "max_btc_notional": "min(300, 10% equity)",
    "equity_buy_gate": "90% equity", "daily_loss_stop": "min(15, 3% equity)", "frozen_from": "equity text",
    "min_order_size": "asset.min_order_size", "qty_increment": "asset.min_trade_increment",
    "price_increment": "asset.price_increment",
}


def fail(why):
    print(f"STAGE D ENGINE ROUTE FAIL: {why}")
    sys.exit(1)


def main(harness, new, sums, ref):
    sys.path.insert(0, harness)
    import sl_pt_001i.lifecycle as lc
    raw = Path(new).read_bytes()
    nsha = hashlib.sha256(raw).hexdigest()
    if Path(sums).read_text(encoding="utf-8").splitlines() != [f"{nsha}  RUN03_D11_TIER2.json"]:
        fail("manifest mismatch")
    t, r = json.loads(raw), json.loads(Path(ref).read_bytes())
    if t.get("kind") != "RUN03_D11_TIER2" or t.get("source") != "LIVE_READ_ONLY_PAPER" or \
            t.get("flat_and_no_open_orders") is not True or t.get("private_report_manifest_verified") is not True:
        fail("kind, source or flat/manifest flags")
    pf = t["policy_fields"]
    m = re.fullmatch(r"verified account equity ([0-9]+(?:\.[0-9]+)?) and asset metadata", pf.get("frozen_from", ""))
    if not m:
        fail("frozen_from does not state verified equity")
    eq = m.group(1)
    a = t["asset"]
    if a.get("symbol") != "BTC/USD" or {k: pf[k] for k in ("min_order_size", "qty_increment", "price_increment")} != \
            {"min_order_size": a["min_order_size"], "qty_increment": a["min_trade_increment"], "price_increment": a["price_increment"]}:
        fail("asset metadata and policy fields disagree")
    bps = int(pf["proposal_bid_headroom_bps"])
    pol = lc.freeze_policy_from_account(eq, eq, dict(a, status="active", tradable=True),
                                        minimum_profile=pf["minimum_profile"], proposal_bid_headroom_bps=bps)
    rebuilt = {k: (lc.S(v) if isinstance(v, F) else str(v)) for k, v in pol.__dict__.items()}
    if rebuilt != pf:
        diff = sorted(k for k in set(rebuilt) | set(pf) if rebuilt.get(k) != pf.get(k))
        fail(f"engine rebuild differs from exported policy_fields in {diff}")
    if pol.digest() != t["policy_digest"]:
        fail("engine digest differs from exported policy_digest")
    canon = hashlib.sha256(json.dumps(pf, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    if canon != pol.digest():
        fail("canonical-field digest differs from engine digest")
    rf = r["policy_fields"]
    changed = sorted(k for k in set(pf) | set(rf) if pf.get(k) != rf.get(k))
    unexplained = [k for k in changed if k not in DERIVED]
    print(f"new export sha256 {nsha}; observed_utc {t['observed_utc']}; equity {eq}; digest {pol.digest()}")
    print(f"reference digest {r['policy_digest']}; changed fields vs reference: {changed or 'none'}")
    for k in changed:
        print(f"  {k}: {rf.get(k)} -> {pf.get(k)}   [{DERIVED.get(k, 'NOT A DERIVED FIELD')}]")
    if unexplained:
        fail(f"changed fields not explained by equity or asset metadata: {unexplained}")
    bid, ask = F(t["broker_reference"]["bid"]), F(t["broker_reference"]["ask"])
    q0 = lc.Quote(bid, ask, 0)
    L = lc.marketable_limit(q0, "BUY", pol.price_increment)
    q = lc.first_contact_quantity(q0, L, pol)
    R = lc.reservation_for(q, L, pol)
    stressed = lc.floor_to(pol.minimum_send_bid(bid) * (1 - pol.adverse_bid_fraction), pol.price_increment)
    net = lc.floor_to(q * (1 - pol.f_res), pol.qty_increment)
    prev_net = lc.floor_to((q - pol.qty_increment) * (1 - pol.f_res), pol.qty_increment)
    got = {"buy_limit": lc.S(L), "quantity": lc.S(q), "reservation": lc.S(R), "exit_limit_floor": lc.S(stressed)}
    if got != t["modeled"]:
        fail(f"modeled sizing differs: engine {got} vs export {t['modeled']}")
    checks = {
        "net-quantity EXIT notional >= exit_cost_floor": net * stressed >= pol.exit_cost_floor,
        "one quantity tick lower fails the EXIT floor (minimality)": prev_net * stressed < pol.exit_cost_floor
            or q - pol.qty_increment < pol.min_order_size or (q - pol.qty_increment) * L < pol.buy_cost_floor,
        "R7 reservation cap": R <= pol.max_buy_reservation,
        "R8 notional cap": q * L <= pol.max_btc_notional,
        "BUY cost floor": q * L >= pol.buy_cost_floor,
        "min order size": q >= pol.min_order_size,
        "R5 band": abs(L - (bid + ask) / 2) <= pol.band * (bid + ask) / 2,
    }
    print(f"sizing: L {lc.S(L)}  q {lc.S(q)}  R {lc.S(R)}  min send bid {lc.S(pol.minimum_send_bid(bid))}  stressed EXIT {lc.S(stressed)}")
    print(f"        net {lc.S(net)}  EXIT notional {lc.S(net * stressed)}  one-tick-lower notional {lc.S(prev_net * stressed)}")
    bad = [k for k, ok in checks.items() if not ok]
    for k, ok in checks.items():
        print(f"  {'PASS' if ok else 'FAIL'} {k}")
    if bad:
        fail(f"sizing checks: {bad}")
    print(f"STAGE D ENGINE ROUTE PASS: digest {pol.digest()} rebuilt by the pinned engine from equity {eq} and asset metadata; "
          f"all {len(pf)} fields and modeled sizing reproduced")


if __name__ == "__main__":
    main(*sys.argv[1:5])
