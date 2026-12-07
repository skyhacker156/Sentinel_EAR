"""Strike I-4 Part 2 §3-4: order-capable path, offline. Every test runs with sockets disabled."""
import ast, glob, io, json, os, tempfile, unittest
from contextlib import redirect_stdout
from fractions import Fraction as F
from unittest import mock

from helpers import Clock, T0, NS
from fake_alpaca import FakeAlpaca
import preflight_fixture as PF
from test_transport_preflight import NoSocket, fx_transport
from sl_pt_001i import order_transport as OT, mode_a as MA, live_market as LM, preflight as PRE
from sl_pt_001i.broker import (AlpacaPaperClient, EndpointRefused, TransportNotSent, TransportUncertain, BrokerReadError,
                               StubBroker)
from sl_pt_001i.lifecycle import (Engine, Quote, GovernanceRefusal, freeze_policy_from_account, propose_entry,
                                  propose_exit, marketable_limit, Policy)
from sl_pt_001i.ledger import Ledger, LedgerDiscrepancy
from sl_pt_001i.journal import Journal
from sl_pt_001i.operational import run_mode_a
from sl_pt_001i.transport import ReadOnlyTransport, fixture_factory

PKG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sl_pt_001i")
ASSET = {"min_order_size": "0.0001", "min_trade_increment": "0.0001", "price_increment": "0.01"}
CRED = {"APCA-API-KEY-ID": "K-ID", "APCA-API-SECRET-KEY": "S-SECRET-XYZ"}


class Mkt:
    def __init__(self, clock, venue):
        self.clock, self.v, self.bar = clock, venue, T0
    def quote(self): return Quote(self.v.bid, self.v.ask, self.clock() - 2 * NS)
    def bar_t(self): return self.bar
    def sleep(self, s): self.clock.sleep(s)


def fake_engine(**venue_kw):
    v = FakeAlpaca(**venue_kw)
    broker, t = OT.paper_broker(CRED, connection_factory=v.factory)
    clk = Clock(); mkt = Mkt(clk, v)
    pol = freeze_policy_from_account("500", "500", ASSET)
    eng = Engine(Ledger(F(0)), Journal(os.path.join(tempfile.mkdtemp(), "j.jsonl")), broker, pol, clk, mkt.bar_t)
    eng.resume_authority()
    return eng, v, broker, t, clk, mkt


def go(eng, mkt, side="BUY"):
    eng.clock.sleep(1)
    p = (propose_entry("OPERATIONAL_TEST", mkt.quote(), mkt.bar_t(), eng.clock(), eng.ledger.cash_available, eng.policy)
         if side == "BUY" else
         propose_exit("OPERATIONAL_TEST", mkt.quote(), mkt.bar_t(), eng.clock(), eng.ledger.btc_available, eng.policy,
                      "OPERATIONAL_EXIT"))
    eng.record_proposal(p)
    a = eng.approve(p, p.approval_token)
    return eng.execute(p, a, mkt.quote), p, a


