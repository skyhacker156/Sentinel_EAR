"""BD-002 author tests (NOT independent verification). Offline: FakeAlpaca, sockets refused. Run from harness/ with
PYTHONPATH=.:tests_i:../bedrock:$E/ofc164:$E/ofc199:$E/ofc218:$E/ofc237:$E/rt04x (E = the EAR-0025 folder)."""
import ast
import dataclasses
import json
import unittest
from fractions import Fraction as F
from pathlib import Path
from unittest import mock

import test_p21_paper as T
import test_rt04x as Y
import test_session_rt04 as W
import test_mkt_headroom as M
from sl_pt_001.exact import floor_to
from sl_pt_001i import p21_paper as PP
from sl_pt_001i import reality as R
from sl_pt_001i.ledger import Ledger
from sl_pt_001i.lifecycle import GovernanceRefusal, NS, S
from v1_rule import v1_rule

setUpModule, tearDownModule = T.setUpModule, T.tearDownModule
FX = json.loads((Path(__file__).parent / "rt04_reality_fixtures.json").read_text())
X = FX["profile"]
P = R.VenueProfile(F(X["usd_step"]), F(X["btc_step"]), F(X["rate"]), F(1, 10**9), F(1, 10**9), F(0), F(X["exit_floor_usd"]))
OBS = R.Observed(F(3000), F(0), F(0), 0, 0, 0, True, 100, 100)
BASE = R.Checkpoint(F(3000), F(1), 0, "h")


def obs(usd, btc, **k):
    return dataclasses.replace(OBS, **dict({"usd": F(usd), "btc": F(btc), "btc_available": F(btc)}, **k))


def rec(e, o):
    return R.reconcile(e, o, P, 100, 10)


