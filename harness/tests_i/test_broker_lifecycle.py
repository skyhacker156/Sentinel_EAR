import os, unittest
from fractions import Fraction as F
from helpers import make, Clock, Market, T0, NS
from sl_pt_001i import broker as B
from sl_pt_001i.broker import guard, EndpointRefused, AlpacaPaperClient, NotAuthorized, redact, StubBroker
from sl_pt_001i.ledger import Ledger, LedgerDiscrepancy, LedgerHalted
from sl_pt_001i.journal import Journal, JournalError
from sl_pt_001i.lifecycle import propose_entry, propose_exit, GovernanceRefusal, Policy, Quote, exit_reason, Engine
from sl_pt_001i.operational import run_mode_a


def entry(eng, mkt, mode="OPERATIONAL_TEST", **kw):
    p = propose_entry(mode, mkt.quote(), mkt.bar_t(), eng.clock(), eng.ledger.cash_available, eng.policy, **kw)
    eng.record_proposal(p); return p


def exitp(eng, mkt):
    p = propose_exit("OPERATIONAL_TEST", mkt.quote(), mkt.bar_t(), eng.clock(), eng.ledger.btc_available, eng.policy,
                     "OPERATIONAL_EXIT")
    eng.record_proposal(p); return p


class Endpoint(unittest.TestCase):
    def test_paper_allowed(self):
        self.assertTrue(guard("POST", "https://paper-api.alpaca.markets/v2/orders"))
        self.assertTrue(guard("GET", "https://paper-api.alpaca.markets/v2/orders:by_client_order_id?client_order_id=x"))

    def test_live_and_others_refused(self):
        for m, u in [("POST", "https://api.alpaca.markets/v2/orders"), ("GET", "https://data.alpaca.markets/v2/account"),
                     ("POST", "http://paper-api.alpaca.markets/v2/orders"), ("POST", "https://paper-api.alpaca.markets:8443/v2/orders"),
                     ("PATCH", "https://paper-api.alpaca.markets/v2/orders/x"), ("GET", "https://paper-api.alpaca.markets/v2/watchlists"),
                     ("POST", "https://paper-api.alpaca.markets.evil.com/v2/orders"), ("POST", "https://u:p@paper-api.alpaca.markets/v2/orders")]:
            with self.assertRaises(EndpointRefused, msg=u):
                guard(m, u)

    def test_default_transport_refuses_io_and_guard_runs_first(self):
        calls = []
        c = AlpacaPaperClient()
        with self.assertRaises(NotAuthorized):
            c.get_account()
        spy = AlpacaPaperClient(transport=lambda *a: calls.append(a) or {})
        B.PAPER_HOST_SAVED = B.PAPER_HOST
        try:
            B.PAPER_HOST = "api.alpaca.markets"           # simulate a mis-configured host: guard must refuse first
            with self.assertRaises(EndpointRefused):
                spy.get_account()
        finally:
            B.PAPER_HOST = B.PAPER_HOST_SAVED
        self.assertEqual(calls, [])

    def test_order_body_is_ioc_limit_and_secrets_redacted(self):
        b = AlpacaPaperClient.order_body("SL1I-x", "buy", "0.0001", "50000.00")
        self.assertEqual((b["type"], b["time_in_force"]), ("limit", "ioc"))
        r = redact({"APCA-API-KEY-ID": "k", "APCA-API-SECRET-KEY": "s", "Accept": "a"})
        self.assertEqual(r["APCA-API-KEY-ID"], "<redacted>"); self.assertEqual(r["Accept"], "a")


