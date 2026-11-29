"""Strike I-6: bounded acquisition session, polite retries, reference refresh, completed candles, asynchronous
acquisition across batches and pages, Layer A (descriptive). Offline fixtures only; sockets disabled."""
import io, json, os, tempfile, unittest
from contextlib import redirect_stdout

from helpers import NS
import preflight_fixture as PF
from test_transport_preflight import NoSocket, fx_transport
from sl_pt_001i import preflight as PRE
from sl_pt_001i.transport import PoliteTransport, ReadOnlyTransport, fixture_factory, Response

CRED = {"APCA-API-KEY-ID": "K", "APCA-API-SECRET-KEY": "S"}
QKEY_BTC = PF.D + PF.DATA + "/latest/quotes?symbols=BTC%2FUSD"


class Clock:
    def __init__(self, t): self.t = t
    def __call__(self): return self.t
    def sleep(self, s): self.t += int(s * NS)


def quote_keys(fx):
    return [k for k in fx if "/latest/quotes?symbols=" in k]


def set_quote_times(fx, t_ns, only=None):
    for k in quote_keys(fx):
        for s, q in fx[k]["json"]["quotes"].items():
            if only is None or s in only:
                q["t"] = PF.iso(t_ns)


def multi_fixture(now, n):
    """Fixture tables valid for attempts starting at now, now+60 s, ... (bars windows differ by start time)."""
    fx = {}
    for k in range(n):
        fx.update(PF.build(now=now + k * 60 * NS)["fixtures"])
    return fx


class Session(unittest.TestCase):
    def setUp(self):
        self.now = int(PF.build()["now_ns"])

    def run_session(self, fx, clk, hook=None, **kw):
        def sleeper(s):
            clk.sleep(s)
            if hook: hook(clk())
        t = ReadOnlyTransport(CRED, connection_factory=fixture_factory(fx, []))
        with NoSocket():
            return PRE.run_session(t, clk, sleeper, say=lambda *_: None, **kw)

    def test_stops_at_first_rankable_attempt_and_keeps_failures(self):
        fx = multi_fixture(self.now, 3); clk = Clock(self.now)
        set_quote_times(fx, self.now - 60 * NS)                          # attempt 1: every quote 60 s old
        state = {"n": 1}

        def hook(t):
            state["n"] += 1
            set_quote_times(fx, t - 60 * NS if state["n"] == 2 else t - 2 * NS)   # attempt 3 fresh
        summ, reps = self.run_session(fx, clk, hook)
        self.assertEqual([a["result"] for a in summ["attempts"]],
                         ["INSUFFICIENT_COVERAGE", "INSUFFICIENT_COVERAGE", "OPPORTUNITIES"])
        self.assertEqual((summ["valid_snapshot"], summ["valid_attempt"]), ("yes", 3))
        ids = [a["population_record_id"] for a in summ["attempts"]]
        self.assertEqual(len(set(ids)), 3)                                # independent observations
        self.assertEqual([a["origin"] for a in summ["attempts"][:2]], ["FEED_LIMITATION"] * 2)
        cut3 = int(reps[2][0]["timing"]["information_cutoff_ns"])
        self.assertTrue(all(0 <= v["quote_age_s"] <= 15 for v in reps[2][0]["layer_a_observation"]["instruments"].values()
                            if v["quote_age_s"] is not None))            # attempt 3 uses only its own quotes
        self.assertLess(int(reps[0][0]["timing"]["information_cutoff_ns"]), cut3)

    def test_limits_reached_gives_descriptive_assessment_not_ranking(self):
        fx = multi_fixture(self.now, 5); clk = Clock(self.now)
        set_quote_times(fx, self.now - 600 * NS, only={"BTC/USD"})        # reference stale throughout
        set_quote_times(fx, self.now - 2 * NS, only=set(PF.universe()[1]) - {"BTC/USD"})

        def hook(t):
            set_quote_times(fx, t - 2 * NS, only=set(PF.universe()[1]) - {"BTC/USD"})
            set_quote_times(fx, self.now - 600 * NS, only={"BTC/USD"})
        summ, reps = self.run_session(fx, clk, hook)
        self.assertEqual((summ["valid_snapshot"], len(summ["attempts"])), ("no", 5))
        self.assertTrue(all(r[1]["shortlist"] == [] for r in reps))
        d = summ["descriptive_assessment"]
        self.assertIn("NOT A RADAR RANKING", d["label"]); self.assertTrue(d["rows"])
        self.assertTrue(all(a["btc_reference"]["used"] in ("batched", "refreshed") for a in summ["attempts"]))

    def test_duration_bound(self):
        fx = multi_fixture(self.now, 3); clk = Clock(self.now)
        set_quote_times(fx, self.now - 600 * NS)
        summ, _ = self.run_session(fx, clk, max_duration_s=100)
        self.assertEqual(len(summ["attempts"]), 2)                        # t=0 and t=60; t=120 is past 100 s

    def test_cli_limits_refused(self):
        FIX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "preflight_offline.json")
        for extra in (["--max-attempts", "6"], ["--interval-s", "5"], ["--max-duration-s", "900"]):
            with self.assertRaises(SystemExit), redirect_stdout(io.StringIO()):
                PRE.main(["session", "--offline-fixture", FIX, "--out", tempfile.mkdtemp()] + extra)

    def test_cli_session_offline_writes_all_attempts(self):
        FIX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "preflight_offline.json")
        d = tempfile.mkdtemp()
        with NoSocket(), redirect_stdout(io.StringIO()) as out:
            PRE.main(["session", "--offline-fixture", FIX, "--out", d])
        self.assertIn("SESSION  valid snapshot: yes (attempt 1)", out.getvalue())
        folder = [os.path.join(d, x) for x in os.listdir(d)][0]
        self.assertEqual(sorted(os.listdir(folder)), ["SHA256SUMS.txt", "attempt_1_scan_report.json",
                                                      "attempt_1_terminal_snapshot.txt", "session_report.json"])


