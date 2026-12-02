"""Socket-disabled R20, root registry, refusal and replay checks."""
import argparse
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import socket
import sys
import tempfile
import unittest
from unittest.mock import patch


def no_network(*args, **kwargs):
    raise AssertionError("network disabled for EAR-0024 targeted checks")


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def registry_override(tmp, expect_counterexample):
    from sl_pt_001i import mode_a
    from sl_pt_001i.lifecycle import GovernanceRefusal
    from test_i4_execution import fake_engine

    first, venue, broker, _, _, market = fake_engine()

    def open_root(name, registry_path):
        with patch.dict(os.environ, {mode_a.REGISTRY_ENV: str(tmp / registry_path)}):
            return mode_a.build_engine(first.policy, broker, market, tmp / name, lock=True,
                                       attested_account="PAFAKE", genesis=("500", "0"))

    one = open_root("root-A", "registry-A.json")
    require(one.authority == "ACTIVE", "first synthetic root was never active")
    try:
        try:
            two = open_root("root-B", "registry-B.json")
        except (GovernanceRefusal, SystemExit):
            observed = False
        else:
            try:
                observed = one.authority == two.authority == "ACTIVE"
                require(all(Path(e.lock_path).is_file() for e in (one, two)),
                        "both synthetic root locks must still be held")
            finally:
                mode_a.release_lock(two.lock_path)
        require(observed == expect_counterexample, "registry override outcome differs")
        require(not any(r["method"] == "POST" for r in venue.requests), "unexpected order attempt")
        print("REPRODUCED registry environment override opened two roots" if observed
              else "PASS independent registry override denied")
    finally:
        mode_a.release_lock(one.lock_path)


def incomplete_first_round_return(expect_counterexample):
    from sl_pt_001i import operational
    from test_i4_execution import fake_engine

    engine, venue, _, _, _, market = fake_engine()
    original = venue.handle

    def partial_history(method, target, body):
        if method == "GET" and target.startswith("/v2/orders?status=all") and len(venue.orders) == 2:
            return 200, [venue._view(venue.orders[0])]
        return original(method, target, body)

    venue.handle = partial_history
    out = operational.run_mode_a(engine, market, lambda p: p.approval_token)
    require(len(engine.continuity_anchors()) == 2, "both original acknowledgments must exist")
    require(len(engine.broker.list_all_orders()) == 1, "fixture did not omit one accepted order")
    observed = out["milestone"] == "ROUND_TRIP_COMPLETED" or out["closure"]["operationally_closed"] == "yes"
    require(observed == expect_counterexample, "incomplete L3 outcome differs")
    print("REPRODUCED first round trip reported completed with missing history anchor" if observed
          else "PASS incomplete history prevented a reconciled first-round result")


