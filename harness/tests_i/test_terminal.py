import unittest
from helpers import make, T0, NS
from test_radar import universe, NOW
from sl_pt_001i.radar import scan
from sl_pt_001i.terminal import render, run_terminal_mode_a


class Terminal(unittest.TestCase):
    def test_render_shows_required_panels(self):
        eng, br, clk, mkt, _ = make()
        s = render(eng, scan(*universe(), NOW))
        for panel in ("[UNIVERSE]", "[OPPORTUNITIES]", "[POPULATION]", "[SELECTED]", "[POSITION]", "[CLOSURE]", "[SITF]"):
            self.assertIn(panel, s)
        self.assertTrue(all(len(l) <= 96 for l in s.splitlines()))

    def test_attended_round_trip_with_typed_approvals(self):
        eng, br, clk, mkt, _ = make()
        out, typed = [], []
        def read(prompt):
            p = eng.journal.of_type("PROPOSAL")[-1]["body"]["proposal_id"]
            typed.append("APPROVE " + p[:12]); return typed[-1]
        r = run_terminal_mode_a(eng, mkt, scan(*universe(), NOW), read, out.append)
        txt = "\n".join(out)
        self.assertIn("[PROPOSAL] BUY", txt); self.assertIn("[PROPOSAL] EXIT", txt); self.assertIn("[CONTROLS]", txt)
        self.assertEqual(len(typed), 2); self.assertEqual(r["closure"]["operationally_closed"], "yes")
        self.assertIn("operational: yes (FLAT)", out[-1])

    def test_decline_keeps_exposure_visible(self):
        eng, br, clk, mkt, _ = make()
        n = {"i": 0}
        def read(prompt):
            n["i"] += 1
            p = eng.journal.of_type("PROPOSAL")[-1]["body"]["proposal_id"]
            return "APPROVE " + p[:12] if n["i"] == 1 else "no"
        out = []
        r = run_terminal_mode_a(eng, mkt, scan(*universe(), NOW), read, out.append)
        self.assertEqual(r["closure"]["unresolved_exposure"], "yes"); self.assertIn("[POSITION] SELLABLE", out[-1])

    def test_insufficient_coverage_is_labelled(self):
        eng, *_ = make()
        assets, bars, quotes = universe()
        s = render(eng, scan([a for a in assets if a["symbol"] != "BTC/USD"], bars, quotes, NOW))
        flat = " ".join(x.strip() for x in s.splitlines())
        self.assertIn("INSUFFICIENT_COVERAGE", flat); self.assertIn("not the same as 'no opportunity'", flat)
        self.assertTrue(all(len(l) <= 96 for l in s.splitlines()))


if __name__ == "__main__":
    unittest.main()
