import unittest
import test_mva001 as suite

setUpModule = suite.setUpModule
tearDownModule = suite.tearDownModule

class LinkedRestart(unittest.TestCase):
    def test_old_link_after_declined_trip(self):
        f = suite.AfterRT04X()
        f.setUp()
        self.assertEqual(f.x()[0], 0)
        f.clock.sleep(3600)
        f.p0, f.n0 = len(f.posts()), len(f.J())
        f.pred = f.tmp / "x1"
        f.pred_sha = f.digest(f.pred, suite.X.FILE)
        old = f.pred, f.pred_sha
        f.adopt()
        f.answer = lambda prompt: "decline"
        first = f.trip("SLPT001-RT05")
        self.assertEqual(first["classification"], "NO_ENTRY")
        self.assertEqual(f.sides(), [])
        f.after_session()
        fresh = f.pred, f.pred_sha
        renewal = f.renewal("SLPT001-RT06")
        def readiness():
            return suite.PP.preconsumption_readiness(f.home, f.root, f.trip_rec("SLPT001-RT06"),
                "6" * 64, f.policy, f.pred, renewal, f.clock())
        self.assertEqual(readiness(), [])
        f.pred, f.pred_sha = old
        failures = readiness()
        print("latest native closure differs from linked:", fresh != old, "latest classification:", first["classification"],
              "stale linked readiness:", failures, "new POSTs:", len(f.sides()))
        if not failures:
            second = f.trip("SLPT001-RT06", sha="6"*64, folder=renewal)
            print("second trip using stale predecessor:", second["classification"], "sessions:", len(f.of("SESSION_OPEN")), "new POSTs:", len(f.sides()))
        self.assertTrue(failures, "superseded linked predecessor passed readiness")
