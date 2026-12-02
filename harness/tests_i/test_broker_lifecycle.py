import os, unittest
from fractions import Fraction as F
from helpers import make, Clock, Market, T0, NS
from sl_pt_001i import broker as B
from sl_pt_001i.broker import guard, EndpointRefused, AlpacaPaperClient, NotAuthorized, redact, StubBroker, classify_submit
from sl_pt_001i.ledger import Ledger, LedgerDiscrepancy, LedgerHalted
from sl_pt_001i.journal import Journal, JournalError
from sl_pt_001i.lifecycle import (propose_entry, propose_exit, GovernanceRefusal, Policy, Quote, exit_reason, Engine,
                                  Authorization, smallest_exitable_q, reservation_for)
from sl_pt_001i.operational import run_mode_a


def entry(eng, mkt, mode="OPERATIONAL_TEST", **kw):
    eng.clock.sleep(1)                     # distinct proposals; identical ones share an id (one authorization each)
    p = propose_entry(mode, mkt.quote(), mkt.bar_t(), eng.clock(), eng.ledger.cash_available, eng.policy, **kw)
    eng.record_proposal(p); return p


def exitp(eng, mkt):
    eng.clock.sleep(1)
    p = propose_exit("OPERATIONAL_TEST", mkt.quote(), mkt.bar_t(), eng.clock(), eng.ledger.btc_available, eng.policy,
                     "OPERATIONAL_EXIT")
    eng.record_proposal(p); return p


def go(eng, mkt, p):
    a = eng.approve(p, p.approval_token); return eng.execute(p, a, mkt.quote), a


def kills(test, eng, p, a, quote_source, text):
    with test.assertRaises(GovernanceRefusal) as e:
        eng.execute(p, a, quote_source)
    test.assertTrue(any(text in f for f in e.exception.failures), e.exception.failures)
    return e.exception.failures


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
        with self.assertRaises(NotAuthorized):
            AlpacaPaperClient().get_account()
        spy = AlpacaPaperClient(transport=lambda *a: calls.append(a) or {})
        saved = B.PAPER_HOST
        try:
            B.PAPER_HOST = "api.alpaca.markets"
            with self.assertRaises(EndpointRefused):
                spy.get_account()
        finally:
            B.PAPER_HOST = saved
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
        self.assertEqual(L.reserved_usd, F("100.25") - F("75.18"))
        L.release("a", "TERMINAL:canceled"); self.assertEqual(L.reserved_usd, 0)

    def test_idempotent_fill_and_overfill_halts(self):
        L = Ledger(F(3000)); L.reserve_buy("a", F("0.001"), F(50000))
        self.assertTrue(L.apply_fill("a", "f1", F("0.001"), F(50000)))
        self.assertFalse(L.apply_fill("a", "f1", F("0.001"), F(50000)))
        with self.assertRaises(LedgerDiscrepancy): L.apply_fill("a", "f2", F("0.0001"), F(50000))
        with self.assertRaises(LedgerHalted): L.reserve_buy("b", F("0.001"), F(50000))

    def test_one_unreleased_reservation_and_cash_check(self):
        L = Ledger(F(100)); L.reserve_buy("a", F("0.001"), F(50000))
        with self.assertRaises(ValueError): L.reserve_buy("b", F("0.0001"), F(50000))
        with self.assertRaises(ValueError): Ledger(F(10)).reserve_buy("a", F("0.001"), F(50000))


