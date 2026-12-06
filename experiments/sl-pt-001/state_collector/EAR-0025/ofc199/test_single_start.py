"""OFC-199 author tests (NOT independent verification): FD-AUTH-1 single-START successor, offline only.
FakeAlpaca and in-memory sealed asset only; sockets refused. Run from harness/ with
PYTHONPATH=.:tests_i:../experiments/sl-pt-001/state_collector/EAR-0025/ofc164
"""
import hashlib
import json
import unittest
from fractions import Fraction
from pathlib import Path

import test_p21_paper as T
CRED, COMMIT, NS = T.CRED, T.COMMIT, T.NS
from sl_pt_001i import p21_paper as PP
from sl_pt_001i.lifecycle import GovernanceRefusal

setUpModule, tearDownModule = T.setUpModule, T.tearDownModule


def with_session(case, r):
    """OFC-237 FD-SESSION-1 release fields (admission requires them); session end = entry deadline + R17 cutoff."""
    r = dict(r)
    r.setdefault("session_transition", "FD-SESSION-1")
    r.setdefault("session_end_utc", case.utc(PP._utc_ns(r["entry_deadline_utc"]) + PP.SESSION_R17_CUTOFF_S * T.NS))
    return r


class SingleStart(unittest.TestCase):
    def rec(self, command, **over):
        if command != "start":
            return T.Paper.rec(self, command, **over)
        gate, scope = PP.GATES["start"]
        r = dict(T.Paper.rec(self, "run"), gate=gate, scope=scope, predecessor_closure_sha256=self.pred_sha,
                 max_buy_reservation_usd="15.00", experiment_id="OFC199-RT02",
                 entry_limit_headroom_bps="5")      # OFC-218 FD-MKT-1 (required START field)
        r.update(over)
        return with_session(self, r) if getattr(self, "fd_session", True) else r

    def predecessor(self, declined=False):
        """A real manual D13 attempt on this journal that ends NO_ENTRY as in OFC-197: the BUY is APPROVED by typing
        and the venue cancels the IOC with zero fill (venue ask above the limit). It becomes THE authorized
        predecessor (the production constants are pointed at this fixture for the test's duration only)."""
        folder = self.stepf()
        if declined:
            self.answer = lambda prompt: "no"
        ask = self.venue.ask
        self.venue.ask = ask + 1000                                            # IOC not marketable at venue
        out = self.execute("run", folder / PP.RENEWAL_FILE, folder)[1]
        self.venue.ask = ask
        self.answer = lambda prompt: (_ for _ in ()).throw(AssertionError("no human prompt allowed under START"))
        self.pred = out
        self.pred_sha = hashlib.sha256((out / PP.CLOSURE_FILE).read_bytes()).hexdigest()
        doc = PP.verify_closure(out, journal=self.journal().records)
        for k, v in (("AUTHORIZED_PREDECESSOR_CLOSURE", self.pred_sha),
                     ("AUTHORIZED_PREDECESSOR_RELEASE", doc["release"]["sha256"]),
                     ("AUTHORIZED_PREDECESSOR_SCOPE", "D13_ONE_ROUND_TRIP"),
                     ("AUTHORIZED_PRIOR_STARTS", 0)):                          # OFC-237: count is a constant     # OFC-218: scope is now a constant
            old = getattr(PP, k)
            setattr(PP, k, v)
            self.addCleanup(setattr, PP, k, old)
        return out, doc

    def start(self, **over):
        self.release_over = {"experiment_id": over.get("experiment_id", "OFC199-RT02")}   # successor's own Step F
        folder = self.stepf()
        self.release_over = {}
        self.n += 1
        out = self.tmp / f"start{self.n}"
        rec = self.rec("start", **over)
        sha = f"{0xA000 + self.n:064x}"
        code = PP.execute("start", self.policy, self.broker(True), self.market, self.root,
                          str(folder / PP.RENEWAL_FILE), CRED, rec, sha, {"commit": COMMIT, "tree": "t" * 40}, out,
                          home=self.home, renewal=folder, read_input=self.answer, write=self.write,
                          monotonic=self.clock, getter=lambda h, s: self.replay.get(s), predecessor=self.pred)
        return code, out, sha

    def test_A1_release_gate_for_start(self):
        self.pred_sha = PP.AUTHORIZED_PREDECESSOR_CLOSURE
        path = self.tmp / "rel.json"

        def check(rec):
            if rec["experiment_id"].startswith("OFC"):              # OFC-220: admission binds the RT03 identity exactly
                rec = dict(rec, experiment_id=PP.AUTHORIZED_EXPERIMENT_ID)
            path.write_bytes(json.dumps(rec).encode())
            return PP.check_release("start", str(path), hashlib.sha256(path.read_bytes()).hexdigest(),
                                    lambda: COMMIT, self.clock())
        self.assertEqual(check(self.rec("start"))[0]["scope"], "D13S_SINGLE_START_ROUND_TRIP")
        for over, needle in (({"max_buy_reservation_usd": "15"}, "malformed"), ({"max_buy_reservation_usd": "0.00"}, "malformed"),
                             ({"predecessor_closure_sha256": "x"}, "only after the"),
                             ({"predecessor_closure_sha256": "9" * 64}, "only after the"),
                             ({"entry_deadline_utc": self.utc(self.clock() + 301 * NS)}, "FD-C-4")):
            with self.assertRaisesRegex(SystemExit, needle):
                check(self.rec("start", **over))
        r = self.rec("start"); r.pop("predecessor_closure_sha256")
        with self.assertRaisesRegex(SystemExit, "not a FD-D13S"):
            check(r)
        with self.assertRaisesRegex(SystemExit, "not a FD-D13 "):                # a START record cannot release run
            check_run = dict(self.rec("start"))
            path.write_bytes(json.dumps(check_run).encode())
            PP.check_release("run", str(path), hashlib.sha256(path.read_bytes()).hexdigest(), lambda: COMMIT, self.clock())

    def test_B1_single_start_round_trip_no_human_prompt(self):
        self.predecessor()
        n0 = len(self.posts())                                                 # the predecessor's canceled BUY
        prefix = Path(self.journal().path).read_bytes()
        code, out, sha = self.start()
        self.assertEqual(code, 0)
        self.assertEqual([json.loads(r["body"])["side"] for r in self.posts()[n0:]], ["buy", "sell"])
        J = self.journal().records
        self.assertTrue(Path(self.journal().path).read_bytes().startswith(prefix))   # history preserved byte for byte
        a0 = max(r["seq"] for r in J if r["type"] == "P21_PAPER_EXPERIMENT")   # the START attempt's own range
        auths = [r["body"] for r in J[a0:] if r["type"] == "AUTHORIZATION"]
        self.assertEqual({a["approver"] for a in auths}, {f"SINGLE_START:{sha}"})     # never claimed as "founder"
        st = [r["body"] for r in J if r["type"] == "P21_START_AUTHORITY"]
        self.assertEqual((len(st), st[0]["human_order_prompts"]), (1, 0))
        doc = PP.verify_closure(out, journal=J, expected={"commit": COMMIT, "tree": "t" * 40, "experiment_id": "OFC199-RT02"})
        self.assertEqual(doc["outcome"]["classification"], "ROUND_TRIP_COMPLETED_FLAT")
        self.assertEqual(doc["outcome"]["certified"], "no")                           # FD-C-3 unchanged
        lat = PP.verify_latency(out, journal=J)
        self.assertEqual([o["authorization_kind"] for o in lat["orders"]], ["SINGLE_START_MACHINE"] * 2)
        for o in lat["orders"]:
            for k in ("quote_to_proposal_ms_crossclock", "proposal_to_authorization_ms", "authorization_to_intent_ms",
                      "intent_to_send_boundary_ms", "quote_to_send_boundary_ms_crossclock", "start_to_send_boundary_ms"):
                self.assertIsNotNone(o[k], k)
        # the predecessor still verifies, unchanged, after the successor
        PP.verify_closure(self.pred, journal=J)
        # single entry across experiments: a further START cannot enter again
        n = len(self.posts())
        with self.assertRaises(SystemExit):
            self.start()
        self.assertEqual(len(self.posts()), n)

    def test_C1_predecessor_continuity_refusals(self):
        self.predecessor()
        for over in ({"predecessor_closure_sha256": "8" * 64},):
            with self.assertRaisesRegex(ValueError, "not the named file"):
                self.start(**over)
        self.assertEqual(len(self.posts()), 1)
        bad = self.tmp / "badpred"
        import shutil
        shutil.copytree(self.pred, bad)
        T.Corrections.remanifest(self, bad, PP.CLOSURE_FILE, lambda d: d["outcome"].update(classification="RESIDUAL"))
        good = self.pred
        self.pred, self.pred_sha = bad, hashlib.sha256((bad / PP.CLOSURE_FILE).read_bytes()).hexdigest()
        with self.assertRaisesRegex(ValueError, "does not re-derive|not the authorized"):
            self.start()
        self.pred = good
        self.assertEqual(len(self.posts()), 1)                                 # only the predecessor's canceled BUY

    def test_C2_predecessor_must_be_no_entry(self):
        folder = self.stepf()
        out = self.execute("run", folder / PP.RENEWAL_FILE, folder)[1]          # a FILLED manual round trip
        self.pred, self.pred_sha = out, hashlib.sha256((out / PP.CLOSURE_FILE).read_bytes()).hexdigest()
        with self.assertRaisesRegex(ValueError, "not the authorized|not a verified NO_ENTRY"):   # (X2 would also refuse)
            PP.verify_predecessor(self.journal().records, out, self.pred_sha, "f" * 64, "OFC199-RT02")

    def test_D1_reservation_cap_never_widens(self):
        self.predecessor()
        code, out, _ = self.start(max_buy_reservation_usd="10.00")             # below the policy R (~10.21)
        self.assertEqual(len(self.posts()), 1)
        self.assertEqual(PP.verify_closure(out, journal=self.journal().records)["outcome"]["classification"], "NO_ENTRY")
        self.assertTrue([r for r in self.journal().records if r["type"] == "P21_PROPOSAL_REFUSED"
                         and "exceeds the START cap" in json.dumps(r["body"])])

    def test_D2_entry_deadline_still_enforced_at_send(self):
        self.fd_session = False             # no session transition: the send-stage deadline gate is what is tested
        self.predecessor()
        code, out, _ = self.start(entry_deadline_utc=self.utc(self.clock() - NS))
        self.assertEqual(len(self.posts()), 1)
        self.assertEqual(PP.verify_closure(out, journal=self.journal().records)["outcome"]["classification"], "NO_ENTRY")

    def test_E1_historical_ioc_cancel_predecessor_positive(self):
        out, doc = self.predecessor()
        self.assertEqual([json.loads(r["body"])["side"] for r in self.posts()], ["buy"])        # sent, canceled
        self.assertEqual(doc["outcome"]["classification"], "NO_ENTRY")
        self.assertEqual(doc["orders"][0]["terminal"]["filled_qty"], "0")
        code, so, _ = self.start()
        self.assertEqual([json.loads(r["body"])["side"] for r in self.posts()], ["buy", "buy", "sell"])

    def test_E2_successor_cannot_reuse_predecessor_experiment_id(self):
        _, doc = self.predecessor()
        with self.assertRaisesRegex(ValueError, "experiment id must differ"):
            self.start(experiment_id=doc["release"]["experiment_id"])
        self.assertEqual(len(self.posts()), 1)                                  # only the predecessor's canceled BUY

    def test_E3_no_chaining_after_a_zero_start(self):
        self.predecessor()
        code, so, _ = self.start(max_buy_reservation_usd="10.00")             # START closes NO_ENTRY (cap)
        self.assertEqual(PP.verify_closure(so, journal=self.journal().records)["outcome"]["classification"], "NO_ENTRY")
        n = len(self.posts())
        start_sha = hashlib.sha256((so / PP.CLOSURE_FILE).read_bytes()).hexdigest()
        for pred, pred_sha in ((so, start_sha), (self.pred, self.pred_sha)):     # chain from START, or re-use original
            self.pred, self.pred_sha = pred, pred_sha
            with self.assertRaisesRegex(ValueError, "not the authorized|not the latest|already exists"):
                self.start(experiment_id="OFC199-RT03")
        # a START record naming anything but the authorized predecessor is refused at the gate
        path = self.tmp / "rel3.json"
        path.write_bytes(json.dumps(self.rec("start", predecessor_closure_sha256=start_sha)).encode())
        with self.assertRaisesRegex(SystemExit, "only after the"):
            PP.check_release("start", str(path), hashlib.sha256(path.read_bytes()).hexdigest(), lambda: COMMIT,
                             self.clock())
        self.assertEqual(len(self.posts()), n)

    def test_E4_no_chaining_via_manual_path_switch(self):
        self.predecessor()
        self.start(max_buy_reservation_usd="10.00")                            # ZERO START
        folder = self.stepf()                                                   # then a manual D13 NO_ENTRY (declined)
        self.answer = lambda prompt: "no"
        manual = self.execute("run", folder / PP.RENEWAL_FILE, folder)[1]
        self.pred, self.pred_sha = manual, hashlib.sha256((manual / PP.CLOSURE_FILE).read_bytes()).hexdigest()
        self.answer = lambda prompt: (_ for _ in ()).throw(AssertionError("no prompt"))
        with self.assertRaisesRegex(ValueError, "not the authorized"):
            self.start(experiment_id="OFC199-RT04")

    def test_D3_manual_path_unchanged(self):
        folder = self.stepf()
        prompts = []
        self.answer = lambda prompt: prompts.append(prompt) or (self.typed[-1] if self.typed else "no")
        out = self.execute("run", folder / PP.RENEWAL_FILE, folder)[1]
        self.assertEqual(len(prompts), 2)                                       # BUY and EXIT typed by hand
        self.assertEqual({r["body"]["approver"] for r in self.journal().records if r["type"] == "AUTHORIZATION"},
                         {"founder"})
        self.assertFalse((out / PP.LATENCY_FILE).exists())


for _n in ("setUp", "utc", "broker", "write", "execute", "posts", "registry", "stepf", "journal"):
    setattr(SingleStart, _n, T.Paper.__dict__[_n])
SingleStart.answer = T.Paper.__dict__["answer"]


if __name__ == "__main__":
    unittest.main(verbosity=1)
