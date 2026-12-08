import unittest
from fractions import Fraction
from unittest.mock import patch
import test_mva001 as suite

setUpModule = suite.setUpModule
tearDownModule = suite.tearDownModule

class Edges(unittest.TestCase):
    def test_changes_during_reconcile(self):
        for later in (-8, 7):
            f = suite.MVA()
            f.setUp()
            f.breach_then_hand_sale()
            f.dispose()
            prior = f.booked()
            posts = len(f.posts())
            f.venue.cash -= 7
            reconcile = suite.PP.P21PaperEngine.reconcile
            def drift(engine):
                f.venue.cash += later
                return reconcile(engine)
            with patch.object(suite.PP.P21PaperEngine, "reconcile", drift):
                with self.assertRaises(SystemExit):
                    f.dispose()
            self.assertEqual(len(f.of("TRIP_DISPOSITION")), 1)
            self.assertEqual(f.booked() - prior, -7)
            self.assertTrue(f.points("BREACH"))
            with self.assertRaisesRegex(SystemExit, "undisposed BREACH"):
                f.execute("stepf")
            f.dispose()
            self.assertEqual(f.booked() - prior, -7 + min(later, 0))
            self.assertEqual(len(f.posts()), posts)

    def test_malformed_basis(self):
        for value in ("invalid", None):
            with self.assertRaises((ValueError, TypeError)):
                suite.PP.accounted_cash([{"type":"TRIP_DISPOSITION","body":{"cash_now":value}}])
