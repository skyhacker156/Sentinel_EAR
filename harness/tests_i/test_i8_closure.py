"""Strike I-8 bounded evidence closure: I8-G01..G10 falsifiers. Offline fixtures only; sockets disabled."""
import email.utils, json, unittest

from helpers import NS
import preflight_fixture as PF
from test_transport_preflight import NoSocket, fx_transport
from test_i6_session import CRED, Clock, multi_fixture, quote_keys
from test_i7_observation import DualClock
from sl_pt_001i import preflight as PRE, observe as OB, radar as RD, longitudinal as LG, opportunity as OP
from sl_pt_001i.transport import PoliteTransport, ReadOnlyTransport, fixture_factory, Response


class GridBase(unittest.TestCase):
    def setUp(self):
        self.now = int(PF.build()["now_ns"])
        self.fx = multi_fixture(self.now, 11)
        self.base = {}
        for k in quote_keys(self.fx):
            for s, q in self.fx[k]["json"]["quotes"].items():
                self.base.setdefault(s, dict(q))

    def market(self, t, script):
        k = (t - self.now) // (60 * NS)
        for key in quote_keys(self.fx):
            for s, q in self.fx[key]["json"]["quotes"].items():
                q.update(self.base[s]); q["t"] = PF.iso(t - 2 * NS)
                if script:
                    script(k, s, q, t)

    def grid(self, script=None, clk=None, after_sleep=None, **kw):
        clk = clk or Clock(self.now); n = {"k": 0}

        def sleeper(x):
            clk.sleep(x); n["k"] += 1
            if after_sleep:
                after_sleep(n["k"], clk)
            self.market(clk(), script)
        self.market(clk(), script)
        t = ReadOnlyTransport(CRED, connection_factory=fixture_factory(self.fx, []))
        with NoSocket():
            return OB.run_observation(t, clk, sleeper, say=lambda *_: None, **kw)


class NotEvaluated(GridBase):
    """I8-G01/G02: gates and setups not applied in an unrankable snapshot are NOT_EVALUATED, never favourable."""

    def stale_at(self, slots):
        def script(k, s, q, t):
            if k in slots:
                q["t"] = PF.iso(t - 120 * NS)
        return script

    def test_unrankable_snapshot_states(self):
        def script(k, s, q, t):                       # 3 of 8 stale: coverage 5/8 still >= 50% would rank, so
            if k == 3 and s not in ("BTC/USD", "SOL/USD", "AVAX/USD"):   # keep only 3 fresh: 3/8 < 50% -> unrankable
                q["t"] = PF.iso(t - 120 * NS)
        summ, snaps = self.grid(script)
        sn = snaps[3]
        self.assertEqual(sn["result"], "INSUFFICIENT_COVERAGE")
        valid = {s: st for s, st in sn["instruments"].items() if st["data"] == "VALID"}
        self.assertTrue(valid)
        self.assertTrue(all(st["economic"] == OB.NOT_EVALUATED and st["setup"] == OB.NOT_EVALUATED for st in valid.values()))
        self.assertIsNone(sn["economic_constraints"]["failing"])
        self.assertFalse(sn["economic_constraints"]["gates_evaluated"])
        txt = OB.render(sn, sn["transitions"], 11, 600, "OFFLINE")
        self.assertIn("gates not evaluated", txt); self.assertNotIn("failing: spread 0", txt)

    def test_no_spurious_economic_or_setup_transition_after_unrankable(self):
        def script(k, s, q, t):
            if k == 3 and s not in ("BTC/USD", "SOL/USD", "AVAX/USD"):
                q["t"] = PF.iso(t - 120 * NS)
        summ, snaps = self.grid(script)
        for k in (3, 4):
            kinds = [x["kind"] for x in snaps[k]["transitions"] or []]
            self.assertFalse([x for x in kinds if x.startswith(("ECONOMIC_", "SETUP_"))], (k, kinds))
        self.assertFalse(snaps[4]["rank_comparable"])
        txt = OB.render(snaps[4], snaps[4]["transitions"], 11, 600, "OFFLINE")
        self.assertIn("economic/setup changes: - (not comparable)", txt)


