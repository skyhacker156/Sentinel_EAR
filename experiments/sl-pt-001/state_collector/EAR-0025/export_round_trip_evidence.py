"""EAR-0025 stage H: whitelisted export of a first-round-trip journal for independent reconstruction.

    py -3.12 -I export_round_trip_evidence.py <journal_snapshot.jsonl> <run_result.json> <out.json> [--tier2]

Offline; reads two private files and writes one export. It verifies the journal hash chain first.
Tier 1 (default): event sequence with types, aliased order ids (O1, O2, ...), sides, quantities, limit and fill
  prices, outcomes, filled quantities, reconciliation and closure dispositions, milestone, refusal reasons.
Tier 2 (--tier2, Founder-approved): adds ledger cash/BTC snapshots and realised P&L.
Never exported: client order ids, venue order ids, authorization ids, request hashes, fill activity ids,
account data of any kind, the binding key or commitment.
"""
import hashlib, json, sys

KEEP_T1 = {"side", "status", "outcome", "filled_qty", "qty", "price", "finding", "ok", "failures", "why",
           "exposure_state", "position_state", "execution_sequence", "economic_closure", "operationally_closed",
           "entries_permitted", "accounting_final", "accounting_pending", "positive_entry_fill",
           "positive_exit_fill", "filled_entry_btc", "filled_exit_btc", "reconciliation_failures", "mode", "reason",
           "q", "L", "R", "tif", "symbol", "type", "outcome_check", "anchors_verified", "authority"}
KEEP_T2 = {"ledger", "pnl", "residual_btc", "cash_delta", "btc_delta", "dust_btc", "sellable_btc"}
ALIAS_KEYS = ("coid", "proposal_id", "auth_id", "venue_id")
DROP = {"request", "request_sha256", "fill_id", "l3_baseline_order_ids", "round_open_cash", "t_intent_ns",
        "approved_ns", "deadline_ns", "created_ns", "bar_t_ns", "quote", "approver", "policy_digest", "evidence"}


def verify_chain(records):
    prev = "0" * 64
    for i, r in enumerate(records):
        body = json.dumps({"seq": r["seq"], "prev": r["prev"], "type": r["type"], "body": r["body"]},
                          sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
        if r["seq"] != i or r["prev"] != prev or hashlib.sha256(body).hexdigest() != r["hash"]:
            raise SystemExit(f"journal chain broken at seq {i}: not exported")
        prev = r["hash"]


def main(argv):
    if len(argv) < 3:
        raise SystemExit(__doc__)
    tier2 = "--tier2" in argv
    with open(argv[0], encoding="utf-8") as f:
        recs = [json.loads(l) for l in f if l.strip()]
    verify_chain(recs)
    with open(argv[1], encoding="utf-8") as f:
        res = json.load(f)
    aliases = {}

    def alias(k, v):
        aliases.setdefault((k, v), f"{ {'coid': 'O', 'proposal_id': 'P', 'auth_id': 'A', 'venue_id': 'V'}[k] }{sum(1 for x in aliases if x[0] == k) + 1}")
        return aliases[(k, v)]

    def clean(body):
        out = {}
        for k, v in body.items():
            if k in DROP:
                continue
            if k in ALIAS_KEYS and isinstance(v, str) and v:
                out[k] = alias(k, v)
            elif k in KEEP_T1 or (tier2 and k in KEEP_T2):
                out[k] = v
        return out
    # OFC-006 fix: a body field named "type" (the order type, e.g. "limit") must not overwrite the record type
    events = [dict({("order_type" if k == "type" else k): v for k, v in clean(r["body"]).items()},
                   seq=r["seq"], type=r["type"]) for r in recs]
    export = {"kind": "EAR-0025 FIRST ROUND TRIP EVIDENCE (whitelisted)", "tier": 2 if tier2 else 1,
              "journal_records": len(recs), "journal_chain_verified": True,
              "milestone": res.get("milestone"), "claim": res.get("claim"),
              "closure": {k: v for k, v in (res.get("closure") or {}).items() if k in KEEP_T1 or (tier2 and k in KEEP_T2)},
              "entry_attempts": res.get("entry_attempts"), "exit_attempts": res.get("exit_attempts"),
              "binding_check_outcomes": [r["body"].get("outcome") for r in recs if r["type"] == "ACCOUNT_BINDING_CHECK"],
              "events": events}
    with open(argv[2], "w", encoding="utf-8") as f:
        json.dump(export, f, indent=1, sort_keys=True)
    print(f"exported tier {export['tier']}: {len(events)} events, milestone {export['milestone']}")


if __name__ == "__main__":
    main(sys.argv[1:])
