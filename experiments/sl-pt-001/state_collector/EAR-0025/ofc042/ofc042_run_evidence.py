"""Read-only experimental analysis for the feed272 Run 06 artifact schema."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

ARTIFACTS = {"run_result.json", "run_terminal.txt", "journal_snapshot.jsonl"}
NS = 1_000_000_000


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    def ordered(item):
        if isinstance(item, dict):
            return {k: ordered(item[k]) for k in sorted(item, key=lambda k: k.encode("utf-16-be"))}
        if isinstance(item, list):
            return [ordered(v) for v in item]
        if item is None or type(item) is str or (type(item) is int and 0 <= item < 2**53):
            return item
        raise ValueError("journal value outside pinned canonical domain")
    return json.dumps(ordered(value), ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def read_run(folder):
    entries = [line.split() for line in (folder / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()]
    require(len(entries) == 3 and {row[1] for row in entries if len(row) == 2} == ARTIFACTS,
            "expected three distinct run artifact manifest entries")
    raw = {name: (folder / name).read_bytes() for name in ARTIFACTS}
    hashes = {name: sha(content) for name, content in raw.items()}
    require(all(hashes[name] == h for h, name in entries), "run artifact SHA-256 mismatch")
    records = []
    prev = "0" * 64
    for line in raw["journal_snapshot.jsonl"].split(b"\n"):
        if not line:
            continue
        row = json.loads(line)
        body = {k: row[k] for k in ("seq", "prev", "type", "body")}
        require(row["seq"] == len(records) and row["prev"] == prev and sha(canonical(body)) == row["hash"],
                "journal chain mismatch")
        prev = row["hash"]
        records.append(row)
    result = json.loads(raw["run_result.json"])
    require(result["journal_types"] == [row["type"] for row in records] and result["journal_verified"] is True,
            "result does not match journal")
    starts = [i for i, row in enumerate(records) if row["type"] == "ENGINE_START"]
    require(starts, "missing invocation boundary")
    delta = records[starts[-1]:]
    require(delta[0]["body"].get("policy_digest") == result["policy_digest"], "run policy mismatch")
    return result, delta, hashes


def adopted_fields(path, result):
    if path is None:
        return {}
    raw = path.read_bytes()
    require(sha(raw) == result["preflight_report_sha256"], "private report hash mismatch")
    policy = json.loads(raw)["proposed_policy"]
    fields = policy["fields"]
    rebuilt = sha(canonical({key: str(value) for key, value in fields.items()}))
    require(rebuilt == policy["digest"] == result["policy_digest"], "adopted policy digest mismatch")
    return fields


def exact(value):
    return None if value is None else str(value)


def utc(ns):
    if ns is None:
        return None
    seconds, fraction = divmod(int(ns), NS)
    return datetime.fromtimestamp(seconds, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S") + f".{fraction:09d}Z"


def latency(later, earlier):
    return None if later is None or earlier is None else str(F(int(later) - int(earlier), 1_000_000))


def event_body(rows, kind):
    return next((row["body"] for row in reversed(rows) if row["type"] == kind), {})


def leg(p, rows, fields):
    related = [r for r in rows if r["body"].get("proposal_id") == p["proposal_id"]]
    auth = event_body(related, "AUTHORIZATION")
    killed = event_body(related, "AUTHORIZATION_KILLED")
    intent = event_body(related, "SEND_INTENT")
    coid = intent.get("coid")
    order = [r for r in rows if coid is not None and r["body"].get("coid") == coid]
    fills = [{k: r["body"].get(k) for k in ("qty", "price", "fee_btc", "fee_usd", "t_ns")}
             for r in order if r["type"] == "FILL"]
    reject = event_body(order, "REJECTED")
    terminal = event_body(order, "TERMINAL")
    not_sent = event_body(order, "NOT_SENT")
    gate = event_body(order, "SEND_GATE_REFUSED")
    refreshed = killed.get("refreshed_quote")
    proposal_quote = p["quote"]
    bid, ask, q, limit = map(F, (proposal_quote["bid"], proposal_quote["ask"], p["q"], p["L"]))
    after_bid = F(refreshed["bid"]) if refreshed else None
    deterioration = (1 - after_bid / bid) * 10_000 if after_bid is not None and bid > 0 else None
    headroom = fields.get("proposal_bid_headroom_bps") if p["side"] == "BUY" else None
    threshold = killed.get("minimum_send_bid")
    if threshold is None and headroom is not None:
        threshold = str(bid * (1 - F(headroom) / 10_000))
    failures = killed.get("failures", []) + gate.get("why", []) + not_sent.get("why", [])
    failures += [r["body"]["why"] for r in related if r["type"] == "APPROVAL_REFUSED"]
    observed_qty = sum((F(f["qty"]) for f in fills), F(0))
    covered = terminal.get("filled_qty") is not None and observed_qty == F(terminal["filled_qty"]) and (
        observed_qty == 0 or all(f["price"] is not None for f in fills))
    notional = sum((F(f["qty"]) * F(f["price"]) for f in fills), F(0)) if covered else None
    midpoint = (bid + ask) / 2
    direction = 1 if p["side"] == "BUY" else -1
    return {
        "side": p["side"], "proposal_created_utc": utc(p["created_ns"]),
        "approved_utc": utc(auth.get("approved_ns")), "approval_deadline_utc": utc(auth.get("deadline_ns")),
        "proposal_to_approval_ms": latency(auth.get("approved_ns"), p["created_ns"]),
        "send_intent_utc": utc(intent.get("t_intent_ns")),
        "approval_to_send_intent_ms": latency(intent.get("t_intent_ns"), auth.get("approved_ns")),
        "actual_send_utc": None, "approval_to_actual_send_ms": None,
        "decision_bar_utc": utc(p["bar_t_ns"]), "refreshed_decision_bar_utc": None,
        "r21": ("refused" if any("R21" in x or "decision bar unavailable" in x for x in failures)
                else "passed_before_intent" if intent else None),
        "r4": ("refused" if any("R4" in x or "quote stale" in x or "fresh quote unavailable" in x for x in failures)
               else "passed_before_intent" if intent else None),
        "proposal_quote": proposal_quote, "refreshed_quote": refreshed,
        "refreshed_quote_utc": utc(refreshed["t_ns"]) if refreshed else None,
        "proposal_quote_age_ms": latency(p["created_ns"], proposal_quote.get("t_ns")),
        "refreshed_quote_age_at_check_ms": latency(killed.get("checked_ns"), refreshed["t_ns"]) if refreshed else None,
        "refreshed_quote_max_age_s": killed.get("max_quote_age_s"),
        "observed_bid_deterioration_bps": exact(deterioration), "adopted_headroom_bps": headroom,
        "remaining_headroom_bps": exact(F(headroom) - deterioration) if headroom is not None and deterioration is not None else None,
        "minimum_send_bid": threshold, "minimum_bid_for_modeled_exit": killed.get("minimum_bid_for_modeled_exit"),
        "refusal_reasons": failures, "declined": bool(event_body(related, "DECLINED")),
        "request": {k: intent["request"].get(k) for k in ("side", "qty", "limit_price", "type", "time_in_force")} if intent else None,
        "lifecycle": [r["type"] for r in rows if r["body"].get("proposal_id") == p["proposal_id"]
                      or (coid is not None and r["body"].get("coid") == coid)],
        "acknowledgment": event_body(order, "ORDER_ACK").get("status"),
        "rejection": {k: reject.get(k) for k in ("http", "code", "message")} if reject else None,
        "terminal": {k: terminal.get(k) for k in ("status", "outcome", "filled_qty")} if terminal else None,
        "fills": fills,
        "costs": {
            "proposal_qty_btc": p["q"], "proposal_limit_usd": p["L"],
            "modeled_fee_usd_at_limit_25bp": exact(q * limit * F(".0025")),
            "modeled_half_spread_usd_at_proposal": exact(q * (ask - bid) / 2),
            "observed_filled_notional_usd": exact(notional),
            "observed_vwap_usd": exact(notional / observed_qty) if covered and observed_qty else None,
            "observed_signed_price_cost_vs_proposal_mid_usd_excluding_fees":
                exact(direction * (notional - observed_qty * midpoint)) if covered else None,
            "recorded_fee_usd": exact(sum((F(f["fee_usd"]) for f in fills), F(0)))
                if covered and fills and all(f["fee_usd"] is not None for f in fills) else None,
            "recorded_fee_btc": exact(sum((F(f["fee_btc"]) for f in fills), F(0)))
                if covered and fills and all(f["fee_btc"] is not None for f in fills) else None,
        },
    }


def classifications(result, rows, legs):
    c = result["closure"]
    entry, exit_ = result.get("filled_buy_btc"), result.get("filled_exit_btc")
    intents = {r["body"]["coid"] for r in rows if r["type"] == "SEND_INTENT"}
    dispositions = {r["body"]["coid"] for r in rows if r["type"] in ("ORDER_ACK", "REJECTED", "NOT_SENT", "TERMINAL")}
    if c.get("ambiguous") or intents - dispositions:
        return ["AMBIGUOUS — unresolved state"]
    if entry is not None and F(entry) > 0:
        partial = any(p["terminal"] and 0 < F(p["terminal"]["filled_qty"]) < F(p["costs"]["proposal_qty_btc"])
                      for p in legs)
        if partial and c.get("exposure_state") != "FLAT":
            return ["PARTIAL_FILL — residual incident"]
        if (result["milestone"] == "ROUND_TRIP_COMPLETED" and exit_ is not None and F(exit_) > 0
                and c.get("exposure_state") == "FLAT" and c.get("operationally_closed") == "yes"
                and c.get("reconciliation_failures") == []):
            labels = ["ROUND_TRIP — operationally closed"]
            if c.get("accounting_final") == "no":
                labels.append("ROUND_TRIP — accounting finality pending")
            return labels
        return ["ENTRY — unresolved EXIT"]
    terminal_ids = {r["body"]["coid"] for r in rows if r["type"] in ("TERMINAL", "REJECTED", "NOT_SENT")}
    if intents - terminal_ids:
        return ["AMBIGUOUS — unresolved state"]
    if result["milestone"] == "NO_ENTRY":
        if any(p["rejection"] for p in legs):
            return ["NO_ENTRY — venue rejection"]
        if any(p["refusal_reasons"] for p in legs):
            return ["NO_ENTRY — pre-send refusal"]
    return []


def lock_state(parent, name):
    if parent is None or not parent.is_dir():
        return None
    try:
        (parent / name).stat()
    except FileNotFoundError:
        return "absent_at_inspection"
    return "present_at_inspection"


def analyze(run, report=None, binding_dir=None):
    result, rows, hashes = read_run(run)
    fields = adopted_fields(report, result)
    legs = [leg(r["body"], rows, fields) for r in rows if r["type"] == "PROPOSAL"]
    counts = Counter(r["type"] for r in rows)
    c = result["closure"]
    ledger = event_body(rows, "RECONCILE").get("ledger", {})
    closure_keys = ("exposure_state", "operationally_closed", "accounting_final", "accounting_pending",
                    "reconciliation_failures", "unresolved_exposure", "dust_btc", "sellable_btc")
    return {
        "schema_baseline": "feed27281feeb524b082d7e1fba2af626c9a34d3",
        "normative_milestone_from_run_result": result["milestone"],
        "analytical_classifications": classifications(result, rows, legs),
        "policy_digest": result["policy_digest"], "legs": legs,
        "journal_delta_types": [r["type"] for r in rows], "delta_send_intents": counts["SEND_INTENT"],
        "filled_buy_btc_reported": result.get("filled_buy_btc"), "filled_exit_btc_reported": result.get("filled_exit_btc"),
        "closure": {**{k: c.get(k) for k in closure_keys},
                    "ambiguous_count": len(c["ambiguous"]) if isinstance(c.get("ambiguous"), list) else None,
                    **{k: ledger.get(k) for k in ("held_btc", "reserved_usd", "reserved_btc", "halted")}},
        "integrity": {"artifact_sha256": hashes, "journal_chain_verified": True, "report_digest_verified": bool(fields)},
        "locks": {"authority": lock_state(binding_dir, "authority.lock"),
                  "state": lock_state(run.parent / "sl_pt_001i_state_paper", "state.lock")},
        "evidence_completeness": {
            "adopted_inputs": "verified supplied report" if fields else "report not supplied",
            "refreshed_quotes_recorded": sum(p["refreshed_quote"] is not None for p in legs),
            "raw_actual_send_timestamps": "not emitted by pinned schema",
            "raw_refreshed_bar_timestamps": "not emitted by pinned schema",
            "fees": "null unless explicitly recorded for all matched fills",
            "lock_scope": "filesystem observation at inspection, no historical release proof",
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="preserved mode_a_run_* artifact folder")
    parser.add_argument("--report", type=Path, help="original receipt-backed private preflight report")
    parser.add_argument("--binding-dir", type=Path, help="optional authority-lock directory; contents stay unread")
    args = parser.parse_args()
    try:
        print(json.dumps(analyze(args.run, args.report, args.binding_dir), indent=2, ensure_ascii=True))
    except (OSError, ValueError, KeyError, TypeError, ArithmeticError):
        raise SystemExit("STOP: missing, mismatched, or unsupported offline evidence; preserve source artifacts") from None


if __name__ == "__main__":
    main()