class StructuralSeparation(unittest.TestCase):
    READ_ONLY = ("transport.py", "preflight.py", "longitudinal.py", "radar.py", "acquisition.py", "opportunity.py",
                 "live_market.py", "terminal.py", "operational.py", "lifecycle.py", "ledger.py", "journal.py", "v1v2.py")

    def tree(self, n):
        with open(os.path.join(PKG, n), encoding="utf-8") as f:
            return ast.parse(f.read())

    def test_read_only_modules_never_import_order_transport(self):
        for n in self.READ_ONLY:
            tr = self.tree(n)
            mods = {(x.module or "") for x in ast.walk(tr) if isinstance(x, ast.ImportFrom)} | \
                   {a.name for x in ast.walk(tr) if isinstance(x, ast.Import) for a in x.names}
            names = {a.name for x in ast.walk(tr) if isinstance(x, ast.ImportFrom) for a in x.names}
            self.assertFalse({"order_transport", "sl_pt_001i.order_transport"} & mods, n)
            self.assertFalse({"PaperOrderTransport", "paper_broker"} & names, n)

    def test_order_capable_construction_is_only_in_mode_a_run_branch(self):
        hits = []
        for path in glob.glob(os.path.join(PKG, "*.py")):
            if path.endswith("order_transport.py"):
                continue
            with open(path, encoding="utf-8") as f:
                src = f.read()
            if "paper_broker(" in src or "PaperOrderTransport(" in src:
                hits.append(os.path.basename(path))
        # OFC-164 (FD-C-1, disclosed): the separately released P2.1 paper composition is the one further site; its own
        # D13-branch-only construction is checked in ofc164/test_p21_paper.py (B2).
        # FD-RT04X-1 (disclosed): the separately released exit-only RT04 successor is the third; see rt04x/test_rt04x.py.
        self.assertEqual(sorted(hits), ["mode_a.py", "p21_paper.py", "rt04x.py"])

    def test_order_transport_cannot_cancel_or_reach_live(self):
        t = OT.PaperOrderTransport(connection_factory=lambda h, to: self.fail("connection created"))
        with self.assertRaises(EndpointRefused): t("DELETE", "https://paper-api.alpaca.markets/v2/orders", {}, None)
        with self.assertRaises(EndpointRefused): t("POST", "https://api.alpaca.markets/v2/orders", {}, b"{}")
        with self.assertRaises(EndpointRefused): t("POST", "https://paper-api.alpaca.markets/v2/watchlists", {}, b"{}")
        with self.assertRaises(EndpointRefused): t("PATCH", "https://paper-api.alpaca.markets/v2/orders/x", {}, b"{}")


class TransportAndAdaptation(unittest.TestCase):
    def test_failure_mapping(self):
        for fault, exc in (("connect", TransportNotSent), ("send", TransportUncertain)):
            v = FakeAlpaca(submit_fault=fault); b, _ = OT.paper_broker(CRED, connection_factory=v.factory)
            with NoSocket(), self.assertRaises(exc):
                b.submit_order(AlpacaPaperClient.order_body("SL1I-x", "buy", "0.0002", "90010.55"))
        v = FakeAlpaca(submit_fault="garbled"); b, _ = OT.paper_broker(CRED, connection_factory=v.factory)
        r = b.submit_order(AlpacaPaperClient.order_body("SL1I-y", "buy", "0.0002", "90010.55"))
        self.assertTrue(r["_malformed"])

    def test_adapt_shapes(self):
        self.assertEqual(OT.adapt(200, b'[{"a":1}]'), [{"a": 1}])
        self.assertEqual(OT.adapt(404, b'{"message":"x"}'), {"message": "x", "_http": 404})
        self.assertEqual(OT.adapt(500, b'[1]'), {"_http": 500, "_malformed": True})
        self.assertEqual(OT.adapt(200, b'{"a":1', complete=True), {"_http": 200, "_malformed": True})

    def test_reads_fail_closed_and_credentials_redacted(self):
        v = FakeAlpaca(submit_fault="connect"); b, t = OT.paper_broker(CRED, connection_factory=v.factory)
        for fn in (b.get_account, b.get_positions, b.list_open_orders, b.get_fills):
            with self.assertRaises(BrokerReadError): fn()
        self.assertEqual(b.get_order_by_coid("SL1I-z")["_http"], None)
        self.assertNotIn("S-SECRET-XYZ", json.dumps(t.log))

    def test_fill_attribution_by_order_id_only(self):
        v = FakeAlpaca(); b, _ = OT.paper_broker(CRED, connection_factory=v.factory)
        b.submit_order(AlpacaPaperClient.order_body("SL1I-mine", "buy", "0.0002", "90010.55"))
        v.fills.append(dict(v.fills[0], id="foreign-fill", order_id="ord-9999"))
        fl = {f["id"]: f for f in b.get_fills()}
        self.assertEqual(fl[v.fills[0]["id"]]["client_order_id"], "SL1I-mine")
        self.assertIsNone(fl["foreign-fill"]["client_order_id"])                     # never attributed


