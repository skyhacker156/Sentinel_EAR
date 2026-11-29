"""Strike I-8R section 3A: retrospective volatility decomposition (keyless, read-only, descriptive only)."""
import io, json, os, tempfile, unittest
from contextlib import redirect_stdout

from helpers import NS
import preflight_fixture as PF
from test_transport_preflight import NoSocket, fx_transport
from sl_pt_001i import preflight as PRE, acquisition as AQ


def scan_and_window(spike=False, symbol="DOGE/USD"):
    """Scan the fixture, then add a fixture entry serving the scan's exact window for one symbol (the URL differs
    because the retrieval asks for a single symbol)."""
    fx = PF.build()
    if spike:
        for v in fx["fixtures"].values():
            b = v.get("json")
            if isinstance(b, dict) and "bars" in b and len(b["bars"].get(symbol) or []) > 100:
                bar = b["bars"][symbol][-20]
                bar["c"] *= 1.05; bar["h"] = max(bar["h"], bar["c"])
    t, _ = fx_transport(fx["fixtures"])
    with NoSocket():
        rep, sc = PRE.run_scan(t, int(fx["now_ns"]))
    rep = json.loads(json.dumps(rep, default=str))
    start, end = (PRE.parse_rfc3339_ns(x) for x in rep["interval"])
    inwin = {}
    for v in fx["fixtures"].values():
        b = v.get("json")
        if isinstance(b, dict) and "bars" in b and symbol in b["bars"]:
            for bar in b["bars"][symbol]:
                t_ = PRE.parse_rfc3339_ns(bar["t"])
                if start <= t_ < end:
                    inwin[t_] = bar
    allbars = [inwin[k] for k in sorted(inwin)]
    if allbars:                                                   # Alpaca's inclusive `end` bar, as served live
        x = dict(allbars[-1]); x["t"] = PF.iso(end); allbars.append(x)
    url = AQ.plan([symbol], start, end, batch=1)[0]["url"]
    fx["fixtures"][url.split("://", 1)[1]] = {"status": 200, "json": {"bars": {symbol: allbars}, "next_page_token": None}}
    return fx, rep


