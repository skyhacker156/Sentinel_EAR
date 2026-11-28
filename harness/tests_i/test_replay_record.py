import unittest, json
from helpers import synth_bars, T0, NS
from sl_pt_001i.opportunity import (ReplayFeed, FutureAccess, opportunity_record, population_record, observe_outcomes,
                                    HORIZONS_MIN)
from sl_pt_001i.radar import scan
from test_radar import universe, NOW


SPREAD = {"WIDE/USD": 0.01}
SIZE_USD = {"THIN/USD": None}            # THIN: 1 unit of the coin at the touch
STOPS_AT = {"STALE/USD": 200}            # STALE: quotes stop updating after bar 200


def quote_series(bars, spread=0.0002, size_usd=1e6):
    """G09: genuinely time-indexed quotes, one per minute, stamped 5 s after each bar closes, from that bar's close.
    Per-symbol conditions of the static fixture are preserved (wide spread, thin book, stale feed)."""
    out = {}
    for s, b in bars.items():
        sp = SPREAD.get(s, spread); last = STOPS_AT.get(s, len(b))
        out[s] = [{"bid": c * (1 - sp / 2), "ask": c * (1 + sp / 2),
                   "bid_size": 1.0 if s in SIZE_USD else size_usd / c, "ask_size": 1.0 if s in SIZE_USD else size_usd / c,
                   "t_ns": t + 65 * NS} for i, (t, o, h, l, c, v) in enumerate(b) if i < last]
    return out


class Replay(unittest.TestCase):
    def test_no_future_bars(self):
        f = ReplayFeed({"BTC/USD": synth_bars(100, T0, 50000)}); f.advance(T0 + 30 * 60 * NS)
        vis = f.bars("BTC/USD")
        self.assertEqual(len(vis), 30); self.assertTrue(all(b[0] + 60 * NS <= f.cursor_ns for b in vis))
        with self.assertRaises(FutureAccess): f.bars_until("BTC/USD", T0 + 31 * 60 * NS)
        with self.assertRaises(ValueError): f.advance(T0)

    def test_replay_uses_time_indexed_quotes(self):                       # I1-G09
        assets, bars, _ = universe()
        f = ReplayFeed(bars, quote_series(bars))
        seen = []
        for k in range(260, 301, 5):
            T = T0 + k * 60 * NS + 10 * NS; f.advance(T)
            qs = {s: f.quote(s) for s in bars}
            for s, q in qs.items():
                self.assertLessEqual(q["t_ns"], T)                           # never stamped after the cursor
            r = scan(assets, {s: f.bars(s) for s in bars}, qs, T)
            seen.append(r["result"])
        self.assertEqual(len(seen), 9)
        f2 = ReplayFeed(bars, quote_series(bars)); f2.advance(T0 + 60 * NS)
        self.assertIsNone(f2.quote("BTC/USD"))                               # first quote at T0+65 s not yet visible


class Record(unittest.TestCase):
    def test_single_candidate_record(self):
        r = scan(*universe(), NOW); self.assertTrue(r["shortlist"])
        rec = opportunity_record(r, r["shortlist"][0], "SYNTHETIC_TEST", NOW - 5 * NS)
        for k in ("opportunity_id", "information_cutoff_ns", "eligible_universe", "indicators", "rank_components",
                  "ranking_method", "sitf_assessment", "model", "founder_decision", "execution_outcome",
                  "estimated_costs", "evidence_limitations", "verification_status", "observation_group", "result_kind"):
            self.assertIn(k, rec)
        with self.assertRaises(ValueError): opportunity_record(r, r["shortlist"][0], "LIVE", NOW)

    def test_population_record_and_outcomes_include_rejected(self):
        assets, bars, quotes = universe()
        T = T0 + 260 * 60 * NS + 10 * NS
        f = ReplayFeed(bars, quote_series(bars)); f.advance(T)
        r = scan(assets, {s: f.bars(s) for s in bars}, {s: f.quote(s) for s in bars}, T)
        pr = population_record(r, "SYNTHETIC_TEST", T)
        self.assertEqual(len(pr["members"]), len(assets)); self.assertEqual(pr["threshold_status"], "EXPLORATORY")
        before = json.dumps(pr, sort_keys=True)
        f.advance(T + 16 * 60 * NS)                                          # 16 min later: 5 and 15 observable, 30 not
        o = observe_outcomes(pr, f, T)
        self.assertEqual(json.dumps(pr, sort_keys=True), before)              # original not edited
        self.assertEqual(o["parent_record_id"], pr["record_id"])
        rejected = [m for m in o["members"] if m["status"] in ("EXCLUDED",) and m["reference_close"]]
        self.assertTrue(rejected)
        for m in rejected:
            self.assertEqual(m["outcomes"]["5"]["status"], "OBSERVED"); self.assertEqual(m["outcomes"]["30"]["status"], "PENDING")
            self.assertEqual(m["outcomes"]["5"]["kind"], "HYPOTHETICAL")
        inel = [m for m in o["members"] if m["status"] == "INELIGIBLE"]
        self.assertTrue(all(m["outcomes"]["5"]["status"] == "NOT_APPLICABLE" for m in inel))


if __name__ == "__main__":
    unittest.main()