class EngineOverFakeAlpaca(unittest.TestCase):
    def test_round_trip_with_real_response_shapes(self):
        eng, v, *_ , clk, mkt = fake_engine()
        r = run_mode_a(eng, mkt, lambda p: p.approval_token, query_wait_s=1, fill_wait_s=1)
        self.assertEqual(r["milestone"], "ROUND_TRIP_COMPLETED", r["log"])
        self.assertEqual((r["closure"]["exposure_state"], r["closure"]["operationally_closed"]), ("FLAT", "yes"))
        self.assertEqual([o["side"] for o in v.orders], ["buy", "sell"])
        self.assertTrue(all(o["time_in_force"] == "ioc" and o["client_order_id"].startswith("SL1I-") for o in v.orders))
        self.assertEqual(eng.ledger.cash, v.cash); self.assertEqual(eng.ledger.held_btc, v.btc)   # exact L-2

    def test_fill_lag_is_verified_not_halted(self):
        eng, v, *_ , clk, mkt = fake_engine(fill_lag=2)
        c, *_ = go(eng, mkt)
        self.assertEqual(eng.orders[c]["state"], "SETTLING"); self.assertTrue(eng.ledger.open_reservations())
        self.assertEqual(eng.exposure_state(), "UNRESOLVED")
        self.assertEqual(eng.settle(c), "FILLS_PENDING"); self.assertEqual(eng.settle(c), "FULL")
        self.assertEqual(eng.ledger.held_btc, v.btc)

    def test_over_report_halts_after_verification_window(self):
        eng, v, *_ , clk, mkt = fake_engine(over_report=True)
        c, *_ = go(eng, mkt)
        with self.assertRaises(LedgerDiscrepancy):
            for _ in range(eng.policy.fill_verify_attempts): eng.settle(c)
        self.assertTrue(eng.ledger.halted); self.assertTrue(eng.ledger.open_reservations())

    def test_lost_response_contained_then_found(self):
        eng, v, *_ , clk, mkt = fake_engine(submit_fault="send")
        c, *_ = go(eng, mkt)
        self.assertIn(c, eng.ambiguous); self.assertTrue(eng.ledger.open_reservations())
        v.submit_fault = None
        self.assertEqual(eng.resolve_ambiguous(c), "FOUND")
        self.assertEqual(eng.ledger.held_btc, v.btc); self.assertFalse(eng.ambiguous)

    def test_recognised_rejection_releases_unknown_403_contains(self):
        eng, v, *_ , clk, mkt = fake_engine()
        v._submit = lambda b: (403, {"code": 40310000, "message": "insufficient balance for USD"})
        c, *_ = go(eng, mkt)
        self.assertEqual(eng.orders[c]["state"], "REJECTED"); self.assertFalse(eng.ledger.open_reservations())
        v._submit = lambda b: (403, {"message": "forbidden"})                          # no recognised code
        c2, *_ = go(eng, mkt)
        self.assertIn(c2, eng.ambiguous); self.assertTrue(eng.ledger.open_reservations())

    def test_broker_read_failure_kills_without_submit(self):
        eng, v, *_ , clk, mkt = fake_engine()
        p = propose_entry("OPERATIONAL_TEST", mkt.quote(), mkt.bar_t(), clk(), eng.ledger.cash_available, eng.policy)
        eng.record_proposal(p); a = eng.approve(p, p.approval_token)
        v.submit_fault = "connect"
        with self.assertRaises(GovernanceRefusal) as e: eng.execute(p, a, mkt.quote)
        self.assertTrue(any("broker read failed" in f for f in e.exception.failures))
        self.assertFalse([r for r in v.requests if r["method"] == "POST"]); self.assertFalse(eng.ledger.open_reservations())

    def test_l3_baseline_tolerates_prior_history_only(self):
        v = FakeAlpaca(); v.history = [{"id": "old-1", "client_order_id": "manual-old", "status": "filled"}]
        broker, _ = OT.paper_broker(CRED, connection_factory=v.factory)
        clk = Clock(); mkt = Mkt(clk, v); pol = freeze_policy_from_account("500", "500", ASSET)
        eng = Engine(Ledger(F(0)), Journal(os.path.join(tempfile.mkdtemp(), "j.jsonl")), broker, pol, clk, mkt.bar_t)
        eng.resume_authority()
        self.assertEqual(eng.reconcile(), [])
        v.history.append({"id": "new-1", "client_order_id": "someone-else", "status": "new"})
        self.assertTrue(any("unmediated" in f for f in eng.reconcile()))