class LedgerTests(unittest.TestCase):
    def test_reservation_cumulative_and_release(self):
        L = Ledger(F(3000)); R = L.reserve_buy("a", F("0.002"), F(50000))
        self.assertEqual(R, F("100.25"))
        L.apply_fill("a", "f1", F("0.001"), F(50000)); L.apply_fill("a", "f2", F("0.0005"), F(50000))
        self.assertEqual(L.held_btc, F("0.0015")); self.assertEqual(L.cash, F(3000) - F(75))
        self.assertEqual(L.reserved_usd, F("100.25") - F("75.18"))     # R - floor_cent(Q_f*L*1.0025)
        L.release("a", "TERMINAL:canceled"); self.assertEqual(L.reserved_usd, 0)

    def test_idempotent_fill_and_overfill_halts(self):
        L = Ledger(F(3000)); L.reserve_buy("a", F("0.001"), F(50000))
        self.assertTrue(L.apply_fill("a", "f1", F("0.001"), F(50000)))
        self.assertFalse(L.apply_fill("a", "f1", F("0.001"), F(50000)))
        with self.assertRaises(LedgerDiscrepancy):
            L.apply_fill("a", "f2", F("0.0001"), F(50000))
        with self.assertRaises(LedgerHalted):
            L.reserve_buy("b", F("0.001"), F(50000))

    def test_one_unreleased_reservation_and_cash_check(self):
        L = Ledger(F(100)); L.reserve_buy("a", F("0.001"), F(50000))
        with self.assertRaises(ValueError): L.reserve_buy("b", F("0.0001"), F(50000))
        L2 = Ledger(F(10))
        with self.assertRaises(ValueError): L2.reserve_buy("a", F("0.001"), F(50000))

    def test_cumulative_decrease_halts(self):
        L = Ledger(F(3000)); L.reserve_buy("a", F("0.001"), F(50000)); L.apply_fill("a", "f1", F("0.001"), F(50000))
        with self.assertRaises(LedgerDiscrepancy): L.observe_cumulative("a", F("0.0005"))


