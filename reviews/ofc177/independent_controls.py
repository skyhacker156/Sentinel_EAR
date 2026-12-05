"""OFC-177 independently designed controls; synthetic fixtures only.
Run from the pinned harness using the released runner. Never uses real credentials.
"""
import hashlib
import json
import socket
import unittest
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch
import test_p21_paper as t
P = t.PP

def remanifest(folder, name, value):
    p = folder / name
    doc = json.loads(p.read_bytes())
    doc["d11r_report_sha256"] = value
    raw = P.jcs_bytes(doc) + b"\n"
    p.write_bytes(raw)
    m = folder / P.SUMS
    lines = m.read_text().splitlines()
    matches = [line for line in lines if line.endswith("  " + name)]
    if len(matches) != 1:
        raise AssertionError("expected one manifest entry")
    m.write_text("\n".join(hashlib.sha256(raw).hexdigest() + "  " + name
                           if line in matches else line for line in lines) + "\n")

class Independent(unittest.TestCase):
    def fresh(self):
        f = t.Paper()
        f.setUp()
        return f

    def changed_account(self, f, key, value, omit=False):
        original = f.venue.handle
        def handle(method, target, body):
            status, result = original(method, target, body)
            if target == "/v2/account":
                result = dict(result)
                if omit:
                    result.pop(key, None)
                else:
                    result[key] = value
            return status, result
        f.venue.handle = handle

    def test_01_fresh_prestart_gate(self):
        for key, value, omit in [("account_blocked", True, False),
                                 ("trading_blocked", None, True),
                                 ("multiplier", "2", False),
                                 ("crypto_status", "INACTIVE", False),
                                 ("trading_blocked", "False", False),
                                 ("currency", "EUR", False)]:
            with self.subTest(key=key):
                f = self.fresh()
                renewal = f.stepf()
                self.changed_account(f, key, value, omit)
                with self.assertRaisesRegex(SystemExit, "PRE_START account not eligible"):
                    f.execute("run", renewal / P.RENEWAL_FILE, renewal)
                self.assertEqual(f.posts(), [])
                self.assertFalse(f.journal().of_type("SEND_INTENT"))

    def test_02_fresh_stepf_gate(self):
        f = self.fresh()
        self.changed_account(f, "account_blocked", True)
        before = f.registry()
        with self.assertRaisesRegex(SystemExit, "Step F account not eligible"):
            f.execute("stepf")
        self.assertEqual(f.posts(), [])
        self.assertEqual(before["d11_receipts"], f.registry()["d11_receipts"])

    def test_03_renewal_digest_anchor(self):
        f = self.fresh()
        folder = f.stepf()
        j = f.journal().records
        P.verify_renewal(folder, journal=j)
        remanifest(folder, P.RENEWAL_FILE, "a" * 64)
        with self.assertRaisesRegex(ValueError, "marker differs"):
            P.verify_renewal(folder, journal=j)
        self.assertEqual(f.posts(), [])

    def test_04_closure_digest_anchor(self):
        f = self.fresh()
        folder = f.stepf()
        f.answer = lambda _: "no"
        _, out = f.execute("run", folder / P.RENEWAL_FILE, folder)
        j = f.journal().records
        self.assertEqual(P.verify_closure(out, journal=j)["outcome"]["classification"], "NO_ENTRY")
        remanifest(out, P.CLOSURE_FILE, "b" * 64)
        with self.assertRaisesRegex(ValueError, "identity differs"):
            P.verify_closure(out, journal=j)
        self.assertEqual(f.posts(), [])

    def test_05_discrepancy_not_certified(self):
        f = self.fresh()
        original = f.venue.handle
        gap = Fraction("0.000000050")
        def understated(method, target, body):
            status, result = original(method, target, body)
            if target == "/v2/positions" and result:
                qty = Fraction(result[0]["qty"]) - gap
                result = [dict(result[0], qty=f.venue._dec(qty))] if qty > 0 else []
            return status, result
        f.venue.handle = understated
        folder = f.stepf()
        _, out = f.execute("run", folder / P.RENEWAL_FILE, folder)
        outcome = P.verify_closure(out, journal=f.journal().records)["outcome"]
        self.assertEqual(f.venue.btc, gap)
        self.assertEqual(outcome["classification"], "EXITED_PENDING_ATTRIBUTION")
        self.assertEqual(outcome["certified"], "no")
        self.assertEqual(Fraction(outcome["recorded_discrepancy_bound_btc"]["value"]), gap)
        self.assertIn("not a guarantee", outcome["recorded_discrepancy_bound_btc"]["scope"])

    def test_06_final_entry_deadline(self):
        f = self.fresh()
        folder = f.stepf()
        f.release_over = {"entry_deadline_utc": f.utc(f.clock() + 2*t.NS)}
        original = P.AlpacaPaperBroker.submit_order
        def at_boundary(broker, body, send_gate=None):
            f.clock.sleep(2)
            return original(broker, body, send_gate=send_gate)
        with patch.object(P.AlpacaPaperBroker, "submit_order", at_boundary):
            _, out = f.execute("run", folder / P.RENEWAL_FILE, folder)
        self.assertEqual(f.posts(), [])
        self.assertTrue(f.journal().of_type("SEND_GATE_REFUSED"))
        self.assertEqual(P.verify_closure(out, journal=f.journal().records)["outcome"]["classification"], "NO_ENTRY")

if __name__ == "__main__":
    t.setUpModule()
    try:
        unittest.main(verbosity=2)
    finally:
        t.tearDownModule()
