"""WP05-R12 author tests (NOT independent verification). Offline, synthetic. Same PYTHONPATH as test_mva001."""
import dataclasses
import hashlib
import json
import os
import tempfile
import unittest
from fractions import Fraction as F
from pathlib import Path
from unittest import mock

import test_mva001 as A
import test_ofc103_p21 as O
import test_p21_paper as T
from sl_pt_001i import d11r_f3
from sl_pt_001i import p21_paper as PP
from sl_pt_001i.journal import Journal
from sl_pt_001i.lifecycle import GovernanceRefusal
from test_ofc103_p21 import raw

setUpModule, tearDownModule = T.setUpModule, T.tearDownModule
CASES = (("2690", 2700), ("2699.99", 2700), ("2700", 2700), ("2700.01", 2700), ("2999.99", 2700), ("3000", 2700),
         ("3000.04", F("2700.036")), ("3500", 3150))


class Floor(A.Trip, A.B.Harness):
    def setUp(self):
        super().setUp()
        self.__dict__.pop("answer", None)

    def at(self, cash):
        """A large synthetic loss, accounted by the existing disposition, out of the R20 window, then re-adopted."""
        self.breach_then_hand_sale()
        self.venue.cash = F(cash)
        self.assertEqual(self.dispose(), 0)
        self.adopt()
        with self.assertRaisesRegex(SystemExit, "daily loss stop|R12"): self.trip("SLPT001-RT06")     # R20 (or the floor first)
        self.clock.sleep(86400 + 2200)
        self.adopt()
        self.n1, self.p1 = len(self.J()), len(self.posts())

    lag_for = A.MVA.lag_for
    breach_then_hand_sale = A.MVA.breach_then_hand_sale

    # ---- the derivation, and the copies of it
    def test_threshold(self):
        for eq, gate in CASES:
            p = T.freeze(eq, eq, raw())
            self.assertEqual(p.equity_buy_gate, gate, eq)
            self.assertEqual(PP.policy_from_fields(p.fields()), p)
            e = F(eq)                                                                                # nothing else moved
            self.assertEqual((p.max_buy_reservation, p.max_btc_notional, p.daily_loss_stop, p.max_entries_per_day),
                             (min(F(150), e / 20), min(F(300), e / 10), F(15), 6))

    def engine(self, x, eq):
        e = O.OfflineEnvelopeEngine(O.Ledger(F(0)), Journal(str(Path(tempfile.mkdtemp()) / "j.jsonl")), x.venue, T.freeze(eq, eq, x.same),
                                    x.market, fetch=lambda d: x.same, monotonic=x.clock, binding="a" * 64)
        e.resume_authority()
        return e

    def test_verifiers_reproduce(self):
        from sl_pt_001i.p21_evidence import audit
        from sl_pt_001i.p21_stage_d import FILENAME, MANIFEST, export_stage_d, verify_stage_d
        for eq in ("2700", "2900", "3000", "3500"):
            x = O.P21(); x.setUp()
            e = self.engine(x, eq)
            e.check_feasibility("D11R", eq, eq)
            self.assertEqual(audit(e.journal, e.raw_assets)["feasibility_records"], 1)
            d = Path(tempfile.mkdtemp()) / "s"
            export_stage_d(e.journal, e.raw_assets, d)
            self.assertEqual(verify_stage_d((d / FILENAME).read_bytes(), (d / MANIFEST).read_text())["policy_digest"], e.policy.digest())
        for eq, why in (("2699.99", "R12"), ("2690", "R12")):
            x = O.P21(); x.setUp()
            e = self.engine(x, eq)
            with self.assertRaisesRegex(GovernanceRefusal, why): e.check_feasibility("D11R", eq, eq)

    def test_d11r(self):
        now = self.clock()
        body = {"BTC/USD": {"bid": "90000", "ask": "90010", "t_ns": now}}
        for eq, ok in (("2699.99", False), ("2700", True), ("2700.01", True)):
            rep = {"data": {"account": {"cash": eq, "equity": eq}}}
            with mock.patch("sl_pt_001i.preflight._quotes", lambda b: body):
                if ok:
                    self.assertEqual(d11r_f3.operative_p21(rep, mock.Mock(), now, raw())[0].equity_buy_gate, 2700)
                else:
                    with self.assertRaisesRegex(d11r_f3.Fail, "R12"): d11r_f3.operative_p21(rep, mock.Mock(), now, raw())

    # ---- adoption: a valid digest does not help, and nothing happens first
    def report(self, gate):
        pol = dataclasses.replace(T.freeze("2990", "2990", raw()), equity_buy_gate=F(gate))
        data = json.dumps({"verdict": "PREFLIGHT_PASS", "proposed_policy": {"kind": "P21_ENVELOPE_POLICY", "digest": pol.digest(),
                                                                         "fields": pol.fields()}}).encode()
        path = self.tmp / f"rep{gate}.json"
        path.write_bytes(data)
        return pol, path, {"d11r_report_sha256": hashlib.sha256(data).hexdigest(), "policy_digest": pol.digest()}

    def test_adoption_boundary(self):
        for gate in ("2421", "2699.99", "2699.999999999"):
            pol, path, rel = self.report(gate)
            with self.assertRaisesRegex(ValueError, "below \\$2700"): PP.adopted_policy(path, pol.digest(), rel)
        for gate in ("2700", "2700.000000001", "3150"):
            pol, path, rel = self.report(gate)
            self.assertEqual(PP.adopted_policy(path, pol.digest(), rel), pol)

    def main(self, command, gate):
        pol, path, rel = self.report(gate)
        if command == "trip":
            rec = self.trip_rec("SLPT001-RT05", **rel)
        else:
            g, s = PP.GATES[command]
            rec = dict(T.Paper.rec(self, "stepf"), gate=g, scope=s, **rel,
                       **({"predecessor_closure_sha256": self.pred_sha} if command == "dispose" else {}))
        rp = self.tmp / "release.json"
        rp.write_bytes(json.dumps(rec).encode())
        argv = [command, "--release-record", str(rp), "--release-sha256", hashlib.sha256(rp.read_bytes()).hexdigest(),
                "--adopt-policy-digest", pol.digest(), "--d11r-report", str(path), "--journal-dir", self.root,
                "--out", str(self.tmp / "none")]
        argv += ["--renewal", str(self.tmp)] * (command == "trip") + ["--predecessor-closure", str(self.pred)] * (command != "stepf")
        with mock.patch.object(PP, "code_identity", lambda h: (T.COMMIT, "t" * 40)), mock.patch.object(PP, "_now", self.clock), \
                mock.patch.object(PP.BD, "default_home", lambda: self.home), mock.patch.dict("os.environ"):
            for k in ("APCA_API_KEY_ID", "APCA_API_SECRET_KEY"): os.environ.pop(k, None)
            PP.main(argv)

    def test_below_floor_refused_before_any_effect(self):
        rel = Path(self.home) / "releases"
        def state():
            return (Path(self.journal().path).read_bytes(), len(self.venue.requests), sorted(p.name for p in rel.glob("*")),
                    (self.tmp / "none").exists())
        before = state()
        for command in ("trip", "stepf", "dispose"):
            for gate in ("2421", "2699.99"):
                with self.assertRaisesRegex(SystemExit, "below \\$2700"): self.main(command, gate)
                self.assertEqual(state(), before)
        with self.assertRaisesRegex(SystemExit, "pre-consumption readiness"): self.main("trip", "2700")   # control: past the floor check
        self.assertEqual(state(), before)
        with self.assertRaisesRegex(SystemExit, "in this shell"): self.main("stepf", "2700")              # control: consumes, then stops
        self.assertEqual(len(state()[2]), len(before[2]) + 1)

    def test_below_floor_policy_object_cannot_renew(self):                                               # Step F reproduces the fields
        n = len(self.posts())
        self.adopt()
        self.policy = dataclasses.replace(self.policy, equity_buy_gate=F(2421))
        with self.assertRaisesRegex((SystemExit, GovernanceRefusal), "policy fields changed"): self.execute("stepf")
        self.assertEqual(len(self.posts()), n)

    # ---- re-adoption after a loss, end to end
    def test_after_loss_below(self):
        self.at("2699.99")
        self.assertEqual(self.policy.equity_buy_gate, 2700)
        with self.assertRaisesRegex((SystemExit, GovernanceRefusal), "R12"): self.trip("SLPT001-RT07")
        self.assertEqual(len(self.posts()), self.p1)
        self.assertFalse([r for r in self.J()[self.n1:] if r["type"] in ("AUTHORIZATION", "SEND_INTENT", "SESSION_OPEN")])

    def test_after_loss_at_and_above(self):                                                           # SELL runs with equity under $2,700
        for cash in ("2700", "2700.01"):
            self.at(cash)
            self.assertEqual(self.trip("SLPT001-RT07")["classification"], "EXITED_PENDING_ATTRIBUTION")
            self.assertEqual(self.sides()[-2:], ["buy", "sell"])
            self.assertEqual((self.venue.btc, self.venue.cash < 2700), (0, True))
            self.after_session()
            self.assertEqual(self.policy.equity_buy_gate, 2700)                                       # and the floor does not follow it down
            with self.assertRaisesRegex((SystemExit, GovernanceRefusal), "R12"): self.trip("SLPT001-RT08")
            self.setUp()

    # ---- the send rule, at the boundary, and SELL
    def test_send_rule_boundary(self):
        real, seen = PP.P21PaperEngine._rule_failures, []
        def probe(eng, p, a, quote, now):
            keep = eng.ledger.cash
            try:
                for eq in (F("2699.99"), F(2700), F("2700.01")):
                    eng.ledger.cash = eq - eng.ledger.held_btc * quote.bid
                    seen.append((p.side, eq, any("R12" in x for x in real(eng, p, a, quote, now))))
            finally:
                eng.ledger.cash = keep
            return real(eng, p, a, quote, now)
        with mock.patch.object(PP.P21PaperEngine, "_rule_failures", probe):
            self.trip("SLPT001-RT05")
        self.assertEqual({x for x in seen if x[0] == "BUY"}, {("BUY", F("2699.99"), True), ("BUY", F(2700), False), ("BUY", F("2700.01"), False)})
        self.assertEqual({x[2] for x in seen if x[0] == "EXIT"}, {False})
        self.assertEqual(self.sides(), ["buy", "sell"])

    def test_stricter_kept(self):
        real, seen = PP.P21PaperEngine._rule_failures, []
        def probe(eng, p, a, quote, now):
            keep, pol = eng.ledger.cash, eng.policy
            try:
                eng.policy = T.freeze("3500", "3500", raw())
                for eq in (F("3149.99"), F(3150)):
                    eng.ledger.cash = eq - eng.ledger.held_btc * quote.bid
                    seen.append((p.side, eq, any("R12" in x for x in real(eng, p, a, quote, now))))
            finally:
                eng.ledger.cash, eng.policy = keep, pol
            return real(eng, p, a, quote, now)
        with mock.patch.object(PP.P21PaperEngine, "_rule_failures", probe):
            self.trip("SLPT001-RT05")
        self.assertEqual({x for x in seen if x[0] == "BUY"}, {("BUY", F("3149.99"), True), ("BUY", F(3150), False)})

    def test_renewal_reproduces(self):
        self.venue.sell_short = F("0.02")
        self.trip("SLPT001-RT05"); self.after_session()                                               # cash now under $3,000
        a = self.broker(False).get_account()
        self.assertLess(F(a["equity"]), 3000)
        folder = self.renewal("SLPT001-RT06")
        doc = PP.verify_renewal(folder)
        self.assertEqual((F(doc["policy"]["fields"]["equity_buy_gate"]), doc["policy"]["digest"]), (2700, self.policy.digest()))


for _n in dir(Floor):
    if _n.startswith("test") and _n not in vars(Floor):
        setattr(Floor, _n, None)

if __name__ == "__main__":
    unittest.main()
