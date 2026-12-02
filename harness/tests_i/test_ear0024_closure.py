"""EAR-0024 closure falsifiers for Codex's EAR-0023 counterexamples (V1-V8, N2, N3, N4) and the deterministic
negative-control matrix. Offline only: fake Alpaca HTTP venue or stub broker; no socket is opened."""
import dataclasses, json, os, tempfile, time, unittest
from fractions import Fraction as F
from types import SimpleNamespace

from helpers import make, Clock, NS, bound_domain
from fake_alpaca import FakeAlpaca
from test_i4_execution import Mkt, CRED, ASSET, fake_engine, go
from sl_pt_001i import order_transport as OT, mode_a as MA, operational, preflight as PRE
from sl_pt_001i.broker import BrokerReadError
from sl_pt_001i.journal import Journal
from sl_pt_001i.ledger import Ledger
from sl_pt_001i.lifecycle import (Engine, GovernanceRefusal, Policy, freeze_policy_from_account, propose_entry,
                                  smallest_exitable_q)
from sl_pt_001.exact import floor_to

ACCT_NO = "PAFAKE"


def posts(v):
    return [r for r in v.requests if r["method"] == "POST"]


def proposal(eng, mkt):
    eng.clock.sleep(1)
    p = propose_entry("OPERATIONAL_TEST", mkt.quote(), mkt.bar_t(), eng.clock(), eng.ledger.cash_available, eng.policy)
    eng.record_proposal(p)
    return p


def attested_engine(**venue_kw):
    v = FakeAlpaca(**venue_kw)
    broker, t = OT.paper_broker(CRED, connection_factory=v.factory)
    clk = Clock(); mkt = Mkt(clk, v)
    eng = Engine(Ledger(F(0)), Journal(os.path.join(tempfile.mkdtemp(), "j.jsonl")), broker,
                 freeze_policy_from_account("500", "500", ASSET), clk, mkt.bar_t, attested_account=ACCT_NO)
    eng.resume_authority()
    return eng, v, broker, t, clk, mkt


class _Receipts(dict):
    """registry(home) -> a D11 report path holding a receipt for the default fake account."""
    def __missing__(self, home):
        _, rp = bound_domain("fake", home=home)
        self[home] = rp
        return rp


def refused(test, fn, text):
    with test.assertRaises(GovernanceRefusal) as e:
        fn()
    test.assertTrue(any(text in f for f in e.exception.failures), e.exception.failures)
    return e.exception.failures


class CX01_SendGate(unittest.TestCase):
    def _slow(self, eng, v, t, clk, delay_s):
        state = {"armed": False}
        orig_factory = t._factory

        def factory(host, timeout):
            conn = orig_factory(host, timeout); oc = conn.connect

            def connect():
                if state["armed"]:
                    clk.sleep(delay_s); state["armed"] = False
                return oc()
            conn.connect = connect
            return conn
        t._factory = factory
        return state

    def test_expiry_during_connect_is_not_sent(self):                     # Codex V1
        eng, v, broker, t, clk, mkt = attested_engine()
        p = proposal(eng, mkt); a = eng.approve(p, p.approval_token)
        clk.t = a.deadline_ns - NS
        st = self._slow(eng, v, t, clk, 3)

        def quote():
            st["armed"] = True; return mkt.quote()
        coid = eng.execute(p, a, quote)
        self.assertEqual(posts(v), [])                                    # no request bytes under an expired approval
        self.assertEqual(eng.orders[coid]["state"], "NOT_SENT")
        self.assertIn("authorization expired at send", json.dumps(eng.journal.of_type("NOT_SENT")[-1]["body"]))
        self.assertTrue(eng.journal.of_type("SEND_GATE_REFUSED"))
        self.assertFalse(eng.ledger.open_reservations()); self.assertEqual(len(eng.entries), 0)
        refused(self, lambda: eng.execute(p, a, mkt.quote), "CONSUMED")    # fresh approval required
        p2 = proposal(eng, mkt); a2 = eng.approve(p2, p2.approval_token)
        eng.execute(p2, a2, mkt.quote)
        self.assertEqual(len(posts(v)), 1)

    def test_quote_stale_and_send_budget_at_send(self):
        for delay, text in ((16, "quote stale at send"), (11, "delta_send exceeded at send")):
            eng, v, broker, t, clk, mkt = attested_engine()
            p = proposal(eng, mkt); a = eng.approve(p, p.approval_token)
            st = self._slow(eng, v, t, clk, delay)

            def quote():
                st["armed"] = True; return mkt.quote()
            coid = eng.execute(p, a, quote)
            self.assertEqual(posts(v), []); self.assertEqual(eng.orders[coid]["state"], "NOT_SENT")
            self.assertIn(text, json.dumps(eng.journal.of_type("SEND_GATE_REFUSED")[-1]["body"]))

    def test_clock_regression_at_send(self):
        eng, v, broker, t, clk, mkt = attested_engine()
        p = proposal(eng, mkt); a = eng.approve(p, p.approval_token)
        st = self._slow(eng, v, t, clk, -5)

        def quote():
            st["armed"] = True; return mkt.quote()
        eng.execute(p, a, quote)
        self.assertEqual(posts(v), [])
        self.assertIn("clock moved backwards", json.dumps(eng.journal.of_type("SEND_GATE_REFUSED")[-1]["body"]))

    def test_gate_runs_after_connect_before_bytes(self):
        order = []
        eng, v, broker, t, clk, mkt = attested_engine()
        orig_factory = t._factory

        def factory(host, timeout):
            conn = orig_factory(host, timeout); oc, orq = conn.connect, conn.request
            conn.connect = lambda: (order.append("connect"), oc())[1]
            conn.request = lambda m, *x, **k: (order.append(m), orq(m, *x, **k))[1]
            return conn
        t._factory = factory
        p = proposal(eng, mkt); a = eng.approve(p, p.approval_token)
        real = eng.journal.append

        def spy(rtype, body):
            if rtype == "SEND_INTENT":
                order.append("intent")
            return real(rtype, body)
        eng.journal.append = spy
        eng.execute(p, a, mkt.quote)
        i = order.index("intent")
        self.assertEqual(order[i:i + 3], ["intent", "connect", "POST"])


