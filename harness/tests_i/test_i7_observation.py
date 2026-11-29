"""Strike I-7: zero-outcome correction (Alpaca's inclusive `end`), I6-G01 / I6-G02 closure, and the bounded
ten-minute observation grid. Offline fixtures only; sockets disabled."""
import io, json, os, tempfile, unittest
from contextlib import redirect_stdout

from helpers import NS
import preflight_fixture as PF
from test_transport_preflight import NoSocket, fx_transport
from test_i6_session import CRED, Clock, multi_fixture, quote_keys
from sl_pt_001i import preflight as PRE, observe as OB
from sl_pt_001i.transport import PoliteTransport, ReadOnlyTransport, fixture_factory, Response


class DualClock:
    """Wall and monotonic clocks: a suspend advances wall only; an adjustment moves wall only."""
    def __init__(self, t):
        self.t, self.m = t, t
    def __call__(self):
        return self.t
    def mono(self):
        return self.m
    def sleep(self, s):
        self.t += int(s * NS); self.m += int(s * NS)
    def suspend(self, s):
        self.t += int(s * NS)
    def adjust_wall(self, s):
        self.t += int(s * NS)


def alpaca_inclusive_end(fixtures):
    """Real Alpaca returns `end` INCLUSIVELY: every bars body also carries the bar stamped exactly at `end`."""
    f = json.loads(json.dumps(fixtures))
    for k, v in f.items():
        b = v.get("json")
        if isinstance(b, dict) and "bars" in b and "end=" in k:
            end = k.split("end=")[1].split("&")[0]
            for bs in b["bars"].values():
                if bs:
                    x = dict(bs[-1]); x["t"] = end; bs.append(x)
    return f


def scan_then_outcomes(fixtures, fx):
    t, _ = fx_transport(fixtures)
    with NoSocket():
        rep, _ = PRE.run_scan(t, int(fx["now_ns"]))
        t2, _ = fx_transport(fixtures)
        return rep, PRE.run_outcomes(t2, int(fx["outcomes_now_ns"]), rep)


