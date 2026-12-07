"""FD-RT04X-1 author tests (NOT independent verification). Offline: FakeAlpaca at HTTP level, sockets refused. RT04 itself is produced
by the accepted START code against a venue that rounds cash to the cent and takes 25 bp of BTC rounded up (the read of 2026-12-07).
Run from harness/ with PYTHONPATH=.:tests_i:$E/ofc164:$E/ofc199:$E/ofc218:$E/ofc237 (E = the EAR-0025 folder).
"""
import ast
import hashlib
import json
import os
import time
import unittest
from fractions import Fraction as F
from pathlib import Path
from unittest import mock

import test_mkt_headroom as M
import test_p21_paper as T
import test_session_rt04 as W
from fake_alpaca import FakeAlpaca
from sl_pt_001.exact import ceil_cent, floor_to
from sl_pt_001i import binding as BD
from sl_pt_001i import p21_paper as PP
from sl_pt_001i import rt04x as X
from sl_pt_001i.journal import Journal
from sl_pt_001i.lifecycle import GovernanceRefusal, NS, Quote, S, ceil_to
from sl_pt_001i.live_market import MarketDataInvalid
from v1_rule import v1_rule

setUpModule, tearDownModule = T.setUpModule, T.tearDownModule
SHA = "e" * 64


