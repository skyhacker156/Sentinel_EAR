import unittest
from helpers import synth_bars, T0, NS
from sl_pt_001i.opportunity import ReplayFeed, FutureAccess, opportunity_record, HORIZONS_MIN, DATA_CLASSES
from sl_pt_001i.radar import scan
from test_radar import universe, NOW


class Replay(unittest.TestCase):
    def test_no_future_bars(self):
        bars = {"BTC/USD": synth_bars(100, T0, 50000)}
        f = ReplayFeed(bars); f.advance(T0 + 30 * 60 * NS)
        vis = f.bars("BTC/USD")
        self.assertEqual(len(vis), 30); self.assertTrue(all(b[0] + 60 * NS <= f.cursor_ns for b in vis))
        with self.assertRaises(FutureAccess): f.bars_until("BTC/USD", T0 + 31 * 60 * NS)
        with self.assertRaises(ValueError): f.advance(T0)

    def test_replay_runs_scanner_minutes_of_history_fast(self):
        assets, bars, quotes = universe(); f = ReplayFeed(bars)
        results = []
        for k in range(260, 301, 5):                               # 40 minutes of history, stepped
            T = T0 + k * 60 * NS; f.advance(T)
            q = {s: dict(v, t_ns=T - 2 * NS) for s, v in quotes.items()}
            results.append(scan(assets, {s: f.bars(s) for s in bars}, q, T + 5 * NS)["result"])
        self.assertEqual(len(results), 9)


class Record(unittest.TestCase):
    def test_record_fields_and_classes(self):
        r = scan(*universe(), NOW)
        self.assertTrue(r["shortlist"])
        rec = opportunity_record(r, r["shortlist"][0], "SYNTHETIC_TEST", NOW - 5 * NS)
        for k in ("opportunity_id", "observed_ns", "information_cutoff_ns", "eligible_universe", "instrument",
                  "indicators", "rank_components", "ranking_method", "sitf_assessment", "model", "founder_decision",
                  "execution_outcome", "evaluation_horizons_min", "estimated_costs", "evidence_limitations",
                  "verification_status", "observation_group", "result_kind"):
            self.assertIn(k, rec)
        self.assertEqual(rec["evaluation_horizons_min"], list(HORIZONS_MIN)); self.assertEqual(rec["result_kind"], "HYPOTHETICAL")
        self.assertEqual(rec["horizon_status"], "PROPOSED - NOT FROZEN")
        with self.assertRaises(ValueError): opportunity_record(r, r["shortlist"][0], "LIVE", NOW)
        if len(r["shortlist"]) > 1:
            r2 = opportunity_record(r, r["shortlist"][1], "SYNTHETIC_TEST", NOW)
            self.assertEqual(rec["observation_group"], r2["observation_group"])
            self.assertNotEqual(rec["opportunity_id"], r2["opportunity_id"])


if __name__ == "__main__":
    unittest.main()