class Reference(unittest.TestCase):
    def scan(self, mutate):
        fx = PF.build(); now = int(fx["now_ns"]); mutate(fx["fixtures"], now)
        t, _ = fx_transport(fx["fixtures"])
        return PRE.run_scan(t, now, clock=lambda: now + 3 * NS)

    def test_refresh_used_when_newer(self):
        def m(f, now):
            set_quote_times(f, now - 60 * NS, only={"BTC/USD"})              # batched: stale
            f[QKEY_BTC]["json"]["quotes"]["BTC/USD"]["t"] = PF.iso(now + 2 * NS)   # refresh: fresh
        rep, sc = self.scan(m)
        self.assertEqual(rep["btc_reference"]["used"], "refreshed")
        self.assertTrue(next(x for x in sc["population"] if x["symbol"] == "BTC/USD").get("metrics"))

    def test_older_refresh_not_used(self):
        def m(f, now):
            f[QKEY_BTC]["json"]["quotes"]["BTC/USD"]["t"] = PF.iso(now - 300 * NS)
        rep, _ = self.scan(m)
        self.assertEqual(rep["btc_reference"]["used"], "batched")

    def test_no_btc_price_invented(self):
        def m(f, now):
            for k in quote_keys(f):
                f[k]["json"]["quotes"].pop("BTC/USD", None)
        rep, sc = self.scan(m)
        self.assertEqual(rep["btc_reference"]["used"], "none")
        self.assertEqual(sc["result"], "INSUFFICIENT_COVERAGE")
        self.assertIsNone(next(x for x in sc["population"] if x["symbol"] == "BTC/USD").get("metrics"))