class Kernel(unittest.TestCase):
    def test_K1_reconcile_and_executable_fixtures(self):
        for c in FX["reconcile"]:
            buy, gross = F(c["buy"]), F(c["sell_gross"])
            fills = (R.Fill("f", "o", "buy", F(1), F(1)),) if buy or gross else ()
            e = R.Expected(*map(F, c["expected"]), BASE, fills, buy, gross)
            self.assertEqual(rec(e, obs(*c["observed"])).status, c["want"], c["id"])
        for c in FX["executable"]:
            e, o = R.Expected(F(0), F(c["expected_btc"]), BASE, (), F(0), F(0)), obs(0, c["observed_btc"])
            x = R.exit_plan(R.Verdict("BOUNDED"), e, o, F(c["bid"]), c["headroom_bps"], P)
            self.assertEqual(S(x.qty) if isinstance(x, R.ExitPlan) else None, c["want_q"], c["id"])

    def test_K1_K5_trips(self):
        for c in FX["trips"]:
            base, got = BASE, []
            for w in c["windows"]:
                try:
                    e = R.expect(base, [R.Fill(i, w["order"], s, F(q), F(p)) for i, s, q, p in w["fills"]])
                except ValueError:
                    got.append("REJECT"); continue
                o = obs(e.usd - F(w["usd_diff"]), e.btc - F(w["btc_diff"]))
                v = rec(e, o)
                got.append(v.status)
                if v.status == "BOUNDED":
                    base = R.Checkpoint(o.usd, o.btc, 1, "h", v.trip)
            self.assertEqual(got, c["want"], c["id"])

    def test_K2_unknown_first_even_when_numbers_agree(self):
        e = R.expect(R.Checkpoint(F(3000), F(0), 0, "h"), [])
        self.assertEqual(rec(e, OBS).status, "EXACT")                                  # P04
        for k in ({"first_ns": 89}, {"first_ns": 101}, {"last_ns": 101}, {"unsettled": 1}, {"stable": False}, {"open_orders": 1},
                  {"other_positions": 1}, {"btc_available": F(1)}, {"btc": F(-1), "btc_available": F(-1)}):
            v = rec(e, dataclasses.replace(OBS, **k))
            self.assertEqual(v.status, "UNKNOWN", k)
            self.assertIsInstance(R.exit_plan(v, e, OBS, F(50000), 0, P), R.Refusal)
        for o in (None, R.Refusal(("x",)), e):
            self.assertEqual(rec(e, o).status, "UNKNOWN")
        self.assertEqual(rec(None, OBS).status, "UNKNOWN")

    def test_K2_observe_never_defaults(self):
        pos = {"symbol": "BTCUSD", "asset_class": "crypto", "side": "long", "qty": "0.1", "qty_available": "0.1"}
        good = ({"cash": "1.00"}, [pos], [])
        self.assertTrue(R.observe(good, good, 0, 1, 2).stable)
        for other in (({"cash": "1.01"}, [pos], []), ({"cash": "1.00"}, [], []), ({"cash": "1.00"}, [pos], [{}])):
            self.assertFalse(R.observe(good, other, 0, 1, 2).stable)
        bad = [({}, [pos], []), ({"cash": 1.0}, [pos], []), ({"cash": "nan"}, [pos], []), ({"cash": "1e3"}, [pos], []), (None, [pos], []),
               ({"cash": "1"}, None, []), ({"cash": "1"}, [pos, pos], []), ({"cash": "1"}, [pos], None)]
        bad += [({"cash": "1"}, [{k: v for k, v in pos.items() if k != drop}], []) for drop in pos]
        bad += [({"cash": "1"}, [dict(pos, side="short")], []), ({"cash": "1"}, [dict(pos, qty=0.1)], [])]
        for b in bad:
            self.assertIsInstance(R.observe(good, b, 0, 1, 2), R.Refusal, b)

    def test_K3_types_and_replay(self):
        f = R.Fill("f", "o", "buy", F(1, 100), F(100))
        for bad in ([dataclasses.replace(f, qty=0.01)], [dataclasses.replace(f, qty=F(0))], [dataclasses.replace(f, side=None)], [{}],
                    [f, f], [f, dataclasses.replace(f, order_id="other")]):            # GPT: one fill id under two orders
            with self.assertRaises(ValueError): R.expect(BASE, bad)
        used = dataclasses.replace(BASE, trip=R.Trip(orders=frozenset({"o"}), fills=frozenset({"g"})))
        for bad in (f, dataclasses.replace(f, order_id="n", fill_id="g")):
            with self.assertRaises(ValueError): R.expect(used, [bad])
        e = R.expect(BASE, [f])
        self.assertIsInstance(R.exit_plan(R.Verdict("EXACT"), e, e, F(50000), 0, P), R.Refusal)   # an expectation is not an observation
        for status, kind in (("BREACH", R.Refusal), ("UNKNOWN", R.Refusal), ("EXACT", R.ExitPlan)):
            self.assertIsInstance(R.exit_plan(R.Verdict(status), e, obs(0, "0.01"), F(50000), 0, P), kind)

    def test_K5_no_fill_no_allowance(self):
        e = R.expect(R.Checkpoint(F(3000), F(0), 0, "h"), [])
        self.assertEqual(rec(e, obs("2999.995", 0)).status, "BREACH")                  # under a cent, but nothing traded

    def test_K4_sizing_model_agrees(self):
        q = F("0.000220568")
        self.assertEqual(floor_to(q * (1 - P.rate), P.qty_step), F(FX["reconcile"][0]["observed"][1]))

    def test_S2_restart(self):
        def records(c, *after):
            body = c["last"] and {"ok": "yes" if c["last_ok"] else "no", "ledger": {"cash": c["last"][0], "held_btc": c["last"][1]}}
            return ([{"type": "RECONCILE", "body": body}] if body else []) + [{"type": t, "body": {}} for t in after]
        for c in FX["restart"]:
            self.assertEqual(not R.restart_failures(records(c), obs(*c["observed"]), 100, 10), c["want"] == "START", c["id"])
        good = FX["restart"][0]
        for o in (obs(*good["observed"], stable=False), obs(*good["observed"], first_ns=1), obs(*good["observed"], unsettled=1), None):
            self.assertTrue(R.restart_failures(records(good), o, 100, 10))                 # agreeing balances, unusable observation
        for t in R.TRADED:
            self.assertTrue(R.restart_failures(records(good, t), obs(*good["observed"]), 100, 10), t)   # stale reconciliation

    # ---- BD-002C (Codex 28b50a4)
    def story(self, *steps):
        """A journal: buy q / sell q at $50,000, 'EXACT', or 'SEND' (an intent with no fill). Returns Expected."""
        J = [{"type": "P21_BASELINE", "seq": 0, "hash": "h", "body": {"cash": "3000", "btc": "0"}}]
        def add(t, **b): J.append({"type": t, "seq": len(J), "hash": "h", "body": b})
        for n, s in enumerate(steps):
            if s == "EXACT":
                add("REALITY_CHECKPOINT", status="EXACT"); continue
            side, q = s if isinstance(s, tuple) else ("sell", None)
            add("SEND_INTENT", coid=f"o{n}", request={"side": side})
            if q: add("FILL", coid=f"o{n}", fill_id=f"f{n}", qty=q, price="50000")
        return R.from_journal(J)

    def short(self, e, btc, usd="0"):
        return rec(e, obs(e.usd - F(usd), e.btc - F(btc)))

    BUY = ("buy", "0.000220")

    def test_I1_codex_counterexample_cross_order_subsidy(self):
        e = self.story(self.BUY, "EXACT", ("sell", "0.000210"))
        self.assertEqual(e.btc, F("0.000010"))
        self.assertEqual(self.short(e, "0.000000001").status, "BREACH")
        self.assertEqual(self.short(e, "0", "0.005").status, "BOUNDED")                # control: the SELL's own allowance

    def test_I1_same_order_delayed_deduction(self):
        e = self.story(self.BUY, "EXACT")
        self.assertEqual(self.short(e, "0.000000551").status, "BOUNDED")               # after EXACT, before another order
        self.assertEqual(self.short(e, "0.000000552").status, "BREACH")                # no additional increment
        self.assertEqual(self.short(self.story(self.BUY, "EXACT", "EXACT"), "0.000000551").status, "BOUNDED")

    def test_I1_expiry_replay_and_order(self):
        e = self.story(self.BUY, "EXACT", "SEND")                                      # expires at the intent, filled or not
        self.assertEqual(self.short(e, "0.000000001").status, "BREACH")
        self.assertEqual((e.base.trip.orders, e.base.trip.fills, e.base.trip.bought), ({"o0"}, {"f0"}, F("0.00022")))   # totals kept
        for again in (R.Fill("f0", "new", "buy", F(1), F(1)), R.Fill("new", "o0", "buy", F(1), F(1))):
            with self.assertRaises(ValueError): R.expect(e.base, [again])
        e = self.story(self.BUY)
        v = self.short(e, "0.000000300")
        spent = R.expect(R.Checkpoint(e.usd, e.btc - F("0.000000300"), 1, "h", v.trip), [])
        self.assertEqual((v.status, self.short(spent, "0.000000001").status), ("BOUNDED", "BREACH"))   # consumed once
        with self.assertRaisesRegex(ValueError, "before the previous one"): self.story(self.BUY, ("sell", "0.0001"))

    def test_I2_undisposed_breach_blocks_restart(self):
        ok = {"type": "RECONCILE", "body": {"ok": "yes", "ledger": {"cash": "3000", "held_btc": "0"}}}
        def seen(s): return {"type": "REALITY_CHECKPOINT", "body": {"status": s}}
        for J in ([ok, seen("BREACH")], [ok, seen("BREACH"), seen("EXACT")], [ok, seen("BREACH"), seen("EXACT"), ok], [seen("BREACH")]):
            self.assertIn("an undisposed BREACH is on record", R.restart_failures(J, OBS, 100, 10))
        for J in ([ok], [ok, seen("EXACT")], [seen("BOUNDED"), ok], [seen("UNKNOWN"), ok], []):
            self.assertEqual(R.restart_failures(J, OBS, 100, 10), ())

    def test_pure(self):
        src = Path(R.__file__).read_text()
        mods = {n.module for n in ast.walk(ast.parse(src)) if isinstance(n, ast.ImportFrom)} | \
            {a.name for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Import) for a in n.names}
        self.assertEqual(mods, {"re", "dataclasses", "fractions", "sl_pt_001.exact"})


