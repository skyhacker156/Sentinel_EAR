"""MARKET-007-I synthetic tests: quote states, reconstruction arithmetic, sensitivity and the release gate.

Synthetic data only. No network, credentials or market acquisition.
"""
import gzip
import hashlib
import json
import math
import os
import tempfile
import unittest

from . import alloc, hist, recon, recon_run
from .engine import S, Sym, at
from .test_alloc import long_fixture
from .test_hist import make_archive

P = at(11, 0)


def sym_with(quotes, halts=()):
    s = Sym("X")
    for (t, bid, ask, exch) in quotes:
        s.qt.append(t)
        s.qv.append((bid, ask, exch))
    s.halts = [list(h) for h in halts]
    return s


def flat_sym(spread_bp=2.0, mid=100.0, start=P - 400 * S, end=P + 500 * S, steps=()):
    q, m, k = [], mid, 0
    steps = sorted(steps)
    for t in range(start, end + 1, S):
        while k < len(steps) and steps[k][0] <= t:
            m = steps[k][1]
            k += 1
        h = m * spread_bp / 2e4
        q.append((t, m - h, m + h, t))
    return sym_with(q)


class QuoteState(unittest.TestCase):
    def test_states_follow_frozen_rules(self):
        s = sym_with([(P, 99.0, 101.0, P)])
        self.assertEqual(recon.quote_state(s, P - S)["state"], "NO_QUOTE")
        self.assertEqual(recon.quote_state(s, P + 2 * S)["state"], "USABLE")         # age 2 s is fresh
        self.assertEqual(recon.quote_state(s, P + 2 * S + 1)["state"], "STALE")
        self.assertEqual(recon.quote_state(sym_with([(P, 99.0, 101.0, P + 3 * S)]), P)["state"], "SKEW")
        self.assertEqual(recon.quote_state(sym_with([(P, 101.0, 101.0, P)]), P)["state"], "INVALID")
        self.assertEqual(recon.quote_state(sym_with([(P, 99.0, 101.0, P)], [(P, None)]), P)["state"], "HALTED")
        u = recon.quote_state(s, P)
        self.assertAlmostEqual(u["mid"], 100.0)
        self.assertAlmostEqual(u["spread_bp"], 200.0)

    def test_no_forward_fill_over_invalid_quote(self):
        s = sym_with([(P, 99.0, 101.0, P), (P + S, 0.0, 101.0, P + S)])
        q = recon.quote_state(s, P + S)
        self.assertEqual(q["state"], "INVALID")
        self.assertNotIn("mid", q)                     # the earlier valid quote is not used


class Arithmetic(unittest.TestCase):
    def test_grid_cell_and_exact_log_decomposition(self):
        qe = {"state": "USABLE", "bid": 99.99, "ask": 100.01, "mid": 100.0, "spread_bp": 2.0}
        qx = {"state": "USABLE", "bid": 100.09, "ask": 100.13, "mid": 100.11, "spread_bp": 4e4 * 0.02 / 100.11 / 1}
        c = recon.grid_cell(qe, qx)
        self.assertAlmostEqual(c["mid_bp"], 11.0)
        self.assertAlmostEqual(c["long_touch_bp"], 1e4 * (100.09 / 100.01 - 1))
        self.assertAlmostEqual(c["log_long_touch_bp"], 1e4 * math.log(100.09 / 100.01))
        self.assertAlmostEqual(c["log_mid_bp"] - c["log_entry_half_spread_bp"] - c["log_exit_half_spread_bp"],
                               c["log_long_touch_bp"])
        self.assertAlmostEqual(c["long_touch_net_bp"]["1"], c["long_touch_bp"] - 2 * 0.01 / 15.0 * 1e4)
        miss = recon.grid_cell(qe, {"state": "STALE"})
        self.assertEqual((miss["status"], miss["exit_state"]), ("MISSING", "STALE"))

    def test_symmetric_decomposition_is_exact(self):
        g = {"30-330": {"status": "USABLE", "v": -4.0}, "30-360": {"status": "USABLE", "v": 1.0},
             "60-330": {"status": "USABLE", "v": -3.5}, "60-360": {"status": "USABLE", "v": 1.5}}
        d = recon.decompose(g, "v")
        self.assertAlmostEqual(d["total"], 5.5)
        self.assertAlmostEqual(d["entry_effect"], 0.5)
        self.assertAlmostEqual(d["exit_effect"], 5.0)
        self.assertAlmostEqual(d["entry_effect"] + d["exit_effect"], d["total"])
        g["60-330"] = {"status": "MISSING"}
        self.assertIsNone(recon.decompose(g, "v"))

    def test_sensitivity(self):
        recs = [{"policy": "B", "observer": "REMOVE", "seq": i, "symbol": s, "time": "t"} for i, s in
                enumerate(["AAPL", "AAPL", "TSLA", "NVDA"])]
        pairs = list(zip(recs, [1.0, 2.0, 30.0, -1.0]))
        z = recon.sensitivity(pairs)
        self.assertEqual(z["mean"], 8.0)
        self.assertEqual(z["loo_min"], round(2.0 / 3, 4))                   # dropping TSLA
        self.assertEqual(z["loo_min_event"]["symbol"], "TSLA")
        self.assertEqual(z["drop_largest_k"], {"1": round(2.0 / 3, 4), "2": 0.0, "3": -1.0})
        self.assertEqual(z["leave_one_symbol_out"]["AAPL"], {"n": 2, "mean": 14.5})
        self.assertEqual(z["largest_events"][0]["value"], 30.0)

    def test_unique_instrument_time(self):
        rs = [{"seq": 3, "symbol": "A", "p": 1}, {"seq": 1, "symbol": "A", "p": 1}, {"seq": 2, "symbol": "B", "p": 1}]
        self.assertEqual([r["seq"] for r in recon.unique_instrument_time(rs)], [1, 2])