class Observability(GridBase):
    """I8-G07: losing sight of a qualified instrument is not a qualification loss."""

    def test_unobserved_instrument_censors_the_run(self):
        def script(k, s, q, t):
            if k == 2 and s == "SOL/USD":
                q["t"] = PF.iso(t - 60 * NS)                 # SOL invalid at slot 2; snapshot still rankable
        summ, snaps = self.grid(script)
        self.assertTrue(snaps[2]["rankable"])
        kinds = [(x["symbol"], x["kind"]) for x in snaps[2]["transitions"]]
        self.assertIn(("SOL/USD", "QUALIFICATION_UNOBSERVED"), kinds)
        self.assertNotIn(("SOL/USD", "QUALIFICATION_LOST"), kinds)
        sol = [r for r in summ["observed_persistence"] if r["symbol"] == "SOL/USD"]
        self.assertTrue(sol[0]["censored_end"]); self.assertTrue(sol[1]["censored_start"])


class Discontinuity(GridBase):
    """I8-G05: a clock-discontinuous slot is recorded, but no change or persistence is attributed across it."""

    def test_short_suspend_breaks_comparability(self):
        def after(n, clk):
            if n == 3:
                clk.suspend(8)                                # within the 15 s lateness: the slot still runs
        clk = DualClock(self.now)
        summ, snaps = self.grid(clk=clk, after_sleep=after, mono=clk.mono)
        sn = next(s for s in snaps if s.get("clock_discontinuity_s"))
        self.assertEqual(sn["status"], "COMPLETED")
        self.assertIsNone(sn["transitions"]); self.assertFalse(sn["rank_comparable"])
        av = [r for r in summ["observed_persistence"] if r["symbol"] == "AVAX/USD"]
        self.assertEqual(len(av), 2); self.assertTrue(av[0]["censored_end"] and av[1]["censored_start"])


class RetryAndCooldown(unittest.TestCase):
    """I8-G05/G06: HTTP-date Retry-After, incomplete-response cooldown, monotonic enforcement."""

    def mk(self, seq, clk=None, mono=None, deadline_s=300):
        clk = clk or Clock(1_796_000_000 * NS); calls = []

        class Inner:
            responses, log, timeout = [], [], 15

            def get(self, url, headers=None):
                calls.append(clk()); cls, hdr = seq[min(len(calls) - 1, len(seq) - 1)]
                return Response(url, cls, 200 if cls == "OK" else 429, {}, headers=hdr)
        inner = Inner(); inner.responses = []
        p = PoliteTransport(inner, clk, clk.sleep, deadline_ns=clk() + deadline_s * NS, mono=mono)
        return p, clk, calls

    def http_date(self, clk, ahead_s):
        return email.utils.formatdate((clk() + ahead_s * NS) / NS, usegmt=True)

    def test_http_date_beyond_allowance_is_held_across_calls(self):
        clk = Clock(1_796_000_000 * NS)
        p, clk, calls = self.mk([("RATE_LIMITED", {"retry-after": self.http_date(clk, 90)}), ("OK", {})], clk=clk)
        p.get("u"); self.assertEqual(len(calls), 1)
        self.assertEqual(p.get("u").cls, PoliteTransport.NOT_SENT_WAIT); self.assertEqual(len(calls), 1)
        self.assertGreaterEqual(p.cooldown_until_ns - clk(), 88 * NS)

    def test_http_date_within_allowance_is_honoured(self):
        clk = Clock(1_796_000_000 * NS)
        p, clk, calls = self.mk([("RATE_LIMITED", {"retry-after": self.http_date(clk, 10)}), ("OK", {})], clk=clk)
        self.assertEqual(p.get("u").cls, "OK"); self.assertGreaterEqual(calls[1] - calls[0], 9 * NS)

    def test_unusable_retry_after_falls_back_to_backoff(self):
        p, clk, calls = self.mk([("RATE_LIMITED", {"retry-after": "soon"}), ("OK", {})])
        self.assertEqual(p.get("u").cls, "OK"); self.assertEqual(calls[1] - calls[0], 2 * NS)

    def test_incomplete_response_cooldown_carries_to_next_call(self):
        p, clk, calls = self.mk([("INCOMPLETE_RESPONSE", {})] * 3 + [("OK", {})])
        self.assertEqual(p.get("u").cls, "INCOMPLETE_RESPONSE")             # 1 + 2 retries, gives up
        t_give_up = clk()
        self.assertEqual(p.get("u").cls, "OK")
        self.assertGreaterEqual(calls[-1] - t_give_up, 8 * NS)               # the final backoff is still honoured

    def test_wall_jump_neither_expires_cooldown_nor_deadline(self):
        clk = DualClock(1_796_000_000 * NS)
        p, clk, calls = self.mk([("RATE_LIMITED", {"retry-after": "120"}), ("OK", {})], clk=clk, mono=clk.mono)
        p.get("u")
        clk.adjust_wall(+600)                                               # wall clock jumps forward 10 min
        self.assertEqual(p.get("u").cls, PoliteTransport.NOT_SENT_WAIT)    # cooldown measured on monotonic time
        p2, clk2, calls2 = self.mk([("OK", {})], clk=DualClock(1_796_000_000 * NS), deadline_s=30)
        p2.mono = clk2.mono; p2.deadline_ns = clk2() + 30 * NS
        clk2.adjust_wall(+600)
        self.assertEqual(p2.get("u").cls, "OK")                             # 30 s of monotonic time remain