class Harness(W.RT04):
    def setUp(self):
        self.__dict__.pop("answer", None)
        super().setUp()
        self.venue = Y.Venue(cash="3000", bid=M.P_BID, ask=M.P_ASK, account_id=T.ACCOUNT)
        self.venue.clock = self.clock
        self.history()
        self.clock.sleep(100)
        self.venue.live, self.p0, self.n0 = True, len(self.posts()), len(self.J())

    def J(self):
        return self.journal().records

    def go(self):
        code, out, _ = self.rt04()
        doc = PP.verify_closure(out, journal=self.J())
        self.assertEqual(doc["outcome"]["certified"], "no")
        self.assertFalse([r for r in self.J() if r["type"] == "OP_FEE_EVIDENCE"])
        return doc["outcome"], [json.loads(r["body"]) for r in self.posts()[self.p0:]]

    def points(self, status=None):
        return [r["body"] for r in self.J()[self.n0:] if r["type"] == "REALITY_CHECKPOINT" and status in (None, r["body"]["status"])]

    def test_H1_history_unchanged_under_v1(self):
        with mock.patch.object(PP.P21PaperEngine, "_broker_state_failures", v1_rule):
            o, sent = self.go()
        self.assertEqual((o["classification"], [x["side"] for x in sent]), ("UNRESOLVED", ["buy"]))

    def test_H2_H3_H7_native_exit(self):
        self.venue.sell_short = F("0.02")
        o, sent = self.go()
        self.assertEqual((o["classification"], [x["side"] for x in sent]), ("EXITED_PENDING_ATTRIBUTION", ["buy", "sell"]))
        self.assertEqual((self.venue.btc, len(self.points("BOUNDED"))), (0, 2))
        self.assertLess(F(sent[1]["qty"]), F(sent[0]["qty"]))                        # sold the observed quantity
        for b in self.points("BOUNDED"):
            for k in ("usd", "btc"):
                self.assertEqual(F(b["expected"][k]) - F(b["observed"][k]), F(b["difference"][k]))
            self.assertEqual(b["profile"]["status"], "UNVERIFIED")
        text = json.dumps(self.points())
        self.assertNotIn(T.ACCOUNT, text); self.assertNotIn("PAFAKE", text)
        J = self.J()[self.n0:]
        end = F([r for r in J if r["type"] == "RECONCILE"][-1]["body"]["ledger"]["cash"])
        self.assertEqual(sum(F(r["body"]["pnl"]) for r in J if r["type"] == "ROUND_CLOSED"), end - 3000)        # R20
        self.assertEqual(len([r for r in J if r["type"] == "SEND_INTENT" and r["body"]["request"]["side"] == "buy"]), 1)   # R19
        self.assertEqual(len([r for r in J if r["type"] == "SESSION_OPEN"]), 1)      # RT04's own FD-SESSION-1 transition (R17)

    def test_S4_one_trip_locks_hold(self):
        self.go()
        n = len(self.posts())
        with self.assertRaisesRegex(SystemExit, "exact adopted policy fields changed"): self.execute("stepf")
        with PP.paper_invocation("run", self.policy, self.broker(True), self.market, self.root, self.d11r, T.CRED, home=self.home,
                                 monotonic=self.clock, getter=lambda h, s: self.replay.get(s)) as (eng, _):
            eng.renewed = eng.send_released = True
            eng.deadlines = {"BUY": self.clock() + 300 * NS}
            with self.assertRaisesRegex(GovernanceRefusal, "single round trip"): eng._proposal("BUY")
        with self.assertRaises(ValueError):
            PP.verify_predecessor(self.J(), self.tmp / f"start{self.n - 1}", PP.AUTHORIZED_PREDECESSOR_CLOSURE, "0" * 64, "NEW")
        self.assertIn("first-contact BUY already filled", (Path(PP.__file__).parent / "lifecycle.py").read_text())
        self.assertEqual(len(self.posts()), n)

    def test_H4_breach_after_buy_traps_nothing_silently(self):
        real = self.venue._submit
        def worse(b):
            out = real(b)
            if b["side"] == "buy": self.venue.btc -= F(1, 10**9)                     # one step past the bound
            return out
        self.venue._submit = worse
        o, sent = self.go()
        self.assertEqual((o["classification"], [x["side"] for x in sent]), ("UNRESOLVED", ["buy"]))
        self.assertTrue(self.points("BREACH")); self.assertFalse(self.points("BOUNDED"))
        self.assertFalse([r for r in self.J()[self.n0:] if r["type"] == "OP_FEE_PENDING"])
        self.assertTrue(all(b["observed"] and b["expected"] for b in self.points("BREACH")))    # both sides recorded
        with self.assertRaisesRegex(SystemExit, "undisposed BREACH"): self.execute("stepf")

    def test_H4_late_difference_after_acceptance(self):
        real, n = self.venue.handle, [0]
        def late(method, target, body):
            if len(self.points("BOUNDED")) == 1 and not n[0] and self.venue.btc: n[0] = 1; self.venue.btc -= F(2, 10**9)
            return real(method, target, body)
        self.venue.handle = late
        o, sent = self.go()
        self.assertEqual(([x["side"] for x in sent], o["classification"]), (["buy"], "UNRESOLVED"))

    def test_H4_sell_bounds(self):
        self.venue.sell_short = F("0.05")
        o, sent = self.go()
        self.assertEqual((o["classification"], len(sent)), ("UNRESOLVED", 2))

    def test_unknown_blocks_exit(self):
        for k, v in (("avail", "0.0001"), ("foreign", True)):
            real = self.venue.handle
            def h(method, target, body, k=k, v=v):
                if self.venue.btc: setattr(self.venue, k, v)
                return real(method, target, body)
            self.venue.handle = h
            o, sent = self.go()
            self.assertEqual([x["side"] for x in sent], ["buy"], k); self.assertTrue(self.points("UNKNOWN"))
            self.setUp()

    def test_exit_needs_the_kernel_plan(self):
        for x in (R.Refusal(("no plan",)), R.ExitPlan(F(1), F(1))):
            with mock.patch.object(R, "exit_plan", return_value=x):
                self.assertEqual([y["side"] for y in self.go()[1]], ["buy"])
            self.setUp()

    def counts(self, sent):
        """(BUY POSTs, SELL POSTs, SELL intents): actual sends, not distinct order ids."""
        sides = [x["side"] for x in sent]
        intents = [r for r in self.J()[self.n0:] if r["type"] == "SEND_INTENT" and r["body"]["request"]["side"] == "sell"]
        return sides.count("buy"), sides.count("sell"), len(intents)

    def test_H5_one_sell_only(self):
        for fill in (F(1), F(0), F(1, 2)):
            self.venue.sell_fill = fill
            o, sent = self.go()
            self.assertEqual(self.counts(sent), (1, 1, 1), fill)
            self.assertEqual(o["classification"] == "EXITED_PENDING_ATTRIBUTION", fill == 1, (fill, o["classification"]))
            self.setUp()

    # ---- FD-BEDROCK-2C: a BREACH that clears itself within the run
    def lag(self, side, reads=4):
        """After one fill on `side`, the venue reports its old balances for a while, then the truth."""
        submit, handle, left = self.venue._submit, self.venue.handle, [0, None]
        def s(b):
            old = self.venue.cash, self.venue.btc
            out = submit(b)
            if b["side"] == side: left[:] = [reads, old]
            return out
        def h(method, target, body):
            if method == "GET" and left[0] and target.split("?")[0] in ("/v2/account", "/v2/positions"):
                left[0] -= 1
                now = self.venue.cash, self.venue.btc
                self.venue.cash, self.venue.btc = left[1]
                try: return handle(method, target, body)
                finally: self.venue.cash, self.venue.btc = now
            return handle(method, target, body)
        self.venue._submit, self.venue.handle = s, h

    def test_2C_breach_then_agreement_sends_no_exit(self):
        self.lag("buy")
        o, sent = self.go()
        seen = [b["status"] for b in self.points()]
        self.assertIn("BREACH", seen)
        self.assertIn(seen[-1], ("EXACT", "BOUNDED"))                                # it did clear itself within the run
        self.assertEqual(self.counts(sent), (1, 0, 0))
        self.assertGreater(self.venue.btc, 0)
        self.assertNotIn(o["classification"], ("NO_ENTRY", "ROUND_TRIP_COMPLETED_FLAT", "EXITED_PENDING_ATTRIBUTION"))

    def test_2C_control_breach_after_the_last_order(self):
        self.lag("sell")
        o, sent = self.go()
        self.assertIn("BREACH", [b["status"] for b in self.points()])
        self.assertEqual(self.counts(sent), (1, 1, 1))                               # nothing left to send; no second order either

    def test_2C_breach_blocks_proposal_and_intent_on_both_sides(self):
        with self.invocation() as (eng, _):
            eng.deadlines = {s: self.clock() + 300 * NS for s in ("BUY", "EXIT")}
            self.assertEqual(eng._intent_failures("BUY") + eng._intent_failures("EXIT"), [])
            eng.journal.append("REALITY_CHECKPOINT", {"status": "BREACH"})
            eng.journal.append("REALITY_CHECKPOINT", {"status": "EXACT"})
            with mock.patch.object(PP.F3FixtureEngine, "_rule_failures", lambda *a: []):      # only the gate under test
                for side in ("BUY", "EXIT"):
                    with self.assertRaisesRegex(GovernanceRefusal, "undisposed BREACH"): eng._proposal_inner(side)
                    self.assertEqual(eng._rule_failures(mock.Mock(side=side), None, None, 0), ["an undisposed BREACH is on record"])

    def test_H5_lost_sell(self):
        real = self.venue._submit
        def h(b):
            if b["side"] == "sell": raise TimeoutError("lost")
            return real(b)
        self.venue._submit = h
        o, sent = self.go()
        self.assertEqual((self.counts(sent), o["classification"]), ((1, 1, 1), "UNRESOLVED"))

    def test_I1_native_delayed_deduction(self):
        """The fee lands after the exit proposal's EXACT check: accepted for the BUY, the stale proposal dies unsent, one SELL follows."""
        real, hit = self.venue.handle, []
        def h(method, target, body):
            J = self.J()
            fill = max((r["seq"] for r in J[self.n0:] if r["type"] == "FILL"), default=None)
            if not hit and fill and any(r["type"] == "REALITY_CHECKPOINT" and r["body"]["status"] == "EXACT" for r in J[fill:]):
                hit.append(1); self.venue.btc -= F(1, 10**7)
            return real(method, target, body)
        self.venue.live, self.venue.handle = False, h
        o, sent = self.go()
        self.assertEqual((self.counts(sent), hit, o["classification"]), ((1, 1, 1), [1], "EXITED_PENDING_ATTRIBUTION"))

    def test_H5_lost_and_zero_and_partial(self):
        self.venue.submit_fault = "lost"
        self.assertEqual((self.go()[0]["classification"], len(self.posts()) - self.p0), ("UNRESOLVED", 1)); self.setUp()
        self.venue.sell_fill = F(0)
        o, sent = self.go()
        sells = [x["client_order_id"] for x in sent if x["side"] == "sell"]
        self.assertEqual(([x["side"] for x in sent].count("buy"), len(set(sells))), (1, len(sells)))
        self.assertNotIn(o["classification"], ("NO_ENTRY", "ROUND_TRIP_COMPLETED_FLAT")); self.setUp()
        self.venue.sell_fill = F(1, 2)
        o, sent = self.go()
        self.assertEqual([x["side"] for x in sent].count("buy"), 1)
        self.assertNotIn(o["classification"], ("NO_ENTRY", "ROUND_TRIP_COMPLETED_FLAT"))

    def invocation(self):
        return PP.paper_invocation("run", self.policy, self.broker(True), self.market, self.root, self.d11r, T.CRED, home=self.home,
                                   monotonic=self.clock, getter=lambda h, s: self.replay.get(s))

    def test_no_checkpoint_inside_an_unsettled_split_order(self):
        with self.invocation() as (eng, _):
            eng.attempt_seq = len(eng.journal.records)
            eng.journal.append("SEND_INTENT", {"coid": "c", "request": {"side": "buy"}})
            for i in ("f1", "f2"):
                eng.journal.append("FILL", {"coid": "c", "fill_id": i, "qty": "0.0001", "price": "50000"})
                eng.ledger.cash -= 5; eng.ledger.held_btc += F("0.0001")
                self.venue.cash -= 5; self.venue.btc += F("0.0001")                 # the numbers agree at every child fill
                self.assertIn("an order is not final", eng._broker_state_failures())
            self.assertEqual({r["body"]["status"] for r in eng.journal.records[eng.attempt_seq:] if r["type"] == "REALITY_CHECKPOINT"}, {"UNKNOWN"})
            eng.journal.append("TERMINAL", {"coid": "c", "side": "BUY", "status": "filled", "outcome": "FULL", "filled_qty": "0.0002"})
            self.assertEqual(eng._broker_state_failures(), [])
            eng.ledger.cash += 1                                                    # ledger no longer equals its own journal
            self.assertIn("ledger differs from its journal", eng._broker_state_failures())

    def test_acceptance_is_one_durable_record(self):
        with mock.patch.object(Ledger, "resync", autospec=True, side_effect=self.crash):
            with self.assertRaises(KeyboardInterrupt): self.go()
        b = self.points("BOUNDED")
        self.assertEqual((len(b), len(b[0]["trip"]["orders"]), len(b[0]["trip"]["fills"])), (1, 1, 1))
        with self.assertRaises(SystemExit): self.execute("stepf")                    # restart refuses; nothing is re-accepted
        self.assertEqual(len(self.points("BOUNDED")), 1)

    def crash(self, ledger, cash, btc, why):
        if "BD-002" in why:
            raise KeyboardInterrupt
        ledger.cash, ledger.held_btc = F(cash), F(btc)

    def test_restart_cash_drift_refused(self):
        self.venue.cash -= F("0.01")
        with self.assertRaisesRegex(SystemExit, "last passed reconciliation"): self.execute("stepf")


class Manual(T.Paper):
    def test_H6_approval(self):
        for a, sides in ((lambda p: "no", []), (lambda p: "APPROVE 000000000000", []), (None, ["buy", "sell"])):
            self.__dict__.pop("answer", None); self.setUp()
            if a: self.answer = a
            T.Corrections.trade(self)
            self.assertEqual([json.loads(r["body"])["side"] for r in self.posts()], sides)

    def test_H6_late(self):
        real = self.answer
        self.answer = lambda p: (self.clock.sleep(91), real(p))[1]
        T.Corrections.trade(self)
        self.assertEqual(self.posts(), [])


for _c, _b in ((Harness, W.RT04), (Manual, T.Paper)):                                # fixtures, not their tests
    for _n in dir(_b):
        if _n.startswith("test"):
            setattr(_c, _n, None)
del _c, _b                                                                           # or the loader would collect them again

if __name__ == "__main__":
    unittest.main()