class Reconstruct(unittest.TestCase):
    def ev(self, **kw):
        e = {"policy": "B", "observer": "REMOVE", "seq": 5, "leg": "selected", "symbol": "X", "p": P,
             "time": "11:00:00", "decision": {"score": "1.0"}, "ledger_outcome": {}}
        e.update(kw)
        return e

    def test_decision_time_uses_no_post_decision_data(self):
        a = flat_sym()
        b = flat_sym(steps=[(P + S, 105.0)])             # differs only after p
        ra, _ = recon.reconstruct({"X": a}, self.ev())
        rb, _ = recon.reconstruct({"X": b}, self.ev())
        self.assertEqual(ra["decision_time"], rb["decision_time"])
        self.assertNotEqual(ra["retrospective"]["grid"], rb["retrospective"]["grid"])
        self.assertTrue(all(int(o) > 0 for o in ra["retrospective"]["quotes"]))

    def test_stale_interval_and_excursions(self):
        q = [x for x in [(t, 99.99, 100.01, t) for t in range(P - 400 * S, P + 500 * S + 1, S)]
             if not (P + 100 * S <= x[0] < P + 140 * S)]                      # 40 s without quotes
        q = [(t, b + (0.05 if t >= P + 200 * S else 0), a + (0.05 if t >= P + 200 * S else 0), e) for t, b, a, e in q]
        r, pth = recon.reconstruct({"X": sym_with(q)}, self.ev(), keep_path=True)
        pa = r["retrospective"]["path"]
        self.assertEqual(pa["longest_unusable_run_post_s"], 139 - 102 + 1)   # fresh to +101 s; quotes resume +140 s
        self.assertEqual(len(pth), 721)
        e = r["retrospective"]["excursions"]["30-330"]
        self.assertAlmostEqual(e["favorable_bp"], 5.0)
        self.assertAlmostEqual(e["adverse_bp"], 0.0)
        self.assertLess(e["usable_seconds"], e["seconds"])

    def test_consistency_flags_mismatch(self):
        s = flat_sym(steps=[(P + 200 * S, 100.1)])
        ok, _ = recon.reconstruct({"X": s}, self.ev(ledger_outcome={"30": {"status": "RESOLVED",
                                                                            "signed_bp": "10.0000"}}))
        self.assertEqual((ok["consistency"]["checked"], ok["consistency"]["mismatch"]), (1, 0))
        bad, _ = recon.reconstruct({"X": s}, self.ev(ledger_outcome={"30": {"status": "RESOLVED",
                                                                             "signed_bp": "9.9990"}}))
        self.assertEqual(bad["consistency"]["mismatch"], 1)
        ex, _ = recon.reconstruct({"X": s}, self.ev(ledger_outcome={"30": {"status": "HALT", "signed_bp": None}}))
        self.assertEqual(ex["consistency"]["ledger_excluded"], 1)


