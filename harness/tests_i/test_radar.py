import unittest, json, math
from helpers import synth_bars, T0, NS
from sl_pt_001i.radar import scan, discover_universe, LIMITS, clean_observations
from sl_pt_001i.acquisition import plan
from sl_pt_001i import acquisition as AQ

NOW = T0 + 300 * 60 * NS + 5 * NS


def universe(extra_movers=0):
    A = lambda s, **k: dict({"symbol": s, "class": "crypto", "status": "active", "tradable": True}, **k)
    assets = [A("BTC/USD"), A("ETH/USD"), A("SOL/USD"), A("DOGE/USD"), A("LINK/USD"), A("AVAX/USD"),
              A("UNI/USD"), A("GAPPY/USD"), A("STALE/USD"), A("WIDE/USD"), A("THIN/USD"),
              A("NOTRADE/USD", tradable=False), A("OLD/USD", status="inactive"), A("BTC/USDT"), A("AAPL", **{"class": "us_equity"})]
    px = {"BTC/USD": 50000, "ETH/USD": 3000, "SOL/USD": 150, "DOGE/USD": 0.2, "LINK/USD": 15, "AVAX/USD": 30,
          "UNI/USD": 8, "GAPPY/USD": 1, "STALE/USD": 2, "WIDE/USD": 3, "THIN/USD": 4}
    drift = {"SOL/USD": 0.0006, "ETH/USD": 0.0002, "DOGE/USD": -0.0004, "LINK/USD": 0.0003, "AVAX/USD": 0.0005}
    for k in range(extra_movers):
        s = f"MOV{k}/USD"; assets.append(A(s)); px[s] = 10 + k; drift[s] = 0.0012
    bars, quotes = {}, {}
    for i, (s, p) in enumerate(px.items()):
        vol = 0.0006 if s == "BTC/USD" else (0.0009 if s == "ETH/USD" else 0.0018)
        b = synth_bars(300, T0, p, drift=drift.get(s, 0.0), vol=vol, seed=i + 1, gap_at=150 if s == "GAPPY/USD" else None)
        if s == "GAPPY/USD": b = b[:-1]
        if s.startswith("MOV"):
            b = [(t, o, h, l, c * (1 + 0.004 * (j > 285)), v * (3 if j > 285 else 1)) for j, (t, o, h, l, c, v) in enumerate(b)]
            b = [(t, o, max(h, c, o), min(l, c, o), c, v) for (t, o, h, l, c, v) in b]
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
        self.assertEqual(excl["NOTRADE/USD"], ["not tradable"]); self.assertIn("not crypto", excl["AAPL"])
        self.assertEqual(discover_universe([])[0], [])

    def test_population_complete_and_exclusions(self):                      # I1-G10
        assets, bars, quotes = universe()
        r = scan(assets, bars, quotes, NOW)
        pop = {m["symbol"]: m for m in r["population"]}
        self.assertEqual(set(pop), {a["symbol"] for a in assets})           # every listed asset present
        self.assertEqual(pop["AAPL"]["status"], "INELIGIBLE")
        self.assertEqual(pop["GAPPY/USD"]["status"], "NO_VALID_DATA")
        self.assertEqual(pop["STALE/USD"]["reasons"], ["stale or missing quote"])
        self.assertEqual(pop["WIDE/USD"]["status"], "EXCLUDED"); self.assertIn("metrics", pop["WIDE/USD"])
        self.assertTrue(any("liquidity" in w for w in pop["THIN/USD"]["reasons"]))
        for m in r["population"]:
            self.assertTrue(m["status"] == "RANKED" or m["reasons"], m)
        for c in r["ranked"]:
            self.assertAlmostEqual(c["score"], sum(c["components"].values()), places=3)

    def test_display_top5_but_keep_all_ranked(self):
        r = scan(*universe(extra_movers=10), NOW)
        self.assertGreater(len(r["ranked"]), 5); self.assertEqual(len(r["shortlist"]), 5)
        self.assertEqual(r["shortlist"], r["ranked"][:5])
        ranks = sorted(m["rank"] for m in r["population"] if m["status"] == "RANKED")
        self.assertEqual(ranks, list(range(1, len(r["ranked"]) + 1)))

    def test_deterministic(self):
        self.assertEqual(json.dumps(scan(*universe(), NOW), sort_keys=True), json.dumps(scan(*universe(), NOW), sort_keys=True))

    def test_no_qualifying_vs_insufficient_coverage(self):
        assets, bars, quotes = universe()
        flat = {s: [(t, 1.0, 1.0, 1.0, 1.0, 10.0) for (t, *_r) in b] for s, b in bars.items()}
        r = scan(assets, flat, quotes, NOW)
        self.assertEqual(r["result"], "INSUFFICIENT_COVERAGE")              # zero-vol everywhere: no valid data
        r2 = scan([a for a in assets if a["symbol"] != "BTC/USD"], bars, quotes, NOW)
        self.assertEqual((r2["result"], r2["reason"]), ("INSUFFICIENT_COVERAGE", "BTC/USD reference unavailable"))
        calm = {s: [(t, o, h, l, c, v) for (t, o, h, l, c, v) in b] for s, b in bars.items()}
        only = [a for a in assets if a["symbol"] in ("BTC/USD", "DOGE/USD", "LINK/USD")]
        r3 = scan(only, calm, quotes, NOW)
        self.assertEqual(r3["result"], "NO_QUALIFYING_OPPORTUNITY"); self.assertEqual(r3["coverage"]["valid"], 3)

    def test_interval_insensitive_helper_retired(self):
        import sl_pt_001i.radar as R
        self.assertFalse(hasattr(R, "batched_requests"))


