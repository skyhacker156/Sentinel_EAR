"""OFC-164 author tests (NOT independent verification): FD-C P2.1 paper composition, offline only.

Deterministic injected transports only: FakeAlpaca at the HTTP-connection level, an in-memory sealed-asset getter, a
synthetic clock. No network (socket creation is refused for the whole module), no credentials, no real broker.
Run from harness/:  PYTHONPATH=.:tests_i python3.12 -B <this file>
"""
import hashlib
import json
import socket
import tempfile
import time
import unittest
from fractions import Fraction
from pathlib import Path
from unittest import mock

from fake_alpaca import FakeAlpaca
from helpers import Clock, Market, bound_domain
from test_ofc103_p21 import raw
from sl_pt_001i import binding as BD
from sl_pt_001i import p21_paper as PP
from sl_pt_001i.broker import StubBroker
from sl_pt_001i.f3_fixture import AssetReplay, F3FixtureEngine
from sl_pt_001i.journal import Journal
from sl_pt_001i.ledger import Ledger
from sl_pt_001i.lifecycle import Engine, GovernanceRefusal, NS, Policy, propose_entry
from sl_pt_001i.mode_a import readonly_broker, state_dir_for
from sl_pt_001i.order_transport import paper_broker
from sl_pt_001i.p21 import OfflineEnvelopeEngine, freeze
from sl_pt_001i.transport import ReadOnlyTransport

ACCOUNT = "PRIVATE-FIXTURE-ACCOUNT"
CRED = {"APCA-API-KEY-ID": "OFC164-KEY", "APCA-API-SECRET-KEY": "OFC164-SECRET-NEVER-PERSISTED"}
BID, ASK = "90000.10", "90010.55"
COMMIT = "c" * 40
_socket = socket.socket


def setUpModule():
    socket.socket = lambda *a, **k: (_ for _ in ()).throw(AssertionError("network refused in OFC-164 tests"))


def tearDownModule():
    socket.socket = _socket