def r20_checks(tmp, option):
    from preflight_fixture import build
    from sl_pt_001i import mode_a, preflight
    from sl_pt_001i.lifecycle import DAY_NS, NS, GovernanceRefusal, freeze_policy_from_account, propose_entry
    from sl_pt_001i.transport import ReadOnlyTransport, fixture_factory
    from test_i4_execution import ASSET, CRED, fake_engine, go

    def policy(equity):
        return freeze_policy_from_account(equity, equity, ASSET)

    def threshold(eq):
        value = Fraction(eq) * Fraction(3, 100)
        return min(Fraction(15), value) if option == "B" else value

    for equity in ("100", "400", "499.99", "500", "500.01", "750", "3000"):
        require(policy(equity).daily_loss_stop == threshold(equity), f"R20 freeze mismatch for {equity}")
    limit = threshold("3000")
    print(f"PASS option {option} freeze at seven equity inputs including the cap boundary; $3000 -> ${limit}")

    # Model a private D11 report using the real check and synthetic GET responses.
    now_ns = (int(datetime.now(timezone.utc).timestamp()) // 60 * 60 + 20) * NS
    fixture = build(now=now_ns)
    account = fixture["fixtures"]["paper-api.alpaca.markets/v2/account"]["json"]
    for key in ("cash", "equity", "buying_power", "non_marginable_buying_power"):
        account[key] = "3000"
    transport = ReadOnlyTransport(CRED, connection_factory=fixture_factory(fixture["fixtures"], []))
    report = preflight.run_check(transport, now_ns, fixture["probe_coid"], attested="PAFAKE000")
    require(report["verdict"] == "PREFLIGHT_PASS", f"synthetic preflight failed: {report['failed']}")
    require(report["proposed_policy"]["status"].startswith("PROPOSED"), "policy must remain proposed")
    report["source"] = "LIVE_READ_ONLY_PAPER"  # CLI shape only, produced with no live I/O.
    proposed = report["proposed_policy"]
    fields = {key: str(value) for key, value in proposed["fields"].items()}

    def independent_digest(values):
        # This policy domain has ASCII keys and string values.
        return hashlib.sha256(json.dumps(values, ensure_ascii=False, sort_keys=True,
                                         separators=(",", ":")).encode("utf-8")).hexdigest()

    accepted = independent_digest(fields)
    require(accepted == proposed["digest"] and Fraction(fields["daily_loss_stop"]) == limit,
            "independent D2 digest or R20 field mismatch")
    original = tmp / "synthetic_d11.json"
    original.write_text(json.dumps(report), encoding="utf-8")
    loaded, _ = mode_a.load_policy(original, accepted)
    require(loaded.daily_loss_stop == limit, "correct digest loaded incorrect stop")
    fields["daily_loss_stop"] = "15" if option == "A" else "90"
    proposed["digest"] = independent_digest(fields)
    proposed["fields"]["daily_loss_stop"] = fields["daily_loss_stop"]
    original.write_text(json.dumps(report), encoding="utf-8")
    try:
        mode_a.load_policy(original, proposed["digest"])
    except SystemExit as exc:
        require("policy rebuilt" in str(exc), "wrong reason for stale alternative digest refusal")
    else:
        raise AssertionError("alternate R20 report and matching typed digest accepted")
    print("PASS private synthetic D11 digest independently reproduced; stale alternative refused")

    for label, offset, realized, blocked in (
        ("below threshold", NS, -limit + Fraction(1, 100), False),
        ("at threshold", NS, -limit, True),
        ("just inside rolling window", DAY_NS - 1, -limit, True),
        ("at rolling cutoff", DAY_NS, -limit, False),
    ):
        engine, venue, _, _, clock, market = fake_engine(cash="3000")
        engine.policy = policy("3000")
        engine.realized = [(clock() - offset, realized)]
        p = propose_entry("OPERATIONAL_TEST", market.quote(), market.bar_t(), clock(),
                          engine.ledger.cash_available, engine.policy)
        engine.record_proposal(p)
        a = engine.approve(p, p.approval_token)
        try:
            engine.execute(p, a, market.quote)
        except GovernanceRefusal as exc:
            require(blocked and "daily loss stop (R20)" in exc.failures, f"{label}: {exc}")
        else:
            require(not blocked, f"{label}: R20 did not refuse")
        require(len([r for r in venue.requests if r["method"] == "POST"]) == (0 if blocked else 1),
                f"{label}: inconsistent transport trace")
    print("PASS inclusive R20 BUY threshold and exclusive 24-hour lookback cutoff")

    engine, venue, _, _, _, market = fake_engine(cash="3000")
    engine.policy = policy("3000")
    go(engine, market)
    go(engine, market, side="EXIT")
    require([json.loads(row["body"])["side"] for row in venue.requests if row["method"] == "POST"]
            == ["buy", "sell"], "fresh synthetic first round trip failed")
    print("PASS empty realized history allows one approved BUY and one separately approved EXIT")

    engine, venue, _, _, _, market = fake_engine(cash="3000")
    engine.policy = policy("3000")
    go(engine, market)
    engine.realized = [(engine.clock(), -limit)]
    go(engine, market, side="EXIT")
    require([json.loads(row["body"])["side"] for row in venue.requests if row["method"] == "POST"]
            == ["buy", "sell"], "R20 unexpectedly blocked an approved EXIT")
    print("PASS R20 is an entry fence; it does not block an already authorized EXIT")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("--option", required=True, choices=("A", "B"))
    parser.add_argument("--expect-reviewed", action="store_true")
    args = parser.parse_args()
    for name in ("APCA_API_KEY_ID", "APCA_API_SECRET_KEY"):
        os.environ.pop(name, None)
    harness = args.checkout.resolve() / "harness"
    sys.path[:0] = [str(harness), str(harness / "tests_i")]
    with tempfile.TemporaryDirectory() as tmp, patch.object(tempfile, "tempdir", tmp), \
            patch.object(socket.socket, "connect", no_network), \
            patch.object(socket.socket, "connect_ex", no_network), \
            patch.object(socket, "create_connection", no_network):
        names = [
            "test_ear0024_closure.NegativeControlMatrix.test_matrix",
            "test_ear0024_closure.CX04_Approval.test_prior_durable_intent_is_never_resubmitted",
            "test_i4_execution.SmokeAndGates.test_smoke_declines_and_never_builds_order_client",
        ]
        suite = unittest.defaultTestLoader.loadTestsFromNames(names)
        if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
            return 1
        registry_override(Path(tmp), args.expect_reviewed)
        incomplete_first_round_return(args.expect_reviewed)
        r20_checks(Path(tmp), args.option)
    return 0


if __name__ == "__main__":
    sys.exit(main())