# ---------------- I1-G01..G07 falsifiers
class G01_NoReleaseOnSingle404(unittest.TestCase):
    def test_single_404_keeps_reservation_and_blocks(self):
        eng, br, clk, mkt, _ = make(default=("hidden", 1))           # accepted+filled; first query 404
        c, _ = go(eng, mkt, entry(eng, mkt))
        R = eng.ledger.reserved_usd
        self.assertEqual(eng.resolve_ambiguous(c), "PENDING")          # ONE 404: nothing released
        self.assertEqual(eng.ledger.reserved_usd, R); self.assertIn(c, eng.ambiguous)
        self.assertEqual(eng.resolve_ambiguous(c), "FOUND")            # order was real
        self.assertEqual(eng.orders[c]["outcome"], "FULL"); self.assertEqual(eng.reconcile(), [])

    def test_not_found_requires_count_span_listing_and_state(self):
        eng, br, clk, mkt, _ = make(default="timeout_lost")
        c, _ = go(eng, mkt, entry(eng, mkt))
        for _ in range(3):
            self.assertEqual(eng.resolve_ambiguous(c), "PENDING")      # 3 quick 404s: span < 60 s
        clk.sleep(61)
        self.assertEqual(eng.resolve_ambiguous(c), "ABSENCE_EVIDENCED")
        self.assertGreater(eng.ledger.reserved_usd, 0); self.assertIn(c, eng.ambiguous)       # absence alone: held
        self.assertEqual(eng.record_incident_disposition(c, "founder: absence reviewed"), "HELD")   # I4-G01
        self.assertGreater(eng.ledger.reserved_usd, 0); self.assertEqual(eng.exposure_state(), "UNRESOLVED")

    def test_count_requirement_independent_of_span(self):
        eng, br, clk, mkt, _ = make(default="timeout_lost")
        c, _ = go(eng, mkt, entry(eng, mkt))
        clk.sleep(61); self.assertEqual(eng.resolve_ambiguous(c), "PENDING")    # 1 query, span satisfied vacuously
        clk.sleep(61); self.assertEqual(eng.resolve_ambiguous(c), "PENDING")    # 2 queries, span 61 s: count short
        self.assertGreater(eng.ledger.reserved_usd, 0)
        clk.sleep(1); self.assertEqual(eng.resolve_ambiguous(c), "ABSENCE_EVIDENCED")   # 3rd query completes evidence

    def test_404s_contradicted_by_listing_stay_pending(self):
        eng, br, clk, mkt, _ = make(default=("hidden", 99))
        c, _ = go(eng, mkt, entry(eng, mkt))
        br.hidden[c] = 99; br.list_all_orders = lambda **k: list(br.orders.values())   # listing shows the order
        for _ in range(4):
            eng.resolve_ambiguous(c); clk.sleep(30)
        self.assertEqual(eng.resolve_ambiguous(c), "PENDING"); self.assertGreater(eng.ledger.reserved_usd, 0)


class G02_VenueFillsExceedLocal(unittest.TestCase):
    def test_over_report_halts_without_release(self):
        eng, br, clk, mkt, _ = make(default="over_report")
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token)
        c = eng.execute(p, a, mkt.quote)
        self.assertEqual(eng.orders[c]["state"], "SETTLING")            # I-4: re-read fills first (activity lag)
        with self.assertRaises(LedgerDiscrepancy):
            for _ in range(eng.policy.fill_verify_attempts): eng.settle(c)
        self.assertTrue(eng.ledger.open_reservations())                # not released
        p2 = entry(eng, mkt); a2 = eng.approve(p2, p2.approval_token)
        kills(self, eng, p2, a2, mkt.quote, "ledger halted")

    def test_decrease_halts(self):
        eng, br, clk, mkt, _ = make(default="shrink")
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token)
        with self.assertRaises(LedgerDiscrepancy): eng.execute(p, a, mkt.quote)


class G03_DustIsNotFlat(unittest.TestCase):
    def test_fee_in_btc_leaves_dust_not_flat(self):
        pol = Policy(f_res=F("0.0025"))
        eng, br, clk, mkt, _ = make(fee_rate=F("0.0025"), fee_in_btc=True, policy=pol)
        p = entry(eng, mkt); go(eng, mkt, p)
        self.assertEqual(eng.ledger.position_state(pol.min_order_size, pol.qty_increment), "SELLABLE")
        clk.sleep(120); go(eng, mkt, exitp(eng, mkt))
        st = eng.closure()
        self.assertEqual(st["position_state"], "DUST"); self.assertEqual(st["operationally_closed"], "no")
        self.assertNotEqual(st["dust_btc"], "0")

    def test_dust_blocks_entry_until_acknowledged(self):
        eng, br, clk, mkt, _ = make(fee_rate=F("0.0025"), fee_in_btc=True)
        go(eng, mkt, entry(eng, mkt)); clk.sleep(60); go(eng, mkt, exitp(eng, mkt))
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token)
        kills(self, eng, p, a, mkt.quote, "not flat before entry (DUST)")
        eng.acknowledge_dust("founder DUST_ACK")                              # recorded ...
        p2 = entry(eng, mkt); a2 = eng.approve(p2, p2.approval_token)
        kills(self, eng, p2, a2, mkt.quote, "not flat before entry (DUST)")    # ... but entries stay blocked (I4-G03)

    def test_minimum_entry_is_exitable_after_btc_fee(self):
        pol = Policy()
        q = smallest_exitable_q(pol)
        self.assertGreaterEqual(q * (1 - pol.f_res), pol.min_order_size); self.assertEqual(q % pol.qty_increment, 0)
        self.assertLess(pol.min_order_size * (1 - pol.f_res), pol.min_order_size)   # min itself is NOT exitable


