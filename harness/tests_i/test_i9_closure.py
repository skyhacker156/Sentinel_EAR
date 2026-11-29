"""Strike I-9: I9-G01..G04 falsifiers. Offline fixtures only; sockets disabled."""
import unittest

from helpers import NS
import preflight_fixture as PF
from test_transport_preflight import NoSocket, fx_transport
from test_i6_session import CRED, Clock
from test_i7_observation import DualClock
from test_i8_closure import GridBase
from sl_pt_001i import preflight as PRE, observe as OB
from sl_pt_001i.transport import PoliteTransport, ReadOnlyTransport, fixture_factory


class HeaderPreservation(unittest.TestCase):
    """I9-G01: 429 + Retry-After 120, then the body read times out: the instruction survives and is obeyed."""

    def test_retry_after_kept_when_body_read_fails(self):
        host = "data.alpaca.markets"
        fx = {host + "/v1beta3/crypto/us/latest/quotes?symbols=A": {"status": 429, "json": {"m": "slow down"}, "headers": {"Retry-After": "120"},
                            "read_error": "timed out"},
              host + "/v1beta3/crypto/us/latest/quotes?symbols=B": {"status": 200, "json": {"ok": True}}}
        seen = []
        clk = Clock(1_796_000_000 * NS)
        inner = ReadOnlyTransport(CRED, connection_factory=fixture_factory(fx, seen))
        p = PoliteTransport(inner, clk, clk.sleep, deadline_ns=clk() + 600 * NS)
        with NoSocket():
            r = p.get("https://" + host + "/v1beta3/crypto/us/latest/quotes?symbols=A")
            self.assertEqual(r.cls, "INCOMPLETE_RESPONSE")
            self.assertEqual(r.headers.get("retry-after"), "120")                 # preserved through the failure
            self.assertEqual(len(seen), 1)                                         # not retried early
            clk.sleep(60)
            self.assertEqual(p.get("https://" + host + "/v1beta3/crypto/us/latest/quotes?symbols=B").cls, PoliteTransport.NOT_SENT_WAIT)
            self.assertEqual(len(seen), 1)                                         # nothing sent inside 120 s
            clk.sleep(61)
            self.assertEqual(p.get("https://" + host + "/v1beta3/crypto/us/latest/quotes?symbols=B").cls, "OK")
        self.assertEqual(len(seen), 2)


class InFlightDiscontinuity(GridBase):
    """I9-G02: a wall/monotonic divergence DURING acquisition makes the snapshot temporally ambiguous."""

    def test_snapshot_rejected_and_not_compared(self):
        clk = DualClock(self.now); hit = {"done": False}

        class Jumpy(ReadOnlyTransport):
            def get(s, url, headers=None):
                if not hit["done"] and clk() - self.now >= 180 * NS and "/bars?" in url:
                    hit["done"] = True
                    clk.suspend(10)                                   # wall jumps while slot 4 is acquiring
                return super().get(url, headers)
        n = {"k": 0}

        def sleeper(x):
            clk.sleep(x); self.market(clk(), None)
        self.market(clk(), None)
        t = Jumpy(CRED, connection_factory=fixture_factory(self.fx, []))
        with NoSocket():
            summ, snaps = OB.run_observation(t, clk, sleeper, mono=clk.mono, say=lambda *_: None)
        bad = [s for s in snaps if s["status"] == "REJECTED_TEMPORALLY_AMBIGUOUS"]
        self.assertEqual(len(bad), 1); self.assertIsNone(bad[0]["instruments"]); self.assertFalse(bad[0]["rankable"])
        k = bad[0]["slot"]
        self.assertIsNone(snaps[k + 1].get("transitions"))                # nothing attributed across it
        self.assertEqual(summ["rejected_temporally_ambiguous_observations"][0]["slot"], k)
        av = [r for r in summ["observed_persistence"] if r["symbol"] == "AVAX/USD"]
        self.assertEqual(len(av), 2); self.assertTrue(av[0]["censored_end"] and av[1]["censored_start"])

    def test_run_session_uses_monotonic_time(self):
        clk = DualClock(self.now); waits = []

        def script(k, s, q, t):
            q["t"] = PF.iso(t - 120 * NS)                             # never rankable: the session keeps trying

        def sleeper(x):
            waits.append(x); clk.sleep(x)
            if len(waits) == 1:
                clk.adjust_wall(-3600)                                # wall set back an hour mid-session
            self.market(clk(), script)
        self.market(clk(), script)
        t = ReadOnlyTransport(CRED, connection_factory=fixture_factory(self.fx, []))
        with NoSocket():
            summ, reports = PRE.run_session(t, clk, sleeper, 50, 60, 300, say=lambda *_: None, mono=clk.mono)
        self.assertTrue(all(w <= 60 for w in waits), waits)               # never a 3600 s wait
        self.assertLessEqual(clk.mono() - self.now, 300 * NS + 60 * NS)   # the wall setback does not extend it
        self.assertLessEqual(len(summ["attempts"]), 6)

    def test_run_session_not_cut_short_by_forward_wall_jump(self):
        clk = DualClock(self.now); waits = []

        def script(k, s, q, t):
            q["t"] = PF.iso(t - 120 * NS)

        def sleeper(x):
            waits.append(x); clk.sleep(x)
            if len(waits) == 1:
                clk.adjust_wall(+3600)                                # wall jumps forward an hour
            self.market(clk(), script)
        self.market(clk(), script)
        t = ReadOnlyTransport(CRED, connection_factory=fixture_factory(self.fx, []))
        with NoSocket():
            summ, _ = PRE.run_session(t, clk, sleeper, 50, 60, 300, say=lambda *_: None, mono=clk.mono)
        self.assertGreaterEqual(len(summ["attempts"]), 4)                 # the session keeps its monotonic budget