class Venue(FakeAlpaca):
    """live=True: cent-rounded cash; BUY credits q less 25 bp rounded up to 1e-9; SELL credits gross less sell_short."""
    live, sell_fill, sell_short, avail, foreign, clock, lag, status = False, F(1), F(0), None, False, None, 0, {}

    def handle(self, method, target, body):
        code, r = super().handle(method, target, body)
        path = target.split("?")[0]
        if path == "/v2/account":
            c = self.old_cash if self.lag > 0 else self.cash
            if self.live:
                r["cash"] = self._dec(F(int(c * 100 + F(1, 2)), 100))
            r.update(self.status)
            self.lag -= 1
        if path == "/v2/positions":
            for x in r:
                x["qty_available"] = x["qty"] if self.avail is None else self.avail
            if self.foreign:
                r.append({"symbol": "ETHUSD", "asset_class": "crypto", "qty": "1", "qty_available": "1"})
        if path == "/v2/orders" and method == "GET":
            for o in r:
                o.setdefault("submitted_at", o.get("created_at"))
        return code, r

    def _submit(self, b):
        if not self.live:
            code, o = super()._submit(b)
        else:
            q, sell = F(b["qty"]), b["side"] == "sell"
            self.old_cash = self.cash
            if sell and not 0 < self.sell_fill < 1:
                take, self.bid = self.bid, (self.bid if self.sell_fill else F(1))
                code, o = super()._submit(b)
                self.bid = take
            else:
                code, o = super()._submit(b)
            if code == 200 and F(o["filled_qty"]):
                if sell:
                    if self.sell_fill < 1:                             # partial IOC
                        got = floor_to(q * self.sell_fill, X.TICK)
                        self.cash -= (q - got) * F(b["limit_price"]); self.btc += q - got
                        o.update(filled_qty=self._dec(got), status="canceled"); self.fills[-1]["qty"] = self._dec(got)
                    px = max(self.bid, F(b["limit_price"]))             # price improvement to the bid
                    f = F(o["filled_qty"])
                    self.cash += f * (px - F(b["limit_price"])) - self.sell_short
                    self.fills[-1]["price"] = self._dec(px); o["filled_avg_price"] = self._dec(px)
                    self.lag = self.lag_after
                else:
                    self.btc -= ceil_to(q * X.RATE, X.TICK)
        if code == 200:
            o["submitted_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(self.clock() // NS))
        return code, o

    lag_after = 0


class RT04X(W.RT04):
    def setUp(self):
        super().setUp()
        self.venue = Venue(cash="3000", bid=M.P_BID, ask=M.P_ASK, account_id=T.ACCOUNT)
        self.venue.clock = self.clock
        self.history()
        self.clock.sleep(100)
        self.venue.live = True
        with mock.patch.object(PP.P21PaperEngine, "_broker_state_failures", v1_rule):   # BD-002: RT04 ran under the V1 rule
            code, self.rt04_out, rel = self.rt04()
        self.venue.bid, self.venue.ask = self.market.bid, self.market.ask
        doc = PP.verify_closure(self.rt04_out, journal=self.J())
        assert doc["outcome"]["classification"] == "UNRESOLVED" and F(doc["outcome"]["sold_btc"]) == 0, doc["outcome"]
        for k, v in (("RT04_CLOSURE", hashlib.sha256((self.rt04_out / PP.CLOSURE_FILE).read_bytes()).hexdigest()),
                     ("RT04_RELEASE", rel), ("MAX_SELL", F(doc["outcome"]["bought_btc"]))):
            old = getattr(X, k); setattr(X, k, v); self.addCleanup(setattr, X, k, old)
        self.bought = X.MAX_SELL
        self.n0, self.p0, self.out, self.typed = len(self.J()), len(self.posts()), [], []
        self.answer = self.yes
        self.clock.sleep(4000)
        self.closure_bytes = (self.rt04_out / PP.CLOSURE_FILE).read_bytes()

    def J(self):
        return self.journal().records

    def yes(self, prompt):
        return prompt.split("Type exactly")[1].split("  ")[1] if "Type exactly" in prompt else ""

    def rec(self, command, **over):
        if command != "x":
            return super().rec(command, **over)
        return dict(dict(gate=X.GATE, scope=X.SCOPE, candidate_commit=T.COMMIT, policy_digest=self.policy.digest(),
                         d11r_report_sha256="d" * 64, predecessor_closure_sha256=X.RT04_CLOSURE, max_sell_btc=S(X.MAX_SELL),
                         exit_limit_headroom_bps="20", issued_utc=self.utc(self.clock()),
                         expires_utc=self.utc(self.clock() + 86400 * NS)), **over)

    def x(self, **over):
        self.k = getattr(self, "k", 0) + 1
        out = self.tmp / f"x{self.k}"
        code = X.execute(self.policy, self.broker(True), self.market, self.root, self.d11r, T.CRED, self.rec("x", **over), SHA,
                         {"commit": T.COMMIT, "tree": "t" * 40}, self.rt04_out, out, home=self.home, read_input=self.answer_,
                         write=self.out.append, monotonic=self.clock, getter=lambda h, s: self.replay.get(s))
        self.assertFalse(Path(BD._paths(self.home)["lock"]).exists())
        self.assertEqual((self.rt04_out / PP.CLOSURE_FILE).read_bytes(), self.closure_bytes)
        PP.verify_closure(self.rt04_out, journal=self.J())             # RT04 still verifies, unchanged
        doc = X.verify_linked(out, journal=self.J())
        self.assertEqual(doc["outcome"]["certified"], "no")
        self.assertFalse([p for p in self.sells() if p["side"] != "sell"])
        self.assertFalse([r for r in self.J()[self.n0:] if "FEE" in r["type"] and r["type"] != "OP_FEE_UNVERIFIED"])
        return code, doc

    def answer_(self, prompt):
        return self.answer(prompt)

    def sells(self):
        return [json.loads(r["body"]) for r in self.posts()[self.p0:]]

    def nothing(self, why, cls="EXIT_NOT_EXECUTED", **over):
        code, doc = self.x(**over)
        self.assertEqual((code, doc["outcome"]["classification"], self.sells()), (3, cls, []), self.out)
        self.assertIn(why, " ".join(self.out))

    # ---- the round trip
    def test_flat(self):
        held, cash = self.venue.btc, F(int(self.venue.cash * 100 + F(1, 2)), 100)
        self.assertEqual(self.bought - held, ceil_to(self.bought * X.RATE, X.TICK))
        self.venue.sell_short = F("0.02")
        code, doc = self.x()
        o, s = doc["outcome"], self.sells()
        self.assertEqual((code, o["classification"]), (0, "ROUND_TRIP_COMPLETED_FLAT"), self.out)
        self.assertEqual((len(s), s[0]["qty"], s[0]["time_in_force"], s[0]["type"]), (1, S(held), "ioc", "limit"))
        self.assertEqual(F(s[0]["limit_price"]), floor_to(self.market.bid * F(998, 1000), self.policy.price_increment))
        self.assertEqual((o["bought_btc"], o["sold_btc"], o["rt04_opening_cash"]), (S(self.bought), S(held), "3000"))
        self.assertEqual(F(o["final_broker_cash"]), F(int(self.venue.cash * 100 + F(1, 2)), 100))
        self.assertEqual(F(o["net_usd"]), F(o["final_broker_cash"]) - 3000)
        u = o["unattributed"]
        self.assertEqual(F(u["start_btc"]), self.bought - held)
        self.assertEqual(cash + F(o["gross_proceeds_usd"]) - F(u["after_sell_usd"]), F(o["final_broker_cash"]))
        self.assertEqual(o["certification_blockers"], ["positive attributable venue fee evidence missing"])
        self.assertEqual(self.venue.btc, 0)

    def test_r19_r20_and_session_records(self):
        before = [r for r in self.J() if r["type"] == "SESSION_OPEN"]
        _, doc = self.x()
        J = self.J()
        self.assertEqual([r for r in J if r["type"] == "SESSION_OPEN"], before)
        pnl = sum(F(r["body"]["pnl"]) for r in J[self.n0:] if r["type"] == "ROUND_CLOSED")
        self.assertEqual(pnl, F(doc["outcome"]["net_usd"]))            # R20 sees broker cash less RT04 opening cash
        self.assertEqual(sum(r["type"] == "SEND_INTENT" and r["body"]["request"]["side"] == "buy" for r in J[self.n0:]), 0)
        from sl_pt_001i.lifecycle import Engine
        e = Engine.__new__(Engine)
        e.journal, e.ledger = self.journal(), mock.Mock()
        e.auths, e.auth_state, e.ambiguous, e.orders = {}, {}, {}, {}
        e.entries, e.session_entries, e.realized, e._round_open_cash = [], 0, [], None
        e._restore()
        self.assertEqual((e.session_entries, sum(p for _, p in e.realized)), (1, pnl))   # RT04's entry still counts
        self.assertIsNone(e._round_open_cash)

    def test_lagging_balance_is_reread_never_resent(self):
        self.venue.lag_after = 4
        code, doc = self.x()
        self.assertEqual((code, len(self.sells())), (0, 1), self.out)

    def test_zero_headroom(self):
        self.x(exit_limit_headroom_bps="0")
        self.assertEqual(F(self.sells()[0]["limit_price"]), floor_to(self.market.bid, self.policy.price_increment))

    # ---- approval
    def test_decline(self):
        self.answer = lambda p: "no"; self.nothing("DECLINED")
        self.answer = self.yes                                        # nothing was sent: a NEW release may still exit
        self.assertEqual(self.x()[0], 0)

    def test_old_or_wrong_token(self): self.answer = lambda p: "APPROVE 000000000000"; self.nothing("DECLINED")

    def test_slow_approval_not_sent(self):
        def slow(p):
            if "Type exactly" in p:
                self.clock.sleep(91)
            return self.yes(p)
        self.answer = slow; self.nothing("approval after deadline")

    def test_bar_superseded_not_sent(self):
        def a(p):
            if "Type exactly" in p:
                self.market.bar += 60 * NS
            return self.yes(p)
        self.answer = a; self.nothing("R21")

    def moved(self, f):
        def a(p):
            if "Type exactly" in p:
                self.market.bid *= f; self.market.ask *= f; self.venue.bid *= f
            return self.yes(p)
        self.answer = a

    def test_bid_falls_within_headroom_sells(self): self.moved(F(9985, 10000)); self.assertEqual(self.x()[0], 0, self.out)
    def test_bid_falls_past_limit_not_sent(self): self.moved(F(9979, 10000)); self.nothing("nonmarketable")

    def test_data_gap_waits_then_sells_once(self):
        real, n = self.market.bar_t, [0]
        def bar():
            n[0] += 1
            if n[0] <= 2:
                raise MarketDataInvalid("gap")
            return real()
        self.market.bar_t = bar
        self.assertEqual(self.x()[0], 0, self.out); self.assertEqual(len(self.sells()), 1)

    def test_data_gap_exhausted(self):
        self.market.bar_t = lambda: (_ for _ in ()).throw(MarketDataInvalid("gap")); self.nothing("nothing sent")

    def test_release_window(self): self.nothing("exit deadline", expires_utc=self.utc(self.clock() + NS))

    # ---- start bounds, each side
    def test_start_cash_bounds(self):
        led = X.rt04_state(self.J())["cash"]
        for d, ok in ((X.CENT, False), (-X.CENT, False), (X.CENT - F(1, 10**6), True), (-X.CENT + F(1, 10**6), True)):
            self.out.clear()
            with mock.patch.object(Venue, "status", {"cash": S(led - d)}):
                self.answer = lambda p: "no"
                self.nothing("DECLINED" if ok else "start cash difference")

    def test_start_btc_bounds(self):
        self.answer = lambda p: "no"
        top = X.RATE * self.bought + X.TICK
        for btc, ok in ((self.bought, True), (self.bought + X.TICK, False), (ceil_to(self.bought - top, X.TICK), True),
                        (ceil_to(self.bought - top, X.TICK) - X.TICK, False), (F(0), False)):
            self.out.clear(); self.venue.btc = btc
            self.nothing("DECLINED" if ok else "", )
            self.assertEqual("DECLINED" in " ".join(self.out), ok, S(btc))

    def test_unavailable(self): self.venue.avail = "0.0001"; self.nothing("not all available")
    def test_foreign(self): self.venue.foreign = True; self.nothing("other positions")
    def test_ineligible(self): self.venue.status = {"trading_blocked": True}; self.nothing("account not eligible")

    def test_later_order(self):
        for t in (None, self.utc(self.clock())):
            self.out.clear()
            self.venue.history.append({"id": "manual-1", "client_order_id": "manual", "symbol": "BTC/USD", "side": "sell", "qty": "1",
                                       "limit_price": "1", "filled_qty": "0", "status": "canceled", "submitted_at": t})
            self.nothing("order"); self.venue.history.pop()

    def test_open_order(self):
        self.venue.history.append({"id": "m", "client_order_id": "m", "status": "new", "submitted_at": "2026-01-01T00:00:00Z"})
        self.nothing("open order")

    def test_floor(self):
        self.market.bid = self.venue.bid = floor_to(F("10.03") / self.venue.btc, X.CENT) - 1; self.market.ask = self.market.bid + 5
        self.nothing("floor")

    def test_floor_after_headroom(self):
        self.market.bid = F("10.03") / self.venue.btc * F(1001, 1000)
        self.market.bid = self.venue.bid = floor_to(self.market.bid, X.CENT); self.market.ask = self.market.bid + 5
        self.nothing("$10.03 floor")

    # ---- after the sell
    def after(self, short):
        self.venue.sell_short = short
        return self.x()

    def test_after_bounds(self):
        gross = self.venue.btc * self.venue.bid
        _, doc = self.after(X.RATE * gross + 2 * X.CENT)               # past 0.25% + 1 cent
        self.assertEqual(doc["outcome"]["classification"], "UNRESOLVED")
        self.assertEqual((doc["outcome"]["net_usd"], len(self.sells())), ("UNAVAILABLE", 1))

    def test_after_excess_cash(self): self.assertEqual(self.after(F("-0.02"))[1]["outcome"]["classification"], "UNRESOLVED")
    def test_after_full_fee_accepted(self):
        self.assertEqual(self.after(ceil_cent(X.RATE * self.venue.btc * self.venue.bid))[0], 0, self.out)

    def test_exact_bound_predicate(self):
        for d, ok in ((-X.CENT, False), (-X.CENT + F(1, 10**9), True), (F("0.0025") * 10 + X.CENT, False),
                      (F("0.0025") * 10 + X.CENT - F(1, 10**9), True)):
            for pos in (F(0), X.TICK):
                e = mock.Mock(spec=X.RT04XEngine)
                e.attempt_seq, e._broker_btc.return_value, e.identity_failures.return_value, e.realized = 0, pos, [], []
                e.broker = mock.Mock(); e.broker.list_open_orders.return_value = []; e.broker.get_account.return_value = {"cash": str(F(3000) - d)}
                e.ledger = mock.Mock(cash=F(3000), held_btc=F(0), halted=None); e.ledger.open_reservations.return_value = []
                e.journal = mock.Mock(records=[{"type": "FILL", "body": {"qty": "0.0002", "price": "50000"}}]); e.clock = lambda: 1
                self.assertEqual(not X.RT04XEngine._broker_state_failures(e), ok and pos == 0, (d, pos))

    def test_partial(self):
        self.venue.sell_fill = F(1, 2)
        code, doc = self.x()
        self.assertEqual((code, doc["outcome"]["classification"], len(self.sells())), (3, "RESIDUAL", 1), self.out)
        self.assert_no_second()

    def test_zero_fill(self):
        self.venue.sell_fill = F(0)
        code, doc = self.x()
        self.assertEqual((code, doc["outcome"]["classification"], len(self.sells())), (3, "EXIT_NOT_FILLED", 1), self.out)
        self.assert_no_second()

    def test_lost_submit(self):
        self.venue.submit_fault = "lost"
        code, doc = self.x()
        self.assertEqual((code, doc["outcome"]["classification"], len(self.sells())), (3, "UNRESOLVED", 1), self.out)
        self.venue.submit_fault = None; self.assert_no_second()

    def test_uncertain_submit_found_not_resent(self):
        self.venue.submit_fault = "send"
        code, doc = self.x()
        self.assertEqual((code, len(self.sells())), (0, 1), self.out)

    def test_connect_failure_not_sent(self):
        def a(p):
            if "Type exactly" in p:
                real = X.PP.AlpacaPaperBroker.submit_order
                def sub(b, *x, **k):
                    self.venue.submit_fault = "connect"
                    try: return real(b, *x, **k)
                    finally: self.venue.submit_fault = None
                self.enterContext(mock.patch.object(X.PP.AlpacaPaperBroker, "submit_order", sub))
            return self.yes(p)
        self.answer = a
        code, doc = self.x()
        self.assertEqual((code, doc["outcome"]["classification"], self.sells()), (3, "EXIT_NOT_EXECUTED", []), self.out)

    def assert_no_second(self):
        """After any send, no later release can act under RT04X."""
        with self.assertRaisesRegex((ValueError, SystemExit), "trading records follow RT04"):
            self.x()
        self.assertEqual(len(self.sells()), 1)

    def test_flat_then_no_second(self): self.x(); self.assert_no_second()

    # ---- structure and continuity
    def test_engine_refuses_buy_and_run(self):
        with X.invocation(self.policy, self.broker(True), self.market, self.root, self.d11r, T.CRED, self.rt04_out, "20",
                          home=self.home, monotonic=self.clock, getter=lambda h, s: self.replay.get(s)) as e:
            e.recovery = False
            self.assertTrue(e.recovery)
            with self.assertRaises(GovernanceRefusal): e._proposal("BUY")
            with self.assertRaises(GovernanceRefusal): e.run(None)
            e.renewed = e.send_released = True
            self.assertFalse(e._p21_offline())                        # not admitted: the send path stays closed

    def test_readonly_broker_refused(self):
        with self.assertRaises(GovernanceRefusal):
            with X.invocation(self.policy, self.broker(False), self.market, self.root, self.d11r, T.CRED, self.rt04_out, "20",
                              home=self.home, monotonic=self.clock): pass

    def test_wrong_account(self):
        self.venue.account_id = "other"; n = len(self.J())
        with self.assertRaisesRegex(SystemExit, "mismatch"): self.x()
        self.assertEqual((len(self.J()), self.sells()), (n, []))

    def test_tampered_linked_closure(self):
        self.x()
        f = self.tmp / "x1" / X.FILE
        d = json.loads(f.read_bytes()); d["outcome"]["certified"] = "yes"
        data = json.dumps(d).encode(); f.write_bytes(data)
        (self.tmp / "x1" / PP.SUMS).write_text(f"{hashlib.sha256(data).hexdigest()}  {X.FILE}\n")
        with self.assertRaises(ValueError): X.verify_linked(self.tmp / "x1", journal=self.J())

    def pre(self, **k):
        a = dict(home=self.home, journal_dir=self.root, folder=self.rt04_out, d11r_report=self.d11r, sha=SHA, out=self.tmp / "new")
        a.update(k)
        return " ".join(X.preconsumption(**a))

    def test_preconsumption(self):
        tree = lambda: {str(p): p.read_bytes() for p in self.tmp.rglob("*") if p.is_file()}
        before = tree()
        self.assertEqual(self.pre(), "")
        self.assertEqual(tree(), before)
        self.assertIn("output folder", self.pre(out=self.tmp))
        self.assertIn("closure folder is not", self.pre(folder=self.rt03))
        self.assertIn("registered paper state root", self.pre(journal_dir=str(self.tmp / "other")))
        other = self.tmp / "other_report"; other.write_text("x")
        self.assertIn("receipt", self.pre(d11r_report=str(other)))
        lock = Path(BD._paths(self.home)["lock"]); lock.write_text(""); self.assertIn("lock", self.pre()); lock.unlink()
        PP.consume_release(self.home, SHA); self.assertIn("already used", self.pre())
        Journal(self.journal().path).append("SEND_INTENT", {"coid": "z", "request": {"side": "sell"}})
        self.assertIn("trading records follow", self.pre(sha="f" * 64))

    def test_release_gate(self):
        path = self.tmp / "r.json"
        def check(rec, sha=None, commit=T.COMMIT, now=None):
            path.write_text(json.dumps(rec))
            return X.check_release(str(path), sha or hashlib.sha256(path.read_bytes()).hexdigest(), lambda: commit, now or self.clock())
        check(self.rec("x"))
        for over, why in (({"gate": "FD-D13"}, "not a"), ({"extra": "1"}, "not a"), ({"predecessor_closure_sha256": "0" * 64}, "exact RT04"),
                          ({"max_sell_btc": "1"}, "cap"), ({"exit_limit_headroom_bps": "50"}, "headroom"), ({"expires_utc": "x"}, "expired")):
            with self.assertRaisesRegex(SystemExit, why): check(self.rec("x", **over))
        with self.assertRaisesRegex(SystemExit, "does not match"): check(self.rec("x"), sha="0" * 64)
        with self.assertRaisesRegex(SystemExit, "different commit"): check(self.rec("x"), commit="e" * 40)
        with self.assertRaisesRegex(SystemExit, "expired"): check(self.rec("x"), now=self.clock() + 86400 * NS)

    def cli(self, command, env):
        path = self.tmp / "rel.json"; path.write_text(json.dumps(self.rec("x")))
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(X, "_now", self.clock), \
                mock.patch.object(PP, "code_identity", lambda h: (T.COMMIT, "t" * 40)), \
                mock.patch.object(PP, "adopted_policy", lambda *a: self.policy), mock.patch.object(BD, "default_home", lambda: self.home), \
                mock.patch.object(X, "execute", lambda *a, **k: "EXECUTED"), mock.patch("builtins.print"):
            try:
                return X.main([command, "--release-record", str(path), "--release-sha256", sha, "--d11r-report", self.d11r, "--journal-dir",
                               self.root, "--rt04-closure", str(self.rt04_out), "--out", str(self.tmp / "new")]), sha
            except SystemExit as e:
                return str(e), sha

    def test_cli(self):
        used = lambda sha: (Path(self.home) / "releases" / f"{sha}.consumed").exists()
        r, sha = self.cli("check", {}); self.assertEqual((r, used(sha)), (0, False))
        r, sha = self.cli("exit", {}); self.assertIn("release NOT used", r); self.assertFalse(used(sha))
        env = {"APCA_API_KEY_ID": "k", "APCA_API_SECRET_KEY": "s"}
        r, sha = self.cli("exit", env); self.assertEqual((r, used(sha)), ("EXECUTED", True))
        r, sha = self.cli("exit", env); self.assertIn("already used", r)

    def test_production_binding(self):
        src = Path(X.__file__).read_text()
        for v in ("8453cfd96b132ea11dcaa47ccc7f8fdc917cf51d6359537ba02b83a446a77b39",
                  "76ef258077d8d7ac6f709d12d73b170f421fb0ff4cbb444df3ca5c15583885ed", 'MAX_SELL = Fraction("0.000220568")'):
            self.assertEqual(src.count(v), 1)
        self.assertEqual((X.CENT, X.TICK, X.RATE), (F(1, 100), F(1, 10**9), F(25, 10000)))
        self.assertEqual(src.count("paper_broker("), 1)
        names = {n.func.attr for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
        self.assertFalse(names & {"submit_order", "open_session", "reserve_buy", "renew"})

    def test_actual_checkpoint_is_inside_the_start_bounds(self):      # the 2026-12-07T00:16Z read
        db = F("0.000220568") - F("0.000220016")
        self.assertTrue(abs(F("2989.816430582") - F("2989.82")) < X.CENT and 0 <= db <= X.RATE * F("0.000220568") + X.TICK)


for _n in dir(W.RT04):                                                # inherit the fixtures, not the OFC-237 tests
    if _n.startswith("test"):
        setattr(RT04X, _n, None)

if __name__ == "__main__":
    unittest.main()
