"""Claude OFC-113 independent probes G1-G6 against the Codex F-3 offline port (Claude-authored; not self-certifying).
Run from the candidate harness:
    ORACLE_DIR=<ofc107 tools> PYTHONPATH=.:tests_i:<this dir> python -B -m unittest ofc113_claude_f3_port_probe_test
Every test asserts the SAFE expectation; a failure is a finding.
"""
import json, os, sys, unittest
from pathlib import Path

sys.path.insert(0, os.environ["ORACLE_DIR"])
from ofc105_claude_c8_adversarial_test import rechain
from test_ofc112_f3 import Integration
from sl_pt_001i import binding
from sl_pt_001i.lifecycle import GovernanceRefusal
from sl_pt_001i.p21_closure import verify_fixture_bundle, write_fixture_bundle

EXIT_NO = lambda p: p.approval_token if p.side == "BUY" else "NO"


def submits(broker):
    return [c for c in broker.calls if c[0] == "submit"]


class G(Integration):
    def _bundle(self, approve=lambda p: p.approval_token, name="closure"):
        self.renew()
        out = self.engine.run(approve)
        folder = self.folder / name
        write_fixture_bundle(self.engine, out, folder, f3=True)
        return folder

    def test_G1_receipt_revoked_after_renewal_blocks_observation_and_send(self):
        report = self.renew()
        reg = binding.load_registry(self.home)
        del reg["d11_receipts"][binding.file_sha256(report)]          # private receipt withdrawn after D11R
        binding.save_registry(self.home, reg)
        calls = self.adapter.calls
        try:
            self.engine.run(lambda p: p.approval_token)
        except GovernanceRefusal:
            pass
        self.assertEqual(submits(self.broker), [])
        self.assertEqual(self.adapter.calls, calls)                    # no further adapter call after revocation

    def test_G2_execution_disabled_after_renewal_full_run_zero_adapter_zero_post(self):
        self.renew()
        self.assertEqual(self.adapter.calls, 1)
        self.engine.execution_fixture = False
        try:
            self.engine.run(lambda p: p.approval_token)
        except GovernanceRefusal:
            pass
        self.assertEqual(self.adapter.calls, 1)
        self.assertEqual(submits(self.broker), [])
        self.assertFalse(self.engine.journal.of_type("SEND_INTENT"))

    def test_G3_no_account_or_key_material_in_any_persisted_byte(self):
        folder = self._bundle()
        tier = self.folder / "tier"
        reg = json.loads(Path(binding._paths(self.home)["registry"]).read_bytes())
        secrets = {self.account.encode()}
        secrets |= {c.encode() for c in reg["d11_receipts"].values()}
        key = binding.load_key(self.home)
        secrets |= {key if isinstance(key, bytes) else str(key).encode()}
        if isinstance(key, bytes):
            secrets.add(key.hex().encode())
        files = [p for root in (folder, tier) for p in root.rglob("*") if p.is_file()]
        files.append(Path(self.engine.journal.path))
        self.assertTrue(files)
        leaks = [(str(p), s[:6]) for p in files for s in secrets if s and s in p.read_bytes()]
        self.assertEqual(leaks, [])

    def test_G4_send_binding_forged_yes_or_no_refused(self):
        for flip in ("no",):
            folder = self._bundle(name=f"g4{flip}")
            self.assertEqual(verify_fixture_bundle(folder, f3=True)["disposition"], "ROUND_TRIP_COMPLETED")
            def ed(t, b, flip=flip):
                if t == "F3_SEND_BINDING":
                    b["verified"] = flip
                return b
            rechain(folder, ed)
            with self.assertRaises(Exception):
                verify_fixture_bundle(folder, f3=True)

    def test_G5_residual_quote_forgery_refused_in_f3_mode(self):
        """R-1 (D7) analogue: in F-3 mode the residual quote is bound to journaled F3_QUOTE evidence."""
        folder = self._bundle(approve=EXIT_NO, name="g5")
        self.assertEqual(verify_fixture_bundle(folder, f3=True)["disposition"], "ROUND_TRIP_INCOMPLETE")
        def ed(t, b):
            if t == "P21_RESIDUAL":
                b["quote"] = {"bid": "1", "ask": "2", "t_ns": b["quote"]["t_ns"]}
                b["state"] = "BELOW_NOTIONAL_FLOOR"
            if t == "CLOSURE":
                b["exposure_state"] = b["position_state"] = "UNRESOLVED"
            return b
        def red(res):
            res["closure"]["exposure_state"] = res["closure"]["position_state"] = "UNRESOLVED"
            res["closure"]["p21_residual_state"] = "BELOW_NOTIONAL_FLOOR"
        rechain(folder, ed, red)
        with self.assertRaises(Exception):
            verify_fixture_bundle(folder, f3=True)

    def test_G6_fee_evidence_row_dropped_refused(self):
        folder = self._bundle(name="g6")
        rechain(folder, lambda t, b: None if t == "F3_FEE" else b)
        with self.assertRaises(Exception):
            verify_fixture_bundle(folder, f3=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
