import unittest, json
from helpers import synth_bars, T0, NS
from sl_pt_001i.radar import scan, discover_universe, batched_requests, LIMITS

NOW = T0 + 300 * 60 * NS + 5 * NS


def universe():
    A = lambda s, **k: dict({"symbol": s, "class": "crypto", "status": "active", "tradable": True}, **k)
    assets = [A("BTC/USD"), A("ETH/USD"), A("SOL/USD"), A("DOGE/USD"), A("LINK/USD"), A("AVAX/USD"),
              A("UNI/USD"), A("GAPPY/USD"), A("STALE/USD"), A("WIDE/USD"), A("THIN/USD"),
              A("NOTRADE/USD", tradable=False), A("OLD/USD", status="inactive"), A("BTC/USDT"), A("AAPL", **{"class": "us_equity"})]
    px = {"BTC/USD": 50000, "ETH/USD": 3000, "SOL/USD": 150, "DOGE/USD": 0.2, "LINK/USD": 15, "AVAX/USD": 30,
          "UNI/USD": 8, "GAPPY/USD": 1, "STALE/USD": 2, "WIDE/USD": 3, "THIN/USD": 4}
    drift = {"SOL/USD": 0.0006, "ETH/USD": 0.0002, "DOGE/USD": -0.0004, "LINK/USD": 0.0003, "AVAX/USD": 0.0005}
    bars, quotes = {}, {}
    for i, (s, p) in enumerate(px.items()):
        vol = 0.0006 if s == "BTC/USD" else (0.0009 if s == "ETH/USD" else 0.0018)   # alts more volatile
        b = synth_bars(300, T0, p, drift=drift.get(s, 0.0), vol=vol, seed=i + 1, gap_at=150 if s == "GAPPY/USD" else None)
        if s == "GAPPY/USD": b = b[:-1]
        bars[s] = b
        c = b[-1][4]; spread = {"WIDE/USD": 0.01}.get(s, 0.0002)
        size = {"THIN/USD": 1.0}.get(s, 1e6 / c)
        quotes[s] = {"bid": c * (1 - spread / 2), "ask": c * (1 + spread / 2), "bid_size": size, "ask_size": size,
                     "t_ns": NOW - (40 * NS if s == "STALE/USD" else 2 * NS)}
    return assets, bars, quotes


class Radar(unittest.TestCase):
    def test_discovery_is_data_driven(self):
        elig, excl = discover_universe(universe()[0])
        self.assertIn("SOL/USD", elig); self.assertNotIn("BTC/USDT", elig)
        self.assertEqual(excl["NOTRADE/USD"], ["not tradable"]); self.assertEqual(excl["OLD/USD"], ["not active"])
        self.assertIn("not crypto", excl["AAPL"])
        self.assertEqual(discover_universe([])[0], [])

    def test_scan_exclusions_and_shortlist(self):
        r = scan(*universe(), NOW)
        ex = r["excluded"]
        self.assertTrue(ex["GAPPY/USD"][0].startswith("incomplete"))
        self.assertEqual(ex["STALE/USD"], ["stale or missing quote"])
        self.assertTrue(any("spread" in w for w in ex["WIDE/USD"]))
        self.assertTrue(any("liquidity" in w for w in ex["THIN/USD"]))
        self.assertLessEqual(len(r["shortlist"]), 5)
        for c in r["shortlist"]:
            self.assertTrue(c["setups"]); self.assertAlmostEqual(c["score"], sum(c["components"].values()), places=3)
            self.assertLessEqual(c["metrics"]["spread_bps"], LIMITS["max_spread_bps"])
        scores = [c["score"] for c in r["shortlist"]]; self.assertEqual(scores, sorted(scores, reverse=True))
        listed = set(r["excluded"]) | {c["symbol"] for c in r["shortlist"]}
        self.assertEqual(set(r["universe"]) - listed, set())           # every eligible symbol accounted for

    def test_deterministic(self):
        a = json.dumps(scan(*universe(), NOW), sort_keys=True); b = json.dumps(scan(*universe(), NOW), sort_keys=True)
        self.assertEqual(a, b)

    def test_no_opportunity_valid(self):
        assets, bars, quotes = universe()
        flat = {s: [(t, 1.0, 1.0, 1.0, 1.0, 10.0) for (t, *_r) in b] for s, b in bars.items()}
        r = scan(assets, flat, quotes, NOW)
        self.assertEqual(r["result"], "NO_OPPORTUNITY"); self.assertEqual(r["shortlist"], [])
        r2 = scan([a for a in assets if a["symbol"] != "BTC/USD"], bars, quotes, NOW)
        self.assertEqual((r2["result"], r2["reason"]), ("NO_OPPORTUNITY", "BTC/USD reference unavailable"))

    def test_batched_not_per_symbol(self):
        syms = ["S%d/USD" % i for i in range(250)]
        reqs = batched_requests(syms, batch=100)
        self.assertEqual(len(reqs), 6)                                  # 3 batches x (bars + quotes)
        self.assertIn("S0%2FUSD,S1%2FUSD", reqs[0])


if __name__ == "__main__":
    unittest.main()