class Lifecycle(unittest.TestCase):
    def go(self, eng, mkt, p):
        a = eng.approve(p, p.approval_token); return eng.execute(p, a, mkt.quote()), a

    def test_full_round_trip_operational_closure_not_accounting_final(self):
        eng, br, clk, mkt, _ = make()
        c1, _ = self.go(eng, mkt, entry(eng, mkt)); self.assertEqual(eng.orders[c1]["outcome"], "FULL")
        clk.sleep(120); c2, _ = self.go(eng, mkt, exitp(eng, mkt)); self.assertEqual(eng.orders[c2]["outcome"], "FULL")
        st = eng.closure()
        self.assertEqual((st["operationally_closed"], st["accounting_final"], st["flat"]), ("yes", "no", "yes"))
        self.assertEqual(st["reconciliation_failures"], [])
        self.assertEqual(eng.ledger.cash, br.cash)

    def test_partial_fill(self):
        eng, br, clk, mkt, _ = make(default=("partial", "0.5"))
        p = entry(eng, mkt, target_notional=F(100)); c, _ = self.go(eng, mkt, p)
        self.assertEqual(eng.orders[c]["outcome"], "PARTIAL"); self.assertEqual(eng.ledger.held_btc, p.q / 2)
        self.assertEqual(eng.ledger.reserved_usd, 0); self.assertEqual(eng.reconcile(), [])

    def test_zero_fill_and_reject_release(self):
        for sc in ("zero", "reject"):
            eng, br, clk, mkt, _ = make(default=sc)
            c, _ = self.go(eng, mkt, entry(eng, mkt))
            self.assertEqual(eng.orders[c]["outcome"], "ZERO"); self.assertEqual(eng.ledger.reserved_usd, 0)
            self.assertEqual(eng.ledger.cash, F(3000)); self.assertEqual(eng.reconcile(), [])

    def test_ambiguous_found_blocks_until_resolved(self):
        eng, br, clk, mkt, _ = make(default="timeout_accepted")
        c, _ = self.go(eng, mkt, entry(eng, mkt))
        self.assertEqual(eng.orders[c]["state"], "AMBIGUOUS"); self.assertGreater(eng.ledger.reserved_usd, 0)
        p2 = entry(eng, mkt); a2 = eng.approve(p2, p2.approval_token)
        with self.assertRaises(GovernanceRefusal) as e: eng.execute(p2, a2, mkt.quote())
        self.assertIn("AMBIGUOUS order unresolved (R16)", e.exception.failures)
        self.assertEqual(eng.resolve_ambiguous(c), "FOUND"); self.assertEqual(eng.orders[c]["outcome"], "FULL")
        self.assertEqual(eng.reconcile(), [])
        self.assertEqual([x for x in br.calls if x[0] == "submit"], [("submit", c)])   # no resubmission

    def test_ambiguous_not_found_releases(self):
        eng, br, clk, mkt, _ = make(default="timeout_lost")
        c, _ = self.go(eng, mkt, entry(eng, mkt))
        self.assertEqual(eng.resolve_ambiguous(c), "NOT_FOUND"); self.assertEqual(eng.ledger.reserved_usd, 0)

    def test_duplicate_fill_event_applied_once(self):
        eng, br, clk, mkt, _ = make(default="dup_fill")
        p = entry(eng, mkt); c, _ = self.go(eng, mkt, p)
        self.assertEqual(eng.ledger.held_btc, p.q); self.assertEqual(eng.reconcile(), [])
        self.assertEqual(len(eng.journal.of_type("FILL_DUPLICATE_IGNORED")), 1)

    def test_fill_decrease_halts_everything(self):
        eng, br, clk, mkt, _ = make(default="shrink")
        with self.assertRaises(LedgerDiscrepancy): self.go(eng, mkt, entry(eng, mkt))
        p2 = entry(eng, mkt); a2 = eng.approve(p2, p2.approval_token)
        with self.assertRaises(GovernanceRefusal) as e: eng.execute(p2, a2, mkt.quote())
        self.assertTrue(any(f.startswith("ledger halted") for f in e.exception.failures))

    def test_approval_binding_single_use_and_deadline(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt)
        with self.assertRaises(GovernanceRefusal): eng.approve(p, "APPROVE " + "0" * 12)
        a = eng.approve(p, p.approval_token); eng.execute(p, a, mkt.quote())
        with self.assertRaises(GovernanceRefusal) as e: eng.execute(p, a, mkt.quote())
        self.assertIn("approval already used", e.exception.failures)
        p2 = entry(eng, mkt); clk.sleep(91)
        with self.assertRaises(GovernanceRefusal): eng.approve(p2, p2.approval_token)
        p3 = entry(eng, mkt); a3 = eng.approve(p3, p3.approval_token)
        p4 = entry(eng, mkt, target_notional=F(50))
        with self.assertRaises(GovernanceRefusal) as e: eng.execute(p4, a3, mkt.quote())
        self.assertIn("approval bound to a different proposal", e.exception.failures)

    def test_presend_kills_on_stale_band_superseded_caps(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token)
        stale = Quote(mkt.bid, mkt.ask, clk() - 16 * NS)
        with self.assertRaises(GovernanceRefusal) as e: eng.execute(p, a, stale)
        self.assertIn("quote stale (R4)", e.exception.failures)
        far = Quote(F(60000), F(60010), clk())
        with self.assertRaises(GovernanceRefusal) as e: eng.execute(p, a, far)
        self.assertIn("limit outside band (R5)", e.exception.failures)
        mkt.bar += 300 * NS
        with self.assertRaises(GovernanceRefusal) as e: eng.execute(p, a, mkt.quote())
        self.assertIn("decision bar superseded (R21)", e.exception.failures)
        self.assertEqual([x for x in br.calls if x[0] == "submit"], [])
        self.assertEqual(len(eng.journal.of_type("AUTHORIZATION_KILLED")), 3)
        eng2, *_ , mkt2, _d = make(cash="2000")                 # equity gate R12 (2700)
        p5 = entry(eng2, mkt2); a5 = eng2.approve(p5, p5.approval_token)
        with self.assertRaises(GovernanceRefusal) as e: eng2.execute(p5, a5, mkt2.quote())
        self.assertIn("equity below buy gate (R12)", e.exception.failures)

    def test_r7_cap_and_exit_while_flat(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt, target_notional=F(1000)); self.assertLessEqual(p.R, F(150))
        q = mkt.quote(); bad = propose_exit("OPERATIONAL_TEST", q, mkt.bar_t(), clk(), F("0.001"), eng.policy, "OPERATIONAL_EXIT")
        a = eng.approve(bad, bad.approval_token)
        with self.assertRaises(GovernanceRefusal) as e: eng.execute(bad, a, q)
        self.assertIn("EXIT while flat (R15)", e.exception.failures)

    def test_intent_durable_before_submit(self):
        eng, br, clk, mkt, d = make()
        seen = {}
        orig = br.submit_order
        def spy(body):
            with open(os.path.join(d, "journal.jsonl")) as fh: seen["on_disk"] = body["client_order_id"] in fh.read()
            return orig(body)
        br.submit_order = spy
        self.go(eng, mkt, entry(eng, mkt)); self.assertTrue(seen["on_disk"])

    def test_not_sent_when_delta_send_exceeded(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token)
        orig = eng.journal.append
        def stall(rtype, body):                      # e.g. a slow fsync of SEND_INTENT
            r = orig(rtype, body)
            if rtype == "SEND_INTENT": clk.sleep(11)
            return r
        eng.journal.append = stall
        c = eng.execute(p, a, mkt.quote())
        self.assertEqual(eng.orders[c]["state"], "NOT_SENT"); self.assertEqual(br.calls, [])
        self.assertEqual(eng.ledger.reserved_usd, 0)

    def test_venue_duplicate_coid_refused(self):
        br = StubBroker(F(3000)); body = AlpacaPaperClient.order_body("SL1I-dup", "buy", "0.0001", "50000")
        br.submit_order(body); self.assertEqual(br.submit_order(body)["_http"], 422)

    def test_journal_tamper_detected_and_restart_blocks(self):
        eng, br, clk, mkt, d = make(default="timeout_accepted")
        self.go(eng, mkt, entry(eng, mkt))
        path = os.path.join(d, "journal.jsonl")
        eng2 = Engine(Ledger(F(3000)), Journal(path), br, eng.policy, clk, mkt.bar_t)   # restart
        self.assertTrue(eng2.ambiguous)
        with open(path) as fh: txt = fh.read().replace('"OPERATIONAL_TEST"', '"STRATEGY"', 1)
        with open(path, "w") as fh: fh.write(txt)
        with self.assertRaises(JournalError): Journal(path)

    def test_exit_reason_precedence(self):
        end = T0 + 4 * 3600 * NS
        self.assertEqual(exit_reason(end - 10 * 60 * NS, T0, 100, 90, end, "EXIT"), "E1_SESSION_FLATTEN")
        self.assertEqual(exit_reason(T0 + 4 * 3600 * NS, T0, 100, 99, end + 3600 * NS, "HOLD"), "E2_TIME_STOP")
        self.assertEqual(exit_reason(T0 + 60 * NS, T0, 100, F("98.5"), end, "HOLD"), "E3_SOFT_STOP")
        self.assertEqual(exit_reason(T0 + 60 * NS, T0, 100, 99, end, "EXIT"), "E4_SIGNAL")
        self.assertIsNone(exit_reason(T0 + 60 * NS, T0, 100, 99, end, "HOLD"))


