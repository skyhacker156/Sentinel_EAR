"""Verify persisted P2.1 synthetic closure and exact net inventory offline."""
import argparse
from fractions import Fraction as F
import json
from math import floor
from pathlib import Path

from sl_pt_001.evidence import jcs_bytes, sha256_hex
from .journal import Journal
from .p21_evidence import audit, load_raw_assets, require

KIND = "P21_SYNTHETIC_CLOSURE_V1"


F3_KIND = "P21_F3_FIXTURE_CLOSURE_V1"


def write_fixture_bundle(engine, result, folder, *, f3=False):
    """Persist fixture-only evidence in a new private directory."""
    from .f3_fixture import F3FixtureEngine
    from .p21 import OfflineEnvelopeEngine
    require(type(engine) is (F3FixtureEngine if f3 else OfflineEnvelopeEngine) and engine._p21_offline(), "synthetic fixture required")
    folder.mkdir()
    assets = folder / "raw_assets"
    assets.mkdir()
    for digest, raw in engine.raw_assets.items():
        require(sha256_hex(raw) == digest, "asset digest mismatch")
        (assets / f"{digest}.json").write_bytes(raw)
    if f3:
        receipts = folder / "provenance"
        receipts.mkdir()
        for row in engine.journal.records:
            receipt = row["body"].get("observation", {}).get("f3_fixture")
            if receipt:
                digest = receipt["public"]["provenance_sha256"]
                (receipts / (digest + ".json")).write_bytes(jcs_bytes(receipt["record"]))
    (folder / "journal.jsonl").write_bytes(Path(engine.journal.path).read_bytes())
    summary = {k: result[k] for k in ("milestone", "filled_buy_btc", "filled_exit_btc", "closure")}
    (folder / "result.json").write_bytes(jcs_bytes(dict(summary, kind=F3_KIND if f3 else KIND)) + b"\n")
    files = sorted(p for p in folder.rglob("*") if p.is_file())
    (folder / "SHA256SUMS.txt").write_text("".join(f"{sha256_hex(p.read_bytes())}  {p.relative_to(folder).as_posix()}\n"
                                                     for p in files), encoding="ascii")


def _derive_residual(rows, policy, btc):
    """Reconstruct residual classification from evidence already checked by audit."""
    if not btc:
        return "EXACT_ZERO", "FLAT"
    residual = rows[-1]["body"]
    policy_digest = sha256_hex(jcs_bytes(policy))
    require(residual["policy_digest"] == policy_digest, "residual policy mismatch")
    dq = F(policy["qty_increment"])
    last_observation = next((r for r in reversed(rows)
                             if r["type"] in ("P21_METADATA", "P21_METADATA_REFUSED")), None)
    observation = (last_observation["body"] if last_observation and
                   last_observation["type"] == "P21_METADATA" else None)
    digest = observation["observation_digest"] if observation else "UNAVAILABLE"
    require(residual["observation_digest"] == digest, "residual observation is not current")
    if observation:
        require(observation["policy_digest"] == policy_digest, "residual observation policy mismatch")
    if btc < dq:
        require(observation and residual.get("grid_observation_digest") == digest
                and residual.get("reconcile_seq") == rows[-3]["seq"]
                and F(residual.get("quantity_increment", "0")) == dq, "mandatory sub-grid proof missing or unbound")
        return "BELOW_QUANTITY_FLOOR", "DUST"
    require("grid_observation_digest" not in residual, "sub-grid proof for a grid-sized residual")
    if not observation or observation["side"] != "EXIT":
        return "METADATA_UNRESOLVED", "UNRESOLVED"
    now, tick = int(residual["checked_utc_ns"]), int(residual["checked_mono_ns"])
    max_meta = int(policy["metadata_age_s"]) * 10**9
    if not (0 <= now - int(observation.get("fresh_utc_ns", observation["received_utc_ns"])) <= max_meta
            and 0 <= tick - int(observation.get("fresh_mono_ns", observation["received_mono_ns"])) <= max_meta):
        return "METADATA_UNRESOLVED", "UNRESOLVED"
    q = floor(btc / dq) * dq
    if q < F(observation["observation"]["fields"]["min_order_size"]):
        return "BELOW_QUANTITY_FLOOR", "DUST"
    quote = residual.get("quote")
    if (not quote or not 0 < F(quote["bid"]) < F(quote["ask"])
            or not 0 <= now - int(quote["t_ns"]) <= int(policy["freshness_s"]) * 10**9):
        return "QUOTE_UNRESOLVED", "UNRESOLVED"
    dp = F(policy["price_increment"])
    if q * floor(F(quote["bid"]) / dp) * dp < F(policy["exit_cost_floor"]):
        return "BELOW_NOTIONAL_FLOOR", "UNRESOLVED"
    return "ELIGIBLE_RESIDUAL", "SELLABLE"