class ClosureReview(unittest.TestCase):
    def test_found_but_unsettled_restores_as_ambiguous(self):
        eng, v, broker, t, clk, mkt = fake_engine(fill_lag=10, submit_fault="send")
        c, *_ = go(eng, mkt)
        v.submit_fault = None
        self.assertEqual(eng.resolve_ambiguous(c), "FOUND"); self.assertEqual(eng.orders[c]["state"], "SETTLING")
        e2 = Engine(Ledger(F(0)), Journal(eng.journal.path), broker, eng.policy, clk, mkt.bar_t)
        self.assertIn(c, e2.ambiguous)                                     # not silently closed by restart
        with self.assertRaises(GovernanceRefusal):                         # EAR-0024 (CX-05): the fill feed still
            e2.resume_authority()                                          # lags: no recovery without fill evidence
        self.assertTrue(e2.journal.of_type("RECOVERY_FILLS_UNVERIFIED"))
        v.fill_lag = 0
        e2 = Engine(Ledger(F(0)), Journal(eng.journal.path), broker, eng.policy, clk, mkt.bar_t)
        e2.resume_authority()                                              # recovered only by a POSITIVE venue report
        self.assertEqual(e2.journal.of_type("AMBIGUOUS_RESOLVED")[-1]["body"]["finding"], "FOUND_ON_RECOVERY")
        self.assertEqual((e2.ledger.cash, e2.ledger.held_btc), (v.cash, v.btc))

    def test_by_coid_instrument_identity(self):
        v = FakeAlpaca(); b, _ = OT.paper_broker(CRED, connection_factory=v.factory)
        b.submit_order(AlpacaPaperClient.order_body("SL1I-e", "buy", "0.0002", "90010.55"))
        v.orders[0]["symbol"] = "ETH/USD"
        self.assertIsNone(b.get_order_by_coid("SL1I-e")["_http"])


class AbsenceNeverReleases(unittest.TestCase):
    """I4-G01: absence observations and Founder acknowledgement never release; only a positive venue report does."""
    def setUp(self):
        from helpers import make
        from test_broker_lifecycle import entry
        self.eng, self.br, self.clk, self.mkt, _ = make(default="timeout_lost")
        p = entry(self.eng, self.mkt); a = self.eng.approve(p, p.approval_token)
        self.c = self.eng.execute(p, a, self.mkt.quote)
        for _ in range(3):
            self.eng.resolve_ambiguous(self.c); self.clk.sleep(31)

    def test_evidence_and_disposition_hold_reservation(self):
        self.assertEqual(self.eng.resolve_ambiguous(self.c), "ABSENCE_EVIDENCED")
        self.assertEqual(self.eng.record_incident_disposition(self.c, "founder: reviewed absence"), "HELD")
        self.assertNotEqual(self.eng.ledger.reserved_usd, 0); self.assertEqual(self.eng.exposure_state(), "UNRESOLVED")
        self.assertIn(self.c, self.eng.ambiguous)
        rec = self.eng.journal.of_type("INCIDENT_DISPOSITION")[-1]["body"]
        self.assertEqual((rec["reservation"], rec["evidence_of_nonacceptance"]), ("HELD", "NONE"))
        self.assertFalse(hasattr(self.eng, "release_absent"))                       # no release path exists
        with self.assertRaises(GovernanceRefusal): self.eng.record_incident_disposition(self.c, "  ")

    def test_positive_report_is_the_only_resolution(self):
        self.eng.resolve_ambiguous(self.c)
        self.br.hidden.pop(self.c, None)
        self.br.orders[self.c] = {"id": "late", "client_order_id": self.c, "status": "canceled", "filled_qty": "0",
                                  "_http": 200}
        self.br.get_order_by_coid = lambda coid: dict(self.br.orders[coid]) if coid in self.br.orders else {"_http": 404}
        self.assertEqual(self.eng.resolve_ambiguous(self.c), "FOUND")
        self.assertEqual(self.eng.ledger.reserved_usd, 0); self.assertEqual(self.eng.exposure_state(), "FLAT")

    def test_disposition_requires_unresolved_order(self):
        from helpers import make
        eng, *_ = make()
        with self.assertRaises(GovernanceRefusal): eng.record_incident_disposition("SL1I-none", "founder")


