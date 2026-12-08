import unittest
import test_mva001 as suite

setUpModule = suite.setUpModule
tearDownModule = suite.tearDownModule


class SellReflection(unittest.TestCase):
    def run_case(self, stale, oversleep=0):
        fixture = suite.MVA()
        fixture.setUp()
        def projection(before, after):
            return tuple(before[i] if i == stale else after[i] for i in range(2))
        fixture.lag_for("sell", 25, projection)
        sleep = fixture.market.sleep
        waits = []
        def venue_wait(seconds):
            if fixture.of("REALITY_PENDING") and seconds == 10:
                waits.append(seconds + oversleep)
                return sleep(seconds + oversleep)
            return sleep(seconds)
        fixture.market.sleep = venue_wait
        outcome = fixture.trip("SLPT001-RT05")
        status = outcome["classification"]
        pending = len(fixture.of("REALITY_PENDING"))
        breaches = len(fixture.points("BREACH"))
        sides = fixture.sides()
        print(f"stale={stale} waits={waits} pending={pending} breach={breaches} sides={sides} result={status}", flush=True)
        self.assertEqual(sides, ["buy", "sell"])
        self.assertTrue(1 <= pending <= 5)
        self.assertTrue(waits)
        if oversleep:
            self.assertEqual(status, "UNRESOLVED", "reread resumed after 60-second deadline")
        else:
            self.assertEqual((status, breaches), ("EXITED_PENDING_ATTRIBUTION", 0))

    def test_cash_late(self):
        self.run_case(0)

    def test_btc_late(self):
        self.run_case(1)

    def test_deadline_after_scheduler_delay(self):
        self.run_case(0, oversleep=55)
