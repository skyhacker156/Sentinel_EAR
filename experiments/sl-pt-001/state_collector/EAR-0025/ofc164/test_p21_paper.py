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
        self.release_over = {}
        self.n = 0

    # ---- helpers
    def rec(self, command, **over):
        over = dict(self.release_over, **over)
        gate, scope = PP.GATES[command]
        return dict(dict(gate=gate, scope=scope, candidate_commit=COMMIT, policy_digest=self.policy.digest(),
                         d11r_report_sha256="d" * 64, experiment_id="OFC164-RT-01",
                         issued_utc=self.utc(self.clock()),
                         expires_utc=self.utc(self.clock() + (1500 if command == "run" else 86400) * NS),
                         **(dict(entry_deadline_utc=self.utc(self.clock() + 300 * NS),
                                 exit_deadline_utc=self.utc(self.clock() + 1500 * NS)) if command == "run" else {})),
                    **over)

    def utc(self, ns):
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ns // NS))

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
            return PP.check_release(command, str(path), h, lambda: commit, now or self.clock())
        self.assertEqual(check("run", self.rec("run"))[0]["scope"], "D13_ONE_ROUND_TRIP")
        for command, rec, kw, needle in (
                ("run", self.rec("stepf"), {}, "not a FD-D13"),                     # a Step F record cannot release D13
                ("stepf", self.rec("run"), {}, "not a FD-STEP-F"),
                ("smoke", self.rec("run"), {}, "not a FD-D15R"),
                ("run", self.rec("run"), {"now": self.clock() + 1500 * NS}, "expired"),
                ("run", self.rec("run", entry_deadline_utc=self.utc(self.clock() + 301 * NS)), {}, "FD-C-4"),
                ("run", self.rec("run", expires_utc=self.utc(self.clock() + 1501 * NS)), {}, "FD-C-4"),
                ("run", {k: v for k, v in self.rec("run").items() if k != "exit_deadline_utc"}, {}, "not a FD-D13"),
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
        self.assertIn('if args.command in ORDER_COMMANDS:', lines[i - 2])  # inside the order-capable branch only
        self.assertEqual(PP.ORDER_COMMANDS, ("run", "start"))               # OFC-199: D13 manual and single START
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
            eng.deadlines = {"BUY": self.clock() + 300 * NS, "EXIT": self.clock() + 1500 * NS}
            with self.assertRaisesRegex(GovernanceRefusal, "not authorized"):
                eng._proposal("BUY")
            with self.assertRaises(GovernanceRefusal):
                eng.renew()                                                 # and no implicit renewal
        self.assertEqual(self.replay.calls, 0)
        folder = self.stepf()
        self.clock.sleep(PP.HANDOFF_S + 1)                                  # FD-C-5: 300 s handoff
        with self.assertRaisesRegex(ValueError, "stale"):
            self.execute("run", folder / PP.RENEWAL_FILE, folder)
        folder = self.stepf()
        self.venue.cash -= 1                                                # account changed after Step F
        with self.assertRaisesRegex(SystemExit, "last passed reconciliation"):   # BD-002: the restart guard refuses first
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
        doc = PP.verify_closure(out, journal=self.journal().records)
        self.assertEqual(doc["outcome"]["classification"], "ROUND_TRIP_COMPLETED_FLAT")
        self.assertEqual(doc["outcome"]["certified"], "no")                     # paper fills carry no fee evidence
        self.assertIn("positive attributable venue fee evidence missing", doc["outcome"]["certification_blockers"])
        self.assertEqual(self.venue.btc, 0)
        for f in out.iterdir():
            for leak in (ACCOUNT, "PAFAKE", CRED["APCA-API-SECRET-KEY"]):
                self.assertNotIn(leak.encode(), f.read_bytes())
        self.assertEqual(sorted(f.name for f in out.iterdir()), [PP.CLOSURE_FILE, PP.SUMS])   # no raw journal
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
        self.assertEqual(PP.verify_closure(out, journal=self.journal().records)["outcome"]["classification"], "NO_ENTRY")

    def test_T3_lost_submit_is_unresolved_never_retried(self):
        folder = self.stepf()
        self.venue.submit_fault = "lost"                                    # the POST outcome is unknown to the client
        code, out = self.execute("run", folder / PP.RENEWAL_FILE, folder)
        self.assertEqual(len(self.posts()), 1)                              # no automatic retry or resubmission
        self.assertTrue(self.journal().of_type("AMBIGUOUS"))
        outcome = PP.verify_closure(out, journal=self.journal().records)["outcome"]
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


class Corrections(unittest.TestCase):
    """OFC-167 targeted corrections (author tests). Reuses Paper's fixtures, not its tests."""

    def fee(self, buy_btc=Fraction(0), sell_usd=Fraction(0), extra_btc=Fraction(0), partial=None):
        """FakeAlpaca reports the GROSS fill; the venue then deducts fees from the credited asset (synthetic)."""
        original = self.venue._submit

        def charged(body):
            if partial and body["side"] == "buy":
                st, o = original(dict(body, qty=partial))
                o.update(qty=body["qty"], status="canceled")
                return st, o
            st, o = original(body)
            if o.get("status") == "filled":
                q, px = Fraction(body["qty"]), Fraction(body["limit_price"])
                if body["side"] == "buy":                                   # venue amounts stay on its 1e-9 grid
                    self.venue.btc -= Fraction(int(q * buy_btc * 10**9), 10**9) - extra_btc
                else:
                    self.venue.cash -= Fraction(int(q * px * sell_usd * 100), 100)
            return st, o
        self.venue._submit = charged

    def trade(self):
        folder = self.stepf()
        return self.execute("run", folder / PP.RENEWAL_FILE, folder)[1]

    def sides(self):
        return [json.loads(r["body"])["side"] for r in self.posts()]

    def test_F1_full_fee_deduction_exit_on_venue_net(self):
        self.fee(buy_btc=Fraction("0.0025"), sell_usd=Fraction("0.0025"))    # tier-1 taker, both legs
        out = self.trade()
        self.assertEqual(self.sides(), ["buy", "sell"])
        sell = json.loads(self.posts()[1]["body"])
        buy = json.loads(self.posts()[0]["body"])
        self.assertLess(Fraction(sell["qty"]), Fraction(buy["qty"]))         # never the gross amount
        self.assertEqual(self.venue.btc, 0)
        o = PP.verify_closure(out, journal=self.journal().records)["outcome"]
        self.assertEqual(o["classification"], "EXITED_PENDING_ATTRIBUTION")     # never flat while unattributed
        self.assertEqual(o["certified"], "no")                              # pending fees: no certification ...
        self.assertNotEqual(o["unattributed_shortfall"], {"btc": "0", "usd": "0"})   # ... but the exit happened

    def test_F2_partial_fee_deduction(self):
        self.fee(buy_btc=Fraction("0.001"))
        out = self.trade()
        self.assertEqual(self.sides(), ["buy", "sell"])
        self.assertEqual(PP.verify_closure(out, journal=self.journal().records)["outcome"]["classification"],
                         "EXITED_PENDING_ATTRIBUTION")

    def test_F3_shortfall_beyond_fee_bound_is_unresolved(self):
        self.fee(buy_btc=Fraction("0.01"))                                   # 1 % > f_res: not attributable
        out = self.trade()
        self.assertEqual(self.sides(), ["buy"])
        self.assertGreater(self.venue.btc, 0)
        o = PP.verify_closure(out, journal=self.journal().records)["outcome"]
        self.assertEqual(o["classification"], "UNRESOLVED")
        self.assertEqual(o["certified"], "no")

    def test_F4_venue_surplus_is_unresolved(self):
        self.fee(extra_btc=Fraction("0.000000100"))                         # venue holds MORE than the fills
        out = self.trade()
        self.assertEqual(self.sides(), ["buy"])
        self.assertEqual(PP.verify_closure(out, journal=self.journal().records)["outcome"]["classification"], "UNRESOLVED")

    def test_F5_subminimum_partial_fill_is_residual(self):
        self.fee(partial="0.000001")
        out = self.trade()
        self.assertEqual(self.sides(), ["buy"])                              # below the exit minimum: no exit
        o = PP.verify_closure(out, journal=self.journal().records)["outcome"]
        self.assertEqual(o["classification"], "RESIDUAL")
        self.assertEqual(o["venue_reported_net_btc"], "0.000001")

    def utc(self, ns):
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ns // NS))

    def test_E1_entry_refused_at_final_boundary_after_expiry(self):
        folder = self.stepf()
        self.release_over = {"entry_deadline_utc": self.utc(self.clock() + 2 * NS)}
        answer = self.answer

        def late(prompt):
            self.clock.sleep(3)                                              # approval arrives after expiry
            return answer(prompt)
        self.answer = late
        out = self.execute("run", folder / PP.RENEWAL_FILE, folder)[1]
        self.assertEqual(self.posts(), [])
        self.assertTrue([r for r in self.journal().records if r["type"] == "OP_DEADLINE"])
        self.assertEqual(PP.verify_closure(out, journal=self.journal().records)["outcome"]["classification"], "NO_ENTRY")

    def test_E2_no_exit_authority_after_expiry_pending_founder_decision(self):
        folder = self.stepf()
        self.release_over = {"exit_deadline_utc": self.utc(self.clock() + 60 * NS)}   # hold outlasts the exit window
        out = self.execute("run", folder / PP.RENEWAL_FILE, folder)[1]
        self.assertEqual(self.sides(), ["buy"])
        self.assertGreater(self.venue.btc, 0)                               # disclosed: exposure remains
        o = PP.verify_closure(out, journal=self.journal().records)["outcome"]
        self.assertNotEqual(o["classification"], "ROUND_TRIP_COMPLETED_FLAT")
        self.assertTrue([e for e in PP.verify_closure(out, journal=self.journal().records)["events"] if e["type"] == "P21_PROPOSAL_REFUSED"
                         and e["seq"] in [r["seq"] for r in self.journal().records
                                          if r["type"] == "P21_PROPOSAL_REFUSED" and "exit deadline" in json.dumps(r)]])

    def remanifest(self, folder, name, change):
        d = json.loads((folder / name).read_bytes())
        change(d)
        data = PP.jcs_bytes(d) + b"\n"
        (folder / name).write_bytes(data)
        lines = [(f"{hashlib.sha256(data).hexdigest()}  {name}" if l.endswith("  " + name) else l)
                 for l in (folder / PP.SUMS).read_text().splitlines()]
        (folder / PP.SUMS).write_text("\n".join(lines) + "\n")

    def test_L1_renewal_linkage_to_local_journal_and_provenance(self):
        folder = self.stepf()
        private = Path(state_dir_for(self.root, "paper")) / "f3_operational_provenance"
        self.remanifest(folder, PP.RENEWAL_FILE, lambda d: d["journal"].update(metadata_seq=999999, head_hash="0" * 64))
        with self.assertRaisesRegex(ValueError, "absent from the local journal"):
            PP.verify_renewal(folder, provenance=private, journal=self.journal().records)
        folder = self.stepf()
        for f in private.glob("*.json"):
            f.unlink()
        with self.assertRaisesRegex(ValueError, "private provenance record missing"):
            self.execute("run", folder / PP.RENEWAL_FILE, folder)
        self.assertEqual(self.posts(), [])

    def test_L2_one_renewal_one_attempt(self):
        folder = self.stepf()
        self.answer = lambda prompt: "no"
        self.execute("run", folder / PP.RENEWAL_FILE, folder)
        with self.assertRaisesRegex(ValueError, "already used or superseded"):
            self.execute("run", folder / PP.RENEWAL_FILE, folder)
        self.assertEqual(self.posts(), [])

    def test_L3_equity_drift_refused_at_pre_start(self):
        folder = self.stepf()
        handle = self.venue.handle

        def changed(method, target, body):
            st, d = handle(method, target, body)
            if target == "/v2/account":
                d["equity"] = "2999.99"
            return st, d
        self.venue.handle = changed
        with self.assertRaisesRegex(SystemExit, "exact adopted policy fields changed"):
            self.execute("run", folder / PP.RENEWAL_FILE, folder)
        self.assertEqual(self.posts(), [])

    def test_C2_closure_coverage_anchor_and_privacy(self):
        folder = self.stepf()
        self.journal().append("PRIVATE_FIXTURE_NOTE", {"value": "LOCAL-CANARY"})   # before the D13 anchor
        original = Journal.append

        def tagged(j, kind, body):                                          # a canary inside an allowed body
            return original(j, kind, dict(body, private_fixture="FIELD-CANARY") if kind == "RECONCILE" else body)
        with mock.patch.object(Journal, "append", tagged):
            out = self.execute("run", folder / PP.RENEWAL_FILE, folder)[1]
        for f in out.iterdir():
            self.assertNotIn(b"LOCAL-CANARY", f.read_bytes())               # raw journal stays local
            self.assertNotIn(b"FIELD-CANARY", f.read_bytes())               # field-level projection only
        J = self.journal().records
        PP.verify_closure(out, journal=J)
        import shutil
        for n, change in enumerate((
                lambda d: d.update(orders=[]), lambda d: d.update(policy_digest="0" * 64),
                lambda d: d["orders"][0]["fills"].clear(), lambda d: d["outcome"].update(certified="yes"),
                lambda d: d["candidate"].update(tree="0" * 40),
                lambda d: d.update(d11r_report_sha256="e" * 64))):                 # OFC-171: D11R basis bound
            bad = self.tmp / f"bad{n}"
            shutil.copytree(out, bad)
            self.remanifest(bad, PP.CLOSURE_FILE, change)
            with self.assertRaises(ValueError):
                PP.verify_closure(bad, journal=J)
        # OFC-168 attack: authentic prefix ending at the D13 marker, summaries recomputed, against the full journal
        bad = self.tmp / "prefix"
        shutil.copytree(out, bad)
        doc = json.loads((bad / PP.CLOSURE_FILE).read_bytes())
        a = doc["journal"]["anchor_seq"]
        R = J[a:a + 1]

        def prefix(d):
            d["journal"].update(end_seq=R[0]["seq"], end_hash=R[0]["hash"])
            d["orders"], d["events"] = PP.project_attempt(R)
            d["outcome"] = PP.derive_closure(R)
        self.remanifest(bad, PP.CLOSURE_FILE, prefix)
        with self.assertRaisesRegex(ValueError, "terminal anchor"):
            PP.verify_closure(bad, journal=J)

class Inventory(unittest.TestCase):
    """OFC-170 / FD-C-6: reproduces the OFC-168 independent attacks (author tests)."""

    def handle_positions(self, change):
        original = self.venue.handle

        def h(method, target, body):
            st, d = original(method, target, body)
            if target == "/v2/positions":
                d = change(d)
            return st, d
        self.venue.handle = h

    def test_U1_understated_positions_never_flat(self):
        def under(d):
            if not d:
                return d
            n = Fraction(d[0]["qty"]) - Fraction("0.000000100")
            return [dict(d[0], qty=self.venue._dec(n), qty_available=self.venue._dec(n))] if n > 0 else []   # BD-002
        self.handle_positions(under)
        out = Corrections.trade(self)
        o = PP.verify_closure(out, journal=self.journal().records)["outcome"]
        self.assertEqual(self.venue.btc, Fraction("0.000000100"))          # the fixture really holds a residual
        self.assertEqual(o["classification"], "EXITED_PENDING_ATTRIBUTION")   # not FLAT (OFC-168 false flat)
        self.assertEqual(o["recorded_discrepancy_bound_btc"]["value"], "0.0000001")
        self.assertTrue(o["recorded_discrepancy_bound_btc"]["scope"].startswith("CONDITIONAL_ON_RECORDED_DISCREPANCY_ONLY"))
        self.assertEqual(o["certified"], "no")

    def test_U2_repeated_unrelated_debits_bounded_then_unresolved(self):
        original = self.venue.handle
        n = [0]

        def debit(method, target, body):
            if target == "/v2/positions" and self.venue.btc and n[0] < 4:
                self.venue.btc -= Fraction("0.000000100")
                n[0] += 1
            return original(method, target, body)
        self.venue.handle = debit
        out = Corrections.trade(self)
        o = PP.verify_closure(out, journal=self.journal().records)["outcome"]
        self.assertLessEqual(Fraction(o["unattributed_shortfall"]["btc"]),
                             self.policy.f_res * Fraction(o["bought_btc"]))
        self.assertNotIn(o["classification"], ("ROUND_TRIP_COMPLETED_FLAT",))
        self.assertEqual(o["certified"], "no")

    def test_U3_delayed_deduction_at_sell_then_manual_exit(self):
        original = self.venue._submit
        hit = [False]

        def delayed(body):
            if body["side"] == "sell" and not hit[0]:
                hit[0] = True
                self.venue.btc -= Fraction("0.000000100")                   # fee appears only now
            return original(body)
        self.venue._submit = delayed
        out = Corrections.trade(self)
        sells = [json.loads(r["body"]) for r in self.posts() if json.loads(r["body"])["side"] == "sell"]
        self.assertEqual(len(sells), 2)                                    # refused, then a NEW manual proposal
        self.assertNotEqual(sells[0]["client_order_id"], sells[1]["client_order_id"])   # never a blind resubmission
        self.assertLess(Fraction(sells[1]["qty"]), Fraction(sells[0]["qty"]))
        self.assertEqual(len(self.typed), 3)                                # BUY + two separately approved EXITs
        self.assertEqual(self.venue.btc, 0)
        o = PP.verify_closure(out, journal=self.journal().records)["outcome"]
        self.assertEqual(o["classification"], "EXITED_PENDING_ATTRIBUTION")

    def test_U4_no_new_proposal_while_an_order_is_unresolved(self):
        self.venue.submit_fault = "lost"
        seen = []

        def probe(eng, approve, write):
            for side in ("EXIT", "BUY"):
                with self.assertRaises(GovernanceRefusal) as cm:
                    eng._proposal(side)
                seen.append(cm.exception.failures)
            return False
        with mock.patch.object(PP, "manual_exits", probe):
            Corrections.trade(self)
        self.assertEqual(len(self.posts()), 1)
        self.assertTrue(all(any("not terminally resolved" in f for f in fs) for fs in seen), seen)

    RAW_NEGATIVES = (("trading_blocked", lambda d: d.update(trading_blocked="False")),     # string, not JSON false
                     ("account_blocked", lambda d: d.update(account_blocked="False")),
                     ("shorting_enabled", lambda d: d.update(shorting_enabled="False")),
                     ("trading_blocked", lambda d: d.update(trading_blocked=True)),          # genuine true
                     ("trading_blocked", lambda d: d.update(trading_blocked=0)),             # falsy, not false
                     ("currency", lambda d: d.update(currency="EUR")),
                     ("currency", lambda d: d.pop("currency")),
                     ("status", lambda d: d.update(status="INACTIVE")),
                     ("crypto_status", lambda d: d.pop("crypto_status")),
                     ("multiplier", lambda d: d.update(multiplier=True)))                    # bool is not 1

    def patch_account(self, change):
        handle = self.venue.handle

        def changed(method, target, body):
            st, d = handle(method, target, body)
            if target == "/v2/account":
                d = dict(d)
                change(d)
            return st, d
        self.venue.handle = changed

    def side_effects(self):
        recs = self.journal().records if Path(state_dir_for(self.root, "paper"), "journal.jsonl").exists() else []
        return len(self.posts()), sum(r["type"] == "SEND_INTENT" for r in recs)

    def test_G1_raw_eligibility_at_step_f_and_pre_start(self):
        valid = self.venue.handle("GET", "/v2/account", None)[1]
        self.assertEqual(PP.raw_eligibility_failures(valid), [])                   # genuine false / USD / "1"
        self.assertEqual(PP.raw_eligibility_failures(dict(valid, multiplier=1)), [])
        for name, change in self.RAW_NEGATIVES:
            with self.subTest(boundary="STEP_F", case=name):                     # rejected Step F: no receipt
                self.setUp()
                before = self.registry()
                self.patch_account(change)
                try:
                    self.execute("stepf")
                    refused = None
                except (SystemExit, GovernanceRefusal) as e:
                    refused = str(e)
                self.assertEqual(self.side_effects(), (0, 0))
                self.assertEqual(self.registry()["d11_receipts"], before["d11_receipts"])   # no receipt recorded
                self.assertIsNotNone(refused)
                self.assertIn(name, refused)
            with self.subTest(boundary="PRE_START", case=name):
                self.setUp()
                folder = self.stepf()
                self.patch_account(change)
                try:
                    self.execute("run", folder / PP.RENEWAL_FILE, folder)
                    refused = None
                except (SystemExit, GovernanceRefusal) as e:
                    refused = str(e)
                self.assertEqual(self.side_effects(), (0, 0))                    # independent of the exception
                self.assertIsNotNone(refused)
                self.assertIn(name, refused)

    def test_G3_projected_renewal_eligibility(self):
        folder = self.stepf()
        PP.verify_renewal(folder)                                                 # valid canonical projection
        for n, change in enumerate((lambda a: a.update(currency="EUR"), lambda a: a.update(currency="None"),
                                    lambda a: a.update(trading_blocked="false"), lambda a: a.update(account_blocked="True"),
                                    lambda a: a.update(multiplier="True"), lambda a: a.pop("currency"))):
            bad = self.tmp / f"proj{n}"
            import shutil
            shutil.copytree(folder, bad)
            Corrections.remanifest(self, bad, PP.RENEWAL_FILE, lambda d, c=change: c(d["account"]))
            with self.assertRaisesRegex(ValueError, "account projection"):
                PP.verify_renewal(bad)

    def test_G2_renewal_d11r_basis_bound_to_step_f_anchor(self):
        folder = self.stepf()
        Corrections.remanifest(self, folder, PP.RENEWAL_FILE, lambda d: d.update(d11r_report_sha256="e" * 64))
        with self.assertRaisesRegex(ValueError, "marker differs"):
            PP.verify_renewal(folder, journal=self.journal().records)

    def test_P1_renewal_tree_and_context_pinned(self):
        folder = self.stepf()
        doc = json.loads((folder / PP.RENEWAL_FILE).read_bytes())
        ctx = {"commit": COMMIT, "tree": "t" * 40, "policy_digest": self.policy.digest(),
               "d11r_report_sha256": "d" * 64, "experiment_id": "OFC164-RT-01", "stage": "STEP_F", "side": "BUY"}
        PP.verify_renewal(folder, expected=ctx)
        for k, v in (("tree", "0" * 40), ("experiment_id", "OTHER-EXP"), ("d11r_report_sha256", "e" * 64)):
            with self.assertRaisesRegex(ValueError, k):
                PP.verify_renewal(folder, expected=dict(ctx, **{k: v}))
        self.assertEqual(doc["candidate"]["tree"], "t" * 40)

    def test_V1_fee_certification_needs_positive_attributable_evidence(self):
        out = Corrections.trade(self)
        J = self.journal().records
        doc = PP.verify_closure(out, journal=J)
        a, e = doc["journal"]["anchor_seq"], doc["journal"]["end_seq"]
        R = J[a:e + 1]
        fills = [r["body"] for r in R if r["type"] == "FILL"]
        sides = {r["body"]["coid"]: r["body"]["request"]["side"] for r in R if r["type"] == "SEND_INTENT"}
        zero = {"btc": Fraction(0), "usd": Fraction(0)}

        def ev(fid, **over):
            return {"type": "OP_FEE_EVIDENCE", "seq": 0, "body": dict(dict(
                fill_id=fid, asset="BTC" if sides[next(f["coid"] for f in fills if f["fill_id"] == fid)] == "buy"
                else "USD", amount="0", source="ALPACA_CFEE_GET", activity_sha256="a" * 64,
                mapping="VENUE_LINKED"), **over)}
        ids = [f["fill_id"] for f in fills]
        self.assertFalse(PP._fee_evidenced(R + [{"type": "OP_FEE_EVIDENCE", "seq": 0, "body": {"fill_id": i}}
                                                for i in ids], fills, sides, zero))     # membership only
        self.assertFalse(PP._fee_evidenced(R + [ev(i, source="FILL") for i in ids], fills, sides, zero))
        self.assertFalse(PP._fee_evidenced(R + [ev(ids[0])], fills, sides, zero))      # incomplete coverage
        self.assertFalse(PP._fee_evidenced(R + [ev(i, amount="1") for i in ids], fills, sides, zero))  # totals
        self.assertTrue(PP._fee_evidenced(R + [ev(i) for i in ids], fills, sides, zero))


for _n in ("setUp", "rec", "utc", "broker", "write", "answer", "execute", "posts", "registry", "stepf", "journal"):
    setattr(Inventory, _n, Paper.__dict__[_n])
for _n in ("sides",):
    setattr(Inventory, _n, Corrections.__dict__[_n])


for _name in ("setUp", "rec", "utc", "broker", "write", "answer", "execute", "posts", "registry", "stepf", "journal"):
    setattr(Corrections, _name, Paper.__dict__[_name])


if __name__ == "__main__":
    unittest.main(verbosity=1)
