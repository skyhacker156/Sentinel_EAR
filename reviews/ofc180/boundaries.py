"""Additional OFC-180 raw account controls using socket-disabled candidate fixtures."""
import unittest
from unittest.mock import patch
import test_p21_paper as t


class Boundaries(unittest.TestCase):
    def test_raw_reads(self):
        flags = ("account_blocked", "trading_blocked", "shorting_enabled")
        cases = [(flag, value, False) for flag in flags for value in (None, 0, "False")]
        cases += [("currency", value, False) for value in (None, "EUR")]
        cases += [("multiplier", value, valid) for value, valid in
                  ((1, True), ("1", True), (True, False), (1.0, False), ("01", False))]
        for stage in ("stepf", "run"):
            for field, value, valid in cases:
                with self.subTest(stage=stage, field=field, value=repr(value)):
                    f = t.Paper()
                    f.setUp()
                    args = ()
                    if stage == "run":
                        renewal = f.stepf()
                        args = (renewal / t.PP.RENEWAL_FILE, renewal)
                    before = f.registry()["d11_receipts"]
                    original = f.venue.handle

                    def respond(method, target, body):
                        status, data = original(method, target, body)
                        if target == "/v2/account":
                            data = dict(data)
                            if value is None:
                                del data[field]
                            else:
                                data[field] = value
                        return status, data

                    refusal = ""
                    with patch.object(f.venue, "handle", respond):
                        try:
                            code, folder = f.execute(stage, *args)
                        except SystemExit as exc:
                            refusal = str(exc)
                    if valid:
                        self.assertFalse(refusal)
                        self.assertEqual(code, 0)
                        if stage == "stepf":
                            t.PP.verify_renewal(folder, journal=f.journal().records)
                    else:
                        self.assertEqual(f.posts(), [])
                        self.assertFalse(f.journal().of_type("SEND_INTENT"))
                        self.assertEqual(f.registry()["d11_receipts"], before)
                        self.assertIn("account not eligible: " + field, refusal)


if __name__ == "__main__":
    t.setUpModule()
    try:
        unittest.main()
    finally:
        t.tearDownModule()
