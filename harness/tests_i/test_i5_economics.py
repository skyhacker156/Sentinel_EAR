"""Strike I-5 §5: economic lens arithmetic (offline)."""
import io, json, os, unittest
from contextlib import redirect_stdout
from fractions import Fraction as F
from sl_pt_001i import economics as EC

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def simulate(spread_bps, N, move, f=EC.FEE):
    """Direct round trip: buy N dollars at the ask (fee in the asset), sell all at the moved bid (fee in USD)."""
    s = F(str(spread_bps)) / 10000; mid = F(100); A = mid * (1 + s / 2); B = mid * (1 - s / 2)
    q = F(N) / A * (1 - f)
    return q * B * (1 + move) * (1 - f) - F(N)


class Lens(unittest.TestCase):
    def test_required_move_is_exact(self):
        for sp in (0, 2, 13.7):
            for N in (25, 150, 3000):
                for T in EC.TARGETS:
                    self.assertEqual(simulate(sp, N, EC.required_move(sp, N, T)), F(T))

    def test_known_values(self):
        self.assertAlmostEqual(float(EC.required_move(0, 3000, 0)) * 1e4, 50.19, places=2)    # fees alone: 1/(1-f)^2 - 1
        self.assertAlmostEqual(float(EC.required_move(0, 3000, 1) - EC.required_move(0, 3000, 0)) * 1e4, 3.35, places=2)

    def test_on_fixture_scan_with_actual_limits(self):
        with open(os.path.join(RES, "sample_scan_report_FIXTURE.json"), encoding="utf-8") as f:
            scan = json.load(f)
        with open(os.path.join(RES, "sample_preflight_report_FIXTURE.json"), encoding="utf-8") as f:
            pre = json.load(f)
        a = EC.analyse(scan, pre)
        self.assertEqual([r["symbol"] for r in a["rows"]], [c["symbol"] for c in scan["scan"]["shortlist"]])
        self.assertIn("actual_paper_R7_25", a["sizes_usd"])
        r = a["rows"][0]["required_bid_move_bps"]
        self.assertLess(r["research_reference_3000"]["1"], r["actual_paper_R7_25"]["1"])      # small size, large move
        self.assertTrue(any("not expected favourable movement" in c for c in a["caveats"]))
        with redirect_stdout(io.StringIO()):
            EC.main(["--scan-report", os.path.join(RES, "sample_scan_report_FIXTURE.json")])

    def test_no_shortlist_uses_lowest_burden_for_scale(self):
        with open(os.path.join(RES, "sample_scan_report_FIXTURE.json"), encoding="utf-8") as f:
            scan = json.load(f)
        scan["scan"]["shortlist"] = []
        a = EC.analyse(scan)
        self.assertTrue(a["selection"].startswith("no shortlist")); self.assertLessEqual(len(a["rows"]), 5)


if __name__ == "__main__":
    unittest.main()
