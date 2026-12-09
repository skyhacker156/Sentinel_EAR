"""Offline P2.1 observation, sizing and intent audit. Legacy tools remain unchanged."""
import argparse
from fractions import Fraction as F
import json
from math import ceil, floor
from pathlib import Path

from sl_pt_001.evidence import jcs_bytes, sha256_hex
from .journal import Journal

NS = 1_000_000_000


def require(ok, message):
    if not ok:
        raise ValueError(message)


def audit(journal, raw_assets, *, f3=False, provenance=None):
    journal.verify()
    require(bool(journal.of_type("F3_FIXTURE")) == f3, "wrong evidence kind")
    require(not f3 or isinstance(provenance, dict), "F-3 audit requires the private provenance store")
    records = journal.records
    policies = {}
    obs = {}
    proposals = {}
    auths = {}
    intents = {}
    gates = {}
    feasibility = 0
    attempt_start = 0

    def limits(p, policy):
        dq, dp, f = (F(policy[k]) for k in ("qty_increment", "price_increment", "f_res"))
        cap = F(policy["entry_minimum_upper"])
        b, a = F(p["quote"]["bid"]), F(p["quote"]["ask"])
        h = F(policy["proposal_bid_headroom_bps"]) / 10000
        stress = F(policy["adverse_bid_fraction"])
        require(0 < b < a, "proposal quote invalid")
        buy_limit = ceil(a / dp) * dp
        stressed_limit = floor(b * (1 - h) * (1 - stress) / dp) * dp
        require(stressed_limit > 0, "stressed quote invalid")
        exit_min = max((floor(cap / dq) + int(policy["strict_exit_grid_steps"])) * dq,
                       ceil(F(policy["exit_cost_floor"]) / stressed_limit / dq) * dq)
        q = ceil(max(cap, F(policy["buy_cost_floor"]) / buy_limit, exit_min / (1 - f)) / dq) * dq
        return q, buy_limit, F(ceil(100 * q * buy_limit * (1 + f)), 100)

    def observation(digest, policy_digest, stage, side):
        item = obs.get(digest)
        require(item is not None and item["policy_digest"] == policy_digest
                and item["stage"] == stage and item["side"] == side, "unbound metadata")
        return item

    last_quote = None
    binding_verified = False
    fees = {}
    for row in records:
        t, b = row["type"], row["body"]
        if f3:
            if t in ("P21_METADATA", "P21_METADATA_REFUSED"):
                last_quote = None
            elif t == "F3_SEND_BINDING":
                binding_verified = b["verified"] == "yes"
            elif t == "F3_QUOTE":
                last_quote = b
            elif t == "P21_RESIDUAL":
                require(b.get("quote") == last_quote, "residual quote differs from fixture market evidence")
            elif t == "F3_FEE":
                key = (b["coid"], b["fill_id"])
                require(fees.setdefault(key, b) == b, "conflicting fee evidence")
            elif t == "FILL":
                fee = fees.get((b["coid"], b["fill_id"]))
                require(fee and all(F(fee[k]) == F(b[k]) for k in ("fee_btc", "fee_usd")), "unbound fee evidence")
        if t == "ENGINE_START":
            attempt_start = row["seq"]
        if t == "P21_POLICY":
            p = b["policy"]
            require(sha256_hex(jcs_bytes(p)) == b["policy_digest"], "policy digest mismatch")
            require(all(p.get(k) == v for k, v in {
                "schema": "OFC-102-P2.1", "entry_minimum_upper": "0.00005",
                "metadata_age_s": "15", "metadata_timeout_s": "4", "exit_excursion": "yes",
                "strict_exit_grid_steps": "1", "lower_predicate": "positive",
                "entry_inventory": "reconciled_exact_zero", "proposal_bid_headroom_bps": "20",
                "adverse_bid_fraction": "0.01", "f_res": "0.0025",
                "buy_cost_floor": "10.03", "exit_cost_floor": "10.03",
            }.items()), "FD-102 parameters differ")
            policies[b["policy_digest"]] = (p, b["fixture_binding"])
        elif t in ("P21_METADATA", "P21_METADATA_REFUSED") and "observation" in b:
            item = b["observation"]
            raw = raw_assets[item["raw_sha256"]]
            require(("f3_fixture" in item) == f3, "wrong observation kind")
            require(f3 or not ({"fresh_utc_ns", "fresh_mono_ns"} & b.keys()), "unexpected freshness anchor")
            if f3:
                from .f3_fixture import verify_observation
                verify_observation(b, raw, row["seq"], auths, provenance)
            require(item["raw_sha256"] == sha256_hex(raw), "raw metadata hash mismatch")
            require(b["observation_digest"] == sha256_hex(jcs_bytes(item)), "metadata digest mismatch")
            data = json.loads(raw)
            policy, binding = policies[b["policy_digest"]]
            require(item["fixture_binding"] == binding and item["source"] == "STUB_BROKER"
                    and item["schema"] == "OFC-102-P2.1/asset"
                    and item["journal_seq"] == str(row["seq"]), "metadata provenance mismatch")
            expected_fields = {"symbol": "BTC/USD", "class": "crypto", "status": "active",
                               "tradable": "yes", "fractionable": "yes"}
            for k, v in expected_fields.items():
                require(data[k] is True if v == "yes" else data[k] == v, "metadata flags mismatch")
                require(item["fields"][k] == v, "normalized metadata flags mismatch")
            for k in ("min_order_size", "min_trade_increment", "price_increment"):
                require(F(data[k]) == F(item["fields"][k]) > 0, "metadata fields mismatch")
            require(F(data["min_trade_increment"]) == F(policy["qty_increment"])
                    and F(data["price_increment"]) == F(policy["price_increment"]), "exact increment mismatch")
            start, end, limit, utc, approval = (int(b[k]) for k in (
                "start_mono_ns", "received_mono_ns", "deadline_mono_ns", "start_utc_ns", "approval_deadline_ns"))
            receipt = int(item["received_utc_ns"])
            budget = int(policy["metadata_timeout_s"]) * NS
            require(int(b["configured_timeout_ns"]) == budget, "configured metadata budget mismatch")
            require(limit == start + min(budget, approval - utc if approval else budget)
                    and start <= end < limit and utc <= receipt == int(b["received_utc_ns"])
                    and (not approval or receipt <= approval), "metadata budget mismatch")
            if approval:
                require(int(b["approval_stop_mono_ns"]) == start + approval - utc,
                        "monotonic authorization budget mismatch")
            m = F(item["fields"]["min_order_size"])
            if t == "P21_METADATA":
                require(b["side"] == "EXIT" or m <= F(policy["entry_minimum_upper"]), "BUY envelope breached")
                obs[b["observation_digest"]] = b
        elif t in ("PROPOSAL", "P21_FEASIBILITY") and b.get("policy_digest") in policies:
            policy, _ = policies[b["policy_digest"]]
            item = observation(b["observation_digest"], b["policy_digest"],
                               "proposal" if t == "PROPOSAL" else b["stage"], b["side"])
            require(0 <= int(b["created_ns"]) - int(item.get("fresh_utc_ns", item["received_utc_ns"]))
                    <= int(policy["metadata_age_s"]) * NS, "stale proposal metadata")
            q, price, reserve = (F(b[k]) for k in ("q", "L", "R"))
            if b["side"] == "BUY":
                require((q, price, reserve) == limits(b, policy), "BUY sizing does not reconstruct")
                require(reserve <= F(policy["max_buy_reservation"])
                        and q * price <= F(policy["max_btc_notional"]), "BUY risk cap exceeded")
            else:
                require(q >= F(item["observation"]["fields"]["min_order_size"])
                        and q * price >= F(policy["exit_cost_floor"]) and reserve == 0, "EXIT terms not eligible")
                require(q % F(policy["qty_increment"]) == 0
                        and price == floor(F(b["quote"]["bid"]) / F(policy["price_increment"]))
                        * F(policy["price_increment"]), "EXIT grid mismatch")
            if t == "P21_FEASIBILITY":
                eq = F(b["account_equity"])
                require(all(F(policy[key]) == value for key, value in {
                    "max_buy_reservation": min(F(150), eq / 20), "max_btc_notional": min(F(300), eq / 10),
                    "equity_buy_gate": max(F(2700), eq * F(".9")), "daily_loss_stop": min(F(15), eq * F(".03")),
                }.items()) and reserve <= F(b["account_cash"]) and eq >= F(policy["equity_buy_gate"]),
                    "equity-derived limits or available cash mismatch")
                feasibility += 1
            else:
                require(sha256_hex(jcs_bytes({k: v for k, v in b.items() if k != "proposal_id"}))
                        == b["proposal_id"], "proposal hash mismatch")
                proposals[b["proposal_id"]] = (b, row["seq"])
        elif t == "AUTHORIZATION" and b["policy_digest"] in policies:
            require(b["proposal_id"] in proposals and proposals[b["proposal_id"]][1] >= attempt_start,
                    "authorization missing current proposal")
            auths[b["auth_id"]] = b
        elif t == "SEND_INTENT" and ("send_observation_digest" in b or b["auth_id"] in auths):
            a = auths[b["auth_id"]]
            p, _ = proposals[b["proposal_id"]]
            policy, _ = policies[p["policy_digest"]]
            require(a["proposal_id"] == b["proposal_id"] and a["policy_digest"] == p["policy_digest"]
                    and b["proposal_observation_digest"] == p["observation_digest"], "immutable approval mismatch")
            require(b["coid"] not in intents and all(x["auth_id"] != b["auth_id"] for x in intents.values()),
                    "reused intent")
            expected = {"symbol": "BTC/USD", "qty": p["q"], "side": "buy" if p["side"] == "BUY" else "sell",
                        "type": "limit", "time_in_force": "ioc", "limit_price": p["L"],
                        "client_order_id": "SL1I-" + b["auth_id"][:32]}
            require(b["coid"] == expected["client_order_id"] and b["request"] == expected
                    and b["request_sha256"] == sha256_hex(jcs_bytes(expected)), "request terms changed")
            item = observation(b["send_observation_digest"], p["policy_digest"], "send", p["side"])
            check, intent, receipt, expiry = (int(v) for v in
                (b["checked_utc_ns"], b["t_intent_ns"], item["received_utc_ns"], a["deadline_ns"]))
            require(item["proposal_id"] == p["proposal_id"] and int(item["approval_deadline_ns"]) == expiry
                    and int(a["approved_ns"]) <= int(item["start_utc_ns"]) <= receipt <= check <= intent
                    and check <= expiry and check - int(item.get("fresh_utc_ns", receipt)) <= int(policy["metadata_age_s"]) * NS,
                    "approval or observation ordering mismatch")
            require(b["checked_bar_ns"] == p["bar_t_ns"], "R21 evidence mismatch")
            quote_t = int(b["refreshed_quote"]["t_ns"])
            require(0 <= check - quote_t <= int(policy["freshness_s"]) * NS, "R4 evidence mismatch")
            m = F(item["observation"]["fields"]["min_order_size"])
            require(F(p["q"]) >= m and b["metadata_excursion"] == (
                "yes" if m > F(policy["entry_minimum_upper"]) else "no"), "send minimum or excursion mismatch")
            intents[b["coid"]] = b
        elif t == "METADATA_TRANSPORT_GATE":
            intent = intents[b["coid"]]
            require(b["coid"] not in gates and b["send_observation_digest"] == intent["send_observation_digest"]
                    and b["request_sha256"] == intent["request_sha256"]
                    and b["quote_utc_ns"] == intent["refreshed_quote"]["t_ns"], "transport binding mismatch")
            auth = auths[intent["auth_id"]]
            policy, _ = policies[auth["policy_digest"]]
            o = obs[intent["send_observation_digest"]]
            fresh = (0 <= int(b["gate_mono_ns"]) - int(o.get("fresh_mono_ns", o["received_mono_ns"])) <= int(policy["metadata_age_s"]) * NS
                     and 0 <= int(b["gate_utc_ns"]) - int(o.get("fresh_utc_ns", o["received_utc_ns"])) <= int(policy["metadata_age_s"]) * NS)
            wire = int(b["gate_utc_ns"])
            valid = ((not f3 or binding_verified) and fresh and int(b["gate_mono_ns"]) <= int(o["approval_stop_mono_ns"])
                     and wire <= int(auth["deadline_ns"])
                     and 0 <= wire - int(intent["t_intent_ns"]) <= int(policy["delta_send_s"]) * NS
                     and 0 <= wire - int(b["quote_utc_ns"]) <= int(policy["freshness_s"]) * NS)
            require(valid == (not b["failures"]), "wire gate disposition mismatch")
            gates[b["coid"]] = valid
        elif t == "P21_RESIDUAL" and "grid_observation_digest" in b:
            policy, _ = policies[b["policy_digest"]]
            item = obs[b["grid_observation_digest"]]
            rid = b["reconcile_seq"]
            require(attempt_start <= rid < row["seq"], "residual reconciliation sequence mismatch")
            rec = records[rid]
            dq = F(policy["qty_increment"])
            require(rec["type"] == "RECONCILE" and rec["body"]["ok"] == "yes"
                    and b["state"] == "BELOW_QUANTITY_FLOOR"
                    and 0 < F(b["held_btc"]) == F(rec["body"]["ledger"]["held_btc"]) < dq
                    and F(b["quantity_increment"]) == dq
                    and item["policy_digest"] == b["policy_digest"]
                    and F(item["observation"]["fields"]["min_trade_increment"]) == dq
                    and not any(r["type"] in ("SEND_INTENT", "FILL", "TERMINAL", "AMBIGUOUS",
                                              "RECONCILE", "STATE_DRIFT_SINCE_LAST_RECONCILE")
                                for r in records[rid + 1:row["seq"]]), "sub-grid residual proof mismatch")

    unresolved = []
    for coid in intents:
        outcomes = {r["type"] for r in records if r["body"].get("coid") == coid}
        wire = outcomes & {"ORDER_ACK", "FILL", "TERMINAL", "REJECTED", "AMBIGUOUS"}
        require(not wire or (gates.get(coid) is not False and "NOT_SENT" not in outcomes),
                "wire outcome contradicts refusal")
        if coid not in gates and "NOT_SENT" not in outcomes:
            unresolved.append(coid)
    require(bool(policies), "not a P2.1 journal")
    return {"feasibility_records": feasibility, "session_intents": len(intents),
            "unresolved_gate_observations": len(unresolved)}