class G04_RecordedAuthorizationOnly(unittest.TestCase):
    def test_fabricated_authorization_refused(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt)
        fake = Authorization("f" * 64, p.proposal_id, clk(), clk() + 90 * NS, "founder", eng.policy.digest())
        with self.assertRaises(GovernanceRefusal) as e: eng.execute(p, fake, mkt.quote)
        self.assertIn("not recorded", e.exception.failures[0]); self.assertEqual(br.calls, [])

    def test_killed_authorization_cannot_be_reused(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token)
        kills(self, eng, p, a, lambda: Quote(mkt.bid, mkt.ask, clk() - 16 * NS), "quote stale")
        with self.assertRaises(GovernanceRefusal) as e: eng.execute(p, a, mkt.quote)   # fresh quote now
        self.assertIn("KILLED", e.exception.failures[0]); self.assertEqual(br.calls, [])

    def test_consumed_authorization_cannot_be_reused_and_one_per_proposal(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt); c, a = go(eng, mkt, p)
        with self.assertRaises(GovernanceRefusal) as e: eng.execute(p, a, mkt.quote)
        self.assertIn("CONSUMED", e.exception.failures[0])
        with self.assertRaises(GovernanceRefusal): eng.approve(p, p.approval_token)

    def test_unrecorded_proposal_and_wrong_token_and_late(self):
        eng, br, clk, mkt, _ = make()
        p = propose_entry("OPERATIONAL_TEST", mkt.quote(), mkt.bar_t(), clk(), eng.ledger.cash_available, eng.policy)
        with self.assertRaises(GovernanceRefusal): eng.approve(p, p.approval_token)          # not recorded
        eng.record_proposal(p)
        with self.assertRaises(GovernanceRefusal): eng.approve(p, "APPROVE " + "0" * 12)
        clk.sleep(91)
        with self.assertRaises(GovernanceRefusal): eng.approve(p, p.approval_token)

    def test_expiry_checked_after_blocking_broker_calls(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token)
        clk.sleep(80)
        orig = br.get_account
        def slow():
            clk.sleep(15); return orig()                              # blocking call crosses the deadline
        br.get_account = slow
        kills(self, eng, p, a, mkt.quote, "authorization expired")
        self.assertEqual([x for x in br.calls if x[0] == "submit"], [])

    def test_quote_fetched_after_blocking_calls(self):
        eng, br, clk, mkt, _ = make()
        order = []
        orig = br.get_positions
        br.get_positions = lambda: order.append("broker") or orig()
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token)
        eng.execute(p, a, lambda: order.append("quote") or mkt.quote())
        self.assertEqual(order[:2], ["broker", "quote"])


