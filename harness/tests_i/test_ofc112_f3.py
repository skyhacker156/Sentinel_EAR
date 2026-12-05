"""Isolated FD-F3-2 replay and reader checks, including OFC-113 E9/E10."""
import json
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch

from helpers import bound_domain, make
import test_ofc103_p21 as base
from test_ofc103_p21 import raw
from sl_pt_001i import binding
from sl_pt_001i.f3_fixture import AssetReplay, F3FixtureEngine
from sl_pt_001i.ledger import Ledger
from sl_pt_001i.lifecycle import GovernanceRefusal, NS
from sl_pt_001i.p21 import freeze
from sl_pt_001i.p21_closure import verify_fixture_bundle, write_fixture_bundle
from sl_pt_001i.p21_evidence import audit
from sl_pt_001i.p21_stage_d import MANIFEST, export_stage_d, verify_stage_d


class Integration(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)
        self.account = "PRIVATE-FIXTURE-ACCOUNT"
        self.home, self.prior = bound_domain(self.account, str(self.folder / "private"))
        old, self.broker, self.clock, market, _ = make()
        self.check = True
        self.adapter = AssetReplay(lambda stop: raw(), self.clock, self.clock)
        self.engine = F3FixtureEngine(Ledger(Fraction(0)), old.journal, self.broker,
                freeze("3000", "3000", raw()), market, adapter=self.adapter,
                binding_check=self.bound, monotonic=self.clock,
                d11r=True, execution_fixture=True)
        self.engine.resume_authority()

    def bound(self):
        binding.check_renewal_binding(self.home, self.prior, self.account)
        return self.check

    def renew(self):
        return self.engine.renew(self.home, self.prior, self.account, self.folder/"tier", "3000", "3000")

    def test_e9_e10(self):
        reg = Path(binding._paths(self.home)["registry"])
        before = reg.read_bytes()
        self.bound()
        self.assertEqual(before, reg.read_bytes())
        with self.assertRaises(GovernanceRefusal):
            self.engine._proposal("BUY")
        self.engine.d11r = False
        with patch("socket.socket", side_effect=AssertionError("unexpected socket")), self.assertRaises(GovernanceRefusal):
            self.renew()
        self.assertEqual(self.adapter.calls, 0)
        self.assertEqual(before, reg.read_bytes())
        self.engine.d11r = True
        self.account += "wrong"
        with self.assertRaises(binding.BindingRefused):
            self.renew()
        self.assertEqual(before, reg.read_bytes())
        self.account = "PRIVATE-FIXTURE-ACCOUNT"
        report = self.renew()
        expected = json.loads(before)
        commitment = next(iter(expected["d11_receipts"].values()))
        expected["d11_receipts"][binding.file_sha256(report)] = commitment
        self.assertEqual(json.loads(reg.read_bytes()), expected)
        self.assertEqual(self.adapter.calls, 1)
        self.assertFalse(any(c[0] == "submit" for c in self.broker.calls))
        for data in (report.read_bytes(), Path(self.engine.journal.path).read_bytes()):
            self.assertNotIn(self.account.encode(), data)
            self.assertNotIn(commitment.encode(), data)
        self.engine.execution_fixture = False
        with self.assertRaises(GovernanceRefusal):
            self.engine._proposal("BUY")
        self.assertEqual(self.adapter.calls, 1)

    def test_e7_e8(self):
        self.renew()
        def delayed(stop):
            self.clock.sleep(1)
            return raw()
        self.adapter.sample = delayed
        obs = self.engine.observe("proposal", "BUY")
        origin = int(obs["fresh_mono_ns"])
        for delta in (-1, 0, 1):
            self.clock.t = origin + 15*NS + delta
            self.assertEqual(bool(self.engine._age_failure(obs)), delta > 0)
        get = self.adapter.get
        def late(stop):
            response = get(stop)
            self.clock.t = stop
            return response
        self.adapter.get = late
        with self.assertRaises(GovernanceRefusal):
            self.engine._proposal("BUY")
        self.assertFalse(any(c[0] == "submit" for c in self.broker.calls))

    def test_e11_e12(self):
        report = self.renew()
        manifest = (report.parent / MANIFEST).read_text()
        verify_stage_d(report.read_bytes(), manifest, f3=True)
        with self.assertRaises(ValueError):
            verify_stage_d(report.read_bytes(), manifest)
        with self.assertRaises(ValueError):
            audit(self.engine.journal, self.engine.raw_assets)
        result = self.engine.run(lambda p: p.approval_token)
        out = self.folder / "closure"
        write_fixture_bundle(self.engine, result, out, f3=True)
        self.assertEqual(verify_fixture_bundle(out, f3=True)["disposition"], "ROUND_TRIP_COMPLETED")
        with self.assertRaises(ValueError):
            verify_fixture_bundle(out)
        row = {"client_order_id": "x", "id":"f", "fee_usd":"0"}
        self.assertTrue(self.engine._fee_evidence_failures([row], "x"))

    def test_e5_e6(self):
        self.renew()
        self.adapter.sample = lambda stop: (_ for _ in ()).throw(TimeoutError("DNS fixture busy"))
        with self.assertRaises(GovernanceRefusal):
            self.engine._proposal("BUY")
        self.adapter.sample = lambda stop: raw()
        p = self.engine._proposal("BUY")
        self.engine.record_proposal(p)
        a = self.engine.approve(p, p.approval_token)
        self.check = False
        with self.assertRaises(GovernanceRefusal):
            self.engine.execute(p, a, self.engine.market.quote)
        self.assertFalse(any(c[0] == "submit" for c in self.broker.calls))

    def test_e3_e4_and_reverse_kind(self):
        from sl_pt_001.evidence import sha256_hex
        old = base.P21()
        old.setUp()
        old.engine.check_feasibility("D11R", "3000", "3000")
        directory = self.folder / "legacy-tier"
        report = export_stage_d(old.engine.journal, old.engine.raw_assets, directory)
        with self.assertRaises(ValueError):
            verify_stage_d(report.read_bytes(), (directory/MANIFEST).read_text(), f3=True)
        with self.assertRaises(ValueError):
            audit(old.engine.journal, old.engine.raw_assets, f3=True)
        bundle = self.folder/"legacy-closure"
        outcome = old.engine.run(lambda p: p.approval_token)
        write_fixture_bundle(old.engine, outcome, bundle)
        with self.assertRaises(ValueError):
            verify_fixture_bundle(bundle, f3=True)
        self.renew()
        bundle = self.folder/"f3-closure"
        outcome = self.engine.run(lambda p: p.approval_token)
        write_fixture_bundle(self.engine, outcome, bundle, f3=True)
        receipt = next((bundle/"provenance").iterdir())
        for change in ("alter", "remove"):
            if change == "alter":
                receipt.write_bytes(b"{}")
            else:
                receipt.unlink()
            manifest = bundle/"SHA256SUMS.txt"
            files = sorted(p for p in bundle.rglob("*") if p.is_file() and p != manifest)
            manifest.write_text("".join(f"{sha256_hex(p.read_bytes())}  {p.relative_to(bundle).as_posix()}\n"
                                        for p in files))
            with self.assertRaises((ValueError, FileNotFoundError)):
                verify_fixture_bundle(bundle, f3=True)

    def test_missing_fee_blocks_settlement(self):
        self.renew()
        original = self.broker.get_fills
        def missing_fee():
            return [{k: v for k, v in row.items() if k != "fee_btc"} for row in original()]
        self.broker.get_fills = missing_fee
        p = self.engine._proposal("BUY")
        self.engine.record_proposal(p)
        self.engine.execute(p, self.engine.approve(p, p.approval_token), self.engine.market.quote)
        self.assertTrue(self.engine.journal.of_type("FILLS_INVALID"))
        self.assertFalse(self.engine.journal.of_type("TERMINAL"))

    def test_cli_isolation(self):
        from sl_pt_001i import mode_a, preflight
        with patch.object(preflight, "build_transport", side_effect=AssertionError("constructed")), self.assertRaisesRegex(SystemExit, "offline-only"):
            preflight.main(["check", "--p21", "--live-read-only", "--out", "unused"])
        with patch.object(mode_a, "load_policy", side_effect=AssertionError("loaded")), self.assertRaisesRegex(SystemExit, "offline-only"):
            mode_a.main(["run", "--p21", "--live", "--paper-orders-authorized", "--preflight-report", "unused",
                         "--journal-dir", "unused", "--adopt-policy-digest", "unused"])

    def test_busy_resolver_prevents_send(self):
        self.renew()
        proposal = self.engine._proposal("BUY")
        self.engine.record_proposal(proposal)
        approval = self.engine.approve(proposal, proposal.approval_token)
        def busy(stop):
            raise TimeoutError("previous fixture resolver outstanding")
        self.adapter.sample = busy
        with self.assertRaises(GovernanceRefusal):
            self.engine._proposal("BUY")
        with self.assertRaises(GovernanceRefusal):
            self.engine.execute(proposal, approval, self.engine.market.quote)
        self.assertFalse(self.engine.journal.of_type("SEND_INTENT"))
        self.assertFalse(any(c[0] == "submit" for c in self.broker.calls))