class CutoffG08(unittest.TestCase):
    def test_future_bar_and_quote_rejected_inside_scanner(self):
        assets, bars, quotes = universe()
        cutoff = NOW - 10 * 60 * NS                                          # information cutoff 10 min earlier
        r = scan(assets, bars, quotes, NOW, info_cutoff_ns=cutoff)
        self.assertGreater(r["coverage"]["rejected_future_observations"], 0)
        for m in r["population"]:
            if "metrics" in m:
                self.assertLessEqual(int(m["metrics"]["last_bar_t_ns"]) + 60 * NS, cutoff)
        self.assertTrue(all(m["status"] in ("NO_VALID_DATA", "INELIGIBLE") for m in r["population"]))  # quotes post-date cutoff

    def test_incomplete_current_bar_never_used(self):
        b = synth_bars(3, T0, 100.0)
        kept, q, fut, bad = clean_observations(b, None, T0 + 150 * NS)       # third bar ends at T0+180 s
        self.assertEqual((len(kept), fut, bad), (2, 1, None))

    def test_invalid_observations_rejected(self):
        good = synth_bars(5, T0, 100.0)
        for bad_bar, txt in [((good[2][0], 1.0, 0.5, 0.4, 1.0, 1.0), "high/low"), ((good[2][0], -1.0, 1, -2, 1, 1), "non-positive"),
                             ((good[2][0], float("nan"), 1, 1, 1, 1), "non-finite"), ((good[1][0], 1, 1, 1, 1, 1), "duplicate")]:
            b = list(good); b[2] = bad_bar
            self.assertIn(txt, clean_observations(b, None, T0 + 3600 * NS)[3])
        with self.assertRaises(ValueError): scan(*universe(), NOW, info_cutoff_ns=NOW + 1)


class AcquisitionG11(unittest.TestCase):
    def test_plan_has_explicit_interval_and_batches(self):
        p = AQ.plan(["A/USD", "B/USD", "C/USD"], T0, T0 + 3600 * NS, batch=2)
        self.assertEqual([x["kind"] for x in p], ["bars", "quotes", "bars", "quotes"])
        self.assertIn("start=", p[0]["url"]); self.assertIn("end=", p[0]["url"]); self.assertIn("A%2FUSD,B%2FUSD", p[0]["url"])
        with self.assertRaises(ValueError): AQ.plan(["A/USD"], T0, T0)

    def test_pagination_merges_dedups_and_caps(self):
        bar = lambda t: {"t_ns": t, "o": 1, "h": 1, "l": 1, "c": 1, "v": 1}
        pages = {None: {"bars": {"A/USD": [bar(T0), bar(T0 + 60 * NS)]}, "next_page_token": "p2"},
                 "p2": {"bars": {"A/USD": [bar(T0 + 60 * NS), bar(T0 + 120 * NS)], "B/USD": [bar(T0)]}, "next_page_token": None}}
        fp = lambda u: pages["p2" if "page_token=p2" in u else None]
        r = AQ.fetch_paginated(fp, "https://x/bars?symbols=A")
        self.assertEqual((r["pagination"], r["pages"], r["duplicates_dropped"], len(r["bars"]["A/USD"])), ("COMPLETE", 2, 1, 3))
        loop = lambda u: {"bars": {}, "next_page_token": "again"}
        self.assertEqual(AQ.fetch_paginated(loop, "u", max_pages=3)["pagination"], "INCOMPLETE_PAGE_CAP")

    def test_per_symbol_completeness(self):
        bar = lambda t: {"t_ns": t, "o": 1, "h": 1, "l": 1, "c": 1, "v": 1}
        data = {"A/USD": [bar(T0 + k * 60 * NS) for k in range(10)],
                "B/USD": [bar(T0 + k * 60 * NS) for k in range(10) if k != 4] + [bar(T0 + 2 * 60 * NS), bar(T0 + 99 * 60 * NS)]}
        rep = AQ.completeness(data, ["A/USD", "B/USD", "C/USD"], T0, T0 + 600 * NS)
        self.assertEqual(rep["A/USD"]["status"], "COMPLETE")
        self.assertEqual((rep["B/USD"]["status"], rep["B/USD"]["missing"], rep["B/USD"]["duplicates"],
                          rep["B/USD"]["out_of_interval_or_off_grid"]), ("INVALID", 1, 1, 1))   # I-3: an off-grid/out-of-interval bar makes the symbol INVALID, not PARTIAL
        gap = {"A/USD": [bar(T0 + k * 60 * NS) for k in range(10) if k != 4]}
        self.assertEqual(AQ.completeness(gap, ["A/USD"], T0, T0 + 600 * NS)["A/USD"]["status"], "PARTIAL")
        self.assertEqual(rep["C/USD"]["status"], "EMPTY")


if __name__ == "__main__":
    unittest.main()