class PreflightFreshness(unittest.TestCase):
    """I9-G03: a stale BTC/USD quote fails the pre-flight."""

    def test_stale_quote_fails(self):
        fx = PF.build()
        for k, v in fx["fixtures"].items():
            b = v.get("json")
            if isinstance(b, dict) and "quotes" in b and list(b["quotes"]) == ["BTC/USD"]:
                b["quotes"]["BTC/USD"]["t"] = PF.iso(int(fx["now_ns"]) - 60 * NS)
        t, _ = fx_transport(fx["fixtures"])
        with NoSocket():
            rep = PRE.run_check(t, int(fx["now_ns"]), fx["probe_coid"])
        c = {x["check"]: x for x in rep["checks"]}
        self.assertEqual(c["quote age <= 15 s"]["result"], "FAIL"); self.assertEqual(c["quote age <= 15 s"]["required"], "yes")
        self.assertEqual(rep["verdict"], "PREFLIGHT_FAIL")
        self.assertIn("fresh_quote", rep["data"]["execution_readiness"] and
                      next(x for x in rep["checks"] if x["check"] == "execution-readiness evidence present")["detail"]["missing"])

    def test_fresh_quote_passes(self):
        fx = PF.build(); t, _ = fx_transport(fx["fixtures"])
        with NoSocket():
            rep = PRE.run_check(t, int(fx["now_ns"]), fx["probe_coid"])
        self.assertEqual(rep["verdict"], "PREFLIGHT_PASS")


class Reobservation(GridBase):
    """I9-G04: ranked after an unobserved slot is not evaluated emergence."""

    def test_qualified_after_unobserved(self):
        def script(k, s, q, t):
            if k == 1 and s == "SOL/USD":
                q["t"] = PF.iso(t - 60 * NS)
        summ, snaps = self.grid(script)
        kinds = [(x["symbol"], x["kind"]) for x in snaps[2]["transitions"]]
        self.assertIn(("SOL/USD", "QUALIFIED_AFTER_UNOBSERVED"), kinds)
        self.assertNotIn(("SOL/USD", "QUALIFIED"), kinds)
        self.assertFalse([e for e in summ["entries_into_qualifying"] if e["symbol"] == "SOL/USD" and e["slot"] == 2])
        self.assertTrue([e for e in summ["qualified_after_unobserved"] if e["symbol"] == "SOL/USD"])


if __name__ == "__main__":
    unittest.main()