def verify_fixture_bundle(folder, *, f3=False):
    lines = (folder / "SHA256SUMS.txt").read_text(encoding="ascii")
    paths = sorted(p for p in folder.rglob("*") if p.is_file() and p != folder / "SHA256SUMS.txt")
    require(not any(p.is_symlink() for p in paths), "symlink in fixture package")
    require(lines == "".join(f"{sha256_hex(p.read_bytes())}  {p.relative_to(folder).as_posix()}\n"
                             for p in paths), "closure manifest mismatch")
    journal = Journal(str(folder / "journal.jsonl"))
    base = audit(journal, load_raw_assets(journal, folder / "raw_assets"), f3=f3)
    if f3:
        expected = set()
        for row in journal.records:
            receipt = row["body"].get("observation", {}).get("f3_fixture")
            if receipt:
                digest = sha256_hex(jcs_bytes(receipt["record"]))
                expected.add(digest + ".json")
                require((folder / "provenance" / (digest + ".json")).read_bytes() == jcs_bytes(receipt["record"]),
                        "private fixture provenance differs")
        require({p.name for p in (folder / "provenance").iterdir()} == expected, "private provenance set differs")
    raw = (folder / "result.json").read_bytes()
    result = json.loads(raw)
    require(raw == jcs_bytes(result) + b"\n" and result["kind"] == (F3_KIND if f3 else KIND), "wrong closure artifact")
    policies = journal.of_type("P21_POLICY")
    require(len(policies) == 1, "expected one P2.1 fixture invocation")
    rows = journal.records[policies[0]["seq"] + 1:]
    require(not any(r["type"] == "ENGINE_START" for r in rows), "unexpected restart")
    start = [r for r in rows if r["type"] == "P21_BASELINE"]
    require(len(start) == 1 and F(start[0]["body"]["btc"]) == 0
            and start[0]["body"]["policy_digest"] == policies[0]["body"]["policy_digest"], "missing resolved flat fixture baseline")
    cash, btc = (F(start[0]["body"][k]) for k in ("cash", "btc"))
    book, seen = {}, set()
    filled = {"buy": F(0), "sell": F(0)}
    scope = set()
    last_reconcile = None
    for row in rows:
        t, b = row["type"], row["body"]
        if t == "SEND_INTENT":
            c = b["coid"]
            side = b["request"]["side"]
            require(row["seq"] > start[0]["seq"] and c not in book and side in ("buy", "sell")
                    and side not in scope and (side == "buy" or filled["buy"] > 0),
                    "invalid execution sequence")
            book[c] = {"side": side, "q": F(b["request"]["qty"]), "sum": F(0), "closed": False,
                       "known": False, "gate": None, "outcome": None}
            scope.add(side)
        elif t in ("METADATA_TRANSPORT_GATE", "ORDER_ACK", "AMBIGUOUS", "AMBIGUOUS_RESOLVED",
                   "FILL", "TERMINAL", "NOT_SENT", "REJECTED"):
            state = book[b["coid"]]
            if t == "METADATA_TRANSPORT_GATE":
                state["gate"] = not b["failures"]  # exception records can precede the final observation
            else:
                require(not state["closed"], "outcome follows terminal disposition")
                if t == "AMBIGUOUS":
                    state["outcome"] = t
                elif t in ("ORDER_ACK", "AMBIGUOUS_RESOLVED"):
                    require(t != "AMBIGUOUS_RESOLVED" or state["outcome"] == "AMBIGUOUS",
                            "resolved without ambiguity")
                    require(state["gate"] is True, "acceptance evidence lacks passing wire gate")
                    state["known"] = True
                    state["outcome"] = t
                elif t == "FILL":
                    require(state["known"] and b["fill_id"] not in seen, "unattributed or duplicate fill")
                    q, price, fee_u, fee_b = (F(b[k]) for k in ("qty", "price", "fee_usd", "fee_btc"))
                    require(q > 0 and price > 0 and fee_u >= 0 and fee_b >= 0, "invalid fill or fee")
                    seen.add(b["fill_id"])
                    state["sum"] += q
                    require(state["sum"] <= state["q"], "overfill")
                    sign = 1 if state["side"] == "buy" else -1
                    btc += sign * q - fee_b
                    cash -= sign * q * price + fee_u
                    require(cash >= 0 and btc >= 0, "negative reconstructed balance")
                elif t == "TERMINAL":
                    qty = state["sum"]
                    require(state["known"] and b["side"].lower().replace("exit", "sell") == state["side"]
                            and F(b["filled_qty"]) == qty and
                            b["outcome"] == ("FULL" if qty == state["q"] else "PARTIAL" if qty else "ZERO"),
                            "terminal fill does not reconcile")
                    filled[state["side"]] += qty
                    state["closed"] = True
                    state["outcome"] = t
                else:
                    require(not state["known"] and not state["sum"]
                            and (t == "NOT_SENT" or state["gate"] is True), "refusal contradicts submission")
                    state["closed"] = True
                    state["outcome"] = t
        elif t == "RECONCILE":
            last_reconcile = b
    closures = [r["body"] for r in rows if r["type"] == "CLOSURE"]
    residuals = [r["body"] for r in rows if r["type"] == "P21_RESIDUAL"]
    require(len(closures) == len(residuals) == 1 and last_reconcile, "missing or repeated final closure")
    closure, residual = closures[0], residuals[0]
    require(rows[-1]["type"] == "P21_RESIDUAL" and rows[-2]["type"] == "CLOSURE"
            and rows[-3]["type"] == "RECONCILE", "closure records out of order")
    require(result["closure"] == dict(closure, p21_residual_state=residual["state"]),
            "result closure differs from journal")
    require(F(last_reconcile["ledger"]["cash"]) == cash
            and F(last_reconcile["ledger"]["held_btc"]) == F(residual["held_btc"]) == btc,
            "fills, fees and reconciled balances disagree")
    require(F(result["filled_buy_btc"]) == filled["buy"] and F(result["filled_exit_btc"]) == filled["sell"],
            "reported fills differ from terminal evidence")
    unresolved = bool(base["unresolved_gate_observations"] or last_reconcile["ok"] != "yes"
                      or any(not st["closed"] for st in book.values()))
    require(not btc or (closure["entries_permitted"] == "no" and closure["operationally_closed"] == "no"),
            "nonzero residual represented as flat or entry eligible")
    if unresolved:
        require(closure["operationally_closed"] == "no", "unresolved execution represented as closed")
        return dict(base, disposition="UNRESOLVED", exact_inventory_btc=str(btc))

    state, exposure = _derive_residual(rows, policies[0]["body"]["policy"], btc)
    require(residual["state"] == state and closure["exposure_state"] == exposure
            and closure["position_state"] == exposure, "residual taxonomy contradicts reconstructed evidence")
    if exposure == "DUST":
        require(F(closure["dust_btc"]) == btc and closure["unresolved_exposure"] == "yes",
                "subminimum residual omitted from closure")
    if not btc:
        require(closure["operationally_closed"] == "yes", "reconciled zero disagrees with closure")
        disposition = "ROUND_TRIP_COMPLETED" if filled["buy"] and filled["sell"] else "NO_ENTRY"
    elif exposure == "DUST" and filled["sell"]:
        disposition = "ROUND_TRIP_EXECUTED_RESIDUAL_DUST"
    else:
        disposition = "ROUND_TRIP_INCOMPLETE"
    require(result["milestone"] == disposition, "result milestone contradicts evidence")
    return dict(base, disposition=disposition, exact_inventory_btc=str(btc))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--f3-fixture", action="store_true")
    args = parser.parse_args()
    result = verify_fixture_bundle(args.bundle, f3=args.f3_fixture)
    print(json.dumps(result, sort_keys=True))
    return 2 if result["disposition"] == "UNRESOLVED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
