"""Author tests for the opt-in, conditional OFC-014-B candidate."""
import json
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
import tempfile
import unittest

from sl_pt_001i import lifecycle as lc, mode_a, preflight
from sl_pt_001i.ledger import Ledger
from sl_pt_001i.operational import run_mode_a
from sl_pt_001i.transport import ReadOnlyTransport, fixture_factory
from preflight_fixture import build
from test_i4_execution import CRED, fake_engine

ASSET = {"min_order_size": "0.00001676", "min_trade_increment": "0.000000001",
         "price_increment": "0.000000001"}


def policy():
    return lc.freeze_policy_from_account("3000", "3000", ASSET, minimum_profile=lc.CONSERVATIVE_PROFILE)


def posts(venue):
    return [r for r in venue.requests if r["method"] == "POST"]


class FirstContact(unittest.TestCase):
    def test_exact_minimum_and_previous_tick(self):
        p = policy()
        quote = lc.Quote(F(60000), F("60118.31"), 0)
        q = lc.first_contact_quantity(quote, quote.ask, p)
        self.assertEqual(q, F("0.000169280"))
        self.assertEqual(lc.reservation_for(q, quote.ask, p), F("10.21"))
        self.assertEqual(lc.floor_to(q * (1 - p.f_res), p.qty_increment), F("0.000168856"))
        self.assertLess(lc.floor_to((q - p.qty_increment) * (1 - p.f_res), p.qty_increment),
                        lc.modeled_exit_minimum(quote.bid, p))

    def test_preflight_builds_and_rebuilds_opt_in_digest(self):
        fx = build()
        account = fx["fixtures"]["paper-api.alpaca.markets/v2/account"]["json"]
        for field in ("cash", "equity", "buying_power", "non_marginable_buying_power"):
            account[field] = "3000"
        t = ReadOnlyTransport(CRED, connection_factory=fixture_factory(fx["fixtures"], []))
        report = preflight.run_check(t, int(fx["now_ns"]), fx["probe_coid"], minimum_profile=lc.CONSERVATIVE_PROFILE)
        self.assertEqual(report["verdict"], "PREFLIGHT_PASS", report["failed"])
        report["source"] = "OFFLINE_FIXTURE"
        digest = report["proposed_policy"]["digest"]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "report.json"
            path.write_text(json.dumps(report), encoding="utf-8")
            self.assertIsInstance(mode_a.load_policy(path, digest, allow_fixture=True)[0], lc.FirstContactPolicy)
            report["proposed_policy"]["fields"]["exit_cost_floor"] = "1"
            path.write_text(json.dumps(report), encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "proposed fields differ"):
                mode_a.load_policy(path, digest, allow_fixture=True)

    def venue(self):
        engine, venue, _, _, _, market = fake_engine(cash="3000", bid="60000", ask="60118.31")
        engine.policy = policy()
        return engine, venue, market

    def test_old_size_cannot_send(self):
        engine, venue, market = self.venue()
        p = lc.propose_entry("OPERATIONAL_TEST", market.quote(), market.bar_t(), engine.clock(),
                             engine.ledger.cash_available, engine.policy)
        qty = F("0.000016803")
        p = replace(p, q=qty, R=lc.reservation_for(qty, p.L, engine.policy))
        engine.record_proposal(p)
        a = engine.approve(p, p.approval_token)
        with self.assertRaisesRegex(lc.GovernanceRefusal, "cost-basis"):
            engine.execute(p, a, market.quote)
        self.assertEqual(posts(venue), [])

    def test_exit_cost_floor_has_exact_inclusive_boundary(self):
        engine, _, market = self.venue()
        q = F("0.0002")
        p = lc.propose_exit("OPERATIONAL_TEST", market.quote(), market.bar_t(), engine.clock(), q, engine.policy,
                            "OPERATIONAL_EXIT")
        engine.ledger.btc = q
        at = replace(p, L=engine.policy.exit_cost_floor / q)
        below = replace(at, L=at.L - engine.policy.price_increment)
        approval = type("Approval", (), {"deadline_ns": engine.clock() + lc.NS, "policy_digest": p.policy_digest})()
        for candidate, fails in ((at, False), (below, True)):
            reasons = engine._rule_failures(candidate, approval, market.quote(), engine.clock())
            self.assertEqual("below adopted cost-basis floor" in reasons, fails)

    def test_stale_and_exposure_limits_keep_post_count_zero(self):
        for field, value, expected in (
            ("max_buy_reservation", F(1), "per-BUY cap"),
            ("max_btc_notional", F(1), "BTC notional cap"),
            ("equity_buy_gate", F(3001), "equity below"),
            ("daily_loss_stop", F(15), "daily loss stop"),
            ("freshness_s", 1, "quote stale"),
        ):
            with self.subTest(field=field):
                engine, venue, market = self.venue()
                engine.policy = replace(engine.policy, **{field: value})
                if field == "daily_loss_stop":
                    engine.realized.append((engine.clock(), F(-15)))
                p = lc.propose_entry("OPERATIONAL_TEST", market.quote(), market.bar_t(), engine.clock(),
                                     engine.ledger.cash_available, engine.policy)
                engine.record_proposal(p)
                a = engine.approve(p, p.approval_token)
                with self.assertRaisesRegex(lc.GovernanceRefusal, expected):
                    engine.execute(p, a, market.quote)
                self.assertEqual(posts(venue), [])

    def test_nonterminal_ack_resolves_and_requires_separate_exit_approval(self):
        engine, venue, market = self.venue()
        original = venue.handle
        pending = []

        def handle(method, target, body):
            code, row = original(method, target, body)
            if method == "GET" and target.startswith("/v2/orders:") and code == 200 and row["side"] == "buy" and not pending:
                pending.append(True)
                return code, dict(row, status="accepted")
            return code, row

        venue.handle = handle
        approvals = []

        def approve(p):
            approvals.append((p.side, p.approval_token))
            return p.approval_token

        result = run_mode_a(engine, market, approve, fill_wait_s=1)
        self.assertEqual(result["milestone"], "ROUND_TRIP_COMPLETED", result)
        self.assertTrue(any(row[0] == "ACK_RECHECK" for row in result["log"]))
        self.assertEqual([side for side, _ in approvals], ["BUY", "EXIT"])
        self.assertEqual(len({token for _, token in approvals}), 2)
        self.assertEqual(len(posts(venue)), 2)
        again = run_mode_a(engine, market, lambda p: p.approval_token)
        self.assertEqual(again["milestone"], "NO_ENTRY")
        self.assertEqual(len(posts(venue)), 2)

    def test_persistent_ack_holds_reservation_without_resend(self):
        engine, venue, market = self.venue()
        original = venue.handle
        reads = []

        def handle(method, target, body):
            code, row = original(method, target, body)
            if method == "GET" and target.startswith("/v2/orders:") and code == 200:
                reads.append(target)
                return code, dict(row, status="accepted")
            return code, row

        venue.handle = handle
        result = run_mode_a(engine, market, lambda p: p.approval_token, fill_wait_s=1)
        self.assertEqual(result["milestone"], "ENTRY_UNRESOLVED")
        self.assertEqual(len(reads), 1 + engine.policy.fill_verify_attempts)
        self.assertEqual(len(set(reads)), 1)
        self.assertEqual(len(posts(venue)), 1)
        self.assertTrue(engine.ledger.open_reservations())

    def test_partial_buy_or_exit_never_claims_flatness(self):
        for side in ("buy", "sell"):
            with self.subTest(side=side):
                engine, venue, market = self.venue()
                original = venue._submit

                def submit(body):
                    code, order = original(body)
                    if body["side"] == side:
                        qty = lc.floor_to(F(order["qty"]) / 2, engine.policy.qty_increment)
                        remainder = F(order["qty"]) - qty
                        cash = remainder * F(order["limit_price"])
                        venue.btc += -remainder if side == "buy" else remainder
                        venue.cash += cash if side == "buy" else -cash
                        order.update(filled_qty=lc.S(qty), status="canceled")
                        venue.fills[-1].update(qty=lc.S(qty), cum_qty=lc.S(qty))
                    return code, order

                venue._submit = submit
                result = run_mode_a(engine, market, lambda p: p.approval_token, fill_wait_s=1)
                self.assertEqual(result["milestone"], "ROUND_TRIP_INCOMPLETE", result)
                self.assertEqual(result["closure"]["operationally_closed"], "no")
                self.assertGreater(venue.btc, 0)
                self.assertEqual(len(posts(venue)), 1 if side == "buy" else 2)

    def pending(self, acknowledged):
        from test_i4_execution import go

        engine, venue, market = self.venue()
        if acknowledged:
            original = engine.broker.get_order_by_coid

            def nonterminal(coid):
                return dict(original(coid), status="accepted")

            engine.broker.get_order_by_coid = nonterminal
            coid, _, _ = go(engine, market)
            engine.broker.get_order_by_coid = original
        else:
            venue.submit_fault = "send"
            coid, _, _ = go(engine, market)
            venue.submit_fault = None
        return engine, venue, market, coid

    def test_restart_and_ambiguous_resolution_refuse_mismatches(self):
        mutations = {"client_order_id": "foreign", "id": "foreign", "symbol": "ETH/USD",
                     "side": "sell", "qty": "1", "limit_price": "1", "time_in_force": "gtc",
                     "type": "market", "filled_qty": "-1", "status": "unknown"}
        for field, value in mutations.items():
            for restart in (False, True):
                with self.subTest(field=field, restart=restart):
                    engine, venue, market, coid = self.pending(acknowledged=restart)
                    valid = engine.broker.get_order_by_coid(coid)
                    engine.broker.get_order_by_coid = lambda _: dict(valid, **{field: value})
                    if restart:
                        engine = lc.Engine(Ledger(F(0)), engine.journal, engine.broker,
                                           engine.policy, engine.clock, market.bar_t, recovery=True)
                        with self.assertRaisesRegex(lc.GovernanceRefusal, "unresolved AMBIGUOUS"):
                            engine.resume_authority()
                    else:
                        self.assertEqual(engine.resolve_ambiguous(coid), "PENDING")
                        self.assertTrue(engine.ledger.open_reservations())
                    self.assertIn(coid, engine.ambiguous)
                    self.assertFalse(engine.journal.of_type("AMBIGUOUS_RESOLVED"))
                    self.assertFalse(engine.journal.of_type("TERMINAL"))
                    self.assertEqual(len(posts(venue)), 1)

    def test_valid_unanchored_identity_uses_history_and_settles(self):
        engine, venue, _, coid = self.pending(acknowledged=False)
        self.assertEqual(engine.resolve_ambiguous(coid), "FOUND")
        self.assertNotIn(coid, engine.ambiguous)
        self.assertEqual(engine.orders[coid]["state"], "TERMINAL")
        self.assertEqual(len(posts(venue)), 1)

    def test_restart_requires_recovery_scope_then_prompts_only_for_exit(self):
        engine, venue, market, coid = self.pending(acknowledged=True)
        original = engine.broker.get_order_by_coid
        reads = []

        def read(order_id):
            reads.append(order_id)
            return original(order_id)

        engine.broker.get_order_by_coid = read
        ordinary = lc.Engine(Ledger(F(0)), engine.journal, engine.broker, engine.policy, engine.clock, market.bar_t)
        with self.assertRaisesRegex(lc.GovernanceRefusal, "separately authorized recovery"):
            ordinary.resume_authority()
        self.assertEqual(reads, [])
        recovery = lc.Engine(Ledger(F(0)), engine.journal, engine.broker, engine.policy,
                             engine.clock, market.bar_t, recovery=True)
        recovery.resume_authority()
        self.assertEqual(reads, [coid])
        with self.assertRaisesRegex(lc.GovernanceRefusal, "starting state"):
            ordinary.ledger.resync(venue.cash, venue.btc, "fixture")
            ordinary.authority = "ACTIVE"
            ordinary.ambiguous.clear()
            run_mode_a(ordinary, market, lambda _: self.fail("ordinary run prompted"))
        prompts = []

        def decline(p):
            prompts.append(p.side)
            return ""

        run_mode_a(recovery, market, decline)
        self.assertEqual(prompts, ["EXIT"])
        self.assertEqual(len(posts(venue)), 1)
        recovery.clock.sleep(1)
        recovery = lc.Engine(Ledger(F(0)), recovery.journal, recovery.broker, recovery.policy,
                             recovery.clock, market.bar_t, recovery=True)
        recovery.resume_authority()
        result = run_mode_a(recovery, market, lambda p: p.approval_token)
        self.assertEqual(result["milestone"], "RECOVERY_EXIT_RECONCILED")
        self.assertEqual(len(posts(venue)), 2)

    def test_stage_d_and_fresh_check_with_synthetic_data(self):
        from datetime import datetime, timedelta, timezone
        import hashlib
        import runpy

        tool = (Path(__file__).resolve().parents[2] / "experiments" / "sl-pt-001" / "state_collector" /
                "EAR-0025" / "ofc018_run03_evidence.py")
        validate = runpy.run_path(str(tool))["validate"]
        fx = build()
        account = fx["fixtures"]["paper-api.alpaca.markets/v2/account"]["json"]
        for field in ("cash", "equity", "buying_power", "non_marginable_buying_power"):
            account[field] = "3000"
        transport = ReadOnlyTransport(CRED, connection_factory=fixture_factory(fx["fixtures"], []))
        report = preflight.run_check(transport, int(fx["now_ns"]), fx["probe_coid"],
                                     minimum_profile=lc.CONSERVATIVE_PROFILE, proposal_bid_headroom_bps=10)
        report.update(source="LIVE_READ_ONLY_PAPER", observed_utc="2026-12-02T12:00:00Z")
        now = datetime(2026, 12, 2, 12, 0, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "preflight_report.json"
            raw = json.dumps(report).encode()
            path.write_bytes(raw)
            digest = report["proposed_policy"]["digest"]
            path.with_name("SHA256SUMS.txt").write_text(
                hashlib.sha256(raw).hexdigest() + "  preflight_report.json\n", encoding="utf-8")
            result = validate(path, now)
            self.assertEqual(result["policy_digest"], digest)
            self.assertEqual(result["policy_fields"]["proposal_bid_headroom_bps"], "10")
            self.assertNotIn("account", result)
            self.assertEqual(validate(path, now, digest), result)
            with self.assertRaisesRegex(ValueError, "differs from signed"):
                validate(path, now, "0" * 64)
            with self.assertRaisesRegex(ValueError, "too old"):
                validate(path, now + timedelta(seconds=16), digest)
            path.write_bytes(raw + b"\n")
            with self.assertRaisesRegex(ValueError, "manifest mismatch"):
                validate(path, now)

    def approved_buy(self, engine, market):
        proposal = lc.propose_entry("OPERATIONAL_TEST", market.quote(), market.bar_t(), engine.clock(),
                                    engine.ledger.cash_available, engine.policy)
        engine.record_proposal(proposal)
        return proposal, engine.approve(proposal, proposal.approval_token)

    def test_run05_mechanism_reproduced_at_exact_immutable_quantity_boundary(self):
        for below in (False, True):
            with self.subTest(below=below):
                engine, venue, market = self.venue()
                p, auth = self.approved_buy(engine, market)
                pol = engine.policy
                net = lc.floor_to(p.q * (1 - pol.f_res), pol.qty_increment)
                minimum_stressed_limit = lc.ceil_to(pol.exit_cost_floor / net, pol.price_increment)
                threshold = minimum_stressed_limit / (1 - pol.adverse_bid_fraction)
                venue.bid = threshold - pol.price_increment if below else threshold
                if below:
                    with self.assertRaisesRegex(lc.GovernanceRefusal, "modeled post-fee EXIT below adopted floor"):
                        engine.execute(p, auth, market.quote)
                    self.assertFalse(engine.journal.of_type("SEND_INTENT"))
                    self.assertEqual(posts(venue), [])
                else:
                    engine.execute(p, auth, market.quote)
                    self.assertEqual(len(posts(venue)), 1)

    def test_explicit_headroom_accepts_boundary_and_refuses_beyond_it(self):
        from dataclasses import asdict

        for bps in lc.PROPOSAL_BID_HEADROOM_BPS:
            for below in (False, True):
                with self.subTest(bps=bps, below=below):
                    engine, venue, market = self.venue()
                    pol = lc.HeadroomPolicy(**asdict(engine.policy), proposal_bid_headroom_bps=bps)
                    engine.policy = pol
                    p, auth = self.approved_buy(engine, market)
                    venue.bid = pol.minimum_send_bid(p.quote.bid)
                    if below:
                        venue.bid -= pol.price_increment
                        with self.assertRaisesRegex(lc.GovernanceRefusal, "exceeds adopted proposal-to-send headroom"):
                            engine.execute(p, auth, market.quote)
                        self.assertFalse(engine.journal.of_type("SEND_INTENT"))
                        self.assertEqual(posts(venue), [])
                    else:
                        engine.execute(p, auth, market.quote)
                        request = json.loads(posts(venue)[0]["body"])
                        self.assertEqual((F(request["qty"]), F(request["limit_price"])), (p.q, p.L))
                        self.assertEqual(len(posts(venue)), 1)

    def test_headroom_digest_roundtrip_and_tamper_refusal(self):
        fx = build()
        account = fx["fixtures"]["paper-api.alpaca.markets/v2/account"]["json"]
        for field in ("cash", "equity", "buying_power", "non_marginable_buying_power"):
            account[field] = "3000"
        digests = set()
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "report.json"
            for bps in (None, *lc.PROPOSAL_BID_HEADROOM_BPS):
                t = ReadOnlyTransport(CRED, connection_factory=fixture_factory(fx["fixtures"], []))
                report = preflight.run_check(t, int(fx["now_ns"]), fx["probe_coid"],
                                             minimum_profile=lc.CONSERVATIVE_PROFILE,
                                             proposal_bid_headroom_bps=bps)
                self.assertEqual(report["verdict"], "PREFLIGHT_PASS")
                report["source"] = "OFFLINE_FIXTURE"
                digest = report["proposed_policy"]["digest"]
                digests.add(digest)
                path.write_text(json.dumps(report), encoding="utf-8")
                rebuilt, _ = mode_a.load_policy(path, digest, allow_fixture=True)
                self.assertEqual(getattr(rebuilt, "proposal_bid_headroom_bps", None), bps)
            self.assertEqual(len(digests), 4)
            for bad in (5, 99, 20.0, None):
                report["proposed_policy"]["fields"]["proposal_bid_headroom_bps"] = bad
                path.write_text(json.dumps(report), encoding="utf-8")
                with self.assertRaises(SystemExit):
                    mode_a.load_policy(path, digest, allow_fixture=True)

    def test_headroom_display_and_kill_evidence_preserve_exact_guard_inputs(self):
        from dataclasses import asdict
        from sl_pt_001i.terminal import render

        engine, venue, market = self.venue()
        pol = lc.HeadroomPolicy(**asdict(engine.policy), proposal_bid_headroom_bps=20)
        engine.policy = pol
        proposal, auth = self.approved_buy(engine, market)
        threshold = pol.minimum_send_bid(proposal.quote.bid)
        terminal = render(engine, mode_a.PLACEHOLDER_SCAN, proposal)
        self.assertIn(f"[HEADROOM] 20 bp; minimum send bid {lc.S(threshold)} USD/BTC", terminal)
        venue.bid = threshold - pol.price_increment
        quote = market.quote()
        with self.assertRaisesRegex(lc.GovernanceRefusal, "exceeds adopted proposal-to-send headroom"):
            engine.execute(proposal, auth, lambda: quote)
        evidence = engine.journal.of_type("AUTHORIZATION_KILLED")[-1]["body"]
        self.assertEqual(F(evidence["minimum_send_bid"]), threshold)
        self.assertEqual(evidence["refreshed_quote"], {"bid": str(quote.bid), "ask": str(quote.ask),
                                                      "t_ns": str(quote.t_ns)})
        self.assertEqual(evidence["checked_ns"], str(engine.clock()))
        self.assertEqual(evidence["max_quote_age_s"], pol.freshness_s)
        net = lc.floor_to(proposal.q * (1 - pol.f_res), pol.qty_increment)
        self.assertEqual(F(evidence["minimum_bid_for_modeled_exit"]),
                         lc.ceil_to(pol.exit_cost_floor / net, pol.price_increment) / (1 - pol.adverse_bid_fraction))
        self.assertFalse(engine.journal.of_type("SEND_INTENT"))
        self.assertEqual(posts(venue), [])