class G05_RestartRequiresReconciliation(unittest.TestCase):
    def test_new_engine_starts_suspended(self):
        eng, br, clk, mkt, _ = make(resume=False)
        self.assertEqual(eng.authority, "SUSPENDED")
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token)
        kills(self, eng, p, a, mkt.quote, "SUSPENDED"); self.assertEqual(br.calls, [])

    def test_restart_with_unresolved_intent_refuses_authority_until_resolved(self):
        eng, br, clk, mkt, d = make(default="timeout_lost")                  # never positively reported
        go(eng, mkt, entry(eng, mkt))
        path = os.path.join(d, "journal.jsonl")
        eng2 = Engine(Ledger(F(0)), Journal(path), br, eng.policy, clk, mkt.bar_t)
        self.assertTrue(eng2.ambiguous)
        with self.assertRaises(GovernanceRefusal): eng2.resume_authority()
        self.assertEqual(eng2.authority, "SUSPENDED")

    def test_resume_restores_ledger_from_broker_not_stale_local(self):
        eng, br, clk, mkt, d = make()
        go(eng, mkt, entry(eng, mkt))
        br.cash += 7                                                   # external change at the broker
        eng2 = Engine(Ledger(F(3000)), Journal(os.path.join(d, "journal.jsonl")), br, eng.policy, clk, mkt.bar_t)
        eng2.resume_authority()
        self.assertEqual((eng2.ledger.cash, eng2.ledger.held_btc), (br.cash, br.btc))

    def test_resume_refused_with_open_broker_order(self):
        eng, br, clk, mkt, _ = make(resume=False)
        br.orders["X"] = {"id": "X", "client_order_id": "ext", "status": "new", "filled_qty": "0"}
        with self.assertRaises(GovernanceRefusal): eng.resume_authority()

    def test_journal_tamper_detected(self):
        eng, br, clk, mkt, d = make()
        go(eng, mkt, entry(eng, mkt))
        path = os.path.join(d, "journal.jsonl")
        with open(path) as fh: txt = fh.read().replace('"OPERATIONAL_TEST"', '"STRATEGY"', 1)
        with open(path, "w") as fh: fh.write(txt)
        with self.assertRaises(JournalError): Journal(path)


class G06_PresendFlatReservationLimits(unittest.TestCase):
    def test_flat_before_entry(self):
        eng, br, clk, mkt, _ = make()
        go(eng, mkt, entry(eng, mkt))
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token)
        kills(self, eng, p, a, mkt.quote, "not flat before entry (SELLABLE)")

    def test_reservation_must_equal_request_derived(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt); p.R = p.R - F("0.01")                     # tampered proposal R
        eng.record_proposal(p); a = eng.approve(p, p.approval_token)
        kills(self, eng, p, a, mkt.quote, "request-derived reservation")

    def test_entry_caps_daily_loss_and_session_cutoff(self):
        pol = Policy(max_entries_per_session=1)
        eng, br, clk, mkt, _ = make(policy=pol)
        go(eng, mkt, entry(eng, mkt)); clk.sleep(60); go(eng, mkt, exitp(eng, mkt))
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token)
        kills(self, eng, p, a, mkt.quote, "session entry cap (R19)")
        eng2, br2, clk2, mkt2, _ = make()
        eng2.realized.append((clk2(), F(-15)))
        p = entry(eng2, mkt2); a = eng2.approve(p, p.approval_token)
        kills(self, eng2, p, a, mkt2.quote, "daily loss stop (R20)")
        eng3, br3, clk3, mkt3, _ = make()
        eng3.session_end_ns = clk3() + 20 * 60 * NS
        p = entry(eng3, mkt3); a = eng3.approve(p, p.approval_token)
        kills(self, eng3, p, a, mkt3.quote, "entry cutoff before session end (R17)")

    def test_stale_band_superseded_equity_r7_exitflat_broker_mismatch(self):
        eng, br, clk, mkt, _ = make()
        for qs, text in [(lambda: Quote(mkt.bid, mkt.ask, clk() - 16 * NS), "quote stale (R4)"),
                         (lambda: Quote(F(60000), F(60010), clk()), "limit outside band (R5)")]:
            p = entry(eng, mkt); a = eng.approve(p, p.approval_token); kills(self, eng, p, a, qs, text)
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token); mkt.bar += 300 * NS
        kills(self, eng, p, a, mkt.quote, "decision bar superseded")
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token); br.cash -= 1
        kills(self, eng, p, a, mkt.quote, "broker cash differs from ledger"); br.cash += 1
        self.assertEqual([x for x in br.calls if x[0] == "submit"], [])
        eng2, *_r, mkt2, _d = make(cash="2000")
        p = entry(eng2, mkt2); a = eng2.approve(p, p.approval_token)
        kills(self, eng2, p, a, mkt2.quote, "equity below buy gate (R12)")
        eng3, br3, clk3, mkt3, _ = make()
        p = entry(eng3, mkt3, mode="STRATEGY", target_notional=F(1000)); self.assertLessEqual(p.R, F(150))
        bad = propose_exit("OPERATIONAL_TEST", mkt3.quote(), mkt3.bar_t(), clk3(), F("0.001"), eng3.policy, "OPERATIONAL_EXIT")
        eng3.record_proposal(bad); a = eng3.approve(bad, bad.approval_token)
        kills(self, eng3, bad, a, mkt3.quote, "EXIT without sellable exposure (R15)")


