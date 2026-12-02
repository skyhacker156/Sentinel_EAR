"""EAR-0025 closure falsifiers: Codex's EAR-0024 counterexamples (send at the socket boundary, equal-balance
cross-account GENESIS, competing roots and registry override, incomplete HTTP 200 history, duplicate half fill)
with positive controls that reach the exercised paths. Offline only: fake venues and fake sockets."""
import http.client, json, os, shutil, tempfile, unittest
from fractions import Fraction as F
from unittest import mock

from helpers import Clock, NS, make, bound_domain
from fake_alpaca import FakeAlpaca
from test_i4_execution import Mkt, CRED, ASSET, fake_engine, go
from sl_pt_001i import order_transport as OT, mode_a as MA, operational, binding as BD
from sl_pt_001i.journal import Journal
from sl_pt_001i.ledger import Ledger
from sl_pt_001i.lifecycle import Engine, GovernanceRefusal, freeze_policy_from_account, propose_entry, unique_fills


def posts(v):
    return [r for r in v.requests if r["method"] == "POST"]


def refused(test, fn, text):
    with test.assertRaises(GovernanceRefusal) as e:
        fn()
    test.assertTrue(any(text in f for f in e.exception.failures), e.exception.failures)
    return e.exception.failures


def proposal(eng, mkt):
    eng.clock.sleep(1)
    p = propose_entry("OPERATIONAL_TEST", mkt.quote(), mkt.bar_t(), eng.clock(), eng.ledger.cash_available, eng.policy)
    eng.record_proposal(p)
    return p


# ------------------------------------------------------------------------------------------------ CX-01
class CX01_FirstApplicationByte(unittest.TestCase):
    def _socket_engine(self, delay_s=0, fail_before_write=False, response_error=True):
        engine, venue, _, transport, clock, market = fake_engine()
        p = proposal(engine, market); auth = engine.approve(p, p.approval_token)
        writes = []

        class FakeSocket:
            def sendall(self, payload):
                writes.append((clock(), bytes(payload)))

            def close(self):
                pass

        class Conn(http.client.HTTPSConnection):
            def connect(self):
                self.sock = FakeSocket()

            def _send_output(self, *a, **k):                 # serialization is done; first write not yet made
                clock.sleep(delay_s)
                if fail_before_write:
                    raise OSError("synthetic failure before the first write")
                return super()._send_output(*a, **k)

            def getresponse(self):
                if response_error:
                    raise ConnectionResetError("synthetic drop after the write")
                return super().getresponse()

        def factory(host, timeout):
            return Conn(host, timeout=timeout) if engine.journal.of_type("SEND_INTENT") else venue.factory(host, timeout)
        transport._factory = factory
        return engine, p, auth, clock, market, writes

    def test_expiry_during_serialization_sends_zero_bytes(self):        # Codex EAR-0024 send_at_socket_boundary
        engine, p, auth, clock, market, writes = self._socket_engine(delay_s=2)
        clock.t = auth.deadline_ns - NS
        coid = engine.execute(p, auth, market.quote)
        self.assertEqual(writes, [])                                       # no application byte reached the socket
        self.assertEqual(engine.orders[coid]["state"], "NOT_SENT")
        self.assertFalse(engine.ledger.open_reservations())               # released: zero bytes established
        self.assertIn("authorization expired at send", json.dumps(engine.journal.of_type("SEND_GATE_REFUSED")[-1]["body"]))
        refused(self, lambda: engine.execute(p, auth, market.quote), "CONSUMED")   # fresh approval required

    def test_positive_control_bytes_written_then_uncertain(self):
        engine, p, auth, clock, market, writes = self._socket_engine(delay_s=0)
        coid = engine.execute(p, auth, market.quote)
        self.assertTrue(writes and writes[0][1].startswith(b"POST /v2/orders"))   # headers (and body) written
        self.assertLessEqual(writes[0][0], auth.deadline_ns)              # authorized first write, inside the window
        self.assertIn(coid, engine.ambiguous)                              # bytes may have left: uncertainty kept
        self.assertTrue(engine.ledger.open_reservations())                # reservation held
        self.assertEqual(sum(1 for _, w in writes if w.startswith(b"POST ")), 1)   # one request, never retried

    def test_failure_before_first_write_is_not_sent(self):
        engine, p, auth, clock, market, writes = self._socket_engine(fail_before_write=True)
        coid = engine.execute(p, auth, market.quote)
        self.assertEqual((writes, engine.orders[coid]["state"]), ([], "NOT_SENT"))
        self.assertFalse(engine.ledger.open_reservations())

    def test_stale_quote_at_first_byte(self):
        engine, p, auth, clock, market, writes = self._socket_engine(delay_s=16)
        coid = engine.execute(p, auth, market.quote)
        self.assertEqual((writes, engine.orders[coid]["state"]), ([], "NOT_SENT"))
        self.assertIn("quote stale at send", json.dumps(engine.journal.of_type("SEND_GATE_REFUSED")[-1]["body"]))