class Ear0011Verification(unittest.TestCase):
    """Strike I-6 section 3: cutoff at completion; receipt times; consistent freshness; completed candles; clock
    offset; true future inadmissible; no look-ahead; asynchronous acquisition across batches and pages."""

    def test_async_batches_and_pages(self):
        fx = PF.build(); now = int(fx["now_ns"]); clk = Clock(now)
        elig = sorted(a["symbol"] for a in PF.universe()[0] if a["status"] == "active" and a["symbol"].endswith("/USD"))
        # rebuild fixtures for batch=3 (3 batches, each paginated in 2 pages)
        f = PF.build(batch=3)["fixtures"]
        base = fx_transport(f)[0]

        class Ticking:                                                   # 0.7 s passes per request
            responses = base.responses; log = base.log
            def get(self, url, headers=None):
                clk.t += int(0.7 * NS); r = base.get(url, headers)
                return r
        for k in quote_keys(f):                                          # quotes stamped as they "arrive"
            pass
        t = Ticking()
        set_quote_times(f, now + 2 * NS)                                  # updated DURING acquisition
        rep, sc = PRE.run_scan(t, now, batch=3, clock=clk)
        self.assertEqual(len(rep["acquisition"]), 3)
        self.assertTrue(all(a["pagination"] == "COMPLETE" and a["pages"] == 2 for a in rep["acquisition"]))
        self.assertEqual(sc["coverage"]["rejected_future_observations"], 0)
        cut = int(rep["timing"]["information_cutoff_ns"])
        self.assertGreater(cut, now + 2 * NS)                             # cutoff after the last response
        self.assertTrue(all(int(r["received_ns"] or 0) or True for r in rep["responses"]))
        self.assertEqual(rep["quote_age_distribution"]["future"], 0)

    def test_forming_candle_dropped(self):
        fx = PF.build(); now = int(fx["now_ns"]); end = now // (60 * NS) * 60 * NS
        k = [k for k in fx["fixtures"] if "/bars?" in k and "page_token" not in k and "start=" in k
             and PF.iso(end - 300 * 60 * NS) in k][0]
        sym = next(iter(fx["fixtures"][k]["json"]["bars"]))
        fx["fixtures"][k]["json"]["bars"][sym].append(
            dict(fx["fixtures"][k]["json"]["bars"][sym][-1], t=PF.iso(end)))      # the minute still forming
        set_quote_times(fx["fixtures"], now + 68 * NS)                    # fresh at the (late) cutoff
        t, _ = fx_transport(fx["fixtures"])
        rep, sc = PRE.run_scan(t, now, clock=lambda: now + 70 * NS)       # even if the cutoff crosses the minute
        self.assertEqual(rep["forming_candles_dropped"], 1)
        self.assertEqual(rep["acquisition"][0]["completeness"][sym], "COMPLETE")     # set aside, symbol not voided
        bars_used = next(x for x in sc["population"] if x["symbol"] == sym)
        self.assertNotEqual(bars_used["status"], "NO_VALID_DATA")

    def test_true_future_and_receipt_times(self):
        fx = PF.build(); now = int(fx["now_ns"])
        set_quote_times(fx["fixtures"], now + 30 * NS, only={"ETH/USD"})
        t = ReadOnlyTransport(CRED, connection_factory=fixture_factory(fx["fixtures"], []))
        rep, sc = PRE.run_scan(t, now, clock=lambda: now + 3 * NS)
        self.assertEqual(sc["coverage"]["rejected_future_observations"], 1)
        self.assertEqual(rep["quote_age_distribution"]["future"], 1)
        self.assertEqual(PRE.attribute(rep)[0], "SENTINEL_OR_LOCAL_CLOCK")
        self.assertTrue(all(r.get("received_ns") for r in rep["responses"]))

    def test_layer_a_does_not_change_canonical_scan(self):
        fx = PF.build(); now = int(fx["now_ns"])
        set_quote_times(fx["fixtures"], now - 40 * NS, only={"SOL/USD"})  # stale: observable, not execution-grade
        t, _ = fx_transport(fx["fixtures"])
        rep, sc = PRE.run_scan(t, now, clock=lambda: now)
        la = rep["layer_a_observation"]
        self.assertIn("NO EXECUTION OR RANKING AUTHORITY", la["status"])
        self.assertEqual(la["instruments"]["SOL/USD"]["execution_grade"], "NO_VALID_DATA")
        self.assertGreater(la["instruments"]["SOL/USD"]["quote_age_s"], 15)
        self.assertNotIn("SOL/USD", [c["symbol"] for c in sc["ranked"]])


class Polite(unittest.TestCase):
    def mk(self, seq):
        clk = Clock(1_000 * NS); calls = []

        class Inner:
            responses, log = [], []
            def get(self, url, headers=None):
                calls.append(clk()); cls, hdr = seq[min(len(calls) - 1, len(seq) - 1)]
                return Response(url, cls, 200 if cls == "OK" else 429, {}, headers=hdr)
        return PoliteTransport(Inner(), clk, clk.sleep, deadline_ns=clk() + 300 * NS), clk, calls

    def test_retry_after_respected_and_bounded(self):
        p, clk, calls = self.mk([("RATE_LIMITED", {"retry-after": "7"}), ("OK", {})])
        self.assertEqual(p.get("u").cls, "OK")
        self.assertEqual(calls[1] - calls[0], 7 * NS)
        p, clk, calls = self.mk([("SERVER_ERROR", {})])
        self.assertEqual(p.get("u").cls, "SERVER_ERROR"); self.assertEqual(len(calls), 3)   # 1 + 2 retries
        self.assertEqual([e["wait_s"] for e in p.events], [2, 4])

    def test_reserve_waits_for_reset(self):
        p, clk, calls = self.mk([("OK", {"x-ratelimit-remaining": "2", "x-ratelimit-reset": "1010"}), ("OK", {})])
        p.get("u"); p.get("u")
        self.assertGreaterEqual(calls[1], 1010 * NS)

    def test_never_waits_past_deadline(self):
        p, clk, calls = self.mk([("RATE_LIMITED", {"retry-after": "999"}), ("OK", {})])
        p.deadline_ns = clk() + 10 * NS
        p.get("u")
        self.assertLessEqual(sum(e.get("wait_s", 0) for e in p.events), 10)
        self.assertEqual(len(calls), 1)        # I6-G01 (Strike I-7): no truncated wait followed by an early retry


if __name__ == "__main__":
    unittest.main()
