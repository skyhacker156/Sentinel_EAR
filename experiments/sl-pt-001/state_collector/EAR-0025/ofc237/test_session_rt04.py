"""OFC-237 author tests (NOT independent verification): FD-SESSION-1 one-use governed session transition for ONE RT04
successor bound to the exact RT03 closure; prospective entry-capacity readiness before the START marker; R17/R19/R20
unweakened. Offline only (FakeAlpaca, sockets refused). Real-shape history: SESSION_OPEN without end, a legacy
sent+canceled BUY intent, RT01 manual sent+canceled, RT02 START sent+canceled, RT03 START killed by R19 unsent.
Actual RT02 quotes are reused for RT04 (proposal 43706.48/43715.16, send 43706.70/43717.82).
Run from harness/ with PYTHONPATH=.:tests_i:<EAR-0025>/ofc164:<EAR-0025>/ofc199:<EAR-0025>/ofc218
"""
import hashlib
import json
import os
import unittest
from fractions import Fraction
from unittest import mock

import test_mkt_headroom as M
import test_p21_paper as T
import test_single_start as SS
from sl_pt_001i import p21_paper as PP
from sl_pt_001i.journal import Journal
from sl_pt_001i.lifecycle import DAY_NS, S, ceil_to
from sl_pt_001i.mode_a import state_dir_for

NS, COMMIT = T.NS, T.COMMIT
setUpModule, tearDownModule = T.setUpModule, T.tearDownModule