class G07_RejectionVsUncertainty(unittest.TestCase):
    def test_classifier(self):
        self.assertEqual(classify_submit({"_http": 200, "id": "O1", "status": "new"}), "ACCEPTED")
        self.assertEqual(classify_submit({"_http": 422, "code": 42210000, "message": "qty too small"}), "REJECTED")
        self.assertEqual(classify_submit({"_http": 422, "message": "qty too small"}), "UNCERTAIN")   # no recognised code
        self.assertEqual(classify_submit({"_http": 422, "code": 42210000, "message": "client_order_id must be unique"}), "UNCERTAIN")
        for r in ({"_http": 500, "message": "x"}, {"_http": 429, "message": "slow"}, "<html>", None, {"_http": 200}):
            self.assertEqual(classify_submit(r), "UNCERTAIN", r)

    def test_definitive_rejection_releases(self):
        eng, br, clk, mkt, _ = make(default="reject_422")
        c, _ = go(eng, mkt, entry(eng, mkt))
        self.assertEqual(eng.orders[c]["state"], "REJECTED"); self.assertEqual(eng.ledger.reserved_usd, 0)
        self.assertFalse(eng.ambiguous)

    def test_server_error_and_malformed_are_ambiguous_not_released(self):
        for sc in ("http_500", "malformed"):
            eng, br, clk, mkt, _ = make(default=sc)
            c, _ = go(eng, mkt, entry(eng, mkt))
            self.assertEqual(eng.orders[c]["state"], "AMBIGUOUS", sc); self.assertGreater(eng.ledger.reserved_usd, 0)
            self.assertEqual(eng.resolve_ambiguous(c), "FOUND")       # the order had actually filled
            self.assertEqual(eng.reconcile(), [])

    def test_connection_refused_is_not_sent(self):
        eng, br, clk, mkt, _ = make(default="conn_refused")
        c, _ = go(eng, mkt, entry(eng, mkt))
        self.assertEqual(eng.orders[c]["state"], "NOT_SENT"); self.assertEqual(eng.ledger.reserved_usd, 0)

    def test_duplicate_coid_response_is_ambiguous(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token)
        coid = "SL1I-" + a.auth_id[:32]
        br.submit_order = lambda body, **kw: {"_http": 422, "message": "client_order_id must be unique"}
        eng.execute(p, a, mkt.quote)
        self.assertIn(coid, eng.ambiguous); self.assertGreater(eng.ledger.reserved_usd, 0)