class ModeA(unittest.TestCase):
    def test_mode_a_round_trip_within_15_min(self):
        eng, br, clk, mkt, _ = make()
        r = run_mode_a(eng, mkt, approve=lambda p: p.approval_token, hold_s=120)
        self.assertTrue(r["entered"]); self.assertTrue(r["within_15_min"])
        self.assertEqual(r["closure"]["operationally_closed"], "yes"); self.assertEqual(r["unresolved_exposure"], "no")

    def test_mode_a_exit_zero_fill_retries_and_never_abandons(self):
        eng, br, clk, mkt, _ = make()
        orig = br.submit_order; n = {"x": 0}
        def sub(body):
            if body["side"] == "sell" and n["x"] < 2:
                n["x"] += 1; br.script[body["client_order_id"]] = "zero"
            return orig(body)
        br.submit_order = sub
        r = run_mode_a(eng, mkt, approve=lambda p: p.approval_token)
        self.assertEqual(n["x"], 2); self.assertEqual(r["unresolved_exposure"], "no")

    def test_mode_a_declined_exit_reports_unresolved(self):
        eng, br, clk, mkt, _ = make()
        r = run_mode_a(eng, mkt, approve=lambda p: p.approval_token if p.side == "BUY" else "NO")
        self.assertEqual(r["unresolved_exposure"], "yes"); self.assertEqual(r["closure"]["operationally_closed"], "no")


if __name__ == "__main__":
    unittest.main()
