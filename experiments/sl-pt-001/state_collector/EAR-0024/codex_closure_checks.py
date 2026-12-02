"""Synthetic EAR-0024 acceptance checks against a separately pinned checkout.

Default mode treats failed invariants as test failures. --expect-baseline
checks the known baseline failure signatures while requiring every negative
control to pass. The runtime guards network connections and the fixtures use
only synthetic accounts and an in-memory broker.
"""
import argparse
import contextlib
import dataclasses
from fractions import Fraction
import io
import json
import os
from pathlib import Path
import socket
import sys
import tempfile

BASELINE = {
    "CX01_send_after_connect": "expired synthetic POST reached transport",
    "CX02_genesis_binding": "unbound report started a different synthetic account",
    "CX02_recovered_anchor": "same-invocation positive recovery lost continuity anchor",
    "CX02_competing_roots": "two independent state roots obtained authority",
    "CX03_unavailable_history": "unavailable order history allowed completed closure",
    "CX03_truncated_history": "truncated order history allowed completed milestone",
    "CX04_decline": "declined proposal acquired an authorization",
    "CX04_restart": "unused authorization retained authority across restart",
    "CX05_terminal_fill_evidence": "missing fill evidence released terminal zero",
    "CX05_minimum_exitable": "grossed-up minimum left no grid-valid exit",
}


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def no_network(*args, **kwargs):
    raise AssertionError("network disabled for independent verification")


