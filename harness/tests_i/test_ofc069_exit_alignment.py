"""Offline timing and authorization checks for first-contact EXIT alignment."""
from dataclasses import replace
from fractions import Fraction
import unittest

from sl_pt_001i import lifecycle as lc
from sl_pt_001i.operational import _aligned_exit_delay, run_mode_a
from test_i4_execution import fake_engine
from test_ofc017_first_contact import ASSET, posts

NS = lc.NS


class ExitAlignment(unittest.TestCase):
    def fixture(self, first_contact=True):
        engine, venue, _, _, clock, market = fake_engine(cash="3000", bid="60000", ask="60118.31")
        clock.t = clock.t // (60 * NS) * (60 * NS) + 15 * NS
        if first_contact:
            engine.policy = lc.freeze_policy_from_account(
                "3000", "3000", ASSET, minimum_profile=lc.CONSERVATIVE_PROFILE,
                proposal_bid_headroom_bps=20,
            )
        return engine, venue, clock, market

    def test_alignment_grid_boundaries(self):
        for earliest, expected in ((4.5, 120.5), (5, 120), (5.5, 179.5), (59.5, 125.5)):
            with self.subTest(earliest=earliest):
                self.assertEqual(_aligned_exit_delay(int(earliest * NS), 120), expected)
        for second in range(60):
            for settlement in range(16):
                phase = (second + settlement) * NS
                delay = _aligned_exit_delay(phase, 120)
                self.assertGreaterEqual(delay, 120)
                self.assertLess(delay, 180)
                self.assertEqual((phase + round(delay * NS)) % (60 * NS), 5 * NS)

    def test_retry_realigns_after_slow_invalid_bar_and_reads_fresh_inputs(self):
        engine, venue, clock, market = self.fixture()
        quote, bar = market.quote, market.bar_t
        reads, approvals, waits = [], [], []
        failed = False

        def get_quote():
            reads.append(("quote", clock()))
            return quote()

        def get_bar():
            nonlocal failed
            reads.append(("bar", clock()))
            if posts(venue) and not failed:
                failed = True
                clock.sleep(35)  # The first acquisition fails at :40.
                raise ValueError("synthetic invalid bar")
            return bar()

        def sleep(delay):
            waits.append(delay)
            clock.sleep(delay)

        def approve(proposal):
            approvals.append((proposal.side, clock()))
            return proposal.approval_token

        market.quote, market.bar_t, market.sleep = get_quote, get_bar, sleep
        result = run_mode_a(engine, market, approve)
        self.assertEqual(result["milestone"], "ROUND_TRIP_COMPLETED", result)
        self.assertEqual([side for side, _ in approvals], ["BUY", "EXIT"])
        self.assertEqual(waits, [170, 85])
        first, second = approvals[0][1] + 170 * NS, approvals[1][1]
        self.assertEqual(reads[-5:-1], [("quote", first), ("bar", first),
                                       ("quote", second), ("bar", second)])
        self.assertEqual(second % (60 * NS), 5 * NS)
        self.assertEqual(len(posts(venue)), 2)
        self.assertTrue(engine.journal.verify())

    def test_retry_exhaustion_bounds_requested_sleep_and_preserves_incident(self):
        engine, venue, clock, market = self.fixture()
        quote = market.quote
        failures, waits, approvals = [], [], []

        def get_quote():
            if posts(venue):
                failures.append(clock())
                clock.sleep(35)
                raise ValueError("synthetic invalid quote")
            return quote()

        def sleep(delay):
            waits.append(delay)
            clock.sleep(delay)

        def approve(proposal):
            approvals.append(proposal.side)
            return proposal.approval_token

        market.quote, market.sleep = get_quote, sleep
        result = run_mode_a(engine, market, approve)
        self.assertEqual(len(failures), 10)
        self.assertTrue(all(t % (60 * NS) == 5 * NS for t in failures))
        self.assertEqual(waits, [170] + [85] * 9)
        self.assertLess(sum(waits), 990)
        self.assertGreater(result["elapsed_s"], sum(waits))
        self.assertEqual(approvals, ["BUY"])
        self.assertEqual(len(posts(venue)), 1)
        self.assertEqual(len(engine.journal.of_type("SEND_INTENT")), 1)
        self.assertEqual(result["milestone"], "ROUND_TRIP_INCOMPLETE")
        self.assertEqual(result["closure"]["exposure_state"], "SELLABLE")

    def test_manual_decline_and_freshness_refusals_add_no_exit_post(self):
        for scenario, text in (("decline", None), ("bar", "R21"), ("quote", "R4")):
            with self.subTest(scenario=scenario):
                engine, venue, clock, market = self.fixture()
                offered = []
                quote = market.quote

                def approve(proposal):
                    offered.append(proposal.side)
                    if proposal.side == "EXIT":
                        if scenario == "decline":
                            return ""
                        if scenario == "bar":
                            market.bar += 60 * NS
                        if scenario == "quote":
                            market.quote = lambda: replace(quote(), t_ns=clock() - 16 * NS)
                    return proposal.approval_token

                result = run_mode_a(engine, market, approve)
                self.assertEqual(offered, ["BUY", "EXIT"])
                self.assertEqual(len(posts(venue)), 1)
                self.assertEqual(len(engine.journal.of_type("SEND_INTENT")), 1)
                self.assertEqual(result["milestone"], "ROUND_TRIP_INCOMPLETE")
                if text:
                    self.assertIn(text, str(result["log"]))

    def test_buy_decline_does_not_wait_and_legacy_keeps_fixed_hold(self):
        for first_contact, expected, post_count in ((True, [], 0), (False, [120], 2)):
            with self.subTest(first_contact=first_contact):
                engine, venue, clock, market = self.fixture(first_contact)
                waits = []

                def sleep(delay):
                    waits.append(delay)
                    clock.sleep(delay)

                market.sleep = sleep
                run_mode_a(engine, market, lambda p: "" if first_contact else p.approval_token)
                self.assertEqual(waits, expected)
                self.assertEqual(len(posts(venue)), post_count)

    def test_frozen_policy_digest_equivalence(self):
        asset = dict(ASSET, min_order_size="0.000016867")
        policy = lc.freeze_policy_from_account(
            Fraction(3000), Fraction(3000), asset, minimum_profile=lc.CONSERVATIVE_PROFILE,
            proposal_bid_headroom_bps=20,
        )
        self.assertEqual(len(vars(policy)), 27)
        self.assertEqual(policy.digest(), "6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b")