class MarketableLimits(unittest.TestCase):
    def test_marketable_at_touch_and_on_grid(self):
        q = Quote(F("90000.105"), F("90010.553"), 0)
        b, s = marketable_limit(q, "BUY", F("0.01")), marketable_limit(q, "EXIT", F("0.01"))
        self.assertEqual((b, s), (F("90010.56"), F("90000.10")))
        self.assertGreaterEqual(b, q.ask); self.assertLessEqual(s, q.bid)

    def test_off_grid_touch_still_fills_at_venue(self):
        eng, v, *_ , clk, mkt = fake_engine(bid="90000.105", ask="90010.553")
        r = run_mode_a(eng, mkt, lambda p: p.approval_token, query_wait_s=1, fill_wait_s=1)
        self.assertEqual(r["milestone"], "ROUND_TRIP_COMPLETED", r["log"])


class LiveMarketChecks(unittest.TestCase):
    def market(self, mutate=None):
        fx = PF.build()
        if mutate:
            mutate(fx["fixtures"])
        t, _ = fx_transport(fx["fixtures"])
        return LM.LiveMarket(t, clock=lambda: int(fx["smoke_now_ns"]), sleeper=lambda s: None), fx

    def test_valid_quote_and_decision_bar(self):
        m, fx = self.market()
        with NoSocket():
            q = m.quote(); bt = m.bar_t()
        self.assertTrue(0 < q.bid < q.ask)
        self.assertLessEqual(bt + 60 * NS, int(fx["smoke_now_ns"]))
        self.assertEqual([x["kind"] for x in m.log], ["quote", "bars"])

    def qkey(self, f):
        return [k for k in f if "latest/quotes?symbols=BTC%2FUSD" in k and "," not in k.split("symbols=")[1]][0]

    def test_q_failure_refuses(self):
        def zero_bid(f): f[self.qkey(f)]["json"]["quotes"]["BTC/USD"]["bp"] = 0
        m, _ = self.market(zero_bid)
        with self.assertRaises(LM.MarketDataInvalid): m.quote()
        self.assertEqual(m.log[-1]["Q1"], "FAIL")

    def test_extra_symbol_fails_v1_quote(self):
        def extra(f): f[self.qkey(f)]["json"]["quotes"]["ETH/USD"] = {"bp": 1, "ap": 2, "bs": 1, "as": 1, "t": "2026-11-30T05:53:38Z"}
        m, _ = self.market(extra)
        with self.assertRaises(LM.MarketDataInvalid): m.quote()

    def test_non_null_token_fails_v2(self):
        def tok(f):
            k = [k for k in f if "/bars?symbols=BTC%2FUSD&" in k][-1]
            for kk in [k for k in f if "/bars?symbols=BTC%2FUSD&" in k]:
                f[kk]["json"]["next_page_token"] = "MORE"
        m, _ = self.market(tok)
        with self.assertRaises(LM.MarketDataInvalid): m.bar_t()
        self.assertEqual((m.log[-1]["V1"], m.log[-1]["V2"]), ("PASS", "FAIL"))

    def test_engine_kills_on_invalid_fresh_quote(self):
        eng, v, *_ , clk, mkt = fake_engine()
        p = propose_entry("OPERATIONAL_TEST", mkt.quote(), mkt.bar_t(), clk(), eng.ledger.cash_available, eng.policy)
        eng.record_proposal(p); a = eng.approve(p, p.approval_token)
        def bad(): raise LM.MarketDataInvalid("Q1 FAIL")
        with self.assertRaises(GovernanceRefusal) as e: eng.execute(p, a, bad)
        self.assertTrue(any("fresh quote unavailable" in f for f in e.exception.failures))
        self.assertEqual(eng.auth_state[a.auth_id], "KILLED"); self.assertFalse(v.orders)

    def test_engine_kills_on_invalid_decision_bar(self):
        eng, v, *_ , clk, mkt = fake_engine()
        p = propose_entry("OPERATIONAL_TEST", mkt.quote(), mkt.bar_t(), clk(), eng.ledger.cash_available, eng.policy)
        eng.record_proposal(p); a = eng.approve(p, p.approval_token)
        def bad(): raise LM.MarketDataInvalid("V2 FAIL")
        eng.latest_bar_t = bad
        with self.assertRaises(GovernanceRefusal) as e: eng.execute(p, a, mkt.quote)
        self.assertTrue(any("decision bar unavailable" in f for f in e.exception.failures)); self.assertFalse(v.orders)


