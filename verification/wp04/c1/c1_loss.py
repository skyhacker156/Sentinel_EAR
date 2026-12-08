import unittest
from fractions import Fraction
import test_mva001 as suite

setUpModule = suite.setUpModule
tearDownModule = suite.tearDownModule


class DispositionAccounting(unittest.TestCase):
    def probe(self, interrupt):
        f = suite.MVA()
        f.setUp()
        f.breach_then_hand_sale()
        self.assertEqual(f.dispose(), 0)
        prior = f.of("TRIP_DISPOSITION")[-1]["cash_now"]
        count = len(f.posts())
        f.venue.cash -= 15
        if interrupt:
            handle = f.venue.handle
            full_lists = []
            def omit_rows(method, target, body):
                code, rows = handle(method, target, body)
                if method == "GET" and "status=all" in target:
                    full_lists.append(target)
                    if len(full_lists) == 3:
                        return code, []
                return code, rows
            f.venue.handle = omit_rows
            with self.assertRaisesRegex(SystemExit, "missing from the venue history"):
                f.dispose()
            f.venue.handle = handle
            self.assertEqual(len(f.of("TRIP_DISPOSITION")), 1)
            failed = f.of("RECONCILE")[-1]
            print("failed reconciliation", failed["ok"], failed["ledger"]["cash"])
        result = f.dispose()
        rows = f.of("TRIP_DISPOSITION")
        pnl = Fraction(f.of("ROUND_CLOSED")[-1]["pnl"])
        print("repeat result", result, "prior", prior, "cash before/now", rows[-1]["cash_before"], rows[-1]["cash_now"], "additional R20 pnl", pnl, "additional POSTs", len(f.posts()) - count)
        self.assertEqual(result, 0)
        self.assertEqual(Fraction(prior) - Fraction(rows[-1]["cash_now"]), 15)
        self.assertEqual(pnl, -15)

    def test_clean(self):
        self.probe(False)

    def test_retry(self):
        self.probe(True)
