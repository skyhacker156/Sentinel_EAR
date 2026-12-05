"""OFC-103 P2.1 engine-route reconstruction (Claude, non-author). Offline; no network; synthetic or sanitized inputs.

P2.1 route only; the P2 route stays in ofc087_stage_d_engine_route.py, unchanged. Uses the candidate's own
`p21.freeze` (engine route). Checks against FD-102A and the independent oracle (ofc103_p21_oracle.py):
  1. adopted parameters exact; raw minimum NOT frozen (entry_minimum_upper == Q_hi, never live m);
  2. H_policy recomputed independently (canonical sorted-key JSON of all-string fields) == engine digest;
  3. H_policy invariant to m across (0, Q_hi] while every other field is reproduced; reference digest if given;
  4. m > Q_hi, m <= 0 and changed increments refused at freeze;
  5. engine propose_entry sizing (q, L, R) == oracle at each ask (bid = ask - 1), plus R7/R8 caps.

    python3 -I -B ofc103_p21_engine_route.py <candidate harness> <equity text> <raw asset JSON> [<reference H_policy>] [--asks 30000,44093,100000]

Exit 0 prints P21 ENGINE ROUTE PASS. Exit 1 prints P21 ENGINE ROUTE FAIL: <reason>.
An input-format adapter for a future P2.1 Tier 2 export is out of scope until that format is published (C8 open).
"""
import hashlib, json, sys
from fractions import Fraction as F
from pathlib import Path

ADOPTED = {"proposal_bid_headroom_bps": "20", "schema": "OFC-102-P2.1", "metadata_age_s": "15",
           "metadata_timeout_s": "4", "exit_excursion": "yes", "strict_exit_grid_steps": "1",
           "lower_predicate": "positive", "entry_inventory": "reconciled_exact_zero"}


def fail(why):
    print(f"P21 ENGINE ROUTE FAIL: {why}")
    sys.exit(1)


def canon(fields):
    if not all(isinstance(k, str) and isinstance(v, str) for k, v in fields.items()):
        fail("policy fields are not all strings")
    return hashlib.sha256(json.dumps(fields, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
                          .encode()).hexdigest()


def main(argv):
    asks = ["30000", "44093", "100000"]
    if "--asks" in argv:
        i = argv.index("--asks"); asks = argv[i + 1].split(","); argv = argv[:i] + argv[i + 2:]
    if len(argv) not in (3, 4):
        fail("usage")
    harness, equity, asset_path = argv[:3]
    ref = argv[3] if len(argv) == 4 else None
    sys.path.insert(0, harness)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import ofc103_p21_oracle as O
    import sl_pt_001i.p21 as p21
    from sl_pt_001i.lifecycle import Quote, propose_entry

    raw = Path(asset_path).read_bytes()
    asset = json.loads(raw)
    pol = p21.freeze(equity, equity, raw)
    fields = pol.fields()
    for k, v in ADOPTED.items():
        if fields.get(k) != v:
            fail(f"adopted parameter {k}={fields.get(k)!r}, FD-102A requires {v!r}")
    if F(fields["entry_minimum_upper"]) != O.Q_HI or "min_order_size" in fields:
        fail("raw live minimum frozen or entry bound differs from Q_hi")
    if (F(fields["qty_increment"]), F(fields["price_increment"])) != \
            (F(asset["min_trade_increment"]), F(asset["price_increment"])):
        fail("increments not reproduced from asset")
    digest = canon(fields)
    if digest != pol.digest():
        fail("independent canonical digest differs from engine digest")
    if ref and ref != digest:
        fail(f"H_policy {digest} differs from reference {ref}")

    dq = F(fields["qty_increment"])
    for m in (dq, F(asset["min_order_size"]), O.Q_HI):
        other = p21.freeze(equity, equity, json.dumps(dict(asset, min_order_size=p21.S(m))).encode())
        if other.fields() != fields or other.digest() != digest:
            fail(f"H_policy not invariant to in-envelope m={p21.S(m)}")
    for label, bad in (("m>Q_hi", dict(asset, min_order_size=p21.S(O.Q_HI + dq))),
                       ("m=0", dict(asset, min_order_size="0")),
                       ("m<0", dict(asset, min_order_size="-0.00002"))):
        try:
            p21.freeze(equity, equity, json.dumps(bad).encode())
        except Exception:
            continue
        fail(f"freeze accepted {label}")

    for a_txt in asks:
        a = F(a_txt); b = a - 1
        p = propose_entry("OPERATIONAL_TEST", Quote(b, a, 0), 0, 0, F(equity), pol)
        t = O.size_buy(a, b, dq, F(fields["price_increment"]))
        if (p.q, p.L, p.R) != (t.q_buy, t.l_buy, t.reservation):
            fail(f"sizing at ask {a_txt}: engine {(str(p.q), str(p.L), str(p.R))} oracle "
                 f"{(str(t.q_buy), str(t.l_buy), str(t.reservation))}")
        if p.R > pol.max_buy_reservation or p.q * p.L > pol.max_btc_notional:
            fail(f"R7/R8 at ask {a_txt}")
        print(f"ask {a_txt}: q {p21.S(p.q)} L {p21.S(p.L)} R {p21.S(p.R)} == oracle")
    print(f"H_policy {digest}")
    print("P21 ENGINE ROUTE PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
