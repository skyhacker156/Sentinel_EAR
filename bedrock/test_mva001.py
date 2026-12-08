"""MVA-001 author tests (NOT independent verification). Offline: FakeAlpaca, sockets refused. Run from harness/ with
PYTHONPATH=.:tests_i:../bedrock:$E/ofc164:$E/ofc199:$E/ofc218:$E/ofc237:$E/rt04x (E = the EAR-0025 folder)."""
import hashlib
import json
import unittest
from fractions import Fraction as F
from pathlib import Path
from unittest import mock

import test_bd002 as B
import test_p21_paper as T
import test_rt04x as Y
import test_single_start as SS
from sl_pt_001i import p21_paper as PP
from sl_pt_001i import reality as R
from sl_pt_001i import rt04x as X
from sl_pt_001i.lifecycle import DAY_NS, NS
from test_ofc103_p21 import raw

setUpModule, tearDownModule = T.setUpModule, T.tearDownModule
CAND = {"commit": T.COMMIT, "tree": "t" * 40}


class Trip:
    """Drives FD-TRIP releases. Production code and constants are never changed between trips."""
    k = 0

    def digest(self, folder, name=PP.CLOSURE_FILE):
        return hashlib.sha256((Path(folder) / name).read_bytes()).hexdigest()

    def adopt(self):                                  # the existing D11R/D2R step: policy fields bind the account's exact equity
        a = self.broker(False).get_account()
        self.policy = T.freeze(a["cash"], a["equity"], raw())

    def trip_rec(self, experiment, **over):
        gate, scope = PP.GATES["trip"]
        r = dict(T.Paper.rec(self, "run"), gate=gate, scope=scope, predecessor_closure_sha256=self.pred_sha,
                 max_buy_reservation_usd="15.00", experiment_id=experiment, entry_limit_headroom_bps="5", session_transition="FD-MVA-001")
        r["session_end_utc"] = self.utc(PP._utc_ns(r["entry_deadline_utc"]) + 1800 * NS)
        return dict(r, **over)

    def renewal(self, experiment):
        self.release_over = {"experiment_id": experiment}
        try:
            return self.stepf()
        finally:
            self.release_over = {}

    def trip(self, experiment, sha=None, folder=None, **over):
        self.k += 1
        folder = folder or self.renewal(experiment)
        sha, out = sha or f"{0xC000 + self.k:064x}", self.tmp / f"trip{self.k}"
        PP.execute("trip", self.policy, self.broker(True), self.market, self.root, str(folder / PP.RENEWAL_FILE), T.CRED,
                   self.trip_rec(experiment, **over), sha, CAND, out, home=self.home, renewal=folder,
                   read_input=lambda p: self.answer(p), write=self.write, monotonic=self.clock,
                   getter=lambda h, s: self.replay.get(s), predecessor=self.pred)
        self.pred, self.pred_sha = out, self.digest(out)
        return PP.verify_closure(out, journal=self.J())["outcome"]

    def dispose(self, **over):
        self.k += 1
        gate, scope = PP.GATES["dispose"]
        rec = dict(T.Paper.rec(self, "stepf"), gate=gate, scope=scope, predecessor_closure_sha256=self.pred_sha, **over)
        return PP.execute("dispose", self.policy, self.broker(False), self.market, self.root, str(self.d11r), T.CRED, rec,
                          f"{0xD000 + self.k:064x}", CAND, self.tmp / "none", home=self.home, read_input=self.answer, write=self.write,
                          monotonic=self.clock, getter=lambda h, s: self.replay.get(s), predecessor=self.pred)

    def after_session(self):
        self.clock.sleep(2200)
        self.adopt()

    def sides(self):
        return [json.loads(r["body"])["side"] for r in self.posts()[self.p0:]]

    def of(self, kind):
        return [r["body"] for r in self.J()[self.n0:] if r["type"] == kind]