class Runner(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.arch, cls.seal, _ = make_archive(cls.tmp, long_fixture(drop=[(at(10, 50), at(10, 51))]))
        fx = hist.HistFixture(cls.arch)
        cls.L = os.path.join(cls.tmp, "L")
        os.makedirs(cls.L)
        cls.H = {}
        for p in "ABC":
            t = alloc.AllocReplay(fx, p).run().ledger.text()
            with open(os.path.join(cls.L, "ledger_%s.jsonl" % p), "w", encoding="ascii", newline="\n") as f:
                f.write(t)
            cls.H[p] = hashlib.sha256(t.encode()).hexdigest()
        cls.gate, cls.s = recon_run.run(cls.arch, cls.L, os.path.join(cls.tmp, "ok"), cls.seal, cls.H["A"],
                                        cls.H["B"], cls.H["C"], log=lambda *a: None)

    def test_pass_and_outputs(self):
        self.assertEqual(self.gate["status"], "PASS")
        self.assertGreater(self.gate["consistency"]["checked"], 100)
        self.assertEqual(self.gate["consistency"]["mismatch"], 0)
        self.assertEqual(sorted(os.listdir(os.path.join(self.tmp, "ok"))),
                         ["GATE.json", "SUMMARY.md", "events.jsonl.gz", "paths.jsonl.gz", "summary.json"])
        self.assertIn("not consolidated NBBO", self.s["label"])
        res = self.s["results"]
        self.assertEqual(set(res), {"A", "B", "C"})
        b = res["B"]["matched_1030_1530"]["selected"]
        self.assertLessEqual(b["unique_instrument_time"]["n_events"], b["observer_weighted"]["n_events"])
        self.assertEqual(set(b["observer_weighted"]["grid"]), {"30-330", "30-360", "60-330", "60-360"})
        self.assertIn("leave_one_symbol_out", b["observer_weighted"]["grid"]["30-330"]["sensitivity_long_touch"])
        self.assertEqual(set(b["observer_weighted"]["offset_state_counts"]), {str(o) for o in recon.OFFSETS})
        with gzip.open(os.path.join(self.tmp, "ok", "events.jsonl.gz"), "rt", encoding="ascii") as f:
            r = json.loads(f.readline())
        self.assertEqual(set(r["decision_time"]), {"ledger_features", "quote_minus300", "quote_0"})

    def test_rederive_when_no_expected_hash(self):
        g, _ = recon_run.run(self.arch, self.L, os.path.join(self.tmp, "re"), self.seal, self.H["A"],
                             log=lambda *a: None)
        self.assertEqual(g["status"], "PASS")
        self.assertEqual(g["ledgers"]["B"]["check"], "rederived_byte_for_byte")

    def _stop(self, name, **kw):
        out = os.path.join(self.tmp, name)
        args = dict(expect_seal=self.seal, expect_a=self.H["A"], expect_b=self.H["B"], expect_c=self.H["C"])
        args.update(kw)
        g, s = recon_run.run(args.pop("archive", self.arch), args.pop("ledgers", self.L), out, log=lambda *a: None,
                             **args)
        self.assertEqual((g["status"], s), ("STOP", None))
        self.assertEqual(os.listdir(out), ["GATE.json"])
        return g

    def test_wrong_seal_or_reference_stops(self):
        self._stop("s1", expect_seal="f" * 64)
        self.assertIn("SHA-256", self._stop("s2", expect_a="0" * 64)["reason"])
        self.assertIn("ledger_B", self._stop("s3", expect_b="0" * 64)["reason"])

    def test_tampered_or_swapped_ledger_stops(self):
        bad = os.path.join(self.tmp, "Lbad")
        os.makedirs(bad)
        for p in "ABC":
            with open(os.path.join(self.L, "ledger_%s.jsonl" % p), encoding="ascii") as f:
                t = f.read()
            if p == "C":
                t = t.replace('"REMOVE"', '"RETAIN"', 1)
            with open(os.path.join(bad, "ledger_%s.jsonl" % p), "w", encoding="ascii", newline="\n") as f:
                f.write(t)
        self.assertIn("chain invalid", self._stop("s4", ledgers=bad, expect_c=None)["reason"])
        sw = os.path.join(self.tmp, "Lswap")
        os.makedirs(sw)
        for p, src in (("A", "A"), ("B", "C"), ("C", "B")):
            with open(os.path.join(self.L, "ledger_%s.jsonl" % src), encoding="ascii") as f:
                t = f.read()
            with open(os.path.join(sw, "ledger_%s.jsonl" % p), "w", encoding="ascii", newline="\n") as f:
                f.write(t)
        self.assertIn("declares policy", self._stop("s5", ledgers=sw, expect_b=None, expect_c=None)["reason"])

    def test_cli_exit_code_on_stop(self):
        self.assertEqual(recon_run.main(["run", "--archive", self.arch, "--ledgers", self.L, "--out",
                                         os.path.join(self.tmp, "cli"), "--expect-seal", self.seal,
                                         "--expect-ledger-a", "0" * 64]), 3)


if __name__ == "__main__":
    unittest.main()