class RetroVolatility(unittest.TestCase):
    def run_retro(self, fx, rep, symbol="DOGE/USD"):
        t, _ = fx_transport(fx["fixtures"])
        with NoSocket():
            return PRE.retro_volatility(t, rep, symbol, int(fx["now_ns"]) + 3600 * NS)

    def test_reproduces_then_decomposes_a_spike(self):
        fx, rep = scan_and_window(spike=True)
        out = self.run_retro(fx, rep)
        self.assertEqual(out["result"], "DECOMPOSED"); self.assertTrue(out["reproduced"])
        self.assertEqual(out["provenance"], "RETROSPECTIVE_RETRIEVAL")
        self.assertEqual(out["authority"], "DESCRIPTIVE - NO AUTHORITY")
        self.assertGreater(out["max_single_share"], 0.4); self.assertGreater(out["top3_share"], 0.9)
        # independent leave-one-out: drop the single largest squared deviation and recompute from the same bars
        import math, statistics
        start, end = (PRE.parse_rfc3339_ns(x) for x in rep["interval"])
        bars = {}
        for v in fx["fixtures"].values():
            b = v.get("json")
            if isinstance(b, dict) and "bars" in b:
                for bar in b["bars"].get("DOGE/USD") or []:
                    t_ = PRE.parse_rfc3339_ns(bar["t"])
                    if start <= t_ < end:
                        bars[t_] = bar["c"]
        c = [bars[k] for k in sorted(bars)][-300:]       # (fixture serves only the window plus the end bar)
        lr = [math.log(c[i] / c[i - 1]) for i in range(len(c) - 60, len(c))]
        mu = statistics.fmean(lr); j = max(range(60), key=lambda k: (lr[k] - mu) ** 2)
        expect = statistics.pstdev([x for k, x in enumerate(lr) if k != j]) * math.sqrt(30) * 1e4
        self.assertAlmostEqual(out["leave_one_out"]["rv30_bps"], expect, places=3)
        self.assertLess(out["leave_one_out"]["rv30_bps"], 0.8 * out["recomputed_rv30_bps"])
        self.assertGreater(out["largest"]["age_at_cutoff_min"], 0)
        self.assertIn("deterministic rescalings", out["estimator_note"])

    def test_no_decomposition_unless_reproduced(self):
        fx, rep = scan_and_window(spike=False)
        end = PRE.parse_rfc3339_ns(rep["interval"][1])
        target = PF.iso(end - 5 * 60 * NS)
        hit = 0
        for v in fx["fixtures"].values():                         # a bar inside the window changed after the scan
            b = v.get("json")
            if isinstance(b, dict) and list(b.get("bars") or {}) == ["DOGE/USD"]:
                for bar in b["bars"]["DOGE/USD"]:
                    if bar["t"] == target:
                        bar["c"] *= 1.03; bar["h"] = max(bar["h"], bar["c"]); hit += 1
        self.assertGreater(hit, 0)
        out = self.run_retro(fx, rep)
        self.assertEqual(out["result"], "NOT_REPRODUCED"); self.assertFalse(out["reproduced"])
        self.assertNotIn("largest", out); self.assertNotIn("leave_one_out", out)

    def test_i9g05_out_of_window_bar_refused(self):
        fx, rep = scan_and_window()
        for v in fx["fixtures"].values():
            b = v.get("json")
            if isinstance(b, dict) and list(b.get("bars") or {}) == ["DOGE/USD"]:
                x = dict(b["bars"]["DOGE/USD"][3]); x["t"] = x["t"][:-3] + "30Z"; b["bars"]["DOGE/USD"].append(x)
        out = self.run_retro(fx, rep)
        self.assertEqual(out["result"], "RETRIEVAL_INVALID"); self.assertNotIn("largest", out)

    def test_i9g05_terminal_bar_and_sequence(self):
        fx, rep = scan_and_window(spike=True)
        out = self.run_retro(fx, rep)
        m = next(x for x in rep["scan"]["population"] if x["symbol"] == "DOGE/USD")
        self.assertEqual(PRE.parse_rfc3339_ns(out["terminal_bar_utc"]), int(m["metrics"]["last_bar_t_ns"]))
        self.assertEqual(len(out["return_sequence"]), 60)
        self.assertEqual(out["return_sequence"][-1]["bar_t_utc"], out["terminal_bar_utc"])
        # a retrieval whose window ends earlier than the scan's terminal bar is NOT reproduced
        for v in fx["fixtures"].values():
            b = v.get("json")
            if isinstance(b, dict) and list(b.get("bars") or {}) == ["DOGE/USD"]:
                b["bars"]["DOGE/USD"] = b["bars"]["DOGE/USD"][:-2]          # drop the last bar and the end bar
        out2 = self.run_retro(fx, rep)
        self.assertIn(out2["result"], ("NOT_REPRODUCED", "RETRIEVAL_INCOMPLETE")); self.assertNotIn("largest", out2)

    def test_i9g05_terminal_bar_mismatch_not_reproduced(self):
        # a complete, valid retrieval whose terminal bar is not the one the scan recorded is refused, even though
        # the bars themselves would reproduce rv30
        fx, rep = scan_and_window(spike=True)
        rep2 = json.loads(json.dumps(rep))
        m = next(x for x in rep2["scan"]["population"] if x["symbol"] == "DOGE/USD")
        m["metrics"]["last_bar_t_ns"] = str(int(m["metrics"]["last_bar_t_ns"]) - 60 * NS)
        out = self.run_retro(fx, rep2)
        self.assertEqual(out["result"], "NOT_REPRODUCED"); self.assertNotIn("largest", out)

    def test_symbol_without_metrics(self):
        fx, rep = scan_and_window()
        out = self.run_retro(fx, rep, symbol="NOPE/USD")
        self.assertEqual(out["result"], "NO_RECORDED_METRICS")

    def test_original_report_untouched(self):
        fx, rep = scan_and_window(spike=True)
        before = json.dumps(rep, sort_keys=True)
        self.run_retro(fx, rep)
        self.assertEqual(json.dumps(rep, sort_keys=True), before)

    def test_cli_is_keyless(self):
        saved = {k: os.environ.pop(k, None) for k in (PRE.ENV_KEY, PRE.ENV_SECRET)}
        try:
            ns = type("A", (), {"offline_fixture": None, "command": "volatility"})()
            t, now, source, _ = PRE.build_transport(ns)
            self.assertEqual(source, "LIVE_READ_ONLY_DATA_KEYLESS")
            self.assertFalse(getattr(t, "headers", None) or getattr(t, "_headers", None))
        finally:
            for k, v in saved.items():
                if v is not None:
                    os.environ[k] = v

    def test_cli_refuses_without_arguments(self):
        with tempfile.TemporaryDirectory() as d:
            fxp = os.path.join(os.path.dirname(__file__), "fixtures", "preflight_offline.json")
            with self.assertRaises(SystemExit), redirect_stdout(io.StringIO()):
                PRE.main(["volatility", "--offline-fixture", fxp, "--out", d])


if __name__ == "__main__":
    unittest.main()