def cases(harness):
    sys.path[:0] = [str(harness), str(harness / "tests_i")]
    from helpers import make
    from test_i4_execution import ASSET, fake_engine, go
    from sl_pt_001i import mode_a, operational
    from sl_pt_001i.broker import BrokerReadError, EndpointRefused, TransportNotSent
    from sl_pt_001i.journal import Journal
    from sl_pt_001i.ledger import Ledger, LedgerDiscrepancy
    from sl_pt_001i.lifecycle import (
        Engine, GovernanceRefusal, NS, Policy, freeze_policy_from_account,
        propose_entry, smallest_exitable_q,
    )
    from sl_pt_001i.order_transport import PaperOrderTransport

    def proposal(engine, market):
        result = propose_entry("OPERATIONAL_TEST", market.quote(), market.bar_t(),
                               engine.clock(), engine.ledger.cash_available, engine.policy)
        engine.record_proposal(result)
        return result

    def restore(engine, broker, market):
        return Engine(Ledger(Fraction(0)), Journal(engine.journal.path), broker,
                      engine.policy, engine.clock, market.bar_t)

    def CX01_send_after_connect():
        engine, venue, _, transport, clock, market = fake_engine()
        p = proposal(engine, market)
        a = engine.approve(p, p.approval_token)
        clock.t = a.deadline_ns - NS
        armed = False
        posts = []

        def connection(host, timeout):
            conn = venue.factory(host, timeout)
            connect, request = conn.connect, conn.request

            def slow_connect():
                if armed and not posts:
                    clock.sleep(3)
                return connect()

            def capture(method, *args, **kwargs):
                if method == "POST":
                    posts.append(clock())
                return request(method, *args, **kwargs)

            conn.connect, conn.request = slow_connect, capture
            return conn

        def quote():
            nonlocal armed
            armed = True
            return market.quote()

        transport._factory = connection
        coid = engine.execute(p, a, quote)
        check(not posts, BASELINE["CX01_send_after_connect"])
        check(engine.orders[coid]["state"] == "NOT_SENT", "missing explicit NOT_SENT")
        check(not engine.ledger.open_reservations(), "NOT_SENT retained a reservation")
        try:
            engine.execute(p, a, market.quote)
        except GovernanceRefusal:
            pass
        else:
            raise AssertionError("NOT_SENT path reused authorization")

    def CX02_genesis_binding():
        _, _, broker, _, _, market = fake_engine(account_id="synthetic-B")
        with tempfile.TemporaryDirectory() as tmp:
            policy = freeze_policy_from_account("500", "500", ASSET)
            report = Path(tmp) / "report.json"
            report.write_text(json.dumps({
                "verdict": "PREFLIGHT_PASS", "source": "LIVE_READ_ONLY_PAPER",
                "data": {"account": {"cash": "500", "equity": "500"}, "asset": ASSET},
                "proposed_policy": {"digest": policy.digest()},
            }), encoding="utf-8")
            try:
                policy, _ = mode_a.load_policy(report, policy.digest())
                result = mode_a.build_engine(policy, broker, market, tmp)
            except (GovernanceRefusal, SystemExit):
                return
            check(result.authority != "ACTIVE", BASELINE["CX02_genesis_binding"])

    def CX02_recovered_anchor():
        first, broker, _, market, _ = make(default="timeout_accepted")
        coid, *_ = go(first, market)
        check(first.resolve_ambiguous(coid) == "FOUND", "fixture not positively recovered")
        check(first.journal.of_type("TERMINAL"), "fixture did not settle")
        _, other, *_ = make()
        candidate = restore(first, other, market)
        try:
            candidate.resume_authority()
        except GovernanceRefusal:
            return
        check(candidate.authority != "ACTIVE", BASELINE["CX02_recovered_anchor"])

    def CX02_competing_roots():
        first, broker, _, market, _ = make()
        locks = []
        with tempfile.TemporaryDirectory() as tmp:
            try:
                for root in ("one", "two"):
                    try:
                        opened = mode_a.build_engine(first.policy, broker, market,
                                                     str(Path(tmp) / root), lock=True)
                    except (GovernanceRefusal, SystemExit):
                        return
                    locks.append(opened.lock_path)
                    if opened.authority != "ACTIVE":
                        return
                raise AssertionError(BASELINE["CX02_competing_roots"])
            finally:
                for lock in locks:
                    mode_a.release_lock(lock)

    def CX03_unavailable_history():
        engine, _, *_, market = fake_engine()
        engine.broker.list_all_orders = lambda: {"_http": None, "error": "synthetic unavailable L3"}
        outcome = operational.run_mode_a(engine, market, lambda p: p.approval_token)
        bad = (outcome["milestone"] == "ROUND_TRIP_COMPLETED"
               or outcome["closure"]["operationally_closed"] == "yes")
        check(not bad, BASELINE["CX03_unavailable_history"])

    def CX03_truncated_history():
        engine, _, *_, market = fake_engine()
        limit = engine.broker.LISTING_LIMIT
        engine.broker.list_all_orders = lambda: [
            {"client_order_id": f"HIST-{i}", "id": f"old-{i}"} for i in range(limit)
        ]
        outcome = operational.run_mode_a(engine, market, lambda p: p.approval_token)
        check(outcome["milestone"] != "ROUND_TRIP_COMPLETED", BASELINE["CX03_truncated_history"])
        check(outcome["closure"]["operationally_closed"] != "yes", "truncation marked closed")

    def CX04_decline():
        engine, _, _, market, _ = make()
        p = proposal(engine, market)
        engine.decline(p)
        try:
            engine.approve(p, p.approval_token)
        except GovernanceRefusal:
            return
        raise AssertionError(BASELINE["CX04_decline"])

    def CX04_restart():
        engine, broker, _, market, _ = make()
        p = proposal(engine, market)
        a = engine.approve(p, p.approval_token)
        after = restore(engine, broker, market)
        check(after.auth_state.get(a.auth_id) != "ACTIVE", BASELINE["CX04_restart"])

    def CX05_terminal_fill_evidence():
        engine, broker, _, market, _ = make(default="zero")

        def unavailable():
            raise BrokerReadError("synthetic fill feed unavailable")

        broker.get_fills = unavailable
        try:
            coid, *_ = go(engine, market)
            for _ in range(engine.policy.fill_verify_attempts):
                engine.settle(coid)
        except (GovernanceRefusal, LedgerDiscrepancy):
            pass
        check(bool(engine.ledger.open_reservations()) or bool(engine.ledger.halted)
              or engine.exposure_state() == "UNRESOLVED", BASELINE["CX05_terminal_fill_evidence"])

    def CX05_minimum_exitable():
        policy = dataclasses.replace(Policy(), min_order_size=Fraction("0.0015"),
                                     qty_increment=Fraction("0.001"))
        gross = smallest_exitable_q(policy)
        net = gross * (1 - policy.f_res)
        sellable = Ledger(Fraction(0), net).sellable_qty(policy.min_order_size, policy.qty_increment)
        check(sellable >= policy.min_order_size, BASELINE["CX05_minimum_exitable"])

    def NC01_declined_entry():
        engine, venue, *_, market = fake_engine()
        result = operational.run_mode_a(engine, market, lambda p: "DECLINE")
        check(result["milestone"] == "NO_ENTRY", result)
        check(not [r for r in venue.requests if r["method"] == "POST"], "decline sent a POST")
        check(not engine.journal.of_type("SEND_INTENT"), "decline wrote SEND_INTENT")
        check(len(engine.journal.of_type("DECLINED")) == 1, "missing recorded refusal")

    def NC02_hold_is_not_exit_approval():
        engine, venue, *_, market = fake_engine()
        result = operational.run_mode_a(engine, market,
            lambda p: p.approval_token if p.side == "BUY" else "DECLINE", max_exit_attempts=1)
        posts = [json.loads(r["body"])["side"] for r in venue.requests if r["method"] == "POST"]
        check(posts == ["buy"], "unapproved synthetic exit POST")
        check(result["closure"]["exposure_state"] == "SELLABLE", "remaining exposure misclassified")
        check(len(engine.journal.of_type("DECLINED")) == 1, "missing exit decline evidence")

    def NC03_positive_operational_control():
        engine, venue, *_, market = fake_engine()
        result = operational.run_mode_a(engine, market, lambda p: p.approval_token)
        posts = [json.loads(r["body"])["side"] for r in venue.requests if r["method"] == "POST"]
        check(posts == ["buy", "sell"], "positive control did not submit each approved side exactly once")
        check(result["milestone"] == "ROUND_TRIP_COMPLETED" and
              result["closure"]["operationally_closed"] == "yes", result)
        check(len(engine.journal.of_type("SEND_INTENT")) == 2, "missing intent evidence")

    def NC04_wrong_and_expired_tokens():
        engine, venue, _, _, clock, market = fake_engine()
        p = proposal(engine, market)
        for token, delay in (("WRONG TOKEN", 0), (p.approval_token, 91)):
            clock.sleep(delay)
            try:
                engine.approve(p, token)
            except GovernanceRefusal:
                pass
            else:
                raise AssertionError("wrong or expired input acquired an authorization")
        check(len(engine.journal.of_type("APPROVAL_REFUSED")) == 2,
              "approval refusal evidence was incomplete")
        check(not engine.journal.of_type("SEND_INTENT"), "refusal wrote SEND_INTENT")
        check(not any(r["method"] == "POST" for r in venue.requests), "refusal sent a POST")

    def NC05_paper_only_and_d15():
        transport = PaperOrderTransport(connection_factory=no_network)
        for method, url in (("POST", "https://api.alpaca.markets/v2/orders"),
                            ("DELETE", "https://paper-api.alpaca.markets/v2/orders")):
            try:
                transport(method, url, {}, b"{}")
            except EndpointRefused:
                pass
            else:
                raise AssertionError("endpoint/method guard accepted prohibited request")
        broker = mode_a.readonly_broker(type("NoIO", (), {"get": no_network})())
        try:
            broker.submit_order({})
        except TransportNotSent:
            pass
        else:
            raise AssertionError("D15 adapter did not refuse before I/O")
        from test_i4_execution import SmokeAndGates
        test = SmokeAndGates("test_smoke_declines_and_never_builds_order_client")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            outcome = test.run()
        check(outcome.wasSuccessful(), str(outcome.failures + outcome.errors))

    return {name: value for name, value in locals().items() if name.startswith(("CX", "NC"))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("--expect-baseline", action="store_true")
    parser.add_argument("--controls-only", action="store_true")
    args = parser.parse_args()
    for name in ("APCA_API_KEY_ID", "APCA_API_SECRET_KEY"):
        os.environ.pop(name, None)
    socket.create_connection = socket.socket.connect = socket.socket.connect_ex = no_network
    failed = False
    with tempfile.TemporaryDirectory(prefix="ear-0024-fixtures-") as scratch:
        tempfile.tempdir = scratch
        for name, case in cases(args.checkout.resolve() / "harness").items():
            if args.controls_only and not name.startswith("NC"):
                continue
            expected = BASELINE.get(name) if args.expect_baseline else None
            try:
                case()
            except AssertionError as exc:
                if expected is not None and str(exc) == expected:
                    print(f"BASELINE DEFECT REPRODUCED {name}: {exc}")
                else:
                    failed = True
                    print(f"FAIL {name}: {exc}")
            except Exception as exc:
                failed = True
                print(f"ERROR {name}: {type(exc).__name__}: {exc}")
            else:
                if expected is not None:
                    failed = True
                    print(f"UNEXPECTED BASELINE PASS {name}")
                else:
                    print(f"PASS {name}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