def load_raw_assets(journal, directory):
    digests = {r["body"]["raw_sha256"] for r in journal.records if "observation" in r["body"]}
    require(all(len(h) == 64 and all(c in "0123456789abcdef" for c in h) for h in digests), "invalid digest")
    return {h: (directory / f"{h}.json").read_bytes() for h in digests}


def load_provenance(journal, directory):
    """OFC-115 N-1: private F-3 provenance records, one canonical file per journaled provenance digest."""
    digests = {r["body"]["observation"]["f3_fixture"]["public"]["provenance_sha256"] for r in journal.records
               if "f3_fixture" in r["body"].get("observation", {})}
    require(all(len(h) == 64 and all(c in "0123456789abcdef" for c in h) for h in digests), "invalid digest")
    require(directory is not None and Path(directory).is_dir() and digests, "private provenance store missing")
    directory = Path(directory)
    require({p.name for p in directory.iterdir()} == {h + ".json" for h in digests}, "private provenance set differs")
    out = {}
    for h in digests:
        data = (directory / f"{h}.json").read_bytes()
        record = json.loads(data)
        require(data == jcs_bytes(record) and sha256_hex(data) == h, "private fixture provenance differs")
        out[h] = record
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("journal", type=Path)
    parser.add_argument("raw_directory", type=Path, help="private fixture files named <sha256>.json")
    parser.add_argument("--f3-fixture", action="store_true")
    parser.add_argument("--provenance-directory", type=Path, help="F-3 only: private provenance records")
    args = parser.parse_args()
    journal = Journal(str(args.journal))
    provenance = load_provenance(journal, args.provenance_directory) if args.f3_fixture else None
    result = audit(journal, load_raw_assets(journal, args.raw_directory), f3=args.f3_fixture, provenance=provenance)
    print(json.dumps(result, sort_keys=True))
    return 2 if result["unresolved_gate_observations"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