class MVA(Trip, B.Harness):
    def setUp(self):
        super().setUp()
        self.__dict__.pop("answer", None)

    # ---- D1
    def test_D1_two_trips_unchanged_code(self):
        code = {p: p.read_bytes() for p in Path(PP.__file__).parent.glob("*.py")}
        prefix = Path(self.journal().path).read_bytes()
        for n, exp in enumerate(("SLPT001-RT05", "SLPT001-RT06"), 1):
            o = self.trip(exp)
            self.assertEqual((o["classification"], self.venue.btc, self.sides()), ("EXITED_PENDING_ATTRIBUTION", 0, ["buy", "sell"] * n))
            self.after_session()
        self.assertEqual(code, {p: p.read_bytes() for p in Path(PP.__file__).parent.glob("*.py")})
        self.assertTrue(Path(self.journal().path).read_bytes().startswith(prefix))
        self.assertEqual([a["approver"] for a in self.of("AUTHORIZATION")], ["founder"] * 4)      # one typed approval per order
        self.assertFalse(self.of("P21_START_AUTHORITY"))
        self.assertEqual(len(self.of("SESSION_OPEN")), 2)
        J = self.J()                                                                             # durable intent precedes each ack
        for c in self.of("ORDER_ACK"):
            i = [r["seq"] for r in J if r["type"] == "SEND_INTENT" and r["body"]["coid"] == c["coid"]]
            a = [r["seq"] for r in J if r["type"] == "ORDER_ACK" and r["body"]["coid"] == c["coid"]]
            self.assertTrue(len(i) == len(a) == 1 and i[0] < a[0])
        self.assertTrue(all(F(x["R"]) <= 15 for x in self.of("PROPOSAL")))

    def test_D1_reuse_refused(self):
        old, old_sha = self.pred, self.pred_sha
        self.trip("SLPT001-RT05", sha="5" * 64)
        self.after_session()
        now, now_sha, n = self.pred, self.pred_sha, len(self.J())
        for exp, sha, pred, why in (("SLPT001-RT05", "6" * 64, (now, now_sha), "experiment id was already used"),
                                    ("SLPT001-RT06", "5" * 64, (now, now_sha), "release was already used"),
                                    ("SLPT001-RT06", "6" * 64, (old, old_sha), "latest D13 attempt"),
                                    ("SLPT001-RT06", "6" * 64, (now, old_sha), "not the named file")):
            with self.assertRaisesRegex(ValueError, why):
                PP.check_predecessor(self.J(), pred[0], self.trip_rec(exp, predecessor_closure_sha256=pred[1]), sha)
        self.assertEqual(len(self.J()), n)
        for exp, sha in (("SLPT001-RT05", "6" * 64), ("SLPT001-RT06", "5" * 64)):                 # and end to end
            with self.assertRaises(ValueError): self.trip(exp, sha=sha)
        self.assertEqual(self.sides(), ["buy", "sell"])
        self.assertEqual(len(self.of("SESSION_OPEN")), 1)

    def test_D1_preconsumption_is_read_only(self):
        def ready(exp, sha):
            before = Path(self.journal().path).read_bytes(), len(self.venue.requests)
            f = PP.preconsumption_readiness(self.home, self.root, self.trip_rec(exp), sha, self.policy, self.pred, folder, self.clock())
            self.assertEqual((Path(self.journal().path).read_bytes(), len(self.venue.requests)), before)
            return " ".join(f)
        folder = self.renewal("SLPT001-RT05")
        self.assertEqual(ready("SLPT001-RT05", "5" * 64), "")
        self.trip("SLPT001-RT05", sha="5" * 64, folder=folder)
        self.assertIn("previous session has not ended", ready("SLPT001-RT06", "6" * 64))
        self.after_session()
        folder = self.renewal("SLPT001-RT06")
        self.assertEqual(ready("SLPT001-RT06", "6" * 64), "")
        self.assertIn("release was already used", ready("SLPT001-RT06", "5" * 64))
        self.assertIn("experiment id was already used", ready("SLPT001-RT05", "6" * 64))

    def test_crash_mid_trip_refuses_everything(self):
        real = PP.P21PaperEngine._broker_state_failures
        def crash(eng):
            if self.of("FILL"): raise KeyboardInterrupt
            return real(eng)
        with mock.patch.object(PP.P21PaperEngine, "_broker_state_failures", crash):
            with self.assertRaises(KeyboardInterrupt): self.trip("SLPT001-RT05")
        self.assertEqual(self.sides(), ["buy"])
        for f in (lambda: self.execute("stepf"), lambda: self.trip("SLPT001-RT06"), self.dispose):
            with self.assertRaises((SystemExit, ValueError)): f()
        self.assertEqual(self.sides(), ["buy"])

    def test_D1_spent_release_refused_before_any_effect(self):
        PP.consume_release(self.home, "5" * 64)
        before = Path(self.journal().path).read_bytes(), len(self.venue.requests)
        with self.assertRaisesRegex(SystemExit, "already used"): PP.consume_release(self.home, "5" * 64)
        self.assertEqual((Path(self.journal().path).read_bytes(), len(self.venue.requests)), before)

    def test_D1_release_gate(self):
        path = self.tmp / "rel.json"
        def check(command="trip", **over):
            path.write_bytes(json.dumps(self.trip_rec("SLPT001-RT05", **over)).encode())
            return PP.check_release(command, str(path), hashlib.sha256(path.read_bytes()).hexdigest(), lambda: T.COMMIT, self.clock())
        self.assertEqual(check()[0]["experiment_id"], "SLPT001-RT05")
        for over, why in (({"max_buy_reservation_usd": "15.01"}, "ceiling"), ({"session_transition": "FD-SESSION-1"}, "FD-MVA-001"),
                          ({"entry_limit_headroom_bps": "6"}, "exactly"), ({"session_end_utc": self.utc(self.clock())}, "session_end"),
                          ({"predecessor_closure_sha256": "x"}, "malformed"), ({"gate": "FD-D13"}, "not a FD-TRIP")):
            with self.assertRaisesRegex(SystemExit, why): check(**over)
        for other in ("run", "start", "dispose"):
            with self.assertRaises(SystemExit): check(other)

    def test_D1_old_paths_stay_locked(self):
        self.trip("SLPT001-RT05")
        self.after_session()
        folder = self.renewal("SLPT001-RT06")
        n = len(self.posts())
        with self.assertRaises((SystemExit, ValueError)):
            PP.execute("start", self.policy, self.broker(True), self.market, self.root, str(folder / PP.RENEWAL_FILE), T.CRED,
                       dict(self.trip_rec("SLPT001-RT06"), gate="FD-D13S", session_transition="FD-SESSION-1"), "8" * 64, CAND,
                       self.tmp / "s", home=self.home, renewal=folder, read_input=self.answer, write=self.write, monotonic=self.clock,
                       getter=lambda h, s: self.replay.get(s), predecessor=self.pred)
        folder = self.renewal("OFC164-RT-01")
        out = self.execute("run", folder / PP.RENEWAL_FILE, folder)[1]
        self.assertEqual(PP.verify_closure(out, journal=self.J())["outcome"]["classification"], "NO_ENTRY")
        self.assertIn("single round trip", json.dumps(self.of("P21_PROPOSAL_REFUSED")))
        self.assertEqual(len(self.posts()), n)

    # ---- approval
    def test_approval_exact_per_order(self):
        for answer in (lambda p: "no", lambda p: "APPROVE 000000000000", lambda p: None):
            self.answer = answer
            self.assertEqual(self.trip("SLPT001-RT05")["classification"], "NO_ENTRY")
            self.assertEqual(self.sides(), [])
            self.setUp()
        real, n = self.answer, [0]
        def stale(p):                                                                            # the BUY's approval, offered for the SELL
            n[0] += 1
            return self.typed[0] if n[0] > 1 else real(p)
        self.typed, self.answer = [], stale
        self.assertEqual(self.trip("SLPT001-RT05")["classification"], "RESIDUAL")
        self.assertEqual(self.sides(), ["buy"])

    def test_approval_late(self):
        real = self.answer
        self.answer = lambda p: (self.clock.sleep(91), real(p))[1]
        self.trip("SLPT001-RT05")
        self.assertEqual(self.sides(), [])

    # ---- D2
    def lag_for(self, side, seconds, old=None):
        """After one fill on `side` the venue reports earlier balances until `seconds` have passed."""
        submit, handle, until = self.venue._submit, self.venue.handle, [None, None]
        def s(b):
            was = self.venue.cash, self.venue.btc
            out = submit(b)
            if b["side"] == side: until[:] = [self.clock() + int(seconds * NS), old(was, (self.venue.cash, self.venue.btc)) if old else was]
            return out
        def h(method, target, body):
            if method == "GET" and until[0] and self.clock() < until[0] and target.split("?")[0] in ("/v2/account", "/v2/positions"):
                now = self.venue.cash, self.venue.btc
                self.venue.cash, self.venue.btc = until[1]
                try: return handle(method, target, body)
                finally: self.venue.cash, self.venue.btc = now
            return handle(method, target, body)
        self.venue._submit, self.venue.handle = s, h

    def test_D2_delay_resolves(self):
        # the hold is at least 120 s, so a BUY delay must outlast it to be seen at all
        for side, secs in (("buy", 200), ("sell", 25)):
            self.lag_for(side, secs)
            o = self.trip("SLPT001-RT05")
            n = len(self.of("REALITY_PENDING"))
            self.assertEqual((o["classification"], self.sides()), ("EXITED_PENDING_ATTRIBUTION", ["buy", "sell"]), side)
            self.assertTrue(1 <= n <= PP.REREADS, (side, n))
            self.assertFalse(self.points("BREACH"))
            self.setUp()

    def test_D2_one_balance_late(self):
        for pick in (lambda was, now: (was[0], now[1]), lambda was, now: (now[0], was[1])):
            self.lag_for("buy", 200, pick)
            self.assertEqual(self.trip("SLPT001-RT05")["classification"], "EXITED_PENDING_ATTRIBUTION")
            self.assertTrue(self.of("REALITY_PENDING"))
            self.setUp()

    def test_D2_deadline_fails_closed(self):
        for side, want in (("buy", ["buy"]), ("sell", ["buy", "sell"])):
            self.lag_for(side, 10**6)
            o = self.trip("SLPT001-RT05")
            self.assertEqual((o["classification"], self.sides()), ("UNRESOLVED", want), side)
            self.assertEqual(len(self.of("REALITY_PENDING")), PP.REREADS)                          # one budget, never a second
            self.assertTrue(self.points("BREACH"))
            with self.assertRaisesRegex(SystemExit, "undisposed BREACH|exposure"): self.execute("stepf")
            self.setUp()

    def test_D2_time_limit(self):
        self.lag_for("buy", 10**6)
        with mock.patch.object(PP, "REREAD_DEADLINE_S", 25): self.trip("SLPT001-RT05")
        self.assertEqual((len(self.of("REALITY_PENDING")), self.sides()), (2, ["buy"]))

    # ---- C1 (Codex 5aa7179): the deadline also binds the wake-up and the finished read
    def late_sell(self, stale=0, lag=25):
        self.lag_for("sell", lag, lambda was, now: tuple(was[i] if i == stale else now[i] for i in range(2)))

    def refused(self, pending):
        o = self.trip("SLPT001-RT05")
        self.assertEqual((o["classification"], self.sides(), len(self.of("REALITY_PENDING"))), ("UNRESOLVED", ["buy", "sell"], pending))
        self.assertTrue(self.points("BREACH"))
        n = len(self.posts())
        self.clock.sleep(2200)
        with self.assertRaisesRegex(SystemExit, "undisposed BREACH"): self.execute("stepf")        # the late clean balance clears nothing
        self.assertEqual(len(self.posts()), n)

    def oversleep(self, seconds):
        real = self.market.sleep
        self.market.sleep = lambda s: real(seconds if s == PP.REREAD_WAIT_S and self.of("REALITY_PENDING") else s)

    def test_C1_one_balance_late_after_sell_in_time(self):
        for stale in (0, 1):
            self.late_sell(stale)
            o = self.trip("SLPT001-RT05")
            self.assertEqual((o["classification"], self.sides(), len(self.of("REALITY_PENDING")), self.points("BREACH")),
                             ("EXITED_PENDING_ATTRIBUTION", ["buy", "sell"], 3, []))
            self.setUp()

    def test_C1_overslept(self):
        for seconds in (60, 65):                                                                  # at the limit is too late
            self.late_sell(); self.oversleep(seconds); self.refused(1); self.setUp()
        self.late_sell(lag=59); self.oversleep(59)                                                # control: just inside it
        self.assertEqual(self.trip("SLPT001-RT05")["classification"], "EXITED_PENDING_ATTRIBUTION")

    def slow_read(self, seconds):
        """The fifth reread starts in time, 50 s in, and takes `seconds`: within the 15 s freshness limit."""
        self.late_sell(lag=45)
        real, hit = self.venue.handle, []
        def h(method, target, body):
            if len(self.of("REALITY_PENDING")) == 5 and not hit: hit.append(1); self.clock.sleep(seconds)
            return real(method, target, body)
        self.venue.handle = h

    def test_C1_read_finishes_late(self):
        self.slow_read(12); self.refused(5); self.setUp()
        self.slow_read(8)
        self.assertEqual(self.trip("SLPT001-RT05")["classification"], "EXITED_PENDING_ATTRIBUTION")

    def test_C1_exit_deadline_is_the_earlier(self):
        real = PP.P21PaperEngine._broker_state_failures
        def near(eng):
            if len(self.of("FILL")) == 2 and not self.of("REALITY_PENDING"): eng.deadlines["EXIT"] = self.clock() + 28 * NS
            return real(eng)
        self.late_sell(); self.oversleep(28)
        with mock.patch.object(PP.P21PaperEngine, "_broker_state_failures", near): self.refused(1)

    def test_D2_conflict_is_not_a_delay(self):
        for pick in (lambda was, now: (was[0], now[1] / 2), lambda was, now: (was[0] - 1, was[1]), lambda was, now: (now[0] - 1, now[1])):
            self.lag_for("buy", 200, pick)
            self.assertNotIn(self.trip("SLPT001-RT05")["classification"], PP.CLOSED)
            self.assertFalse(self.of("REALITY_PENDING")); self.assertTrue(self.points("BREACH")); self.assertEqual(self.sides(), ["buy"])
            self.setUp()

    def test_D2_unknown_during_reread_stops(self):
        self.lag_for("buy", 10**6)
        real = self.venue.handle
        def h(method, target, body):
            if self.of("REALITY_PENDING"): self.venue.foreign = True
            return real(method, target, body)
        self.venue.handle = h
        self.assertEqual(self.trip("SLPT001-RT05")["classification"], "UNRESOLVED")
        self.assertEqual(len(self.of("REALITY_PENDING")), 1); self.assertEqual(self.sides(), ["buy"])

    def test_D2_breach_on_reread_is_kept(self):
        self.lag_for("buy", 190)
        real = self.venue.handle
        def h(method, target, body):
            if self.of("REALITY_PENDING") and not getattr(self, "hit", 0): self.hit = 1; self.venue.btc -= F(2, 10**9)
            return real(method, target, body)
        self.venue.handle = h
        self.assertEqual(self.trip("SLPT001-RT05")["classification"], "UNRESOLVED")
        self.assertTrue(self.points("BREACH")); self.assertEqual(self.sides(), ["buy"])

    def test_D2_regress_after_agreement_is_a_breach(self):
        real = self.venue.handle                                                                  # reconciled once, then the old cash again
        def h(method, target, body):
            J = self.J()[self.n0:]
            fill = max((i for i, r in enumerate(J) if r["type"] == "FILL"), default=None)
            seen = fill is not None and any(r["type"] == "REALITY_CHECKPOINT" and r["body"]["status"] == "EXACT" for r in J[fill:])
            if seen and target.startswith("/v2/account"):
                now, self.venue.cash = self.venue.cash, F(3000)
                try: return real(method, target, body)
                finally: self.venue.cash = now
            return real(method, target, body)
        self.venue.live, self.venue.handle = False, h
        self.trip("SLPT001-RT05")
        self.assertFalse(self.of("REALITY_PENDING")); self.assertTrue(self.points("BREACH")); self.assertEqual(self.sides(), ["buy"])

    def test_D2_not_in_the_old_paths(self):
        self.lag("sell")
        self.go()
        self.assertFalse(self.of("REALITY_PENDING")); self.assertTrue(self.points("BREACH"))

    # ---- one BUY, one SELL, no resend
    def test_one_order_each_way(self):
        for fill in (F(0), F(1, 2)):
            self.venue.sell_fill = fill
            self.assertNotIn(self.trip("SLPT001-RT05")["classification"], PP.CLOSED)
            self.assertEqual(self.sides(), ["buy", "sell"], fill)
            with self.assertRaises((SystemExit, ValueError)): self.trip("SLPT001-RT06")
            self.assertEqual(self.sides(), ["buy", "sell"], fill)
            self.setUp()
        for side in ("buy", "sell"):                                                              # sent, then nothing heard
            real = self.venue._submit
            def h(b):
                if b["side"] == side: raise TimeoutError("lost")
                return real(b)
            self.venue._submit = h
            self.assertEqual(self.trip("SLPT001-RT05")["classification"], "UNRESOLVED")
            want = self.sides()
            self.assertEqual(want, ["buy", "sell"][:1 + (side == "sell")])
            for f in (lambda: self.trip("SLPT001-RT06"), self.dispose):
                with self.assertRaises((SystemExit, ValueError)): f()
            self.assertEqual(self.sides(), want)
            self.setUp()

    def test_partial_and_zero_buy(self):
        real = self.venue._submit
        def half(b):
            code, o = real(b)
            if b["side"] == "buy":
                got = B.floor_to(F(b["qty"]) / 2, F(1, 10**9)); px = F(self.venue.fills[-1]["price"])
                self.venue.cash += (F(b["qty"]) - got) * px; self.venue.btc -= F(b["qty"]) - got
                o.update(filled_qty=self.venue._dec(got), status="canceled"); self.venue.fills[-1]["qty"] = self.venue._dec(got)
            return code, o
        self.venue._submit = half
        self.assertNotIn(self.trip("SLPT001-RT05")["classification"], PP.CLOSED)
        self.assertEqual(self.sides().count("buy"), 1)
        self.setUp()
        self.venue.ask = F(60000)                                                                 # IOC not marketable at the venue
        self.assertEqual(self.trip("SLPT001-RT05")["classification"], "NO_ENTRY")
        self.assertEqual(self.sides(), ["buy"])
        self.after_session(); self.venue.ask = self.market.ask
        self.assertEqual(self.trip("SLPT001-RT06")["classification"], "EXITED_PENDING_ATTRIBUTION")     # NO_ENTRY is proven closed

    # ---- D3
    def breach_then_hand_sale(self):
        self.lag_for("buy", 10**6)
        self.trip("SLPT001-RT05")
        del self.venue._submit, self.venue.handle
        self.venue.cash += self.venue.btc * self.venue.bid - F("0.50"); self.venue.btc = F(0)      # sold by hand, some lost
        self.clock.sleep(2200)

    def test_D3_undisposed_history_refused(self):
        self.breach_then_hand_sale()
        n = len(self.posts())
        with self.assertRaisesRegex(SystemExit, "undisposed BREACH"): self.execute("stepf")
        with self.assertRaisesRegex(ValueError, "neither proven closed nor disposed"):
            PP.check_predecessor(self.J(), self.pred, self.trip_rec("SLPT001-RT06"), "6" * 64)
        self.assertEqual(len(self.posts()), n)

    def test_D3_disposition_then_trip(self):
        self.breach_then_hand_sale()
        self.assertEqual(self.dispose(), 0)
        d, cash = self.of("TRIP_DISPOSITION")[0], F(int(self.venue.cash * 100 + F(1, 2)), 100)
        self.assertEqual((d["classification"], F(d["cash_before"]), F(d["cash_now"])), ("UNRESOLVED", 3000, cash))
        self.assertEqual(F(self.of("ROUND_CLOSED")[-1]["pnl"]), cash - 3000)                       # R20 sees the whole loss
        self.adopt()
        self.assertEqual(self.trip("SLPT001-RT06")["classification"], "EXITED_PENDING_ATTRIBUTION")
        self.assertEqual(self.sides(), ["buy", "buy", "sell"])
        self.clock.sleep(2200)                                                                    # it cleared the past, not the future
        self.venue.cash -= F("0.01")
        with self.assertRaisesRegex(SystemExit, "last passed reconciliation"): self.execute("stepf")

    def test_D3_disposition_refused(self):
        self.lag_for("buy", 10**6)
        self.trip("SLPT001-RT05")
        del self.venue._submit, self.venue.handle
        with self.assertRaisesRegex(SystemExit, "not flat"): self.dispose()                       # still holding
        self.venue.cash += self.venue.btc * self.venue.bid; self.venue.btc = F(0)
        good = self.pred_sha
        self.pred_sha = "0" * 64
        with self.assertRaisesRegex(ValueError, "not the named file"): self.dispose()
        self.pred_sha = good
        self.venue.foreign = True
        with self.assertRaisesRegex(SystemExit, "other positions"): self.dispose()
        self.assertFalse(self.of("TRIP_DISPOSITION"))
        with self.assertRaisesRegex(GovernanceRefusalText, "only D13"):                           # cannot hold an order path
            with PP.paper_invocation("dispose", self.policy, self.broker(True), self.market, self.root, self.d11r, T.CRED, home=self.home,
                                     monotonic=self.clock): pass

    def test_D3_gain_never_offsets(self):
        self.breach_then_hand_sale()
        self.venue.cash += 500
        self.dispose()
        self.assertEqual(F(self.of("ROUND_CLOSED")[-1]["pnl"]), 0)

    def test_D3_disposition_kernel(self):
        def r(t, **b): return {"type": t, "body": b}
        breach, d = r("REALITY_CHECKPOINT", status="BREACH"), r("TRIP_DISPOSITION")
        for J, want in (([], False), ([breach], True), ([breach, r("REALITY_CHECKPOINT", status="EXACT")], True), ([breach, d], False),
                        ([breach, d, breach], True), ([d, breach], True)):
            self.assertEqual(R.undisposed_breach(J), want)

    # ---- C2 (Codex 5c06bbf): each debit counts in R20 exactly once, whatever fails on the way
    def booked(self):
        return sum(F(x["pnl"]) for x in self.of("ROUND_CLOSED"))

    def cash(self):
        return F(int(self.venue.cash * 100 + F(1, 2)), 100)

    def interrupted(self, how):
        """One failed disposition: incomplete order history at its reconciliation, or a crash at its Nth journal append of `how`."""
        if how == "history":
            real, n = self.venue.handle, [0]
            def h(method, target, body):
                code, rows = real(method, target, body)
                if method == "GET" and "status=all" in target:
                    n[0] += 1
                    if n[0] == 3: return code, []
                return code, rows
            self.venue.handle = h
            with self.assertRaisesRegex(SystemExit, "missing from the venue history"): self.dispose()
            self.venue.handle = real
            return
        real = PP.Journal.append
        def append(j, kind, body):
            if kind == how: raise KeyboardInterrupt
            return real(j, kind, body)
        with mock.patch.object(PP.Journal, "append", append):
            with self.assertRaises(KeyboardInterrupt): self.dispose()

    def test_C2_debit_counts_once(self):
        for fail in ((), ("history",), ("history", "history"), ("ROUND_CLOSED",), ("RECONCILE",), ("TRIP_DISPOSITION",)):
            self.breach_then_hand_sale()
            self.dispose()
            self.assertEqual(self.booked(), self.cash() - 3000, fail)
            self.venue.cash -= 15
            posts, done = len(self.posts()), len(self.of("TRIP_DISPOSITION"))
            for how in fail:
                self.interrupted(how)
                self.assertEqual(len(self.of("TRIP_DISPOSITION")), done)
            for _ in range(2):                                                                    # and again: nothing is counted twice
                self.dispose()
                self.assertEqual(self.booked(), self.cash() - 3000, fail)
            self.assertEqual(len(self.posts()), posts)
            self.adopt(); self.clock.sleep(2200)
            with self.assertRaisesRegex(SystemExit, "daily loss stop"): self.trip("SLPT001-RT06")  # the existing R20 gate
            self.assertEqual(len(self.posts()), posts)
            self.setUp()

    def test_C2_open_round_and_a_crash_before_acceptance(self):
        for how in ("history", "ROUND_CLOSED", "RECONCILE", "TRIP_DISPOSITION"):
            self.breach_then_hand_sale()                                                          # the round itself is still open
            self.interrupted(how); self.dispose()
            self.assertEqual(self.booked(), self.cash() - 3000, how)
            self.setUp()

    def test_C2_drift_after_a_clean_trip(self):
        """No breach is on record, so only the cash difference holds the account: a crash must not let the loss through unbooked."""
        for how in ("history", "ROUND_CLOSED", "RECONCILE", "TRIP_DISPOSITION"):
            self.trip("SLPT001-RT05"); self.clock.sleep(2200)
            self.venue.cash -= 15
            self.interrupted(how); self.adopt()
            n = len(self.posts())
            with self.assertRaisesRegex(SystemExit, "last passed reconciliation|daily loss stop"): self.trip("SLPT001-RT06")
            self.dispose()
            self.assertEqual((self.booked(), len(self.posts())), (self.cash() - 3000, n), how)
            with self.assertRaisesRegex(SystemExit, "daily loss stop"): self.trip("SLPT001-RT06")
            self.setUp()

    def test_C2_no_buy_yet_and_no_basis(self):
        def r(t, **b): return {"type": t, "body": b}
        def rec(ok, cash): return r("RECONCILE", ok=ok, ledger={"cash": cash})
        buy = r("SEND_INTENT", coid="c", request={"side": "buy"}, round_open_cash="3000")
        for J, want in (([], None), ([rec("no", "9")], None), ([rec("yes", "3000"), rec("yes", "2985")], 3000), ([buy, rec("yes", "9")], 3000),
                        ([buy, r("ROUND_CLOSED", pnl="-1"), r("ROUND_CLOSED", pnl="-2"), rec("no", "9")], 2997),
                        ([rec("yes", "5"), buy, r("NOT_SENT", coid="c")], 5), ([buy, r("TRIP_DISPOSITION", cash_now="7")], 7)):
            self.assertEqual(PP.accounted_cash(J), want)

    # ---- D4
    def test_D4_session_continuity(self):
        self.trip("SLPT001-RT05")
        self.adopt()
        n = len(self.posts())
        with self.assertRaisesRegex(SystemExit, "previous session has not ended"): self.trip("SLPT001-RT06")
        self.assertEqual((len(self.posts()), len(self.of("SESSION_OPEN"))), (n, 1))

    def test_D4_daily_entries_cumulative(self):
        o, i = None, 5
        while i < 15:
            try:
                o = self.trip(f"SLPT001-RT{i:02d}")
            except SystemExit as e:
                self.assertIn("daily entry capacity exhausted (R19 6/6", str(e)); break
            self.after_session(); i += 1
        st = PP.journal_capacity(self.J())
        self.assertEqual(len([t for t in st["entries"] if t > self.clock() - DAY_NS]), 6)           # history's own sends count too
        self.assertLess(i, 11)
        self.clock.sleep(86400); self.adopt()
        self.assertEqual(self.trip("SLPT001-RT99")["classification"], "EXITED_PENDING_ATTRIBUTION")

    def test_D4_daily_loss_cumulative_and_replayed(self):
        self.trip("SLPT001-RT05")
        self.after_session()
        j = self.journal()
        j.append("ROUND_CLOSED", {"t_ns": str(self.clock()), "pnl": "-15", "residual_btc": "0"})
        n = len(self.posts())
        with self.assertRaisesRegex(SystemExit, "daily loss stop"): self.trip("SLPT001-RT06")
        self.assertEqual(len(self.posts()), n)

    def test_D4_send_check_reads_the_journal_not_memory(self):
        real = PP.P21PaperEngine._rule_failures
        def forget(eng, p, a, quote, now):
            if p.side == "BUY":
                eng.journal.append("ROUND_CLOSED", {"t_ns": str(now), "pnl": "-15", "residual_btc": "0"})      # durable, not in memory
                eng.realized, eng.entries, eng.session_entries = [], [], 0
            return real(eng, p, a, quote, now)
        with mock.patch.object(PP.P21PaperEngine, "_rule_failures", forget):
            self.assertEqual(self.trip("SLPT001-RT05")["classification"], "NO_ENTRY")
        self.assertIn("daily loss stop (R20)", json.dumps(self.of("AUTHORIZATION_KILLED")))
        self.assertEqual(self.sides(), [])

    def test_D4_r20_equals_cash(self):
        self.venue.sell_short = F("0.02")
        for exp in ("SLPT001-RT05", "SLPT001-RT06"):
            self.trip(exp); self.after_session()
        self.assertEqual(sum(F(x["pnl"]) for x in self.of("ROUND_CLOSED")), F(int(self.venue.cash * 100 + F(1, 2)), 100) - 3000)


