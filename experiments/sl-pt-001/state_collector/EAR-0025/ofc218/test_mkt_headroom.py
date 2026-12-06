"""OFC-218 author tests (NOT independent verification): FD-MKT-1 fixed 5 bp release-scoped BUY headroom with
fail-closed marketability validation; one RT03 single-START successor bound to the exact RT02 closure. Offline only:
FakeAlpaca and in-memory sealed asset; sockets refused. Actual RT02 quotes (OFC-216 seq156/seq160):
proposal bid 43706.48 / ask 43715.16; fresh send bid 43706.70 / ask 43717.82.
Run from harness/ with
PYTHONPATH=.:tests_i:../experiments/sl-pt-001/state_collector/EAR-0025/ofc164:../experiments/sl-pt-001/state_collector/EAR-0025/ofc199
"""
import copy
import hashlib
import json
import unittest
from unittest import mock
from fractions import Fraction

import test_p21_paper as T
import test_single_start as SS
from fake_alpaca import FakeAlpaca
from helpers import Market
from sl_pt_001i import p21_paper as PP
from sl_pt_001i.lifecycle import S, ceil_cent, ceil_to

COMMIT, NS = T.COMMIT, T.NS
P_BID, P_ASK = "43706.48", "43715.16"          # RT02 seq156: proposal quote
S_BID, S_ASK = "43706.70", "43717.82"          # RT02 seq160: fresh send quote
setUpModule, tearDownModule = T.setUpModule, T.tearDownModule