class SmokeAndGates(unittest.TestCase):
    FIX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "preflight_offline.json")

    def report(self, d, **over):
        fx = PF.build(); t, _ = fx_transport(fx["fixtures"])
        rep = dict(PRE.run_check(t, int(fx["now_ns"]), fx["probe_coid"]), source="OFFLINE_FIXTURE", **over)
        path = os.path.join(d, "preflight_report.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(rep, f)
        return path, rep["proposed_policy"]["digest"] if rep.get("proposed_policy") else None

    def test_smoke_declines_and_never_builds_order_client(self):
        d = tempfile.mkdtemp(); path, dig = self.report(d)
        boom = mock.Mock(side_effect=AssertionError("order-capable transport constructed in smoke"))
        with mock.patch.object(OT.PaperOrderTransport, "__init__", boom), mock.patch("builtins.input", return_value="APPROVE x"), \
                NoSocket(), redirect_stdout(io.StringIO()) as out:
            MA.main(["smoke", "--preflight-report", path, "--adopt-policy-digest", dig, "--journal-dir", d,
                     "--offline-fixture", self.FIX])
        boom.assert_not_called()
        res = [os.path.join(r, f) for r, _, fs in os.walk(d) for f in fs if f == "smoke_result.json"][0]
        with open(res, encoding="utf-8") as f:
            r = json.load(f)
        self.assertEqual((r["declined"], r["orders_sent"]), (True, 0))
        self.assertIn("DECLINED", r["journal_types"]); self.assertNotIn("SEND_INTENT", r["journal_types"])
        self.assertTrue(r["journal_verified"])

    def test_gates(self):
        d = tempfile.mkdtemp(); path, dig = self.report(d)
        for argv in (["smoke", "--preflight-report", path, "--adopt-policy-digest", "0" * 64, "--journal-dir", d,
                      "--offline-fixture", self.FIX],
                     ["run", "--preflight-report", path, "--adopt-policy-digest", dig, "--journal-dir", d,
                      "--offline-fixture", self.FIX],
                     ["smoke", "--preflight-report", path, "--adopt-policy-digest", dig, "--journal-dir", d, "--live"]):
            with NoSocket(), self.assertRaises(SystemExit), redirect_stdout(io.StringIO()), \
                    mock.patch("builtins.input", side_effect=AssertionError("gate passed: prompt reached")):
                MA.main(argv)
        bad, dig2 = self.report(tempfile.mkdtemp(), verdict="PREFLIGHT_FAIL")
        with self.assertRaises(SystemExit): MA.load_policy(bad, dig2, allow_fixture=True)
        with self.assertRaises(SystemExit): MA.load_policy(path, dig, allow_fixture=False)     # fixture not live

    def test_readonly_broker_cannot_send(self):
        ro = ReadOnlyTransport({}, connection_factory=lambda h, to: self.fail("connection created"))
        b = MA.readonly_broker(ro)
        with self.assertRaises(TransportNotSent):
            b.submit_order(AlpacaPaperClient.order_body("SL1I-q", "buy", "0.0002", "1"))


if __name__ == "__main__":
    unittest.main()