class AfterRT04X(Trip, Y.RT04X):
    """The real predecessor's shape: RT04 left UNRESOLVED, then closed by RT04-X."""
    def test_first_trip_follows_rt04x(self):
        rt04, rt04_sha = self.rt04_out, X.RT04_CLOSURE
        self.assertEqual(self.x()[0], 0)
        self.__dict__.pop("answer")
        self.clock.sleep(3600)
        self.p0, self.n0 = len(self.posts()), len(self.J())
        with self.assertRaisesRegex(ValueError, "trading records follow"):     # RT04 alone is not closed
            PP.check_predecessor(self.J(), rt04, self.trip_rec_for(rt04_sha), "6" * 64)
        self.pred, self.pred_sha = self.tmp / f"x{self.kx}", self.digest(self.tmp / f"x{self.kx}", X.FILE)
        self.adopt()
        self.assertEqual(self.trip("SLPT001-RT05")["classification"], "EXITED_PENDING_ATTRIBUTION")
        self.assertEqual(self.sides(), ["buy", "sell"])
        self.after_session()
        self.assertEqual(self.trip("SLPT001-RT06")["classification"], "EXITED_PENDING_ATTRIBUTION")

    kx = 1

    def trip_rec_for(self, sha):
        self.pred_sha = sha
        return self.trip_rec("SLPT001-RT05")


GovernanceRefusalText = B.GovernanceRefusal
for _c, _keep in ((MVA, MVA), (AfterRT04X, AfterRT04X)):                                           # fixtures, not their tests
    for _n in dir(_c):
        if _n.startswith("test") and _n not in vars(_keep):
            setattr(_c, _n, None)
del _c, _keep, _n

if __name__ == "__main__":
    unittest.main()