class RT04(unittest.TestCase):
    setUp = M.RT03.setUp

    # ---------------------------------------------------------------- real-shape history
    def legacy_prefix(self, recent_intents=0):
        """Pre-P2.1 records as the account journal holds them before RT01: one SESSION_OPEN without end (seq3 shape)
        and one legacy BUY intent sent and canceled ZERO (seq20 shape), 3 days old. For the daily-cap control only,
        extra recent canceled intents are placed BEFORE that SESSION_OPEN (they count in the rolling 24 h, not in the
        session), so the historical RT01/RT02 sends remain valid."""
        d = state_dir_for(self.root, "paper")
        os.makedirs(d, exist_ok=True)
        j = Journal(os.path.join(d, "journal.jsonl"))
        ages = [3600 * NS] * recent_intents + [None, 3 * DAY_NS]
        for i, age in enumerate(ages):
            if age is None:
                j.append("SESSION_OPEN", {"end_ns": ""})
                continue
            coid = f"LEGACY-{i:02d}"
            j.append("SEND_INTENT", {"auth_id": "a" * 63 + str(i), "coid": coid, "round_open_cash": "3000",
                                     "t_intent_ns": str(self.clock() - age),
                                     "request": {"client_order_id": coid, "side": "buy", "symbol": "BTC/USD",
                                                 "qty": "0.000113079", "limit_price": "43715.16", "type": "limit",
                                                 "time_in_force": "ioc"}})
            j.append("ORDER_ACK", {"coid": coid, "status": "canceled", "venue_id": f"legacy-{i}"})
            self.venue.history.append({"id": f"legacy-{i}", "client_order_id": coid, "symbol": "BTC/USD",  # venue
                                       "asset_class": "crypto", "side": "buy", "type": "limit",          # history
                                       "time_in_force": "ioc", "qty": "0.000113079", "limit_price": "43715.16",
                                       "filled_qty": "0", "filled_avg_price": None, "status": "canceled",
                                       "created_at": "2026-11-20T00:00:00Z"})
            j.append("TERMINAL", {"coid": coid, "filled_qty": "0", "outcome": "ZERO", "side": "BUY", "status": "canceled"})

    def history(self, **prefix):
        """legacy prefix -> RT01 manual (sent, canceled) -> RT02 START (sent, canceled) -> RT03 START under the
        accepted RT03 code (no prospective readiness): authorization killed by R19, nothing sent. Then the production
        RT03 binding is pointed at this fixture RT03 closure (prior START count stays at its production value 2)."""
        self.legacy_prefix(**prefix)
        SS.SingleStart.predecessor(self)                                     # RT01 manual, constants -> RT01
        self.send_quote, self.venue_quote = (M.P_BID, M.P_ASK), (M.P_BID, "44715.16")
        with mock.patch.object(PP, "start_readiness_failures", lambda *a: []):   # the accepted RT02 behaviour
            code, rt02, rt02_rel = self.start(experiment_id="SLPT001-P21-RT02")
        self.venue.ask = Fraction(M.P_ASK)
        PP.AUTHORIZED_PREDECESSOR_CLOSURE = hashlib.sha256((rt02 / PP.CLOSURE_FILE).read_bytes()).hexdigest()
        PP.AUTHORIZED_PREDECESSOR_RELEASE, PP.AUTHORIZED_PREDECESSOR_SCOPE = rt02_rel, "D13S_SINGLE_START_ROUND_TRIP"
        PP.AUTHORIZED_PRIOR_STARTS = 1
        self.pred, self.pred_sha = rt02, PP.AUTHORIZED_PREDECESSOR_CLOSURE
        self.send_quote = self.venue_quote = None
        n = len(self.posts())
        with mock.patch.object(PP, "start_readiness_failures", lambda *a: []):   # the accepted RT03 behaviour
            code, rt03, rt03_rel = self.start(experiment_id="SLPT001-P21-RT03")
        self.assertEqual(len(self.posts()), n)                                    # RT03 sent nothing
        J = self.journal().records
        a0 = max(r["seq"] for r in J if r["type"] == "P21_PAPER_EXPERIMENT")
        killed = [r["body"] for r in J[a0:] if r["type"] == "AUTHORIZATION_KILLED"]
        self.assertTrue(killed and "session entry cap (R19)" in json.dumps(killed))
        self.assertFalse([r for r in J[a0:] if r["type"] == "SEND_INTENT"])
        self.assertEqual(PP.verify_closure(rt03, journal=J)["outcome"]["classification"], "NO_ENTRY")
        self.rt03, self.rt03_sha = rt03, hashlib.sha256((rt03 / PP.CLOSURE_FILE).read_bytes()).hexdigest()
        PP.AUTHORIZED_PREDECESSOR_CLOSURE, PP.AUTHORIZED_PREDECESSOR_RELEASE = self.rt03_sha, rt03_rel
        PP.AUTHORIZED_PRIOR_STARTS = 2                                            # production value
        self.pred, self.pred_sha = rt03, self.rt03_sha
        return J

    def rt04(self, fd=True, **over):
        self.fd_session = fd
        self.send_quote, self.venue_quote = (M.S_BID, M.S_ASK), None
        try:
            return self.start(**dict({"experiment_id": "SLPT001-P21-RT04"}, **over))
        finally:
            self.fd_session = False

    def tail(self, n0):
        return self.journal().records[n0:]

    def assert_nothing_started(self, n0, posts0, why):
        R = self.tail(n0)
        self.assertEqual(len(self.posts()), posts0)
        self.assertFalse([r for r in R if r["type"] in ("P21_START_AUTHORITY", "SEND_INTENT") or
                          (r["type"] == "P21_PAPER_EXPERIMENT" and r["body"]["scope"] == "D13S_SINGLE_START_ROUND_TRIP")])
        self.assertFalse([r for r in R if r["type"] == "SESSION_OPEN"])
        ref = [r["body"] for r in R if r["type"] == "P21_START_READINESS_REFUSED"]
        self.assertTrue(ref and why in json.dumps(ref), ref)

    # ---------------------------------------------------------------- tests
    def test_S0_production_binding(self):
        self.assertEqual((PP.AUTHORIZED_PREDECESSOR_CLOSURE, PP.AUTHORIZED_PREDECESSOR_RELEASE),
                         ("82c23a83c7da76e25e65f10da839c6c802de063991ae7e645199c48a97d53ce1",
                          "3e583c71cdedaa123bbf7708e669045296963f7046d27c5a7edbad48100dc7c9"))
        self.assertEqual((PP.AUTHORIZED_PREDECESSOR_SCOPE, PP.AUTHORIZED_PRIOR_STARTS, PP.AUTHORIZED_EXPERIMENT_ID),
                         ("D13S_SINGLE_START_ROUND_TRIP", 2, "SLPT001-P21-RT04"))
        self.assertEqual((PP.SESSION_TRANSITION, PP.SESSION_R17_CUTOFF_S, PP.ENTRY_HEADROOM_BPS, PP.MAX_START_RESERVATION),
                         ("FD-SESSION-1", 1800, "5", Fraction("15.00")))
        self.assertEqual(self.policy.entry_cutoff_s, PP.SESSION_R17_CUTOFF_S)         # adopted R17 value
        self.assertEqual((self.policy.max_entries_per_session, self.policy.max_entries_per_day), (3, 6))

    def test_S1_real_shape_history_and_rt04_fills_only_under_transition(self):
        J = self.history()
        buys = [r for r in J if r["type"] == "SEND_INTENT" and r["body"]["request"]["side"] == "buy"]
        self.assertEqual(len(buys), 3)                                              # legacy, RT01, RT02
        self.assertEqual([r["body"]["end_ns"] for r in J if r["type"] == "SESSION_OPEN"], [""])
        n0, p0 = len(J), len(self.posts())
        code, out, sha = self.rt04()
        self.assertEqual(code, 0)
        R = self.tail(n0)
        sess = [r for r in R if r["type"] == "SESSION_OPEN"]
        mark = [r for r in R if r["type"] == "P21_PAPER_EXPERIMENT" and r["body"]["scope"] == "D13S_SINGLE_START_ROUND_TRIP"]
        self.assertEqual(len(sess), 1)
        self.assertEqual(sess[0]["seq"] + 1, mark[0]["seq"])                        # transition, then the marker
        b = sess[0]["body"]
        self.assertEqual((b["transition"], b["release_sha256"], b["experiment_id"], b["predecessor_closure_sha256"]),
                         ("FD-SESSION-1", sha, "SLPT001-P21-RT04", self.rt03_sha))
        self.assertEqual(int(b["end_ns"]), PP._utc_ns(mark[0]["body"]["session_end_utc"]))
        sides = [json.loads(r["body"])["side"] for r in self.posts()[p0:]]
        self.assertEqual(sides, ["buy", "sell"])                                    # one entry, then the exit
        L = ceil_to(Fraction(M.P_ASK) * Fraction(10005, 10000), self.policy.price_increment)
        self.assertEqual(json.loads(self.posts()[p0]["body"])["limit_price"], S(L))
        doc = PP.verify_closure(out, journal=self.journal().records)
        self.assertEqual((doc["outcome"]["classification"], doc["outcome"]["certified"]), ("ROUND_TRIP_COMPLETED_FLAT", "no"))
        for f in (self.rt03,):                                                       # history still verifies
            PP.verify_closure(f, journal=self.journal().records)

    def test_S2_runtime_r17_under_transitioned_session(self):
        """After the transition the engine runs under the bounded session end: if the send happens at or after
        entry deadline (= session end - R17 cutoff), R17 itself is among the send-stage refusals (not only FD-C-4)."""
        self.history()
        n0, p0 = len(self.journal().records), len(self.posts())
        soon = self.utc(self.clock() + 2 * NS)                                     # entry deadline 2 s ahead
        self.advance_at_auto = 3 * NS                                              # send happens after it
        code, out, _ = self.rt04(entry_deadline_utc=soon)
        self.assertEqual(len(self.posts()), p0)                                    # nothing sent
        killed = [r["body"] for r in self.tail(n0) if r["type"] == "AUTHORIZATION_KILLED"]
        self.assertTrue(killed and "entry cutoff before session end (R17)" in json.dumps(killed), killed)
        self.assertEqual(PP.verify_closure(out, journal=self.journal().records)["outcome"]["classification"], "NO_ENTRY")

    def test_N1_without_transition_readiness_refuses_before_start(self):
        J = self.history()
        n0, p0 = len(J), len(self.posts())
        with self.assertRaisesRegex(SystemExit, r"prospective session entry capacity exhausted \(R19 3/3\)"):
            self.rt04(fd=False)
        self.assert_nothing_started(n0, p0, "R19 3/3")

    def test_N2_repeated_transition_refused(self):
        J = self.history()
        Journal(self.journal().path).append("SESSION_OPEN", {"end_ns": "1", "transition": "FD-SESSION-1",
                                                             "release_sha256": "f" * 64})
        n0, p0 = len(self.journal().records), len(self.posts())
        with self.assertRaisesRegex(SystemExit, "transition already used"):
            self.rt04()
        self.assert_nothing_started(n0, p0, "one-use")

    def test_N3_rolling_daily_cap_exhausted(self):
        J = self.history(recent_intents=4)                                         # 4 recent + RT01 + RT02 = 6
        n0, p0 = len(J), len(self.posts())
        with self.assertRaisesRegex(SystemExit, r"prospective daily entry capacity exhausted \(R19 6/6"):
            self.rt04()
        self.assert_nothing_started(n0, p0, "daily entry capacity")

    def test_N4_daily_loss_stop(self):
        self.history()
        Journal(self.journal().path).append("ROUND_CLOSED", {"t_ns": str(self.clock() - 3600 * NS), "pnl": "-15.00"})
        n0, p0 = len(self.journal().records), len(self.posts())
        with self.assertRaisesRegex(SystemExit, r"daily loss stop \(R20\)"):
            self.rt04()
        self.assert_nothing_started(n0, p0, "R20")

    def test_N5_r17_cutoff_and_session_end_binding(self):
        J = self.history()
        n0, p0 = len(J), len(self.posts())
        past = self.utc(self.clock() - NS)                                         # entry deadline already passed
        with self.assertRaisesRegex(SystemExit, r"entry cutoff before session end \(R17\)"):
            self.rt04(entry_deadline_utc=past)
        self.assert_nothing_started(n0, p0, "R17")
        n0 = len(self.journal().records)
        late = self.utc(PP._utc_ns(self.rec("start")["entry_deadline_utc"]) + 3600 * NS)
        with self.assertRaisesRegex(SystemExit, "session end is not entry deadline"):
            self.rt04(session_end_utc=late)                                         # longer session: refused
        self.assert_nothing_started(n0, p0, "session end")

    def test_N6_altered_history_refused(self):
        J = self.history()
        path = self.journal().path
        lines = open(path, encoding="utf-8").read().splitlines()
        i = next(k for k, l in enumerate(lines) if '"LEGACY-01"' in l and "SEND_INTENT" in l)
        new = lines[i].replace('"43715.16"', '"43715.17"')                          # rewrite the legacy intent
        self.assertNotEqual(new, lines[i]); lines[i] = new
        open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
        p0 = len(self.posts())
        with self.assertRaisesRegex(Exception, "journal integrity failure at seq 1"):
            self.rt04()
        self.assertEqual(len(self.posts()), p0)

    def test_N7_admission_identity_cap_transition_fields(self):
        self.pred_sha = PP.AUTHORIZED_PREDECESSOR_CLOSURE
        path = self.tmp / "rel237.json"

        def gate(**over):
            rec = SS.with_session(self, dict(self.rec("start"), **dict({"experiment_id": "SLPT001-P21-RT04"}, **over)))
            path.write_bytes(json.dumps(rec).encode())
            return PP.check_release("start", str(path), hashlib.sha256(path.read_bytes()).hexdigest(),
                                    lambda: COMMIT, self.clock())[0]
        r = gate()
        self.assertEqual(PP._utc_ns(r["session_end_utc"]) - PP._utc_ns(r["entry_deadline_utc"]), 1800 * NS)
        for over, why in (({"experiment_id": "SLPT001-P21-RT03"}, "only for experiment"),
                          ({"experiment_id": "SLPT001-P21-RT05"}, "only for experiment"),
                          ({"max_buy_reservation_usd": "15.01"}, "ceiling"),
                          ({"session_transition": "NEW"}, "FD-SESSION-1"),
                          ({"session_transition": "fd-session-1"}, "FD-SESSION-1"),
                          ({"session_end_utc": self.utc(self.clock() + 2400 * NS)}, "FD-SESSION-1"),
                          ({"session_end_utc": "never"}, "FD-SESSION-1"),
                          ({"predecessor_closure_sha256": "2f973d44fe1e4176be3f3fcafe5bea3b60e3c1e8eb08acc2630a8e60f9862141"},
                           "only after the")):
            with self.assertRaisesRegex(SystemExit, why):
                gate(**over)
        rec = SS.with_session(self, dict(self.rec("start"), experiment_id="SLPT001-P21-RT04"))
        rec.pop("session_transition")
        path.write_bytes(json.dumps(rec).encode())
        with self.assertRaisesRegex(SystemExit, "not a FD-D13S"):
            PP.check_release("start", str(path), hashlib.sha256(path.read_bytes()).hexdigest(), lambda: COMMIT,
                             self.clock())

    def test_N8_no_rt05_after_rt04(self):
        self.history()
        code, out, _ = self.rt04()
        p0 = len(self.posts())
        self.pred, self.pred_sha = out, hashlib.sha256((out / PP.CLOSURE_FILE).read_bytes()).hexdigest()
        with self.assertRaises((SystemExit, ValueError)):
            self.rt04(experiment_id="SLPT001-P21-RT05")
        self.assertEqual(len(self.posts()), p0)


for _n in ("utc", "broker", "execute", "posts", "registry", "stepf", "journal", "answer"):
    setattr(RT04, _n, T.Paper.__dict__[_n])
RT04.rec = M.RT03.__dict__["rec"]
RT04.advance_at_auto = 0


def _write(self, line):
    M.RT03.__dict__["write"](self, line)
    if line.startswith("AUTO BUY") and self.advance_at_auto:
        self.clock.t += self.advance_at_auto


RT04.write = _write
RT04.start = SS.SingleStart.start
RT04.venue_quote = None


if __name__ == "__main__":
    unittest.main(verbosity=1)
