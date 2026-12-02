"""Independent wire, first-round reconciliation and fill evidence assertions.

Default mode requires the corrected outcomes. Predecessor mode verifies
specific observations on 5b36b84 and requires the unaffected controls to pass.
Only synthetic venue responses and socket writes are used.
"""
import argparse
from fractions import Fraction
import http.client
import os
from pathlib import Path
import socket
import sys
import tempfile
from unittest.mock import patch


def forbidden_network(*args, **kwargs):
    raise AssertionError("network disabled for EAR-0025")


def require(ok, detail):
    if not ok:
        raise AssertionError(detail)


def wire_outcome(delay):
    from sl_pt_001i.lifecycle import NS, GovernanceRefusal, propose_entry
    from test_i4_execution import fake_engine

    engine, venue, _, transport, clock, market = fake_engine()
    proposal = propose_entry("OPERATIONAL_TEST", market.quote(), market.bar_t(),
                             clock(), engine.ledger.cash_available, engine.policy)
    engine.record_proposal(proposal)
    approval = engine.approve(proposal, proposal.approval_token)
    clock.t = approval.deadline_ns - NS
    writes = []
    events = []

    class FakeSocket:
        def sendall(self, data):
            writes.append((clock(), bytes(data)))
            raise ConnectionResetError("synthetic reset after attempted write")

        def close(self):
            pass

    class DelayedWrite(http.client.HTTPSConnection):
        def connect(self):
            events.append("TLS complete")
            self.sock = FakeSocket()

        def _send_output(self, *args, **kwargs):
            events.append("HTTP serialization")
            clock.sleep(delay)
            return super()._send_output(*args, **kwargs)

    def factory(host, timeout):
        if engine.journal.of_type("SEND_INTENT"):
            return DelayedWrite(host, timeout=timeout)
        return venue.factory(host, timeout)

    transport._factory = factory
    coid = engine.execute(proposal, approval, market.quote)
    require(events == ["TLS complete", "HTTP serialization"], "wire boundary fixture was not reached")
    observed = engine.orders[coid]["state"]
    held = coid in engine.ledger.open_reservations()
    if writes:
        require(len(writes) == 1 and writes[0][1].startswith(b"POST "), "expected one synthetic POST write")
        require((writes[0][0] > approval.deadline_ns) == bool(delay), "wrong fixture write timing")
        require(observed == "AMBIGUOUS" and held and coid in engine.ambiguous,
                "write uncertainty lost its reservation")
    else:
        require(observed == "NOT_SENT" and not held and coid not in engine.ambiguous,
                "zero-byte refusal did not give explicit NOT_SENT and release")
        require(bool(engine.journal.of_type("NOT_SENT")), "zero-byte refusal lacked durable evidence")
    require(engine.auth_state[approval.auth_id] == "CONSUMED", "send attempt did not consume authority")
    try:
        engine.execute(proposal, approval, market.quote)
    except GovernanceRefusal:
        pass
    else:
        raise AssertionError("one authorization was usable twice")
    require(len(engine.journal.of_type("SEND_INTENT")) == 1, "unexpected repeated intent")
    return bool(writes)


def history_outcome(variant):
    from sl_pt_001i import operational
    from test_i4_execution import fake_engine

    engine, venue, broker, _, _, market = fake_engine()
    original = venue.handle
    listings = []

    def history(method, target, body):
        if method == "GET" and target.startswith("/v2/orders?status=all") and len(venue.orders) == 2:
            buy, sell = (venue._view(order) for order in venue.orders)
            rows = {
                "complete": [buy, sell],
                "missing": [buy],
                "wrong_venue_id": [buy, dict(sell, id="different-synthetic-venue-id")],
                "conflicting_anchor": [buy, sell, dict(sell, id="conflicting-synthetic-venue-id")],
            }[variant]
            listings.append(rows)
            return 200, rows
        return original(method, target, body)

    venue.handle = history
    result = operational.run_mode_a(engine, market, lambda proposal: proposal.approval_token)
    require([req["method"] for req in venue.requests].count("POST") == 2, "both approved legs must run")
    require(len(engine.continuity_anchors()) == 2 and bool(listings), "final engine L3 was not reached")
    require(len(venue.orders) == 2 and all(order["status"] == "filled" for order in venue.orders),
            "synthetic venue did not positively fill both legs")
    closure = result["closure"]
    entirely_closed = (result["milestone"] == "ROUND_TRIP_COMPLETED"
                       and closure["operationally_closed"] == "yes"
                       and not closure["reconciliation_failures"])
    unreconciled = (result["milestone"] != "ROUND_TRIP_COMPLETED"
                    and closure["operationally_closed"] == "no"
                    and closure["entries_permitted"] == "no"
                    and bool(closure["reconciliation_failures"]))
    require(entirely_closed or unreconciled, "inconsistent first-round reconciliation disposition")
    require(broker is engine.broker, "fixture broker was replaced")
    return entirely_closed


