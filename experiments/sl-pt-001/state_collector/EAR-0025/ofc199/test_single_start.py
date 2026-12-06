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


class SingleStart(unittest.TestCase):
    def rec(self, command, **over):
        if command != "start":
            return T.Paper.rec(self, command, **over)
        gate, scope = PP.GATES["start"]
        r = dict(T.Paper.rec(self, "run"), gate=gate, scope=scope, predecessor_closure_sha256=self.pred_sha,
                 max_buy_reservation_usd="15.00", experiment_id="OFC199-RT02")
        r.update(over)
        return r

    def predecessor(self):
        """A real manual D13 attempt on this journal that ends NO_ENTRY (declined), as in OFC-197."""
        folder = self.stepf()
        self.answer = lambda prompt: "no"
        out = self.execute("run", folder / PP.RENEWAL_FILE, folder)[1]
        self.answer = lambda prompt: (_ for _ in ()).throw(AssertionError("no human prompt allowed under START"))
        self.pred = out
        self.pred_sha = hashlib.sha256((out / PP.CLOSURE_FILE).read_bytes()).hexdigest()
        return out

    def start(self, **over):
        self.release_over = {"experiment_id": "OFC199-RT02"}               # the successor's own Step F renewal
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
        self.pred_sha = "9" * 64
        path = self.tmp / "rel.json"

        def check(rec):
            path.write_bytes(json.dumps(rec).encode())
            return PP.check_release("start", str(path), hashlib.sha256(path.read_bytes()).hexdigest(),
                                    lambda: COMMIT, self.clock())
        self.assertEqual(check(self.rec("start"))[0]["scope"], "D13S_SINGLE_START_ROUND_TRIP")
        for over, needle in (({"max_buy_reservation_usd": "15"}, "malformed"), ({"max_buy_reservation_usd": "0.00"}, "malformed"),
                             ({"predecessor_closure_sha256": "x"}, "malformed"),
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
        prefix = Path(self.journal().path).read_bytes()
        code, out, sha = self.start()
        self.assertEqual(code, 0)
        self.assertEqual([json.loads(r["body"])["side"] for r in self.posts()], ["buy", "sell"])
        J = self.journal().records
        self.assertTrue(Path(self.journal().path).read_bytes().startswith(prefix))   # history preserved byte for byte
        auths = [r["body"] for r in J if r["type"] == "AUTHORIZATION"]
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
        bad = self.tmp / "badpred"
        import shutil
        shutil.copytree(self.pred, bad)
        T.Corrections.remanifest(self, bad, PP.CLOSURE_FILE, lambda d: d["outcome"].update(classification="RESIDUAL"))
        good = self.pred
        self.pred, self.pred_sha = bad, hashlib.sha256((bad / PP.CLOSURE_FILE).read_bytes()).hexdigest()
        with self.assertRaisesRegex(ValueError, "does not re-derive"):
            self.start()
        self.pred = good
        self.assertEqual(self.posts(), [])

    def test_C2_predecessor_must_be_no_entry(self):
        folder = self.stepf()
        out = self.execute("run", folder / PP.RENEWAL_FILE, folder)[1]          # a FILLED manual round trip
        self.pred, self.pred_sha = out, hashlib.sha256((out / PP.CLOSURE_FILE).read_bytes()).hexdigest()
        with self.assertRaisesRegex(ValueError, "not a verified NO_ENTRY"):    # (Step F would also refuse: X2)
            PP.verify_predecessor(self.journal().records, out, self.pred_sha, "f" * 64)

    def test_D1_reservation_cap_never_widens(self):
        self.predecessor()
        code, out, _ = self.start(max_buy_reservation_usd="10.00")             # below the policy R (~10.21)
        self.assertEqual(self.posts(), [])
        self.assertEqual(PP.verify_closure(out, journal=self.journal().records)["outcome"]["classification"], "NO_ENTRY")
        self.assertTrue([r for r in self.journal().records if r["type"] == "P21_PROPOSAL_REFUSED"
                         and "exceeds the START cap" in json.dumps(r["body"])])

    def test_D2_entry_deadline_still_enforced_at_send(self):
        self.predecessor()
        code, out, _ = self.start(entry_deadline_utc=self.utc(self.clock() - NS))
        self.assertEqual(self.posts(), [])
        self.assertEqual(PP.verify_closure(out, journal=self.journal().records)["outcome"]["classification"], "NO_ENTRY")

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