class CX02_AccountContinuity(unittest.TestCase):
    def setUp(self):
        self._receipt = _Receipts()

    def _report(self, d, attested=True, age_s=60):
        pol = freeze_policy_from_account("500", "500", ASSET)
        obs = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - age_s))
        rep = {"verdict": "PREFLIGHT_PASS", "source": "LIVE_READ_ONLY_PAPER", "observed_utc": obs,
               "data": {"account": {"cash": "500", "equity": "500"}, "asset": ASSET, "positions": {"btc_qty": "0"},
                        "execution_readiness": {"operator_account_attested": attested}},
               "proposed_policy": {"digest": pol.digest()}}
        path = os.path.join(d, "preflight_report.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(rep, f)
        return path, pol.digest()

    def test_stale_report_is_refused(self):                              # EAR-0025: the account binding of a live
        d = tempfile.mkdtemp()                                           # report is the private receipt (build_engine)
        path, dig = self._report(d, age_s=25 * 3600)
        with self.assertRaises(SystemExit) as e:
            MA.load_policy(path, dig)
        self.assertIn("older than 24 h", str(e.exception))
        path, dig = self._report(d)
        MA.load_policy(path, dig)

    def _build(self, v, root, registry, attested=ACCT_NO, genesis=None):
        broker, _ = OT.paper_broker(CRED, connection_factory=v.factory)
        rp = self._receipt[registry]                                     # EAR-0025: receipt for the fake account
        return MA.build_engine(freeze_policy_from_account("500", "500", ASSET), broker, Mkt(Clock(), v), root,
                               attested_account=attested, home=registry, genesis=genesis, report_path=rp)

    def test_wrong_or_missing_identity_refused_before_state(self):      # Codex V2 (account side)
        root, reg = tempfile.mkdtemp(), os.path.join(tempfile.mkdtemp(), "r.json")
        refused(self, lambda: self._build(FakeAlpaca(), root, reg, attested="PAOTHER"), "does not match")
        refused(self, lambda: self._build(FakeAlpaca(), root, reg, attested=""), "attestation required")
        v = FakeAlpaca(); orig = v.handle
        v.handle = lambda m, tg, b: ((lambda st, o: (st, {k: x for k, x in o.items() if k != "account_number"}))(*orig(m, tg, b))
                                     if tg.startswith("/v2/account") and m == "GET" and "activities" not in tg else orig(m, tg, b))
        refused(self, lambda: self._build(v, root, reg), "identity unavailable")
        self.assertEqual(os.listdir(root), [])                          # no state selected, created or recovered
        self.assertIsNone(json.load(open(os.path.join(reg, "registry", "registry.json")))["paper"])   # nothing bound

    def test_identity_rechecked_at_presend(self):
        eng, v, broker, t, clk, mkt = attested_engine()
        p = proposal(eng, mkt); a = eng.approve(p, p.approval_token)
        orig = v.handle
        v.handle = lambda m, tg, b: ((lambda st, o: (st, dict(o, account_number="PASWAPPED")))(*orig(m, tg, b))
                                     if m == "GET" and tg.startswith("/v2/account") and "activities" not in tg else orig(m, tg, b))
        refused(self, lambda: eng.execute(p, a, mkt.quote), "does not match the operator-attested account")
        self.assertEqual(posts(v), [])

    def test_same_invocation_found_creates_anchor(self):                 # Codex N2
        eng, v, broker, t, clk, mkt = attested_engine(submit_fault="send")
        coid, *_ = go(eng, mkt)
        v.submit_fault = None
        self.assertEqual(eng.resolve_ambiguous(coid), "FOUND")
        self.assertEqual(eng.continuity_anchors(), {coid: "ord-0001"})
        other = FakeAlpaca()                                             # same number "PAFAKE": continuity must catch it
        b2, _ = OT.paper_broker(CRED, connection_factory=other.factory)
        e2 = Engine(Ledger(F(0)), Journal(eng.journal.path), b2, eng.policy, clk, mkt.bar_t, attested_account=ACCT_NO)
        refused(self, e2.resume_authority, "account continuity not established")

    def test_competing_state_roots_refused(self):                        # Codex N3
        reg = os.path.join(tempfile.mkdtemp(), "r.json"); v = FakeAlpaca()
        one = self._build(v, tempfile.mkdtemp(), reg)
        self.assertEqual(one.authority, "ACTIVE")
        refused(self, lambda: self._build(v, tempfile.mkdtemp(), reg), "another paper state root is registered")
        with open(os.path.join(reg, "registry", "registry.json"), encoding="utf-8") as f:
            self.assertNotIn('"fake"', f.read())                        # EAR-0025: a commitment, never the raw id

    def test_genesis_balances_must_match_report(self):
        reg = os.path.join(tempfile.mkdtemp(), "r.json")
        refused(self, lambda: self._build(FakeAlpaca(cash="3000"), tempfile.mkdtemp(), reg, genesis=("500", "0")),
                "GENESIS")
        reg2 = os.path.join(tempfile.mkdtemp(), "r.json")
        self.assertEqual(self._build(FakeAlpaca(), tempfile.mkdtemp(), reg2, genesis=("500", "0")).authority, "ACTIVE")

    def test_identity_checked_before_any_recovery_query(self):
        eng, v, broker, t, clk, mkt = attested_engine(submit_fault="lost")
        coid, *_ = go(eng, mkt)
        self.assertIn(coid, eng.ambiguous)
        v.submit_fault = None; n = len(v.requests)
        e2 = Engine(Ledger(F(0)), Journal(eng.journal.path), broker, eng.policy, clk, mkt.bar_t, attested_account="PAOTHER")
        refused(self, e2.resume_authority, "does not match")
        self.assertFalse([r for r in v.requests[n:] if "by_client_order_id" in r["target"]])   # no recovery query
        self.assertFalse([r for r in e2.journal.records[len(eng.journal.records):] if r["type"] == "AMBIGUOUS_RESOLVED"])


class CX03_Reconciliation(unittest.TestCase):
    def test_unavailable_history_never_completes(self):                  # Codex V3
        eng, v, broker, t, clk, mkt = fake_engine()
        eng.broker.list_all_orders = lambda *a, **kw: {"_http": None, "error": "synthetic failure"}
        out = operational.run_mode_a(eng, mkt, lambda p: p.approval_token)
        self.assertEqual(out["milestone"], "ROUND_TRIP_EXECUTED_UNRECONCILED")
        c = out["closure"]
        self.assertEqual((c["operationally_closed"], c["entries_permitted"]), ("no", "no"))
        self.assertTrue(any("L-3 order history unavailable" in x for x in c["reconciliation_failures"]))
        p = proposal(eng, mkt); a = eng.approve(p, p.approval_token)
        refused(self, lambda: eng.execute(p, a, mkt.quote), "last reconciliation did not pass")

    def test_invalid_rows_fail_reconciliation(self):
        eng, v, broker, t, clk, mkt = fake_engine()
        eng.broker.list_all_orders = lambda *a, **kw: ["not-an-order"]
        self.assertTrue(any("invalid" in x for x in eng.reconcile()))


class CX04_Approval(unittest.TestCase):
    def test_declined_proposal_cannot_be_approved(self):                 # Codex V8 (decline)
        eng, broker, clk, mkt, _ = make()
        p = proposal(eng, mkt); eng.decline(p)
        refused(self, lambda: eng.approve(p, p.approval_token), "declined")
        self.assertEqual(broker.calls, [])

    def test_unused_authorization_dies_with_its_invocation(self):        # Codex V8 (restart)
        eng, broker, clk, mkt, _ = make()
        p = proposal(eng, mkt); a = eng.approve(p, p.approval_token)
        e2 = Engine(Ledger(F(0)), Journal(eng.journal.path), broker, eng.policy, clk, mkt.bar_t)
        self.assertEqual(e2.auth_state[a.auth_id], "KILLED")
        self.assertTrue(any(r["body"]["auth_id"] == a.auth_id for r in e2.journal.of_type("AUTHORIZATION_KILLED")))
        e2.resume_authority()
        refused(self, lambda: e2.execute(p, a, mkt.quote), "KILLED")
        refused(self, lambda: e2.approve(p, p.approval_token), "prior invocation")
        self.assertEqual(broker.calls, [])

    def test_prior_durable_intent_is_never_resubmitted(self):
        eng, v, broker, t, clk, mkt = attested_engine(submit_fault="send")
        coid, *_ = go(eng, mkt)
        v.submit_fault = None
        e2 = Engine(Ledger(F(0)), Journal(eng.journal.path), broker, eng.policy, clk, mkt.bar_t, attested_account=ACCT_NO)
        e2.resume_authority()                                            # resolved by COID query, not by resending
        self.assertEqual(len(posts(v)), 1)
        self.assertEqual(e2.journal.of_type("AMBIGUOUS_RESOLVED")[-1]["body"]["finding"], "FOUND_ON_RECOVERY")


class CX05_FillEvidenceAndSize(unittest.TestCase):
    def test_terminal_zero_with_failed_fill_reads_stays_unresolved(self):    # Codex V4
        eng, broker, clk, mkt, _ = make(default="zero")

        def fills_unavailable():
            raise BrokerReadError("synthetic fill read failure")
        broker.get_fills = fills_unavailable
        p = proposal(eng, mkt); a = eng.approve(p, p.approval_token); coid = eng.execute(p, a, mkt.quote)
        out = None
        for _ in range(eng.policy.fill_verify_attempts + 2):
            out = eng.settle(coid)
        self.assertEqual(out, "FILLS_UNVERIFIED")
        self.assertTrue(eng.ledger.open_reservations()); self.assertEqual(eng.exposure_state(), "UNRESOLVED")
        self.assertFalse(eng.journal.of_type("TERMINAL"))

    def test_recovery_needs_fill_evidence(self):
        eng, v, broker, t, clk, mkt = attested_engine(submit_fault="send")
        coid, *_ = go(eng, mkt)
        v.submit_fault = None
        b2, _ = OT.paper_broker(CRED, connection_factory=v.factory)
        b2.get_fills = lambda: (_ for _ in ()).throw(BrokerReadError("synthetic"))
        e2 = Engine(Ledger(F(0)), Journal(eng.journal.path), b2, eng.policy, clk, mkt.bar_t, attested_account=ACCT_NO)
        refused(self, e2.resume_authority, "unresolved AMBIGUOUS")
        self.assertTrue(e2.journal.of_type("RECOVERY_FILLS_UNVERIFIED"))

    def test_smallest_exitable_on_grid(self):                             # Codex V5 and a grid of cases
        cases = [("0.0015", "0.001"), ("0.0001", "0.0001"), ("0.000016919", "0.000000001"), ("0.00012", "0.0001"),
                 ("0.001", "0.0003"), ("5", "2")]
        for mn, inc in cases:
            pol = dataclasses.replace(Policy(), min_order_size=F(mn), qty_increment=F(inc))
            q = smallest_exitable_q(pol)
            held = q * (1 - pol.f_res)
            self.assertEqual(q % pol.qty_increment, 0, (mn, inc))
            self.assertGreaterEqual(floor_to(held, pol.qty_increment), pol.min_order_size, (mn, inc))
            self.assertGreater(Ledger(0, held).sellable_qty(pol.min_order_size, pol.qty_increment), 0, (mn, inc))
            smaller = q - pol.qty_increment                              # and it is the smallest such size
            self.assertLess(floor_to(smaller * (1 - pol.f_res), pol.qty_increment), pol.min_order_size, (mn, inc))


class CX07_DescriptiveEvidence(unittest.TestCase):
    def test_invalid_retrieval_reports_in_window_count(self):            # Codex N4: pins bars_retrieved
        start, end = "2026-11-29T00:00:00Z", "2026-11-29T00:01:00Z"
        t = PRE.parse_rfc3339_ns(start); sym = "BTC/USD"
        bar = {"o": 100, "h": 110, "l": 90, "c": 100, "v": 1}
        captured = {"bars": {sym: [dict(bar, t_ns=t), dict(bar, t_ns=t - 60 * NS)]}, "conflicts": [], "invalid": []}
        scan = {"interval": [start, end], "timing": {"information_cutoff_ns": str(t)},
                "scan": {"population": [{"symbol": sym, "metrics": {"rv30_bps": 1}}]}}
        orig = PRE._fetch_bars
        PRE._fetch_bars = lambda *a: (captured, "COMPLETE")
        try:
            r = PRE.retro_volatility(SimpleNamespace(responses=[]), scan, sym, t)
        finally:
            PRE._fetch_bars = orig
        self.assertEqual((r["result"], r["bars_retrieved"]), ("RETRIEVAL_INVALID", 1))


class NegativeControlMatrix(unittest.TestCase):
    """Deterministic refusal evidence (Gemini F-04 as relayed in EAR-0024 §IV): every governance refusal below is
    triggered on the fake Alpaca HTTP venue and must leave ZERO order requests at the venue and a journal record."""

    def test_matrix(self):
        rows = []

        def control(name, setup, text):
            eng, v, broker, t, clk, mkt = attested_engine()
            n0 = len(eng.journal.records)
            fn = setup(eng, v, clk, mkt)
            with self.assertRaises(GovernanceRefusal) as e:
                fn()
            ok = any(text in f for f in e.exception.failures)
            rows.append((name, ok, len(posts(v)), len(eng.journal.records) > n0))
            self.assertTrue(ok, (name, e.exception.failures)); self.assertEqual(posts(v), [], name)

        def wrong_token(eng, v, clk, mkt):
            p = proposal(eng, mkt); return lambda: eng.approve(p, "APPROVE 000000000000")

        def late(eng, v, clk, mkt):
            p = proposal(eng, mkt); clk.sleep(91); return lambda: eng.approve(p, p.approval_token)

        def declined(eng, v, clk, mkt):
            p = proposal(eng, mkt); eng.decline(p); return lambda: eng.approve(p, p.approval_token)

        def transfer(eng, v, clk, mkt):
            p = proposal(eng, mkt); a = eng.approve(p, p.approval_token)
            p2 = dataclasses.replace(p, q=p.q * 2); eng.record_proposal(p2)
            return lambda: eng.execute(p2, a, mkt.quote)

        def stale_quote(eng, v, clk, mkt):
            p = proposal(eng, mkt); a = eng.approve(p, p.approval_token)
            from sl_pt_001i.lifecycle import Quote
            q = mkt.quote(); return lambda: eng.execute(p, a, lambda: Quote(q.bid, q.ask, clk() - 16 * NS))

        def account_swap(eng, v, clk, mkt):
            p = proposal(eng, mkt); a = eng.approve(p, p.approval_token)
            eng.attested_account = "PAOTHER"; return lambda: eng.execute(p, a, mkt.quote)

        def open_order(eng, v, clk, mkt):
            p = proposal(eng, mkt); a = eng.approve(p, p.approval_token)
            v.history.append({"id": "x", "client_order_id": "manual", "symbol": "BTC/USD", "status": "new"})
            return lambda: eng.execute(p, a, mkt.quote)

        def failed_reconcile(eng, v, clk, mkt):
            eng.journal.append("RECONCILE", {"ok": "no", "failures": ["synthetic"]})
            p = proposal(eng, mkt); a = eng.approve(p, p.approval_token)
            return lambda: eng.execute(p, a, mkt.quote)

        for name, setup, text in (("wrong token", wrong_token, "does not match"), ("late approval", late, "deadline"),
                                  ("declined proposal", declined, "declined"),
                                  ("authorization moved to a changed proposal", transfer, "different proposal"),
                                  ("stale quote at pre-send", stale_quote, "quote stale"),
                                  ("account differs at pre-send", account_swap, "operator-attested"),
                                  ("open order at the venue", open_order, "open orders"),
                                  ("failed last reconciliation", failed_reconcile, "last reconciliation")):
            control(name, setup, text)
        self.assertEqual(len(rows), 8)
        self.assertTrue(all(ok and sent == 0 and journaled for _, ok, sent, journaled in rows), rows)


if __name__ == "__main__":
    unittest.main()