class ZeroOutcomeCorrection(unittest.TestCase):
    """First genuine scan follow-up returned 5: 0, 15: 0, 30: 0. Cause: the outcome fetch kept Alpaca's bar at t == end
    (inclusive end), completeness classed it out-of-interval, so EVERY symbol was INVALID and no bars were replayed."""

    def setUp(self):
        self.fx = PF.build()

    def test_inclusive_end_bar_no_longer_voids_outcomes(self):
        rep, out = scan_then_outcomes(alpaca_inclusive_end(self.fx["fixtures"]), self.fx)
        rec = out["outcome_record"]
        with_ref = [m for m in rec["members"] if m["reference_close"] is not None]
        self.assertTrue(with_ref)
        for h in ("5", "15", "30"):
            self.assertEqual(sum(1 for m in with_ref if m["outcomes"][h]["status"] == "OBSERVED"), len(with_ref), h)
        self.assertTrue(all(a["boundary_bars_set_aside"] > 0 for a in out["acquisition"]))
        self.assertTrue(all(st == "COMPLETE" for a in out["acquisition"] for st in a["completeness"].values()))

    def test_rejected_members_keep_outcomes_and_dispositions(self):
        rep, out = scan_then_outcomes(alpaca_inclusive_end(self.fx["fixtures"]), self.fx)
        excl = [m for m in out["outcome_record"]["members"] if m["status"] == "EXCLUDED" and m["reference_close"]]
        self.assertTrue(excl)
        self.assertTrue(all(m["outcomes"]["30"]["status"] == "OBSERVED" for m in excl))
        self.assertEqual(out["parent_record_id"], rep["population_record"]["record_id"])   # original untouched

    def test_off_grid_bar_inside_interval_is_still_invalid(self):
        """No weakening: only the boundary bar is set aside; an off-grid bar inside the window still voids."""
        f = alpaca_inclusive_end(self.fx["fixtures"])
        o_start = "start=" + PF.iso(int(self.fx["now_ns"]) // (60 * NS) * 60 * NS)      # the outcome fetch only
        for k, v in f.items():
            b = v.get("json")
            if isinstance(b, dict) and o_start in k and "SOL/USD" in (b.get("bars") or {}):
                x = dict(b["bars"]["SOL/USD"][3]); x["t"] = x["t"][:-3] + "30Z"; b["bars"]["SOL/USD"].append(x)
        rep, out = scan_then_outcomes(f, self.fx)
        st = {s: v for a in out["acquisition"] for s, v in a["completeness"].items()}
        self.assertEqual(st["SOL/USD"], "INVALID")
        sol = next(m for m in out["outcome_record"]["members"] if m["symbol"] == "SOL/USD")
        self.assertTrue(all(sol["outcomes"][h]["status"] != "OBSERVED" for h in ("5", "15", "30")))

    def test_scan_sets_aside_boundary_bar_as_before(self):
        rep, _ = scan_then_outcomes(alpaca_inclusive_end(self.fx["fixtures"]), self.fx)
        self.assertGreater(rep["forming_candles_dropped"], 0)
        self.assertEqual(rep["scan"]["result"], "OPPORTUNITIES")


    def test_g01_bar_after_end_is_not_swallowed(self):
        """Only the bar stamped exactly at `end` is set aside; a bar beyond `end` still voids the symbol."""
        f = alpaca_inclusive_end(self.fx["fixtures"])
        o_start = "start=" + PF.iso(int(self.fx["now_ns"]) // (60 * NS) * 60 * NS)
        for k, v in f.items():
            b = v.get("json")
            if isinstance(b, dict) and o_start in k and "SOL/USD" in (b.get("bars") or {}):
                end = k.split("end=")[1].split("&")[0]
                x = dict(b["bars"]["SOL/USD"][-1]); x["t"] = PF.iso(PRE.parse_rfc3339_ns(end) + 60 * NS)
                b["bars"]["SOL/USD"].append(x)
        rep, out = scan_then_outcomes(f, self.fx)
        st = {s: v for a in out["acquisition"] for s, v in a["completeness"].items()}
        self.assertEqual(st["SOL/USD"], "INVALID")
        self.assertTrue(all(v == "COMPLETE" for s, v in st.items() if s != "SOL/USD"))

    def test_g01_check_mode_btc_completeness_with_inclusive_end(self):
        f = alpaca_inclusive_end(self.fx["fixtures"])
        t, _ = fx_transport(f)
        with NoSocket():
            rep = PRE.run_check(t, int(self.fx["now_ns"]), self.fx["probe_coid"])
        c = next(c for c in rep["checks"] if c["check"].startswith("keyless BTC/USD 1-min bars"))
        self.assertEqual(c["result"], "PASS"); self.assertEqual(c["detail"]["coverage"]["status"], "COMPLETE")

    def test_failed_snapshot_has_no_outcomes_and_no_crash(self):
        out = PRE.run_outcomes(None, int(self.fx["outcomes_now_ns"]), {"kind": "READ_ONLY_SCAN", "result": "ACQUISITION_FAILED"})
        self.assertEqual(out["result"], "NO_POPULATION_RECORD")


class ReferencePrecision(unittest.TestCase):
    """I7-G07: the authoritative reference close is the unrounded computational close."""

    def setUp(self):
        from sl_pt_001i import opportunity as OP
        self.OP = OP

    def scan_with_price(self, scale):
        fx = PF.build()
        for k, v in fx["fixtures"].items():
            b = v.get("json")
            if isinstance(b, dict) and "bars" in b:
                for bar in (b["bars"].get("DOGE/USD") or []):
                    for f_ in ("o", "h", "l", "c", "vw"):
                        bar[f_] = bar[f_] * scale
            if isinstance(b, dict) and "quotes" in b and "DOGE/USD" in b["quotes"]:
                q = b["quotes"]["DOGE/USD"]
                q["bp"] *= scale; q["ap"] *= scale; q["bs"] /= scale; q["as"] /= scale
        t, _ = fx_transport(fx["fixtures"])
        with NoSocket():
            rep, sc = PRE.run_scan(t, int(fx["now_ns"]))
        return rep, sc

    def test_sub_cent_reference_is_exact(self):
        for scale in (1.6e-5, 1e-7):                                  # DOGE 0.2 -> about 3.2e-06 and 2e-08
            rep, sc = self.scan_with_price(scale)
            raw = next(m for m in sc["population"] if m["symbol"] == "DOGE/USD")["reference_close"]
            pop = next(m for m in rep["population_record"]["members"] if m["symbol"] == "DOGE/USD")
            self.assertEqual(pop["reference_close"], raw)
            self.assertGreater(len(("%.10g" % raw).replace("0.", "").lstrip("0")), 3)
            self.assertEqual(rep["population_record"]["reference_source"], "RAW_CLOSE")

    def test_reference_never_taken_from_display_metrics(self):
        rep, sc = self.scan_with_price(1.6e-5)
        m = next(m for m in sc["population"] if m["symbol"] == "DOGE/USD")
        self.assertNotEqual(m["metrics"]["close"], m["reference_close"])          # display value is rounded
        pop = next(x for x in rep["population_record"]["members"] if x["symbol"] == "DOGE/USD")
        self.assertEqual(pop["reference_close"], m["reference_close"])

    def test_legacy_record_small_price_is_not_scored(self):
        from sl_pt_001i.opportunity import ReplayFeed
        legacy = {"record_id": "x", "members": [
            {"symbol": "PEPE/USD", "reference_close": 3e-06, "roundtrip_cost_bps": 80, "outcomes": {}},
            {"symbol": "BTC/USD", "reference_close": 59211.5, "roundtrip_cost_bps": 53, "outcomes": {}}]}
        T = 1_796_000_000 * NS
        bars = {s: [(T + i * 60 * NS, p, p, p, p, 1.0) for i in range(40)] for s, p in (("PEPE/USD", 3.365e-06), ("BTC/USD", 59300.0))}
        feed = ReplayFeed(bars); feed.advance(T + 40 * 60 * NS)
        out = self.OP.observe_outcomes(legacy, feed, T)
        pepe, btc = out["members"]
        self.assertTrue(all(v["status"] == "REFERENCE_PRECISION_INSUFFICIENT" for v in pepe["outcomes"].values()))
        self.assertTrue(all(v["status"] == "OBSERVED" for v in btc["outcomes"].values()))
        self.assertNotIn("reference_source", legacy)                                 # historical input untouched


class PoliteClosure(unittest.TestCase):
    def mk(self, seq, deadline_s=300, timeout=15):
        clk = Clock(1_000 * NS); calls = []

        class Inner:
            responses, log = [], []

            def __init__(self):
                self.timeout = timeout
                self.timeouts = []

            def get(self, url, headers=None):
                calls.append(clk()); self.timeouts.append(self.timeout)
                cls, hdr = seq[min(len(calls) - 1, len(seq) - 1)]
                return Response(url, cls, 200 if cls == "OK" else 429, {}, headers=hdr)
        inner = Inner(); inner.responses = []
        return PoliteTransport(inner, clk, clk.sleep, deadline_ns=clk() + deadline_s * NS), clk, calls, inner

    def test_g01_retry_after_beyond_max_wait_is_not_truncated(self):
        p, clk, calls, _ = self.mk([("RATE_LIMITED", {"retry-after": "45"}), ("OK", {})])
        r = p.get("u")
        self.assertEqual(r.cls, "RATE_LIMITED"); self.assertEqual(len(calls), 1)
        self.assertEqual(clk(), 1_000 * NS)                                  # no partial wait either
        self.assertEqual(p.events[-1]["action"], "NOT_RETRIED"); self.assertEqual(p.events[-1]["required_wait_s"], 45)

    def test_g01_retry_after_beyond_deadline_is_not_truncated(self):
        p, clk, calls, _ = self.mk([("RATE_LIMITED", {"retry-after": "20"}), ("OK", {})], deadline_s=15)
        p.get("u")
        self.assertEqual(len(calls), 1); self.assertEqual(clk(), 1_000 * NS)

    def test_g01_retry_after_within_allowance_is_honoured_in_full(self):
        p, clk, calls, _ = self.mk([("RATE_LIMITED", {"retry-after": "12"}), ("OK", {})])
        self.assertEqual(p.get("u").cls, "OK"); self.assertEqual(calls[1] - calls[0], 12 * NS)

    def test_g01_reserve_reset_beyond_allowance_holds_the_request(self):
        p, clk, calls, inner = self.mk([("OK", {"x-ratelimit-remaining": "1", "x-ratelimit-reset": "1100"}), ("OK", {})])
        p.get("u"); r = p.get("u")
        self.assertEqual(r.cls, PoliteTransport.NOT_SENT_WAIT); self.assertEqual(len(calls), 1)
        self.assertEqual(inner.responses[-1]["class"], PoliteTransport.NOT_SENT_WAIT)

    def test_g02_no_request_after_deadline(self):
        p, clk, calls, inner = self.mk([("OK", {})], deadline_s=10)
        clk.sleep(10)
        r = p.get("u")
        self.assertEqual(r.cls, PoliteTransport.NOT_SENT_DEADLINE); self.assertEqual(calls, [])
        self.assertEqual(inner.responses[-1]["class"], PoliteTransport.NOT_SENT_DEADLINE)

    def test_g02_socket_timeout_never_outlives_deadline(self):
        p, clk, calls, inner = self.mk([("OK", {})], deadline_s=6, timeout=15)
        p.get("u")
        self.assertLessEqual(inner.timeouts[0], 6); self.assertEqual(inner.timeout, 15)    # restored afterwards

    def test_g02_backoff_never_crosses_deadline(self):
        p, clk, calls, _ = self.mk([("SERVER_ERROR", {})], deadline_s=5)
        p.get("u")
        self.assertLess(clk(), 1_000 * NS + 5 * NS)
        self.assertTrue(all(c < 1_000 * NS + 5 * NS for c in calls))

    def test_g02_cooldown_retained_across_calls(self):
        p, clk, calls, inner = self.mk([("RATE_LIMITED", {"retry-after": "120"}), ("OK", {})])
        p.get("u")                                                         # not retried: 120 s > max_wait
        p.deadline_ns = clk() + 300 * NS
        r = p.get("u")                                                     # a later call must not send early either
        self.assertEqual(r.cls, PoliteTransport.NOT_SENT_WAIT); self.assertEqual(len(calls), 1)
        clk.sleep(121); p.deadline_ns = clk() + 60 * NS
        self.assertEqual(p.get("u").cls, "OK"); self.assertGreaterEqual(calls[1] - calls[0], 120 * NS)

    def test_attribution_names_the_held_request(self):
        rep = {"scan": {"result": "INSUFFICIENT_COVERAGE"}, "response_classes": {"OK": 3, "NOT_SENT_DEADLINE": 2}}
        self.assertEqual(PRE.attribute(rep)[0], "ACQUISITION_BOUND_REACHED")


class Grid(unittest.TestCase):
    """The fixed 60-second grid over a scripted synthetic market (one fixture per grid point)."""

    def setUp(self):
        self.now = int(PF.build()["now_ns"])
        self.fx = multi_fixture(self.now, 11)

    def quotes(self, fn):
        for k in quote_keys(self.fx):
            for s, q in self.fx[k]["json"]["quotes"].items():
                fn(s, q)

    def refresh(self, t):
        """Fresh quotes at wall time t (helper for the clock tests)."""
        def put(s, q):
            q["t"] = PF.iso(t - 2 * NS)
        self.quotes(put)

    def run_grid(self, script=None, **kw):
        clk = Clock(self.now); slot = {"k": 0}
        base = {}
        self.quotes(lambda s, q: base.setdefault(s, dict(q)))

        def market(t):
            k = (t - self.now) // (60 * NS)
            def put(s, q):
                q.update(base[s]); q["t"] = PF.iso(t - 2 * NS)
                if script:
                    script(k, s, q, t)
            self.quotes(put)

        def sleeper(s):
            clk.sleep(s)
            if kw.get("oversleep") and slot["k"] in kw["oversleep"]:
                clk.sleep(kw["oversleep"][slot["k"]])
            slot["k"] += 1
            market(clk())
        market(clk())
        t = ReadOnlyTransport(CRED, connection_factory=fixture_factory(self.fx, []))
        kept = []
        with NoSocket():
            summ, snaps = OB.run_observation(t, clk, sleeper, say=lambda *_: None,
                                             on_snapshot=lambda *a: kept.append(a), **{k: v for k, v in kw.items() if k != "oversleep"})
        return summ, snaps, kept, t

    def test_eleven_independent_snapshots_with_own_cutoffs(self):
        summ, snaps, kept, t = self.run_grid()
        self.assertEqual(summ["scheduled_observations"], 11); self.assertEqual(summ["completed_observations"], 11)
        cut = [s["information_cutoff_ns"] for s in snaps]
        self.assertEqual(len(set(cut)), 11)
        self.assertEqual(len({s["population_record_id"] for s in snaps}), 11)
        sched = [int(s["scheduled_ns"]) for s in snaps]
        self.assertEqual([b - a for a, b in zip(sched, sched[1:])], [60 * NS] * 10)
        self.assertEqual(sched[-1] - sched[0], 600 * NS)
        self.assertEqual(len(kept), 11)                                     # evidence written after every slot
        self.assertEqual(summ["order_authority"], "NONE")

    def test_transitions_and_persistence(self):
        def script(k, s, q, t):
            mid = (q["bp"] + q["ap"]) / 2
            if s == "SOL/USD" and k == 1:                                   # spread 80 bp: economically excluded
                q["bp"], q["ap"] = mid * (1 - 0.004), mid * (1 + 0.004)
            if s == "ETH/USD" and k == 2:                                   # stale quote: invalid data
                q["t"] = PF.iso(t - 60 * NS)
        summ, snaps, _, _ = self.run_grid(script)
        kinds = lambda k: [(x["symbol"], x["kind"]) for x in snaps[k]["transitions"]]
        self.assertIn(("SOL/USD", "QUALIFICATION_LOST"), kinds(1))
        self.assertIn(("SOL/USD", "ECONOMIC_ELIGIBLE_TO_EXCLUDED"), kinds(1))
        self.assertIn(("SOL/USD", "QUALIFIED"), kinds(2))
        self.assertIn(("ETH/USD", "DATA_VALID_TO_INVALID"), kinds(2))
        self.assertIn(("ETH/USD", "DATA_INVALID_TO_VALID"), kinds(3))
        self.assertIsNone(snaps[0]["transitions"])
        runs = {(r["symbol"], r["first_slot"]): r for r in summ["observed_persistence"]}
        av = runs[("AVAX/USD", 0)]
        self.assertEqual(av["consecutive_qualifying_observations"], 11); self.assertTrue(av["censored_start"] and av["censored_end"])
        self.assertEqual(av["continuous_persistence"], "UNVERIFIED")                     # I7-G05
        self.assertAlmostEqual(av["cutoff_span_s"], (int(snaps[10]["information_cutoff_ns"]) - int(snaps[0]["information_cutoff_ns"])) / NS, 3)
        self.assertNotIn("persisted_at_least_s", av); self.assertNotIn("persisted_less_than_s", av)
        sol0 = runs[("SOL/USD", 0)]
        self.assertEqual(sol0["consecutive_qualifying_observations"], 1); self.assertTrue(sol0["censored_start"]); self.assertFalse(sol0["censored_end"])
        self.assertEqual(summ["unique_qualifying_instruments"], ["AVAX/USD", "SOL/USD"])
        self.assertIn("NOT independent", summ["independence_note"])
        self.assertTrue(snaps[0]["economics"]["rows"] if "rows" in snaps[0]["economics"] else snaps[0]["economics"])

    def test_missed_slot_is_recorded_and_not_caught_up(self):
        summ, snaps, _, t = self.run_grid(oversleep={2: 30})               # wake 30 s late for slot 3
        self.assertEqual(snaps[3]["status"], "MISSED")
        self.assertEqual(summ["missed_observations"][0]["slot"], 3)
        per = [s["slot"] for s in snaps if s["status"] == "COMPLETED"]
        self.assertEqual(len(per), 10)
        self.assertIsNone(snaps[4]["transitions"])                          # no change attributed across the gap
        started = [int(s["started_ns"]) for s in snaps if s["status"] == "COMPLETED"]
        self.assertTrue(all(b - a >= 55 * NS for a, b in zip(started, started[1:])))   # no rapid catch-up
        windows = {r["url"].split("start=")[1].split("&")[0] for r in t.responses if "/bars?" in r["url"]}
        self.assertEqual(len(windows), 10)                                  # one bar window per completed slot

    def test_invalid_snapshot_does_not_end_the_session(self):
        def script(k, s, q, t):
            if k == 4:
                q["t"] = PF.iso(t - 120 * NS)                               # every quote stale
        summ, snaps, _, _ = self.run_grid(script)
        self.assertEqual(snaps[4]["result"], "INSUFFICIENT_COVERAGE"); self.assertFalse(snaps[4]["rankable"])
        self.assertEqual(summ["completed_observations"], 11); self.assertEqual(summ["valid_snapshots"], 10)
        self.assertIsNone(summ["qualifying_per_observation"][4])
        self.assertFalse(snaps[4]["rank_comparable"]); self.assertFalse(snaps[5]["rank_comparable"])
        self.assertTrue(snaps[6]["rank_comparable"])
        self.assertIn("not comparable", OB.render(snaps[4], snaps[4]["transitions"], 11, 600, "OFFLINE"))
        self.assertTrue(all(not t_["kind"].startswith("QUALIF") for t_ in snaps[4]["transitions"]))
        av = [r for r in summ["observed_persistence"] if r["symbol"] == "AVAX/USD"]
        self.assertEqual([(r["first_slot"], r["last_slot"]) for r in av], [(0, 3), (5, 10)])
        self.assertTrue(av[0]["censored_end"] and av[1]["censored_start"])

    def test_snapshot_error_is_contained(self):
        calls = {"n": 0}
        real = PRE.run_scan

        def flaky(*a, **k):
            calls["n"] += 1
            if calls["n"] == 2:
                raise RuntimeError("synthetic failure")
            return real(*a, **k)
        OB.run_scan = flaky
        try:
            summ, snaps, _, _ = self.run_grid()
        finally:
            OB.run_scan = real
        self.assertEqual(snaps[1]["result"], "SNAPSHOT_ERROR"); self.assertEqual(summ["completed_observations"], 11)

    def test_requests_stop_at_slot_deadline(self):
        clk = Clock(self.now)

        class Slow(ReadOnlyTransport):
            def get(s, url, headers=None):
                clk.sleep(20)                                              # each request takes 20 s
                return super().get(url, headers)
        t = Slow(CRED, connection_factory=fixture_factory(self.fx, []))
        with NoSocket():
            summ, snaps = OB.run_observation(t, clk, clk.sleep, duration_s=60, say=lambda *_: None)
        # each request runs 20 s whatever its socket timeout says: the cutoff lands past the admissible window,
        # so the snapshot is REJECTED, not used (I7-G03), and the next slot still starts on its own schedule
        self.assertEqual([s_["status"] for s_ in snaps], ["REJECTED_OVERDUE", "REJECTED_OVERDUE"])
        self.assertEqual(len(summ["rejected_overdue_observations"]), 2); self.assertEqual(summ["valid_snapshots"], 0)
        self.assertEqual(summ["observed_persistence"], [])
        self.assertLessEqual(int(snaps[1]["started_ns"]) - (self.now + 60 * NS), 15 * NS)

    def test_g02_retry_after_120s_spans_slots_without_premature_request(self):
        assets = PF.P + "/v2/assets?asset_class=crypto"
        ok = self.fx[assets]
        seen_at = []

        def script(k, s, q, t):
            self.fx[assets] = ({"status": 429, "json": {"message": "rate limited"}, "headers": {"Retry-After": "120"}}
                               if k == 1 else ok)
        clk = Clock(self.now)

        class Watch(ReadOnlyTransport):
            def get(s_, url, headers=None):
                seen_at.append(clk())
                return super().get(url, headers)
        base = {}
        self.quotes(lambda s_, q: base.setdefault(s_, dict(q)))

        def market(t):
            k = (t - self.now) // (60 * NS)
            def put(s_, q):
                q.update(base[s_]); q["t"] = PF.iso(t - 2 * NS); script(k, s_, q, t)
            self.quotes(put)

        def sleeper(x):
            clk.sleep(x); market(clk())
        market(clk())
        t = Watch(CRED, connection_factory=fixture_factory(self.fx, []))
        with NoSocket():
            summ, snaps = OB.run_observation(t, clk, sleeper, say=lambda *_: None)
        self.fx[assets] = ok
        hit = int(snaps[1]["started_ns"])
        self.assertEqual(snaps[1]["result"], "ACQUISITION_FAILED")
        self.assertFalse([x for x in seen_at if hit < x < hit + 120 * NS])        # nothing sent inside the cooldown
        self.assertEqual(snaps[2]["contributing_failures"]["held_requests"],
                         {PoliteTransport.NOT_SENT_WAIT: 1})
        self.assertTrue(snaps[3]["rankable"])                                     # resumes once the cooldown ends

    def test_g03_held_request_recorded_and_not_used(self):
        clk = Clock(self.now)

        class Slow(ReadOnlyTransport):
            def get(s, url, headers=None):
                clk.sleep(14)
                return super().get(url, headers)
        t = Slow(CRED, connection_factory=fixture_factory(self.fx, []))
        with NoSocket():
            summ, snaps = OB.run_observation(t, clk, clk.sleep, duration_s=60, say=lambda *_: None)
        self.assertTrue([r for r in t.responses if r["class"] == "NOT_SENT_DEADLINE"])
        self.assertEqual(snaps[0]["contributing_failures"]["held_requests"].get("NOT_SENT_DEADLINE", 0) > 0, True)
        self.assertIn(snaps[0]["status"], ("COMPLETED", "REJECTED_OVERDUE"))
        self.assertFalse(snaps[0]["rankable"])

    def test_g04_laptop_sleep_misses_slots_without_burst(self):
        clk = DualClock(self.now); slot = {"k": 0}

        def sleeper(s):
            clk.sleep(s)
            slot["k"] += 1
            if slot["k"] == 2:
                clk.suspend(200)                                         # wall jumps, monotonic does not
            self.refresh(clk())
        self.refresh(clk())
        t = ReadOnlyTransport(CRED, connection_factory=fixture_factory(self.fx, []))
        with NoSocket():
            summ, snaps = OB.run_observation(t, clk, sleeper, mono=clk.mono, say=lambda *_: None)
        st = [s_["status"] for s_ in snaps]
        self.assertIn("MISSED", st)
        self.assertTrue(summ["clock_discontinuities"])
        started = [int(s_["started_ns"]) for s_ in snaps if s_["status"] == "COMPLETED"]
        self.assertTrue(all(b - a >= 45 * NS for a, b in zip(started, started[1:])))     # no catch-up burst
        windows = {r["url"].split("start=")[1].split("&")[0] for r in t.responses if "/bars?" in r["url"]}
        self.assertEqual(len(windows), len(started))

    def test_g04_backward_clock_adjustment_cannot_extend_the_session(self):
        clk = DualClock(self.now); n = {"k": 0}

        def sleeper(s):
            clk.sleep(s); n["k"] += 1
            if n["k"] == 3:
                clk.adjust_wall(-3600)                                   # wall set back an hour
            self.refresh(clk())
        self.refresh(clk())
        t = ReadOnlyTransport(CRED, connection_factory=fixture_factory(self.fx, []))
        with NoSocket():
            summ, snaps = OB.run_observation(t, clk, sleeper, mono=clk.mono, say=lambda *_: None)
        self.assertIn("ABSOLUTE_LIMIT_REACHED", summ["stopped"] or "")
        self.assertLessEqual(clk.mono() - self.now, (600 + 45 + 60 + 60) * NS)
        self.assertLess(len(snaps), 11)

    def test_g04_deadline_anchored_to_scheduled_slot(self):
        summ, snaps, _, _ = self.run_grid(oversleep={1: 10})                 # slot 2 starts 10 s late
        sn = snaps[2]
        self.assertEqual(sn["status"], "COMPLETED"); self.assertGreaterEqual(sn["delay_s"], 10)
        self.assertEqual(int(sn["admissible_until_ns"]), int(sn["scheduled_ns"]) + 45 * NS)

    def test_g06_termination_separate_from_contributing(self):
        def script(k, s, q, t):
            if k == 4:
                q["t"] = PF.iso(t - 120 * NS)
        summ, snaps, _, _ = self.run_grid(script)
        sn = snaps[4]
        self.assertEqual(sn["termination_reason"], "FEED_LIMITATION")
        self.assertEqual(sn["contributing_failures"]["quotes_over_age_limit"], 8)
        self.assertIn("contributing_failures", summ["acquisition"]["slots"][4])

    def test_thresholds_unchanged(self):
        from sl_pt_001i import radar as RD
        summ, *_ = self.run_grid()
        self.assertEqual(summ["limits"]["thresholds"], RD.LIMITS)
        self.assertEqual(RD.LIMITS["max_spread_bps"], 50.0); self.assertEqual(RD.LIMITS["max_cost_burden"], 1.0)
        self.assertEqual(RD.LIMITS["min_top_liquidity_usd"], 2000.0); self.assertEqual(RD.LIMITS["max_quote_age_s"], 15)

    def test_display_marks_unavailable_information(self):
        summ, snaps, _, _ = self.run_grid()
        txt = OB.render(snaps[0], None, 11, 600, "OFFLINE")
        self.assertIn("Observation: 1 / 11", txt); self.assertIn("Order authority: NONE", txt)
        self.assertIn("- (no completed preceding slot)", txt)
        miss = OB.render({"slot": 3, "status": "MISSED", "scheduled_ns": str(self.now), "elapsed_s": 180,
                          "why": "x"}, None, 11, 600, "OFFLINE")
        self.assertIn("MISSED", miss); self.assertIn("no catch-up", miss)


class Cli(unittest.TestCase):
    def test_observe_refuses_outside_bounds(self):
        with tempfile.TemporaryDirectory() as d:
            fxp = os.path.join(os.path.dirname(__file__), "fixtures", "preflight_offline.json")
            for extra in (["--duration-s", "900"], ["--interval-s", "30"]):
                with self.assertRaises(SystemExit):
                    PRE.main(["observe", "--offline-fixture", fxp, "--out", d] + extra)

    def test_g08_interruption_keeps_completed_slots_and_a_consistent_manifest(self):
        import hashlib
        real = OB.run_scan; n = {"k": 0}

        def flaky(*a, **k):
            n["k"] += 1
            if n["k"] == 2:
                raise KeyboardInterrupt
            return real(*a, **k)
        with tempfile.TemporaryDirectory() as d:
            fxp = os.path.join(os.path.dirname(__file__), "fixtures", "preflight_offline.json")
            OB.run_scan = flaky
            try:
                with NoSocket(), redirect_stdout(io.StringIO()):
                    PRE.main(["observe", "--offline-fixture", fxp, "--out", d])
            finally:
                OB.run_scan = real
            (sub,) = os.listdir(d); root = os.path.join(d, sub)
            names = set(os.listdir(root))
            self.assertIn("observation_01_scan_report.json", names)
            self.assertFalse([x for x in names if x.endswith(".partial")])
            with open(os.path.join(root, "observation_session_report.json"), encoding="utf-8") as f:
                summ = json.load(f)
            self.assertIn("interrupted", summ["interrupted"]); self.assertEqual(summ["completed_observations"], 1)
            with open(os.path.join(root, "SHA256SUMS.txt"), encoding="utf-8") as f:
                for ln in f.read().splitlines():
                    h, nm = ln.split("  ")
                    with open(os.path.join(root, nm), "rb") as g:
                        self.assertEqual(hashlib.sha256(g.read()).hexdigest(), h)

    def _interrupt_on(self, predicate):
        import hashlib
        real = PRE._atomic_write; n = {"k": 0}

        def flaky(path, data):
            n["k"] += 1
            if predicate(os.path.basename(path), n["k"]):            # interrupt the REAL writer after the temp
                orig = os.replace                                    # file exists, before it is committed

                def boom(a, b):
                    raise KeyboardInterrupt
                os.replace = boom
                try:
                    return real(path, data)
                finally:
                    os.replace = orig
            return real(path, data)
        d = tempfile.mkdtemp()
        fxp = os.path.join(os.path.dirname(__file__), "fixtures", "preflight_offline.json")
        PRE._atomic_write = flaky
        try:
            with NoSocket(), redirect_stdout(io.StringIO()):
                PRE.main(["observe", "--offline-fixture", fxp, "--duration-s", "120", "--out", d])
        finally:
            PRE._atomic_write = real
        (sub,) = os.listdir(d); root = os.path.join(d, sub)
        names = set(os.listdir(root))
        with open(os.path.join(root, "observation_session_report.json"), encoding="utf-8") as f:
            summ = json.load(f)
        listed = {}
        with open(os.path.join(root, "SHA256SUMS.txt"), encoding="utf-8") as f:
            for ln in f.read().splitlines():
                h, nm = ln.split("  "); listed[nm] = h
        for nm, h in listed.items():
            with open(os.path.join(root, nm), "rb") as g:
                self.assertEqual(hashlib.sha256(g.read()).hexdigest(), h)
        return names, summ, listed

    def test_g10_interrupted_data_file_write(self):
        names, summ, listed = self._interrupt_on(lambda nm, k: nm == "observation_02_scan_report.json")
        self.assertFalse([x for x in names if x.endswith(".partial")])
        self.assertNotIn("observation_02_scan_report.json", names)
        self.assertEqual(summ["acquired_slots"], [0, 1]); self.assertEqual(summ["artifact_committed_slots"], [0])
        self.assertEqual(summ["uncommitted_slots"], [1]); self.assertIn("interrupted", summ["interrupted"])

    def test_g10_interrupted_manifest_write(self):
        seen = {"m": 0}

        def pred(nm, k):
            if nm == "SHA256SUMS.txt":
                seen["m"] += 1
                return seen["m"] == 2                                   # the manifest write of slot 2
            return False
        names, summ, listed = self._interrupt_on(pred)
        self.assertFalse([x for x in names if x.endswith(".partial")])
        self.assertEqual(summ["artifact_committed_slots"], [0]); self.assertEqual(summ["acquired_slots"], [0, 1])
        self.assertIn("observation_02_scan_report.json", listed)           # complete file, listed by the final manifest

    def test_observe_offline_writes_every_slot_and_hashes(self):
        with tempfile.TemporaryDirectory() as d:
            fxp = os.path.join(os.path.dirname(__file__), "fixtures", "preflight_offline.json")
            buf = io.StringIO()
            with NoSocket(), redirect_stdout(buf):
                PRE.main(["observe", "--offline-fixture", fxp, "--duration-s", "120", "--out", d])
            (sub,) = os.listdir(d)
            names = sorted(os.listdir(os.path.join(d, sub)))
            self.assertIn("observation_session_report.json", names)
            self.assertEqual(sum(1 for n in names if n.endswith("_display.txt")), 3)
            with open(os.path.join(d, sub, "SHA256SUMS.txt"), encoding="utf-8") as f:
                listed = {ln.split("  ")[1] for ln in f.read().splitlines()}
            self.assertEqual(listed, set(names) - {"SHA256SUMS.txt"})
            self.assertIn("OBSERVATION  completed", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