class ReferenceProvenance(unittest.TestCase):
    """I8-G08: validate the reference actually used; fresh deadline closes are not legacy; zero is invalid."""

    def legacy_pop(self):
        T = 1_796_000_000 * NS
        pop = {"record_id": "legacy", "observed_ns": str(T), "members": [
            {"symbol": "PEPE/USD", "status": "EXCLUDED", "reference_close": 3e-06, "roundtrip_cost_bps": 80, "outcomes": {}},
            {"symbol": "ZERO/USD", "status": "EXCLUDED", "reference_close": 0.0, "roundtrip_cost_bps": 80, "outcomes": {}}]}
        bars = {"PEPE/USD": [(T + i * 60 * NS, 3.365e-06, 3.365e-06, 3.365e-06, 3.365e-06, 1.0) for i in range(-2, 45)],
                "ZERO/USD": [(T + i * 60 * NS, 1.0, 1.0, 1.0, 1.0, 1.0) for i in range(-2, 45)]}
        feed = OP.ReplayFeed(bars); feed.advance(T + 45 * 60 * NS)
        return pop, feed, T

    def test_fresh_deadline_reference_is_not_classified_legacy(self):
        pop, feed, T = self.legacy_pop()
        c = LG.comparison_outcomes(pop, feed, T + 5 * 60 * NS)
        pepe = next(m for m in c["members"] if m["symbol"] == "PEPE/USD")
        self.assertEqual(pepe["reference_provenance"], "DEADLINE_BAR_CLOSE")
        self.assertTrue(all(v["status"] == "OBSERVED" and v["reference_provenance"] == "DEADLINE_BAR_CLOSE"
                            for v in pepe["outcomes"].values()))

    def test_legacy_scan_reference_still_withheld_and_zero_is_invalid(self):
        pop, feed, T = self.legacy_pop()
        o = OP.observe_outcomes(pop, feed, T)
        pepe, zero = o["members"]
        self.assertTrue(all(v["status"] == "REFERENCE_PRECISION_INSUFFICIENT" for v in pepe["outcomes"].values()))
        self.assertTrue(all(v["status"] == "REFERENCE_INVALID" for v in zero["outcomes"].values()))

    def test_current_records_carry_raw_provenance(self):
        fx = PF.build(); t, _ = fx_transport(fx["fixtures"])
        with NoSocket():
            rep, _ = PRE.run_scan(t, int(fx["now_ns"]))
            t2, _ = fx_transport(fx["fixtures"])
            out = PRE.run_outcomes(t2, int(fx["outcomes_now_ns"]), rep)
        provs = {v["reference_provenance"] for m in out["outcome_record"]["members"] for v in m["outcomes"].values()
                 if v["status"] == "OBSERVED"}
        self.assertEqual(provs, {"RAW_CLOSE"})
        ss = out["status_summary"]
        self.assertEqual(set(ss["scan_time"]["provenance"]), {"RAW_CLOSE"})
        self.assertEqual(set(ss["from_deadline"]["provenance"]), {"DEADLINE_BAR_CLOSE"})


