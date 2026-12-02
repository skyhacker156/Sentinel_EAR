"""Read-only baseline test runner and synthetic EAR-0022-CX observations."""
import dataclasses
from fractions import Fraction as F
import json
import os
from pathlib import Path
import socket
import sys
from tempfile import TemporaryDirectory
import unittest


def no_network(*args, **kwargs):
    raise AssertionError("network disabled for technical verification")


def main():
    for name in ("APCA_API_KEY_ID", "APCA_API_SECRET_KEY"):
        os.environ.pop(name, None)
    socket.create_connection = socket.socket.connect = socket.socket.connect_ex = no_network
    harness = Path(sys.argv[1]).resolve() / "harness"
    os.chdir(harness)
    sys.path[:0] = [str(harness), str(harness / "tests_i")]
    if len(sys.argv) > 2 and sys.argv[2] == "--suites":
        passed = True
        for directory in ("tests", "tests_i"):
            suite = unittest.defaultTestLoader.discover(directory, top_level_dir=directory)
            passed &= unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful()
        return 0 if passed else 1
    observations()
    return 0


def observations():
    from helpers import make
    from test_i4_execution import fake_engine, ASSET, go
    from sl_pt_001i import mode_a, operational
    from sl_pt_001i.broker import BrokerReadError, TransportNotSent
    from sl_pt_001i.lifecycle import Engine, Policy, NS, freeze_policy_from_account, propose_entry, smallest_exitable_q
    from sl_pt_001i.ledger import Ledger
    from sl_pt_001i.journal import Journal

    # V1: a slow order connection can cross the approval deadline.
    engine, venue, _, transport, clock, market = fake_engine()
    proposal = propose_entry("OPERATIONAL_TEST", market.quote(), market.bar_t(),
                             clock(), engine.ledger.cash_available, engine.policy)
    engine.record_proposal(proposal)
    auth = engine.approve(proposal, proposal.approval_token)
    clock.t = auth.deadline_ns - NS
    post_times = []
    sleep_on_connect = False

    def connection(host, timeout):
        conn = venue.factory(host, timeout)
        orig_connect, orig_request = conn.connect, conn.request
        def connect():
            if sleep_on_connect and not post_times:
                clock.sleep(3)
            return orig_connect()
        def request(method, *a, **kw):
            if method == "POST":
                post_times.append(clock())
            return orig_request(method, *a, **kw)
        conn.connect, conn.request = connect, request
        return conn

    def quote():
        nonlocal sleep_on_connect
        sleep_on_connect = True
        return market.quote()

    transport._factory = connection
    engine.execute(proposal, auth, quote)
    assert post_times == [auth.deadline_ns + 2 * NS], post_times
    print("V1 synthetic POST starts 2s after approval deadline")

    # V2: a report reconstructed for account A is accepted alongside account B.
    with TemporaryDirectory() as scratch:
        account = {"cash": "500", "equity": "500"}
        policy = freeze_policy_from_account("500", "500", ASSET)
        path = Path(scratch) / "preflight.json"
        path.write_text(json.dumps({"verdict": "PREFLIGHT_PASS", "source": "LIVE_READ_ONLY_PAPER",
                                    "data": {"account": account, "asset": ASSET},
                                    "proposed_policy": {"digest": policy.digest()}}))
        loaded, _ = mode_a.load_policy(path, policy.digest())
        _, other, broker, _, _, market = fake_engine(account_id="synthetic-B")
        selected = mode_a.build_engine(loaded, broker, market, scratch)
        assert selected.authority == "ACTIVE"
        other.account_id = None
        assert selected._broker_state_failures() == []
    print("V2 local preflight has no account provenance binding; missing current identity is not refused")

    # V3: unavailable L3 is accepted and can yield a completed/closed label.
    engine, venue, *_ , clock, market = fake_engine()
    engine.broker.list_all_orders = lambda *a, **kw: {"_http": None, "error": "synthetic failure"}
    outcome = operational.run_mode_a(engine, market, lambda p: p.approval_token)
    assert outcome["milestone"] == "ROUND_TRIP_COMPLETED"
    assert outcome["closure"]["operationally_closed"] == "yes"
    print("V3 synthetic round trip marked closed despite unavailable L3")

    # V4: repeated fill-read error plus a terminal zero returns ZERO after the retry limit.
    engine, broker, clock, market, _ = make(default="zero")
    def fills_unavailable():
        raise BrokerReadError("synthetic fill read failure")
    broker.get_fills = fills_unavailable
    coid, *_ = go(engine, market)
    for _ in range(engine.policy.fill_verify_attempts - 1):
        outcome = engine.settle(coid)
    assert outcome == "ZERO" and not engine.ledger.open_reservations()
    print("V4 terminal zero releases reservation after fill feed repeatedly fails")

    # V5: positive min and increment need not be aligned.
    policy = dataclasses.replace(Policy(), min_order_size=F("0.0015"), qty_increment=F("0.001"))
    gross = smallest_exitable_q(policy)
    holdings = gross * (1 - policy.f_res)
    assert gross == F("0.002") and Ledger(0, holdings).sellable_qty(policy.min_order_size, policy.qty_increment) == 0
    print("V5 synthetic off-grid minimum leaves zero sellable BTC")

    # V6: R20 uses the passed policy's loss stop, independent of research capital.
    results = []
    for equity, loss in (("500", "-15"), ("3000", "-15"), ("3000", "-90")):
        policy = freeze_policy_from_account(equity, equity, ASSET)
        engine, _, clock, market, _ = make(cash=equity, policy=policy)
        p = propose_entry("OPERATIONAL_TEST", market.quote(), market.bar_t(),
                          clock(), engine.ledger.cash_available, policy)
        engine.record_proposal(p)
        a = engine.approve(p, p.approval_token)
        engine.realized = [(clock() - NS, F(loss))]
        result = "daily loss stop (R20)" in engine._rule_failures(p, a, market.quote(), clock())
        results.append((str(policy.daily_loss_stop), result))
    assert results == [("15", True), ("90", False), ("90", True)]
    print("V6 account-derived R20 reproduced:", results)

    # V7: D15 adapter rejects mutations before touching a read transport.
    class NoIO:
        def get(self, url):
            raise AssertionError("D15 write reached the read transport")
    try:
        mode_a.readonly_broker(NoIO()).submit_order({})
    except TransportNotSent:
        pass
    else:
        raise AssertionError("D15 escaped the read-only adapter")
    print("V7 D15 transport refused the synthetic mutation before I/O")

    # V8: decline is an event, and unused authorizations restore as active.
    engine, broker, clock, market, _ = make()
    proposal = propose_entry("OPERATIONAL_TEST", market.quote(), market.bar_t(),
                             clock(), engine.ledger.cash_available, engine.policy)
    engine.record_proposal(proposal)
    engine.decline(proposal)
    authorization = engine.approve(proposal, proposal.approval_token)
    restarted = Engine(Ledger(F(0)), Journal(engine.journal.path), broker,
                       engine.policy, clock, market.bar_t)
    assert restarted.auth_state[authorization.auth_id] == "ACTIVE"
    assert restarted._recorded(authorization)
    print("V8 declined proposal can still be approved; unused authorization restores ACTIVE")


if __name__ == "__main__":
    raise SystemExit(main())