class Paper(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.home, self.d11r = bound_domain(ACCOUNT, str(self.tmp / "private"))
        self.root = str(self.tmp / "state")
        self.venue = FakeAlpaca(cash="3000", bid=BID, ask=ASK, account_id=ACCOUNT)
        self.clock = Clock()
        self.market = Market(self.clock, BID, ASK)
        self.replay = AssetReplay(lambda stop: raw(), self.clock, self.clock)
        self.policy = freeze("3000", "3000", raw())
        self.out, self.typed = [], []
        self.n = 0

    # ---- helpers
    def rec(self, command, **over):
        gate, scope = PP.GATES[command]
        return dict(dict(gate=gate, scope=scope, candidate_commit=COMMIT, policy_digest=self.policy.digest(),
                         d11r_report_sha256="d" * 64, experiment_id="OFC164-RT-01",
                         issued_utc="2026-01-01T00:00:00Z", expires_utc="2027-01-01T00:00:00Z"), **over)

    def broker(self, order_capable):
        if order_capable:
            return paper_broker(CRED, connection_factory=self.venue.factory)[0]
        return readonly_broker(ReadOnlyTransport(CRED, connection_factory=self.venue.factory))

    def write(self, line):
        self.out.append(line)
        if line.startswith("PROPOSAL"):
            self.typed.append("APPROVE " + line.split()[2])

    def answer(self, prompt):
        return self.typed[-1] if self.typed else "no"

    def execute(self, command, binding_report=None, renewal=None, broker=None):
        self.n += 1
        out = self.tmp / f"out{self.n}"
        rec = self.rec(command)
        return PP.execute(command, self.policy, broker or self.broker(command == "run"), self.market, self.root,
                          str(binding_report or self.d11r), CRED, rec, f"{self.n:064x}", {"commit": COMMIT, "tree": "t" * 40},
                          out, home=self.home, renewal=renewal, read_input=self.answer, write=self.write,
                          monotonic=self.clock, getter=lambda h, stop: self.replay.get(stop)), out

    def posts(self):
        return [r for r in self.venue.requests if r["method"] == "POST"]

    def registry(self):
        return json.loads(Path(BD._paths(self.home)["registry"]).read_bytes())

    def stepf(self):
        code, out = self.execute("stepf")
        self.assertEqual(code, 0)
        return out

    def journal(self):
        return Journal(str(Path(state_dir_for(self.root, "paper")) / "journal.jsonl"))

    # ---- release gate (before credentials and any I/O)
    def test_R1_release_gate(self):
        path = self.tmp / "rel.json"

        def check(command, rec, now=None, commit=COMMIT, sha=None):
            path.write_bytes(json.dumps(rec).encode())
            h = sha or hashlib.sha256(path.read_bytes()).hexdigest()
            return PP.check_release(command, str(path), h, lambda: commit, now or 1_790_000_000 * NS)
        self.assertEqual(check("run", self.rec("run"))[0]["scope"], "D13_ONE_ROUND_TRIP")
        for command, rec, kw, needle in (
                ("run", self.rec("stepf"), {}, "not a FD-D13"),                     # a Step F record cannot release D13
                ("stepf", self.rec("run"), {}, "not a FD-STEP-F"),
                ("smoke", self.rec("run"), {}, "not a FD-D15R"),
                ("run", self.rec("run", expires_utc="2026-01-02T00:00:00Z"), {}, "expired"),
                ("run", self.rec("run"), {"commit": "e" * 40}, "different commit"),
                ("run", self.rec("run", experiment_id="x"), {}, "malformed"),
                ("run", dict(self.rec("run"), extra="1"), {}, "not a FD-D13"),
                ("run", self.rec("run"), {"sha": "0" * 64}, "does not match")):
            with self.assertRaisesRegex(SystemExit, needle):
                check(command, rec, **kw)
        with self.assertRaisesRegex(SystemExit, "no FD-D13"):
            PP.check_release("run", None, None, lambda: COMMIT, 0)
        PP.consume_release(self.home, "a" * 64)
        with self.assertRaisesRegex(SystemExit, "already used"):
            PP.consume_release(self.home, "a" * 64)

    def test_R2_cli_refuses_before_credentials_or_io(self):
        with mock.patch.dict("os.environ", {}, clear=True), \
                mock.patch.object(PP, "code_identity", lambda h: (COMMIT, "t" * 40)):
            for command in PP.GATES:
                with self.assertRaisesRegex(SystemExit, "default-refused"):
                    PP.main([command, "--adopt-policy-digest", "0" * 64, "--d11r-report", "x",
                             "--journal-dir", self.root, "--out", str(self.tmp / "o")])
        self.assertEqual(self.venue.requests, [])
        self.assertFalse((Path(self.home) / "releases").exists())

    # ---- FD-C-1 boundary: exact admissions, fixture protections preserved
    def test_B1_admission_boundary(self):
        order = self.broker(True)
        with self.assertRaises(GovernanceRefusal):                          # synthetic classes stay StubBroker-only
            OfflineEnvelopeEngine(Ledger(Fraction(0)), Journal(str(self.tmp / "j1")), order, self.policy, self.market,
                                  fetch=lambda d: raw(), monotonic=self.clock, binding="0" * 64)
        with self.assertRaises(GovernanceRefusal):
            F3FixtureEngine(Ledger(Fraction(0)), Journal(str(self.tmp / "j2")), order, self.policy, self.market,
                            adapter=self.replay, binding_check=lambda: True, monotonic=self.clock)
        from sl_pt_001i import f3_operational as OP
        with self.assertRaises(GovernanceRefusal):                          # FD-A-1 constructor unchanged
            with OP.f3_invocation(self.policy, order, self.market, self.root, self.d11r, CRED, home=self.home,
                                  monotonic=self.clock):
                pass
        with self.assertRaises(GovernanceRefusal):                          # the paper engine refuses the stub
            PP.P21PaperEngine(Ledger(Fraction(0)), Journal(str(self.tmp / "j3")), StubBroker(Fraction(3000)),
                              self.policy, self.market, adapter=PP.PaperSealedAdapter(CRED), binding_check=lambda: True,
                              monotonic=self.clock, scope="run")
        with self.assertRaises(ValueError):                                 # and the fixture replay adapter
            PP.P21PaperEngine(Ledger(Fraction(0)), Journal(str(self.tmp / "j4")), order, self.policy, self.market,
                              adapter=self.replay, binding_check=lambda: True, monotonic=self.clock, scope="run")
        for command, capable in (("smoke", True), ("stepf", True), ("run", False)):
            with self.assertRaisesRegex(GovernanceRefusal, "only D13"):
                with PP.paper_invocation(command, self.policy, self.broker(capable), self.market, self.root, self.d11r,
                                         CRED, home=self.home, monotonic=self.clock):
                    pass
        self.assertEqual(self.posts(), [])
        self.assertFalse(Path(BD._paths(self.home)["lock"]).exists())

    def test_B2_order_capable_construction_only_in_d13_branch(self):
        src = Path(PP.__file__).read_text()
        self.assertEqual(src.count("paper_broker("), 1)
        self.assertNotIn("PaperOrderTransport(", src)
        line = next(l for l in src.splitlines() if "paper_broker(" in l)
        lines = src.splitlines()
        i = lines.index(line)
        self.assertIn('if args.command == "run":', lines[i - 2])           # inside the D13 branch only
        for needle in ("os.environ", "getenv"):                            # credentials read only in main, after the gate
            self.assertEqual([n for n, l in enumerate(lines) if needle in l and n < lines.index("def main(argv=None):")], [])
        gate = next(n for n, l in enumerate(lines) if "check_release(args.command" in l)
        creds = next(n for n, l in enumerate(lines) if "os.environ.get" in l)
        consume = next(n for n, l in enumerate(lines) if "consume_release(home, sha)" in l)
        self.assertLess(gate, consume)
        self.assertLess(consume, creds)

    # ---- D15R smoke: structurally non-submitting
    def test_D1_smoke_non_submitting(self):
        code, _ = self.execute("smoke")
        self.assertEqual(code, 0)
        self.assertIn("SMOKE_DECLINED", self.out)
        types = [r["type"] for r in self.journal().records]
        self.assertIn("DECLINED", types)
        self.assertNotIn("SEND_INTENT", types)
        self.assertEqual(self.posts(), [])
        with PP.paper_invocation("smoke", self.policy, self.broker(False), self.market, self.root, self.d11r, CRED,
                                 home=self.home, monotonic=self.clock,
                                 getter=lambda h, s: self.replay.get(s)) as (eng, _):
            self.assertFalse(eng._p21_offline())
            p = eng._proposal("BUY")
            eng.record_proposal(p)
            with self.assertRaises(GovernanceRefusal):                      # send gate closed under smoke
                eng.execute(p, eng.approve(p, p.approval_token), self.market.quote)
        self.assertEqual(self.posts(), [])

    # ---- Step F operational renewal (FD-C-2)
    def test_S1_stepf_renewal_export_reader_and_receipt(self):
        before = self.registry()
        folder = self.stepf()
        doc = PP.verify_renewal(folder)
        self.assertEqual(doc["policy"]["digest"], self.policy.digest())
        self.assertEqual(doc["exposure"]["position_state"], "FLAT")
        self.assertEqual(self.posts(), [])
        new = set(self.registry()["d11_receipts"]) - set(before["d11_receipts"])
        self.assertEqual(new, {BD.file_sha256(str(folder / PP.RENEWAL_FILE))})
        for leak in (ACCOUNT, "PAFAKE", CRED["APCA-API-SECRET-KEY"]):
            for f in folder.iterdir():
                self.assertNotIn(leak.encode(), f.read_bytes(), (leak, f.name))
        private = Path(state_dir_for(self.root, "paper")) / "f3_operational_provenance"
        PP.verify_renewal(folder, provenance=private)                    # S11 pair verified with the private record
        # tamper: sizing, policy and account projection each fail closed (manifest recomputed by the tamperer)
        for path, value in ((("feasibility", "q"), "0.001"), (("account", "equity"), "2000"),
                            (("exposure", "held_btc"), "0.1")):
            bad = self.tmp / f"bad_{path[1]}"
            bad.mkdir()
            d = json.loads((folder / PP.RENEWAL_FILE).read_bytes())
            d[path[0]][path[1]] = value
            data = json.dumps(d).encode()
            (bad / PP.RENEWAL_FILE).write_bytes(data)
            (bad / PP.ASSET_FILE).write_bytes((folder / PP.ASSET_FILE).read_bytes())
            (bad / PP.SUMS).write_text(f"{hashlib.sha256(data).hexdigest()}  {PP.RENEWAL_FILE}\n"
                                       f"{hashlib.sha256(raw()).hexdigest()}  {PP.ASSET_FILE}\n")
            with self.assertRaises(ValueError):
                PP.verify_renewal(bad)

    def test_S2_run_requires_fresh_matching_renewal(self):
        with PP.paper_invocation("run", self.policy, self.broker(True), self.market, self.root, self.d11r, CRED,
                                 home=self.home, monotonic=self.clock,
                                 getter=lambda h, s: self.replay.get(s)) as (eng, _):
            eng.send_released = True                                        # even released, no renewal: no read
            with self.assertRaisesRegex(GovernanceRefusal, "not authorized"):
                eng._proposal("BUY")
            with self.assertRaises(GovernanceRefusal):
                eng.renew()                                                 # and no implicit renewal
        self.assertEqual(self.replay.calls, 0)
        folder = self.stepf()
        self.clock.sleep(PP.RENEWAL_MAX_AGE_S + 1)
        with self.assertRaisesRegex(ValueError, "stale"):
            self.execute("run", folder / PP.RENEWAL_FILE, folder)
        folder = self.stepf()
        self.venue.cash -= 1                                                # account changed after Step F
        with self.assertRaisesRegex(ValueError, "changed since Step F"):
            self.execute("run", folder / PP.RENEWAL_FILE, folder)
        self.assertEqual(self.posts(), [])

    # ---- D13 one round trip (FD-C-3 closure)
    def test_T1_one_round_trip_and_closure(self):
        folder = self.stepf()
        code, out = self.execute("run", folder / PP.RENEWAL_FILE, folder)
        self.assertEqual(code, 0)
        posts = [json.loads(r["body"]) for r in self.posts()]
        self.assertEqual([p["side"] for p in posts], ["buy", "sell"])           # one entry, one exit, no retry
        self.assertTrue(all(p["symbol"] == "BTC/USD" and p["time_in_force"] == "ioc" for p in posts))
        doc = PP.verify_closure(out)
        self.assertEqual(doc["outcome"]["classification"], "ROUND_TRIP_COMPLETED_FLAT")
        self.assertEqual(doc["outcome"]["certified"], "no")                     # paper fills carry no fee evidence
        self.assertIn("fee evidence unverified for fill(s)", doc["outcome"]["certification_blockers"])
        self.assertEqual(self.venue.btc, 0)
        for f in out.iterdir():
            for leak in (ACCOUNT, "PAFAKE", CRED["APCA-API-SECRET-KEY"]):
                self.assertNotIn(leak.encode(), f.read_bytes())
        j = (out / "journal.jsonl").read_bytes()                               # tampered journal fails closed
        (out / "journal.jsonl").write_bytes(j.replace(b'"held_btc"', b'"held_btx"', 1))
        with self.assertRaises(ValueError):
            PP.verify_closure(out)
        # no subsequent entry. (1) Step F cannot renew: the exact adopted policy no longer reproduces from the changed
        # account (frozen_from carries the verified equity), so no fresh D13 basis exists.
        n = len(self.posts())
        with self.assertRaisesRegex(SystemExit, "exact adopted policy fields changed"):
            self.execute("stepf")
        # (2) even inside a D13 composition, the engine refuses a second entry from the journal itself
        with PP.paper_invocation("run", self.policy, self.broker(True), self.market, self.root,
                                 folder / PP.RENEWAL_FILE, CRED, home=self.home, monotonic=self.clock,
                                 getter=lambda h, s: self.replay.get(s)) as (eng, _):
            eng.renewed = eng.send_released = True
            with self.assertRaisesRegex(GovernanceRefusal, "single round trip"):
                eng._proposal("BUY")
        self.assertEqual(len(self.posts()), n)

    def test_T2_declined_entry_is_no_entry(self):
        folder = self.stepf()
        self.answer = lambda prompt: "no"
        code, out = self.execute("run", folder / PP.RENEWAL_FILE, folder)
        self.assertEqual(self.posts(), [])
        self.assertEqual(PP.verify_closure(out)["outcome"]["classification"], "NO_ENTRY")

    def test_T3_lost_submit_is_unresolved_never_retried(self):
        folder = self.stepf()
        self.venue.submit_fault = "lost"                                    # the POST outcome is unknown to the client
        code, out = self.execute("run", folder / PP.RENEWAL_FILE, folder)
        self.assertEqual(len(self.posts()), 1)                              # no automatic retry or resubmission
        self.assertTrue(self.journal().of_type("AMBIGUOUS"))
        outcome = PP.verify_closure(out)["outcome"]
        self.assertEqual(outcome["classification"], "UNRESOLVED")              # never NO_ENTRY or flat on uncertainty
        self.assertEqual(outcome["certified"], "no")

    # ---- registered root / legacy journal compatibility (no migration)
    def test_C1_resumes_existing_legacy_paper_journal(self):
        d = state_dir_for(self.root, "paper")
        BD.bind_execution(self.home, self.root, self.d11r, ACCOUNT)          # the registered root, as in the field
        legacy = Engine(Ledger(Fraction(0)), Journal(str(Path(d) / "journal.jsonl")), self.broker(True), Policy(),
                        self.clock, self.market.bar_t)
        legacy.resume_authority()
        legacy.open_session(None)
        from sl_pt_001i.lifecycle import Quote
        q = Quote(Fraction(BID) - 1000, Fraction(ASK) - 1000, self.clock() - 2 * NS)  # not marketable: IOC cancels
        p = propose_entry("OPERATIONAL_TEST", q, self.market.bar_t(), self.clock(), legacy.ledger.cash_available,
                          legacy.policy)
        legacy.record_proposal(p)
        legacy.execute(p, legacy.approve(p, p.approval_token), lambda: q)
        before = len(self.journal().records)
        self.assertTrue(self.journal().of_type("SEND_INTENT"))
        self.stepf()                                                        # P2.1 resumes the same journal
        j = self.journal()
        self.assertTrue(j.verify())
        self.assertGreater(len(j.records), before)
        self.assertEqual(len(self.posts()), 1)                              # only the legacy order


if __name__ == "__main__":
    unittest.main(verbosity=1)