class PreflightReadiness(unittest.TestCase):
    """I8-G09: complete pagination is not complete bars; readiness evidence must all be present."""

    def check(self, mutate=None):
        fx = PF.build()
        if mutate:
            mutate(fx["fixtures"])
        t, _ = fx_transport(fx["fixtures"])
        with NoSocket():
            return PRE.run_check(t, int(fx["now_ns"]), fx["probe_coid"])

    def test_partial_btc_bars_fail_even_with_complete_pagination(self):
        def drop(f):
            for k, v in f.items():
                b = v.get("json")
                if isinstance(b, dict) and "bars" in b and list(b["bars"]) == ["BTC/USD"] and len(b["bars"]["BTC/USD"]) == 15:
                    del b["bars"]["BTC/USD"][7]
        rep = self.check(drop)
        c = {x["check"]: x for x in rep["checks"]}
        self.assertEqual(c["keyless BTC/USD 1-min bars, pagination explicit"]["result"], "PASS")
        self.assertEqual(c["BTC/USD 1-min bars complete and valid"]["result"], "FAIL")
        self.assertEqual(rep["verdict"], "PREFLIGHT_FAIL")

    def test_readiness_complete_and_no_account_identifier_recorded(self):
        rep = self.check()
        self.assertEqual(rep["verdict"], "PREFLIGHT_PASS")
        ev = rep["data"]["execution_readiness"]
        self.assertTrue(ev["account_binding_available"] and ev["policy_digest"] and ev["minimum_exitable_size_btc"])
        self.assertNotIn("00000000-fake-fake-fake-000000000000", json.dumps(rep, default=str))

    def test_missing_account_id_fails_readiness(self):
        def strip(f):
            f[PF.P + "/v2/account"]["json"].pop("id")
        rep = self.check(strip)
        self.assertIn("execution-readiness evidence present", rep["failed"])


class VolConcentration(unittest.TestCase):
    """I8-G03: descriptive only; a single spike dominates and is located; ranking is unaffected."""

    def scan(self, spike):
        fx = PF.build()
        for k, v in fx["fixtures"].items():
            b = v.get("json")
            if spike and isinstance(b, dict) and "bars" in b and len(b["bars"].get("DOGE/USD") or []) > 100:
                bar = b["bars"]["DOGE/USD"][-20]
                bar["c"] *= 1.05; bar["h"] = max(bar["h"], bar["c"])
        t, _ = fx_transport(fx["fixtures"])
        with NoSocket():
            return PRE.run_scan(t, int(fx["now_ns"]))

    def test_spike_is_measured_and_located(self):
        rep, sc = self.scan(True)
        m = next(x for x in sc["population"] if x["symbol"] == "DOGE/USD")
        vc = m["metrics"]["vol_concentration"]
        self.assertGreater(vc["max_single_share"], 0.4); self.assertGreater(vc["top3_share"], 0.9)
        self.assertEqual(vc["status"], "DESCRIPTIVE - NO AUTHORITY")
        self.assertIsNotNone(vc["max_return_bar_t_ns"])

    def test_no_authority(self):
        self.assertNotIn("vol_concentration", RD.WEIGHTS)
        real = RD._vol_concentration
        rep1, sc1 = self.scan(True)
        RD._vol_concentration = lambda lr, bars: None
        try:
            rep2, sc2 = self.scan(True)
        finally:
            RD._vol_concentration = real
        key = lambda sc: [(m["symbol"], m["status"], m.get("rank"), m.get("score"), m.get("reasons")) for m in sc["population"]]
        self.assertEqual(key(sc1), key(sc2))


if __name__ == "__main__":
    unittest.main()
