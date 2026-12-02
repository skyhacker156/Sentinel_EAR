"""Independent synthetic regression cases against an EAR-0024 checkout.

Use --expect-reviewed to reproduce the known 5b36b84 counterexamples.
Default mode requires the governance invariants to hold. All I/O is synthetic.
"""
import argparse
from datetime import datetime, timezone
import http.client
import json
import os
from pathlib import Path
import socket
import sys
import tempfile
from unittest.mock import patch


def no_network(*args, **kwargs):
    raise AssertionError("network disabled")


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def cases(harness, tmp):
    sys.path[:0] = [str(harness), str(harness / "tests_i")]
    from preflight_fixture import build
    from test_i4_execution import CRED, fake_engine
    from sl_pt_001i import mode_a, operational, preflight
    from sl_pt_001i.lifecycle import GovernanceRefusal, NS, propose_entry
    from sl_pt_001i.transport import ReadOnlyTransport, fixture_factory

    def send_at_socket_boundary():
        engine, venue, _, transport, clock, market = fake_engine()
        p = propose_entry("OPERATIONAL_TEST", market.quote(), market.bar_t(),
                          engine.clock(), engine.ledger.cash_available, engine.policy)
        engine.record_proposal(p)
        auth = engine.approve(p, p.approval_token)
        clock.t = auth.deadline_ns - NS
        post_bytes = []

        class FakeSocket:
            def sendall(self, payload):
                post_bytes.append((clock(), bytes(payload)))

            def close(self):
                pass

        class DelayedSerialization(http.client.HTTPSConnection):
            def connect(self):
                self.sock = FakeSocket()

            def _send_output(self, *args, **kwargs):
                # CPython request() is active but has yet to call socket.sendall().
                clock.sleep(2)
                return super()._send_output(*args, **kwargs)

            def getresponse(self):
                raise ConnectionResetError("synthetic drop after socket write")

        def factory(host, timeout):
            if engine.journal.of_type("SEND_INTENT"):
                return DelayedSerialization(host, timeout=timeout)
            return venue.factory(host, timeout)

        transport._factory = factory
        coid = engine.execute(p, auth, market.quote)
        if post_bytes:
            require(post_bytes[0][0] > auth.deadline_ns and post_bytes[0][1].startswith(b"POST "),
                    "fixture failed to target expired first write")
            return "expired POST reached synthetic socket"
        require(engine.orders[coid]["state"] == "NOT_SENT", "missing NOT_SENT")
        require(not engine.ledger.open_reservations(), "NOT_SENT held reservation")
        return None

    def equal_balance_cross_account():
        now_ns = (int(datetime.now(timezone.utc).timestamp()) // 60 * 60 + 20) * NS
        fixture = build(now=now_ns)
        transport = ReadOnlyTransport(CRED, connection_factory=fixture_factory(fixture["fixtures"], []))
        report = preflight.run_check(transport, now_ns, fixture["probe_coid"], attested="PAFAKE000")
        require(report["verdict"] == "PREFLIGHT_PASS", "account A preflight fixture failed")
        report.update(source="LIVE_READ_ONLY_PAPER")  # Same shape as CLI output, no live input.
        report_path = tmp / "d11-A.json"
        report_path.write_text(json.dumps(report), encoding="utf-8")
        policy, doc = mode_a.load_policy(report_path, report["proposed_policy"]["digest"])
        _, venue, broker, _, _, market = fake_engine(account_id="different-synthetic-id")
        require(broker.get_account()["account_number"] != "PAFAKE000",
                "accounts must have distinct numbers")
        genesis = (doc["data"]["account"]["cash"], doc["data"]["positions"]["btc_qty"])
        try:
            eng = mode_a.build_engine(policy, broker, market, tmp / "account-B", lock=True,
                                      registry=str(tmp / "account-registry.json"),
                                      attested_account="PAFAKE", genesis=genesis)
        except (GovernanceRefusal, SystemExit):
            return None
        try:
            require(eng.authority == "ACTIVE", "unexpected state classification")
            require(not any(r["method"] == "POST" for r in venue.requests), "setup sent a POST")
            return "account A report granted GENESIS to account B with equal balances"
        finally:
            mode_a.release_lock(eng.lock_path)

    def competing_roots_registration():
        engine, _, broker, _, _, market = fake_engine()
        registry = str(tmp / "root-registry.json")

        def open_root(name, register=False):
            return mode_a.build_engine(
                engine.policy, broker, market, tmp / name, lock=True,
                registry=registry, attested_account="PAFAKE", register_root=register,
                genesis=("500", "0"),
            )

        one = open_root("one")
        try:
            require(one.authority == "ACTIVE", "ordinary first root was not usable")
            try:
                ordinary = open_root("two")
            except (GovernanceRefusal, SystemExit):
                pass
            else:
                mode_a.release_lock(ordinary.lock_path)
                return "ordinary second root obtained authority"
            try:
                two = open_root("two", register=True)
            except (GovernanceRefusal, SystemExit):
                return None
            try:
                require(one.authority == two.authority == "ACTIVE", "unexpected active state")
                require(all(Path(e.lock_path).is_file() for e in (one, two)), "missing root lock")
                return "re-registration left two roots ACTIVE with locks"
            finally:
                mode_a.release_lock(two.lock_path)
        finally:
            mode_a.release_lock(one.lock_path)

    def incomplete_history_hides_ack():
        engine, venue, *_, market = fake_engine()
        result = operational.run_mode_a(engine, market, lambda p: p.approval_token)
        require(result["milestone"] == "ROUND_TRIP_COMPLETED", "positive round trip did not complete")
        require(len(engine.continuity_anchors()) == 2, "two anchors expected")
        original = venue.handle

        def partial_history(method, target, body):
            if method == "GET" and target.startswith("/v2/orders?status=all"):
                return 200, [venue._view(venue.orders[0])]
            return original(method, target, body)

        venue.handle = partial_history
        require(len(engine.broker.list_all_orders()) == 1, "incomplete list did not reach broker")
        if engine.closure()["operationally_closed"] == "yes":
            return "HTTP 200 history missing a known ACK still reconciled"
        return None

    def recovery_duplicate_fill_masks_gap():
        first, venue, broker, _, clock, market = fake_engine(submit_fault="send")
        p = propose_entry("OPERATIONAL_TEST", market.quote(), market.bar_t(),
                          first.clock(), first.ledger.cash_available, first.policy)
        first.record_proposal(p)
        a = first.approve(p, p.approval_token)
        coid = first.execute(p, a, market.quote)
        require(coid in first.ambiguous and len(venue.fills) == 1, "lost-ACK fixture failed")
        fill = dict(venue.fills[0], qty=preflight.S(p.q / 2))
        venue.fills = [fill, dict(fill)]
        from sl_pt_001i.journal import Journal
        from sl_pt_001i.ledger import Ledger
        from sl_pt_001i.lifecycle import Engine
        restored = Engine(Ledger(0), Journal(first.journal.path), broker, first.policy, clock, market.bar_t,
                          attested_account="PAFAKE")
        try:
            restored.resume_authority()
        except GovernanceRefusal:
            return None
        require(restored.authority == "ACTIVE", "unexpected recovery state")
        return "duplicate half fill satisfied full cumulative recovery"

    return (send_at_socket_boundary, equal_balance_cross_account, competing_roots_registration,
            incomplete_history_hides_ack, recovery_duplicate_fill_masks_gap)


EXPECTED = {
    "send_at_socket_boundary": "expired POST reached synthetic socket",
    "equal_balance_cross_account": "account A report granted GENESIS to account B with equal balances",
    "competing_roots_registration": "re-registration left two roots ACTIVE with locks",
    "incomplete_history_hides_ack": "HTTP 200 history missing a known ACK still reconciled",
    "recovery_duplicate_fill_masks_gap": "duplicate half fill satisfied full cumulative recovery",
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("checkout", type=Path)
    parser.add_argument("--expect-reviewed", action="store_true")
    args = parser.parse_args()
    for name in ("APCA_API_KEY_ID", "APCA_API_SECRET_KEY"):
        os.environ.pop(name, None)
    failed = False
    with patch.object(socket.socket, "connect", no_network), patch.object(socket.socket, "connect_ex", no_network), \
            patch.object(socket, "create_connection", no_network), tempfile.TemporaryDirectory() as tmp, \
            patch.object(tempfile, "tempdir", tmp):
        for case in cases(args.checkout.resolve() / "harness", Path(tmp)):
            try:
                observed = case()
                expected = EXPECTED[case.__name__] if args.expect_reviewed else None
                require(observed == expected, observed or "expected counterexample did not reproduce")
                print(f"{'REPRODUCED' if observed else 'PASS'} {case.__name__}: {observed or 'held'}")
            except Exception as exc:
                print(f"FAIL {case.__name__}: {type(exc).__name__}: {exc}")
                failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