class Lifecycle(unittest.TestCase):
    def test_full_round_trip_operational_closure_not_accounting_final(self):
        eng, br, clk, mkt, _ = make()
        c1, _ = go(eng, mkt, entry(eng, mkt)); self.assertEqual(eng.orders[c1]["outcome"], "FULL")
        clk.sleep(120); c2, _ = go(eng, mkt, exitp(eng, mkt)); self.assertEqual(eng.orders[c2]["outcome"], "FULL")
        st = eng.closure()
        self.assertEqual((st["operationally_closed"], st["accounting_final"], st["position_state"]), ("yes", "no", "FLAT"))
        self.assertEqual(st["reconciliation_failures"], [])

    def test_partial_zero_reject_and_duplicate_fill(self):
        eng, br, clk, mkt, _ = make(default=("partial", "0.5"))
        p = entry(eng, mkt, mode="STRATEGY", target_notional=F(100)); c, _ = go(eng, mkt, p)
        self.assertEqual(eng.orders[c]["outcome"], "PARTIAL"); self.assertEqual(eng.ledger.held_btc, p.q / 2)
        self.assertEqual(eng.reconcile(), [])
        for sc in ("zero", "reject"):
            e2, b2, c2, m2, _ = make(default=sc)
            k, _ = go(e2, m2, entry(e2, m2))
            self.assertEqual(e2.orders[k]["outcome"], "ZERO"); self.assertEqual(e2.ledger.reserved_usd, 0)
        e3, b3, c3, m3, _ = make(default="dup_fill")
        p = entry(e3, m3); go(e3, m3, p)
        self.assertEqual(e3.ledger.held_btc, p.q); self.assertEqual(len(e3.journal.of_type("FILL_DUPLICATE_IGNORED")), 1)

    def test_intent_durable_before_submit_and_delta_send(self):
        eng, br, clk, mkt, d = make()
        seen = {}; orig = br.submit_order
        def spy(body, **kw):
            with open(os.path.join(d, "journal.jsonl")) as fh: seen["on_disk"] = body["client_order_id"] in fh.read()
            return orig(body)
        br.submit_order = spy
        go(eng, mkt, entry(eng, mkt)); self.assertTrue(seen["on_disk"])
        eng2, br2, clk2, mkt2, _ = make()
        oj = eng2.journal.append
        def stall(rtype, body):
            r = oj(rtype, body)
            if rtype == "SEND_INTENT": clk2.sleep(11)
            return r
        eng2.journal.append = stall
        c, _ = go(eng2, mkt2, entry(eng2, mkt2))
        self.assertEqual(eng2.orders[c]["state"], "NOT_SENT"); self.assertEqual([x for x in br2.calls if x[0] == "submit"], [])

    def test_exit_reason_precedence(self):
        end = T0 + 4 * 3600 * NS
        self.assertEqual(exit_reason(end - 10 * 60 * NS, T0, 100, 90, end, "EXIT"), "E1_SESSION_FLATTEN")
        self.assertEqual(exit_reason(T0 + 4 * 3600 * NS, T0, 100, 99, end + 3600 * NS, "HOLD"), "E2_TIME_STOP")
        self.assertEqual(exit_reason(T0 + 60 * NS, T0, 100, F("98.5"), end, "HOLD"), "E3_SOFT_STOP")
        self.assertEqual(exit_reason(T0 + 60 * NS, T0, 100, 99, end, "EXIT"), "E4_SIGNAL")
        self.assertIsNone(exit_reason(T0 + 60 * NS, T0, 100, 99, end, "HOLD"))


class ModeA(unittest.TestCase):
    def test_round_trip_120s_within_15_min(self):
        eng, br, clk, mkt, _ = make()
        r = run_mode_a(eng, mkt, approve=lambda p: p.approval_token, hold_s=120)
        self.assertTrue(r["entered"]); self.assertTrue(r["within_target_15_min"])
        self.assertEqual(r["closure"]["operationally_closed"], "yes")

    def test_every_exit_attempt_needs_approval_and_exposure_not_abandoned(self):
        eng, br, clk, mkt, _ = make()
        orig = br.submit_order; n = {"zero": 0}; asked = []
        def sub(body, **kw):
            if body["side"] == "sell" and n["zero"] < 2:
                n["zero"] += 1; br.script[body["client_order_id"]] = "zero"
            return orig(body)
        br.submit_order = sub
        r = run_mode_a(eng, mkt, approve=lambda p: asked.append(p.side) or p.approval_token)
        self.assertEqual(asked, ["BUY", "EXIT", "EXIT", "EXIT"]); self.assertEqual(r["closure"]["position_state"], "FLAT")

    def test_declined_exit_reports_unresolved_exposure(self):
        eng, br, clk, mkt, _ = make()
        r = run_mode_a(eng, mkt, approve=lambda p: p.approval_token if p.side == "BUY" else "DECLINE", max_exit_attempts=3)
        self.assertEqual(r["closure"]["unresolved_exposure"], "yes"); self.assertEqual(r["closure"]["operationally_closed"], "no")
        self.assertEqual(len(eng.journal.of_type("DECLINED")), 3)

    def test_suspended_engine_refuses_mode_a(self):
        eng, br, clk, mkt, _ = make(resume=False)
        with self.assertRaises(GovernanceRefusal): run_mode_a(eng, mkt, approve=lambda p: p.approval_token)


if __name__ == "__main__":
    unittest.main()