def fill_outcome(path, variant):
    from sl_pt_001i import lifecycle
    from sl_pt_001i.journal import Journal
    from sl_pt_001i.ledger import Ledger, LedgerDiscrepancy
    from test_i4_execution import fake_engine, go

    first, venue, broker, _, clock, market = fake_engine(submit_fault="send" if path == "recovery" else None)
    original = venue.handle
    observed_fill_payloads = []

    def response(method, target, body):
        if method == "POST" and variant == "verified_zero":
            old_ask = venue.ask
            venue.ask += Fraction(1)
            try:
                return original(method, target, body)
            finally:
                venue.ask = old_ask
        status, value = original(method, target, body)
        if method == "GET" and target.startswith("/v2/account/activities/FILL?") and venue.orders:
            if variant == "verified_zero":
                require(value == [] and venue.orders[0]["filled_qty"] == "0", "fixture did not yield zero")
            else:
                require(len(value) == 1, "one synthetic full venue fill expected")
                full = value[0]
                half = dict(full, qty=lifecycle.S(Fraction(full["qty"]) / 2))
                changed_price = lifecycle.S(Fraction(full["price"]) + Fraction(1, 100))
                value = {
                    "unique_full": [full],
                    "identical_full": [full, dict(full)],
                    "distinct_halves": [half, dict(half, id=half["id"] + "-second")],
                    "missing_identity": [dict(full, id=None)],
                    "twice_half": [half, dict(half)],
                    "conflicting_halves": [half, dict(half, price=changed_price)],
                    "conflicting_full": [full, dict(full, price=changed_price)],
                }[variant]
            observed_fill_payloads.append(value)
        return status, value

    venue.handle = response
    engine = first
    try:
        coid, _, _ = go(first, market)
        if path == "recovery":
            require(coid in first.ambiguous, "accepted-but-unacknowledged fixture did not reach recovery")
            venue.submit_fault = None
            engine = lifecycle.Engine(Ledger(0), Journal(first.journal.path), broker, first.policy,
                                      clock, market.bar_t, attested_account="PAFAKE")
            engine.resume_authority()
        else:
            for _ in range(first.policy.fill_verify_attempts):
                if first.journal.of_type("TERMINAL"):
                    break
                first.settle(coid)
    except (lifecycle.GovernanceRefusal, LedgerDiscrepancy):
        pass
    require(len(venue.orders) == 1 and len([r for r in venue.requests if r["method"] == "POST"]) == 1,
            "fixture did not place exactly one fake order")
    require(bool(observed_fill_payloads), "fill path did not read the challenged payload")
    terminal = engine.journal.of_type("TERMINAL")
    if terminal:
        expect_qty = Fraction(venue.orders[0]["filled_qty"])
        require(Fraction(terminal[-1]["body"]["filled_qty"]) == expect_qty, "mismatched terminal quantity")
        require(not engine.ledger.open_reservations() and not engine.ambiguous, "terminal status retains unresolved state")
        return True
    require(engine.exposure_state() == "UNRESOLVED", "unverified fill lost unresolved exposure")
    return False


def assertions(predecessor):
    failures = []

    def compare(label, observe, expected, old=None):
        want = old if predecessor and old is not None else expected
        try:
            observed = observe()
            require(observed == want, f"observed {observed}, expected {want}")
        except Exception as exc:
            failures.append(label)
            print(f"FAIL {label}: {type(exc).__name__}: {exc}", flush=True)
            return
        result = "PREDECESSOR_DIFFERENCE" if want != expected else "PASS"
        print(f"{result} {label}: {observed}", flush=True)

    compare("CX-01 authorized first write, uncertain after write", lambda: wire_outcome(0), True)
    compare("CX-01 expired first write after serialization", lambda: wire_outcome(2), False, old=True)
    for variant in ("complete", "missing", "wrong_venue_id", "conflicting_anchor"):
        compare(f"CX-03 final first-round history {variant}", lambda: history_outcome(variant),
                variant == "complete", old=True)
    for path in ("normal", "recovery"):
        for variant in ("unique_full", "identical_full", "distinct_halves", "verified_zero",
                        "missing_identity", "twice_half", "conflicting_halves", "conflicting_full"):
            expected = variant in ("unique_full", "identical_full", "distinct_halves", "verified_zero")
            old = {
                ("normal", "missing_identity"): True,
                ("normal", "conflicting_full"): True,
                ("recovery", "missing_identity"): True,
                ("recovery", "identical_full"): False,
                ("recovery", "twice_half"): True,
                ("recovery", "conflicting_halves"): True,
            }.get((path, variant))
            compare(f"CX-05 {path} {variant}", lambda: fill_outcome(path, variant), expected, old=old)
    print(f"Failed assertions: {len(failures)}", flush=True)
    return int(bool(failures))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("--expect-predecessor", action="store_true")
    args = parser.parse_args()
    for key in ("APCA_API_KEY_ID", "APCA_API_SECRET_KEY"):
        os.environ.pop(key, None)
    harness = args.checkout.resolve() / "harness"
    sys.path[:0] = [str(harness), str(harness / "tests_i")]
    with tempfile.TemporaryDirectory() as tmp, patch.object(tempfile, "tempdir", tmp), \
            patch.object(socket.socket, "connect", forbidden_network), \
            patch.object(socket.socket, "connect_ex", forbidden_network), \
            patch.object(socket, "create_connection", forbidden_network):
        return assertions(args.expect_predecessor)


if __name__ == "__main__":
    sys.exit(main())