# ------------------------------------------------------------------------------------------------ CX-02
class CX02_PrivateBinding(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()

    def build(self, v, root, report, lock=False, **kw):
        broker, _ = OT.paper_broker(CRED, connection_factory=v.factory)
        mkt = Mkt(Clock(), v)
        eng = MA.build_engine(freeze_policy_from_account("500", "500", ASSET), broker, mkt, root,
                              lock=lock, home=self.home, report_path=report, genesis=("500", "0"), **kw)
        eng._test_market = mkt
        return eng

    def test_equal_balances_different_account_refused(self):            # Codex equal_balance_cross_account
        _, report_a = bound_domain("acct-A", home=self.home)
        refused(self, lambda: self.build(FakeAlpaca(account_id="acct-B"), tempfile.mkdtemp(), report_a),
                "different account")
        eng = self.build(FakeAlpaca(account_id="acct-A"), tempfile.mkdtemp(), report_a)   # positive control
        self.assertEqual(eng.authority, "ACTIVE")
        self.assertEqual(eng.journal.of_type("ACCOUNT_BINDING_CHECK")[-1]["body"], {"outcome": "PASS"})

    def test_report_without_receipt_refused(self):
        bound_domain("acct-A", home=self.home)
        rp = os.path.join(tempfile.mkdtemp(), "other_report.json")
        with open(rp, "w") as f:
            f.write("{}")
        refused(self, lambda: self.build(FakeAlpaca(account_id="acct-A"), tempfile.mkdtemp(), rp), "no private binding receipt")

    def test_missing_unreadable_or_malformed_domain_refused(self):
        _, rp = bound_domain("acct-A", home=self.home)
        os.remove(os.path.join(self.home, "key", "binding.key"))
        refused(self, lambda: self.build(FakeAlpaca(account_id="acct-A"), tempfile.mkdtemp(), rp), "key missing")
        self.home = tempfile.mkdtemp(); _, rp = bound_domain("acct-A", home=self.home)
        with open(os.path.join(self.home, "registry", "registry.json"), "w") as f:
            f.write("{not json")
        refused(self, lambda: self.build(FakeAlpaca(account_id="acct-A"), tempfile.mkdtemp(), rp), "registry unreadable")
        self.home = tempfile.mkdtemp(); _, rp = bound_domain("acct-A", home=self.home)
        with open(os.path.join(self.home, "registry", "registry.json"), "w") as f:
            json.dump({"version": 99}, f)
        refused(self, lambda: self.build(FakeAlpaca(account_id="acct-A"), tempfile.mkdtemp(), rp), "unknown version")
        with open(os.path.join(self.home, "registry", "registry.json"), "w") as f:       # well-formed, wrong version
            json.dump({"version": 2, "paper": None, "retired_roots": [], "d11_receipts": {}}, f)
        refused(self, lambda: self.build(FakeAlpaca(account_id="acct-A"), tempfile.mkdtemp(), rp), "unknown version")

    def test_missing_broker_identity_refused(self):
        _, rp = bound_domain("acct-A", home=self.home)
        v = FakeAlpaca(account_id=""); refused(self, lambda: self.build(v, tempfile.mkdtemp(), rp), "identifier unavailable")

    def test_competing_roots_cannot_both_be_active(self):              # Codex competing_roots_registration
        _, rp = bound_domain("fake", home=self.home); v = FakeAlpaca()
        one = self.build(v, tempfile.mkdtemp(), rp, lock=True)
        try:
            refused(self, lambda: self.build(v, tempfile.mkdtemp(), rp, lock=True), "authority is held")
            refused(self, lambda: self.build(v, tempfile.mkdtemp(), rp, lock=True, register_root=True),
                    "re-registration is not supported")
        finally:
            MA.release_lock(one.lock_path)
        refused(self, lambda: self.build(v, tempfile.mkdtemp(), rp, lock=True), "another paper state root is registered")

    def test_registry_environment_override_is_ignored(self):           # Codex registry_override
        with mock.patch.dict(os.environ, {"SL_PT_001I_STATE_REGISTRY": tempfile.mkdtemp(),
                                          "SENTINEL_EAR_HOME": tempfile.mkdtemp()}):
            self.assertFalse(hasattr(MA, "REGISTRY_ENV"))
            if os.name != "nt":
                self.assertEqual(BD.default_home(), os.path.join(os.path.expanduser("~"), ".local", "share", "sentinel_ear"))

    def test_governed_handover(self):
        _, rp = bound_domain("fake", home=self.home); v = FakeAlpaca()
        old, new = tempfile.mkdtemp(), tempfile.mkdtemp()
        eng = self.build(v, old, rp, lock=True)
        res = operational.run_mode_a(eng, eng_market(eng), lambda p: p.approval_token, query_wait_s=1, fill_wait_s=1)
        self.assertEqual(res["milestone"], "ROUND_TRIP_COMPLETED")
        with self.assertRaises(BD.BindingRefused):                          # authority still held
            BD.handover(self.home, old, new, "HANDOVER")
        MA.release_lock(eng.lock_path)
        with self.assertRaises(BD.BindingRefused):
            BD.handover(self.home, old, new, "yes")                         # not confirmed
        self.assertTrue(BD.handover(self.home, old, new, "HANDOVER"))
        refused(self, lambda: self.build(v, old, rp), "retired")           # the old root can never regain authority
        e2 = self.build(v, new, rp)
        self.assertEqual(e2.journal.of_type("CONTINUITY")[-1]["body"], {"status": "ESTABLISHED", "anchors_verified": 2})
        self.assertTrue(e2.journal.of_type("HANDOVER_IN"))

    def test_handover_refused_with_unresolved_order(self):
        _, rp = bound_domain("fake", home=self.home); v = FakeAlpaca(submit_fault="lost")
        old = tempfile.mkdtemp(); eng = self.build(v, old, rp)
        go(eng, eng_market(eng))
        with self.assertRaises(BD.BindingRefused) as e:
            BD.handover(self.home, old, tempfile.mkdtemp(), "HANDOVER")
        self.assertIn("unresolved", str(e.exception))

    def test_binding_checked_before_recovery_and_at_presend(self):
        _, rp = bound_domain("fake", home=self.home); v = FakeAlpaca(submit_fault="lost")
        root = tempfile.mkdtemp(); eng = self.build(v, root, rp)
        coid, *_ = go(eng, eng_market(eng)); self.assertIn(coid, eng.ambiguous)
        v.submit_fault = None; v.account_id = "swapped"; n = len(v.requests)
        refused(self, lambda: self.build(v, root, rp), "different account")
        self.assertFalse([r for r in v.requests[n:] if "by_client_order_id" in r["target"]])   # no recovery query
        v3 = FakeAlpaca(); h3 = tempfile.mkdtemp(); _, rp3 = bound_domain("fake", home=h3); self.home = h3
        e3 = self.build(v3, tempfile.mkdtemp(), rp3); p = proposal(e3, eng_market(e3)); a = e3.approve(p, p.approval_token)
        v3.account_id = "swapped"
        refused(self, lambda: e3.execute(p, a, eng_market(e3).quote), "differs from the bound account")
        self.assertEqual(posts(v3), [])

    def test_no_identifier_key_or_commitment_outside_the_private_domain(self):
        _, rp = bound_domain("acct-secret-id", home=self.home); v = FakeAlpaca(account_id="acct-secret-id")
        root = tempfile.mkdtemp(); eng = self.build(v, root, rp)
        operational.run_mode_a(eng, eng_market(eng), lambda p: p.approval_token, query_wait_s=1, fill_wait_s=1)
        with open(os.path.join(self.home, "key", "binding.key"), "rb") as f:
            key_hex = f.read().hex()
        with open(os.path.join(self.home, "registry", "registry.json"), encoding="utf-8") as f:
            reg = json.load(f)
        forbidden = ["acct-secret-id", key_hex, reg["paper"]["commitment"]]
        for dp, _, fs in os.walk(root):
            for fn in fs:
                text = open(os.path.join(dp, fn), encoding="utf-8").read()
                for x in forbidden:
                    self.assertNotIn(x, text, fn)
        self.assertNotIn("acct-secret-id", json.dumps(reg))               # the registry holds a commitment only
        if os.name != "nt":
            self.assertEqual(os.stat(os.path.join(self.home, "key", "binding.key")).st_mode & 0o777, 0o600)
            self.assertEqual(os.stat(os.path.join(self.home, "key")).st_mode & 0o777, 0o700)
            self.assertNotEqual(os.path.dirname(os.path.join(self.home, "key", "binding.key")),
                                os.path.dirname(os.path.join(self.home, "registry", "registry.json")))


def eng_market(eng):
    return eng._test_market


# ------------------------------------------------------------------------------------------------ CX-03
class CX03_PositiveCoverage(unittest.TestCase):
    def test_incomplete_history_during_first_round_trip(self):         # Codex incomplete_first_round_return
        engine, venue, _, _, _, market = fake_engine()
        orig = venue.handle

        def partial(method, target, body):
            if method == "GET" and target.startswith("/v2/orders?status=all") and len(venue.orders) == 2:
                return 200, [venue._view(venue.orders[0])]
            return orig(method, target, body)
        venue.handle = partial
        out = operational.run_mode_a(engine, market, lambda p: p.approval_token)
        self.assertEqual(len(engine.continuity_anchors()), 2)
        self.assertNotEqual(out["milestone"], "ROUND_TRIP_COMPLETED")
        self.assertEqual(out["milestone"], "ROUND_TRIP_EXECUTED_UNRECONCILED")
        self.assertEqual((out["closure"]["operationally_closed"], out["closure"]["entries_permitted"]), ("no", "no"))
        self.assertTrue(any("missing from the venue history" in x for x in out["closure"]["reconciliation_failures"]))

    def test_incomplete_history_after_completion(self):                 # Codex incomplete_history_hides_ack
        engine, venue, *_, market = fake_engine()
        self.assertEqual(operational.run_mode_a(engine, market, lambda p: p.approval_token)["milestone"], "ROUND_TRIP_COMPLETED")
        orig = venue.handle
        venue.handle = lambda m, t, b: ((200, [venue._view(venue.orders[0])])
                                        if m == "GET" and t.startswith("/v2/orders?status=all") else orig(m, t, b))
        self.assertEqual(engine.closure()["operationally_closed"], "no")

    def test_positive_control_complete_history(self):
        engine, venue, *_, market = fake_engine()
        out = operational.run_mode_a(engine, market, lambda p: p.approval_token)
        self.assertEqual((out["milestone"], out["closure"]["reconciliation_failures"]), ("ROUND_TRIP_COMPLETED", []))

    def test_duplicate_conflicting_or_altered_rows_fail(self):
        for mutate, text in ((lambda rows: rows + [dict(rows[0], id="ord-x")], "more than once"),
                             (lambda rows: [dict(rows[0], qty="0.0004")] + rows[1:], "terms differ"),
                             (lambda rows: [dict(rows[0], filled_qty="0")] + rows[1:], "filled quantity differs"),
                             (lambda rows: [dict(rows[0], id="ord-9")] + rows[1:], "different venue id"),
                             (lambda rows: rows + [{"client_order_id": "z"}], "without a venue order id")):
            engine, venue, *_, market = fake_engine()
            operational.run_mode_a(engine, market, lambda p: p.approval_token)
            orig = venue.handle
            venue.handle = (lambda o, mu: lambda m, t, b: ((200, mu([venue._view(x) for x in venue.orders]))
                                                          if m == "GET" and t.startswith("/v2/orders?status=all")
                                                          else o(m, t, b)))(orig, mutate)
            self.assertTrue(any(text in x for x in engine.reconcile()), text)


# ------------------------------------------------------------------------------------------------ CX-05
class CX05_UniqueFills(unittest.TestCase):
    def test_duplicate_half_fill_does_not_satisfy_recovery(self):     # Codex recovery_duplicate_fill_masks_gap
        first, venue, broker, _, clock, market = fake_engine(submit_fault="send")
        p = proposal(first, market); a = first.approve(p, p.approval_token); coid = first.execute(p, a, market.quote)
        self.assertIn(coid, first.ambiguous)
        half = dict(venue.fills[0], qty=str(p.q / 2)); venue.fills = [half, dict(half)]
        restored = Engine(Ledger(0), Journal(first.journal.path), broker, first.policy, clock, market.bar_t)
        refused(self, restored.resume_authority, "unresolved AMBIGUOUS")
        self.assertTrue(restored.journal.of_type("RECOVERY_FILLS_UNVERIFIED"))

    def test_duplicate_half_fill_does_not_complete_in_normal_settlement(self):
        eng, br, clk, mkt, _ = make(default=("partial", "0.5"))
        p = proposal(eng, mkt); a = eng.approve(p, p.approval_token)
        orig = br.get_order_by_coid
        br.get_order_by_coid = lambda c: dict(orig(c), filled_qty=str(p.q), status="filled")   # venue claims full
        br.get_fills = lambda: [dict(br.fills[0]), dict(br.fills[0])]                          # two copies of half
        from sl_pt_001i.ledger import LedgerDiscrepancy
        with self.assertRaises(LedgerDiscrepancy):                          # never "FULL": halts instead
            eng.execute(p, a, mkt.quote)
            for _ in range(eng.policy.fill_verify_attempts + 1):
                eng.settle(next(iter(eng.orders)))
        self.assertFalse(any(r["body"].get("outcome") == "FULL" for r in eng.journal.of_type("TERMINAL")))

    def test_conflicting_records_sharing_an_id(self):
        eng, br, clk, mkt, _ = make()
        p = proposal(eng, mkt); a = eng.approve(p, p.approval_token)
        good = {"id": "F1", "client_order_id": None, "qty": str(p.q / 2), "price": "90000", "side": "buy"}
        orig_submit = br.submit_order

        def sub(body, **kw):
            r = orig_submit(body, **kw)
            c = body["client_order_id"]
            br.get_fills = lambda: [dict(good, client_order_id=c), dict(good, client_order_id=c, qty=str(p.q))]
            return r
        br.submit_order = sub
        coid = eng.execute(p, a, mkt.quote)
        self.assertEqual(eng.orders[coid]["state"], "FILLS_UNVERIFIED")
        self.assertTrue(eng.ledger.open_reservations())
        self.assertIn("conflicting records", json.dumps(eng.journal.of_type("FILLS_INVALID")[-1]["body"]))

    def test_unique_fills_validation(self):
        rows = [{"id": "a", "client_order_id": "c", "qty": "1", "price": "2", "side": "buy"},
                {"id": "a", "client_order_id": "c", "qty": "1", "price": "2", "side": "buy"},
                {"id": "", "client_order_id": "c", "qty": "1", "price": "2", "side": "buy"},
                {"id": "b", "client_order_id": "c", "qty": "0", "price": "2", "side": "buy"},
                {"id": "d", "client_order_id": "c", "qty": "1", "price": "2", "side": "sell"},
                {"id": "e", "client_order_id": "other", "qty": "1", "price": "2", "side": "buy"}]
        out, bad, dups = unique_fills(rows, "c", "BUY")
        self.assertEqual([x["id"] for x in out], ["a"]); self.assertEqual(dups, ["a"]); self.assertEqual(len(bad), 3)

    def test_positive_controls_full_and_verified_zero(self):
        for sc, outcome in (("full", "FULL"), ("zero", "ZERO")):
            eng, br, clk, mkt, _ = make(default=sc)
            p = proposal(eng, mkt); a = eng.approve(p, p.approval_token); coid = eng.execute(p, a, mkt.quote)
            self.assertEqual(eng.orders[coid]["outcome"], outcome); self.assertFalse(eng.ledger.open_reservations())


# ------------------------------------------------------------------------------------------------ R20 (FD-1)
class R20_OptionB_Adopted(unittest.TestCase):
    def test_formula_and_digest_differs_from_option_a(self):
        import dataclasses
        for eq, want in (("100", "3"), ("400", "12"), ("499.99", "14.9997"), ("500", "15"), ("500.01", "15"), ("3000", "15")):
            self.assertEqual(freeze_policy_from_account(eq, eq, ASSET).daily_loss_stop, F(want), eq)
        b = freeze_policy_from_account("3000", "3000", ASSET)
        a_like = dataclasses.replace(b, daily_loss_stop=F(90))
        self.assertNotEqual(b.digest(), a_like.digest())                 # an Option A digest cannot be reused

    def test_inclusive_buy_refusal_and_exit_still_allowed(self):
        engine, venue, _, _, clock, market = fake_engine(cash="3000")
        engine.policy = freeze_policy_from_account("3000", "3000", ASSET)
        go(engine, market)
        engine.realized = [(clock() - NS, F(-15))]                         # exactly at the stop
        go(engine, market, side="EXIT")                                    # exposure-reducing exit still allowed
        p = proposal(engine, market); a = engine.approve(p, p.approval_token)
        refused(self, lambda: engine.execute(p, a, market.quote), "daily loss stop (R20)")
        self.assertEqual([json.loads(r["body"])["side"] for r in posts(venue)], ["buy", "sell"])


if __name__ == "__main__":
    unittest.main()