class RT03(unittest.TestCase):
    def setUp(self):
        T.Paper.setUp(self)
        self.venue = FakeAlpaca(cash="3000", bid=P_BID, ask=P_ASK, account_id=T.ACCOUNT)
        self.market = Market(self.clock, P_BID, P_ASK)
        self.send_quote = None                  # (bid, ask) switched in when the START BUY is machine-authorized
        self.fd_session = False                 # pre-FD-SESSION-1 execute semantics (admission tests add the fields)

    def write(self, line):
        T.Paper.write(self, line)
        if line.startswith("AUTO BUY") and self.send_quote:
            self.market.bid, self.market.ask = map(Fraction, self.send_quote)
            self.venue.bid, self.venue.ask = map(Fraction, self.venue_quote or self.send_quote)

    def rec(self, command, **over):
        r = SS.SingleStart.rec(self, command, **over)
        return r

    def rt02_history(self):
        """Manual D13 NO_ENTRY (OFC-197 analog), then a START closed NO_ENTRY with its IOC canceled ZERO (RT02 analog,
        the venue ask above the limit). The production predecessor constants are pointed at that RT02 fixture closure
        for the test's duration only, exactly as OFC-218 binds them to the real RT02 closure."""
        SS.SingleStart.predecessor(self)                               # binds constants to the manual closure (RT02's own)
        self.send_quote, self.venue_quote = (P_BID, P_ASK), (P_BID, "44715.16")
        code, out, sha = self.start(experiment_id="OFC218-RT02")
        self.send_quote = self.venue_quote = None
        self.venue.bid, self.venue.ask = Fraction(P_BID), Fraction(P_ASK)
        J = self.journal().records
        doc = PP.verify_closure(out, journal=J)
        self.assertEqual(doc["outcome"]["classification"], "NO_ENTRY")
        self.assertEqual(doc["orders"][0]["terminal"]["filled_qty"], "0")
        self.rt02, self.rt02_sha = out, hashlib.sha256((out / PP.CLOSURE_FILE).read_bytes()).hexdigest()
        PP.AUTHORIZED_PREDECESSOR_CLOSURE, PP.AUTHORIZED_PREDECESSOR_RELEASE = self.rt02_sha, sha
        PP.AUTHORIZED_PREDECESSOR_SCOPE = "D13S_SINGLE_START_ROUND_TRIP"
        PP.AUTHORIZED_PRIOR_STARTS = 1                                    # OFC-237 constant (restored by cleanup)
        self.pred, self.pred_sha = out, self.rt02_sha
        return out

    def rt03(self, send=(S_BID, S_ASK), venue=None, **over):
        self.send_quote, self.venue_quote = send, venue
        return self.start(**dict({"experiment_id": "OFC218-RT03"}, **over))

    def buys(self, n0):
        return [json.loads(r["body"]) for r in self.posts()[n0:] if json.loads(r["body"])["side"] == "buy"]

    def test_G0_production_binding_is_exact_rt02(self):      # OFC-237 supersedes: the binding is now RT03
        self.assertEqual(PP.AUTHORIZED_PREDECESSOR_CLOSURE,
                         "82c23a83c7da76e25e65f10da839c6c802de063991ae7e645199c48a97d53ce1")
        self.assertEqual(PP.AUTHORIZED_PREDECESSOR_RELEASE,
                         "3e583c71cdedaa123bbf7708e669045296963f7046d27c5a7edbad48100dc7c9")
        self.assertEqual((PP.AUTHORIZED_PREDECESSOR_SCOPE, PP.ENTRY_HEADROOM_BPS), ("D13S_SINGLE_START_ROUND_TRIP", "5"))

    def test_G1_rt02_quotes_rt03_fills_and_exits(self):
        self.rt02_history()
        n0 = len(self.posts())
        code, out, sha = self.rt03()
        self.assertEqual(code, 0)
        b = self.buys(n0)
        self.assertEqual(len(b), 1)                                           # one entry, no retry
        L = ceil_to(Fraction(P_ASK) * Fraction(10005, 10000), self.policy.price_increment)
        self.assertEqual(b[0]["limit_price"], S(L))                           # ceil(43715.16 * 1.0005) on the grid
        self.assertGreaterEqual(L, Fraction(S_ASK))
        sells = [json.loads(r["body"]) for r in self.posts()[n0:] if json.loads(r["body"])["side"] == "sell"]
        self.assertEqual(sells[0]["limit_price"], "43706.7")                  # EXIT unchanged: floor(fresh bid)
        J = self.journal().records
        a0 = max(r["seq"] for r in J if r["type"] == "P21_PAPER_EXPERIMENT")
        prop = [r["body"] for r in J[a0:] if r["type"] == "PROPOSAL" and r["body"]["side"] == "BUY"]
        self.assertEqual(len(prop), 1)
        self.assertEqual((prop[0]["L"], prop[0]["quote"]["ask"]), (S(L), P_ASK))
        self.assertLessEqual(Fraction(prop[0]["R"]), Fraction("15.00"))
        self.assertEqual(prop[0]["R"], "10.21")                              # R unchanged vs RT02 (q from fixture policy)
        st = [r["body"] for r in J if r["type"] == "P21_START_AUTHORITY"][-1]
        self.assertEqual((st["entry_limit_headroom_bps"], st["human_order_prompts"]), ("5", 0))
        doc = PP.verify_closure(out, journal=J, expected={"commit": COMMIT, "tree": "t" * 40, "experiment_id": "OFC218-RT03"})
        self.assertEqual((doc["outcome"]["classification"], doc["outcome"]["certified"]), ("ROUND_TRIP_COMPLETED_FLAT", "no"))
        PP.verify_latency(out, journal=J)
        PP.verify_closure(self.rt02, journal=J)                                # RT02 history still verifies

    def test_G1b_cent_grid_arithmetic(self):
        """The adopted venue price increment is private; RT02's L = ask = 43715.16 shows it divides 0.01. On either the
        cent grid or the fixture grid, the RT03 limit is marketable against 43717.82 and R stays 10.21."""
        q = Fraction("0.000232851")
        for inc, want in ((Fraction(1, 100), "43737.02"), (Fraction(1, 10**9), "43737.01758")):
            L = ceil_to(Fraction(P_ASK) * Fraction(10005, 10000), inc)
            self.assertEqual(S(L), want)
            self.assertTrue(L >= Fraction(S_ASK) and ceil_to(Fraction(P_ASK), inc) < Fraction(S_ASK))
            self.assertEqual(S(ceil_cent(q * L * Fraction(10025, 10000))), "10.21")

    def test_G2_backstop_refuses_nonmarketable_no_send_no_retry(self):
        self.rt02_history()
        n0 = len(self.posts())
        code, out, _ = self.rt03(send=(S_BID, "43740.00"))                    # fresh ask above L = 43737.02
        self.assertEqual(self.posts()[n0:], [])                               # nothing sent
        J = self.journal().records
        a0 = max(r["seq"] for r in J if r["type"] == "P21_PAPER_EXPERIMENT")
        self.assertTrue(any("FD-MKT-1" in json.dumps(r["body"]) for r in J[a0:]))
        self.assertFalse([r for r in J[a0:] if r["type"] == "SEND_INTENT"])
        self.assertEqual(len([r for r in J[a0:] if r["type"] == "PROPOSAL"]), 1)   # no repricing, no second entry
        self.assertEqual(PP.verify_closure(out, journal=J)["outcome"]["classification"], "NO_ENTRY")

    def test_G3_rt02_counterfactual_zero_headroom_is_refused_not_sent(self):
        """Control: the RT02 limit (h = 0, L = 43715.16) against the RT02 fresh ask 43717.82 is refused pre-send."""
        self.rt02_history()
        old = PP.ENTRY_HEADROOM_BPS
        PP.ENTRY_HEADROOM_BPS = "0"
        self.addCleanup(setattr, PP, "ENTRY_HEADROOM_BPS", old)
        n0 = len(self.posts())
        code, out, _ = self.rt03(entry_limit_headroom_bps="0")
        self.assertEqual(self.posts()[n0:], [])
        J = self.journal().records
        a0 = max(r["seq"] for r in J if r["type"] == "P21_PAPER_EXPERIMENT")
        self.assertEqual([r["body"]["L"] for r in J[a0:] if r["type"] == "PROPOSAL"], [P_ASK])
        self.assertTrue(any("below fresh ask 43717.82" in json.dumps(r["body"]) for r in J[a0:]))

    def test_G4_cap_binds_after_widening(self):
        self.rt02_history()
        n0 = len(self.posts())
        code, out, _ = self.rt03(max_buy_reservation_usd="10.20")
        self.assertEqual(self.posts()[n0:], [])
        self.assertTrue([r for r in self.journal().records if r["type"] == "P21_PROPOSAL_REFUSED"
                         and "exceeds the START cap" in json.dumps(r["body"])])

    def test_G5_release_headroom_field_exact(self):
        self.pred_sha = PP.AUTHORIZED_PREDECESSOR_CLOSURE
        path = self.tmp / "rel.json"

        def check(rec):
            if rec["experiment_id"].startswith("OFC"):              # OFC-220: admission binds the RT03 identity exactly
                rec = dict(rec, experiment_id=PP.AUTHORIZED_EXPERIMENT_ID)
            rec = SS.with_session(self, rec)                       # OFC-237 required fields
            path.write_bytes(json.dumps(rec).encode())
            return PP.check_release("start", str(path), hashlib.sha256(path.read_bytes()).hexdigest(),
                                    lambda: COMMIT, self.clock())
        self.assertEqual(check(self.rec("start"))[0]["entry_limit_headroom_bps"], "5")
        for v in ("0", "1", "05", "5.0", "10", 5):
            with self.assertRaises(SystemExit):
                check(self.rec("start", entry_limit_headroom_bps=v))
        r = self.rec("start"); r.pop("entry_limit_headroom_bps")
        with self.assertRaisesRegex(SystemExit, "not a FD-D13S"):
            check(r)
        for bad in ("962e94dc14289492ee74b94686efef1b02409b0651004c7d82e475375cb38734", "9" * 64):   # OFC-197 / other
            with self.assertRaisesRegex(SystemExit, "only after the"):
                check(self.rec("start", predecessor_closure_sha256=bad))

    def test_G6_no_chaining_after_rt03_and_no_rt02_reuse(self):
        self.rt02_history()
        code, so, _ = self.rt03(send=(S_BID, "43740.00"))                     # RT03 closes ZERO (backstop)
        n = len(self.posts())
        rt03_sha = hashlib.sha256((so / PP.CLOSURE_FILE).read_bytes()).hexdigest()
        for pred, pred_sha in ((so, rt03_sha), (self.rt02, self.rt02_sha)):
            self.pred, self.pred_sha = pred, pred_sha
            with self.assertRaisesRegex(ValueError, "not the authorized|not the latest|beyond the predecessor"):
                self.start(experiment_id="OFC218-RT04")
        self.assertEqual(len(self.posts()), n)

    def test_G6b_no_further_start_after_filled_rt03(self):
        self.rt02_history()
        code, so, _ = self.rt03()
        n = len(self.posts())
        self.pred, self.pred_sha = so, hashlib.sha256((so / PP.CLOSURE_FILE).read_bytes()).hexdigest()
        with self.assertRaises((SystemExit, ValueError)):
            self.start(experiment_id="OFC218-RT04")
        self.assertEqual(len(self.posts()), n)

    def test_G7_rt03_cannot_reuse_rt02_experiment_id(self):
        self.rt02_history()
        n = len(self.posts())
        with self.assertRaisesRegex(ValueError, "experiment id must differ"):
            self.rt03(experiment_id="OFC218-RT02")
        self.assertEqual(len(self.posts()), n)

    def test_G8_manual_path_has_no_headroom(self):
        self.venue_quote = None
        folder = self.stepf()
        out = self.execute("run", folder / PP.RENEWAL_FILE, folder)[1]
        buy = [json.loads(r["body"]) for r in self.posts() if json.loads(r["body"])["side"] == "buy"]
        self.assertEqual(buy[0]["limit_price"], P_ASK)                         # manual D13 L = ceil(ask), unchanged

    def test_G9_extra_start_beyond_predecessor_refused(self):
        """No-chaining in isolation: an otherwise valid RT02 predecessor, but the journal holds another START mark."""
        self.rt02_history()
        J = copy.deepcopy(self.journal().records)
        manual = [r for r in J if r["type"] == "P21_PAPER_EXPERIMENT" and r["body"]["scope"] == "D13_ONE_ROUND_TRIP"][-1]
        PP.verify_predecessor(J, self.rt02, self.rt02_sha, "e" * 64, "OFC218-RT03")      # clean journal passes
        manual["body"]["scope"] = "D13S_SINGLE_START_ROUND_TRIP"                         # an earlier, foreign START
        clean, real = self.journal().records, PP.verify_closure                         # closure proof on the clean
        with mock.patch.object(PP, "verify_closure", lambda f, journal, **k: real(f, journal=clean, **k)):   # chain;
            with self.assertRaisesRegex(ValueError, "beyond the predecessor"):          # rules see the edited copy
                PP.verify_predecessor(J, self.rt02, self.rt02_sha, "e" * 64, "OFC218-RT03")

    def test_G10_predecessor_scope_must_be_start(self):
        """Release/closure constants pointed at a MANUAL attempt while the scope constant stays START: refused."""
        out, doc = SS.SingleStart.predecessor(self)
        PP.AUTHORIZED_PREDECESSOR_SCOPE = "D13S_SINGLE_START_ROUND_TRIP"
        with self.assertRaisesRegex(ValueError, "not the authorized predecessor attempt"):
            PP.verify_predecessor(self.journal().records, out, self.pred_sha, "e" * 64, "OFC218-RT03")

    def test_G11_reservation_rederived_from_widened_limit(self):
        """At proposal ask 43716.58 the 5 bp limit moves R from 10.21 to 10.22: R must be re-derived (and the
        request-derived reservation check in lifecycle agrees), so the BUY is sent and fills."""
        self.rt02_history()
        self.market.ask = self.venue.ask = Fraction("43716.58")
        n0 = len(self.posts())
        code, out, _ = self.rt03(send=(P_BID, "43716.58"))
        self.assertEqual(len(self.buys(n0)), 1)
        J = self.journal().records
        a0 = max(r["seq"] for r in J if r["type"] == "P21_PAPER_EXPERIMENT")
        self.assertEqual([r["body"]["R"] for r in J[a0:] if r["type"] == "PROPOSAL" and r["body"]["side"] == "BUY"],
                         ["10.22"])

    def gate(self, **over):
        self.pred_sha = PP.AUTHORIZED_PREDECESSOR_CLOSURE
        path = self.tmp / "rel220.json"
        rec = dict(self.rec("start", **over))
        rec.setdefault("experiment_id", PP.AUTHORIZED_EXPERIMENT_ID)
        rec = SS.with_session(self, rec)                           # OFC-237 required fields
        path.write_bytes(json.dumps(rec).encode())
        return PP.check_release("start", str(path), hashlib.sha256(path.read_bytes()).hexdigest(), lambda: COMMIT,
                                self.clock())

    def test_G12_admission_binds_exact_rt03_identity(self):    # OFC-237 supersedes: the identity is now RT04
        self.assertEqual(PP.AUTHORIZED_EXPERIMENT_ID, "SLPT001-P21-RT04")
        self.assertEqual(self.gate(experiment_id="SLPT001-P21-RT04")[0]["experiment_id"], "SLPT001-P21-RT04")
        for bad in ("SLPT001-P21-RT03", "SLPT001-P21-RT05", "SLPT001-P21-RT04X", "SLPT001-P21-RT0", "OFC218-RT03"):
            with self.assertRaisesRegex(SystemExit, "only for experiment SLPT001-P21-RT04"):
                self.gate(experiment_id=bad)
        with self.assertRaises(SystemExit):
            self.gate(experiment_id="slpt001-p21-rt04")

    def test_G13_admission_enforces_15_dollar_ceiling(self):
        e = {"experiment_id": PP.AUTHORIZED_EXPERIMENT_ID}
        for ok in ("15.00", "14.99", "10.21", "0.01"):
            self.assertEqual(self.gate(max_buy_reservation_usd=ok, **e)[0]["max_buy_reservation_usd"], ok)
        for bad in ("15.01", "16.00", "100.00", "9999.99"):
            with self.assertRaisesRegex(SystemExit, "exceeds the FD-C-7R"):
                self.gate(max_buy_reservation_usd=bad, **e)
        for bad in ("15", "15.000", "0.00", "-1.00", "1e1"):
            with self.assertRaisesRegex(SystemExit, "malformed"):
                self.gate(max_buy_reservation_usd=bad, **e)


for _n in ("utc", "broker", "execute", "posts", "registry", "stepf", "journal", "answer"):
    setattr(RT03, _n, T.Paper.__dict__[_n])
RT03.start = SS.SingleStart.start
RT03.venue_quote = None


if __name__ == "__main__":
    unittest.main(verbosity=1)
