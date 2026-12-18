"""MARKET-012 synthetic tests: measurement, stability, C0 reproduction, C1/C2 matching, contrasts and gates.

Synthetic data only. No network, credentials or market acquisition.
"""
import json
import os
import shutil
import tempfile
import unittest

from . import alloc, census, m012, m012_run
from .engine import Replay, S, Sym, at
from .test_census import HALF, SimpleFixture

REF = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reference", "market011_local.py")
A = at(11, 0)


def sym_from(quotes):
    s = Sym("X")
    for t, b, a in quotes:
        s.qt.append(t)
        s.qv.append((b, a, t))
    return s


def base_quotes(start=A - 10 * S, end=A + 10 * S, step=HALF, b=99.99, a=100.01):
    return [(t, b, a) for t in range(start, end + 1, step)]


class Measurement(unittest.TestCase):
    def test_window_measures_and_reanchoring(self):
        q = [x for x in base_quotes() if not (A < x[0] <= A + S)]
        q += [(A + HALF, 99.93, 100.04)]                       # bid 6 bp down, ask 3 bp up
        q.sort()
        w = m012.window(sym_from(q), A, "bid", level=99.93)
        self.assertEqual(w["status"], "OK")
        self.assertAlmostEqual(w["same"], 6.0, places=6)
        self.assertAlmostEqual(w["opposite"], 3.0, places=6)
        self.assertAlmostEqual(w["mid"], 1.5, places=6)
        self.assertAlmostEqual(w["spread"], 9.0, places=6)
        self.assertTrue(w["reached_detection_level"])
        w2 = m012.window(sym_from(q), A + HALF, "bid")         # re-anchored at the current quote
        self.assertAlmostEqual(w2["same"], 0.0)

    def test_censoring(self):
        q = base_quotes() + [(A + HALF + 1, 100.02, 100.01)]   # invalid quote inside the window
        q.sort()
        self.assertEqual(m012.window(sym_from(q), A, "bid")["status"], "CENSORED_UNUSABLE_UPDATE")
        q = [x for x in base_quotes() if x[0] <= A - 3 * HALF or x[0] > A + 3 * S]
        self.assertEqual(m012.window(sym_from(q), A, "bid")["status"], "CENSORED_STALE_AT_END")
        q = [x for x in base_quotes() if x[0] <= A - 3 * S]
        self.assertEqual(m012.window(sym_from(q), A, "bid")["status"], "ANCHOR_STALE")

    def test_stable_through(self):
        s = sym_from(base_quotes())
        self.assertTrue(m012.stable_through(s, A, A + 5 * S, "bid"))
        gap = sym_from([x for x in base_quotes() if not (A < x[0] < A + 3 * S)])
        self.assertFalse(m012.stable_through(gap, A, A + 5 * S, "bid"))     # unobservable stretch
        mv = sym_from(sorted(base_quotes() + [(A + S + 1, 99.95, 100.01)]))
        self.assertFalse(m012.stable_through(mv, A, A + 5 * S, "bid"))      # 4 cents > max(2 cents, 1 cent)
        self.assertTrue(m012.stable_through(mv, A, A + S, "bid"))

    def test_control_follow_up_contamination(self):
        s = sym_from(base_quotes(end=A + 120 * S))
        sym = {"X": s}

        class Ctx:
            syms = sym
        out = m012.measure_control(Ctx, "X", A, "bid", onset=A + 6 * S)
        self.assertEqual(out["0s"]["status"], "OK")
        self.assertEqual(out["5s"]["status"], "CONTAMINATED_BY_CASE_ONSET")   # 5 + 1 s reaches the onset
        self.assertEqual(out["60s"]["status"], "CONTAMINATED_BY_CASE_ONSET")


class Stats(unittest.TestCase):
    def test_bootstrap_deterministic_and_contrast(self):
        rows = [(i % 7, 6.0 if i % 3 else 0.0, 6.0 if i % 5 == 0 else 0.0) for i in range(60)]
        a = m012.boot_ci(rows, 5, "seed")
        self.assertEqual(a, m012.boot_ci(rows, 5, "seed"))
        self.assertLessEqual(a[0], a[1])
        ok = {"status": "OK", "same": 6.0, "opposite": 0.0, "mid": 0.0, "spread": 0.0, "stable": True}
        bad = {"status": "CENSORED_UNUSABLE_UPDATE"}
        uns = dict(ok, stable=False)
        pairs = [{"id": "a", "cluster": 0, "symbol": "X", "case_recovery": {"0s": ok}, "ctrl": {"0s": dict(ok, same=0.0)}},
                 {"id": "b", "cluster": 1, "symbol": "X", "case_recovery": {"0s": bad}, "ctrl": {"0s": ok}},
                 {"id": "c", "cluster": 1, "symbol": "Y", "case_recovery": {"0s": uns}, "ctrl": {"0s": ok}}]
        c = m012.contrast(pairs, "recovery", "0s", "unconditional", "s")
        self.assertEqual((c["usable_pairs"], c["censored_case"]), (2, {"CENSORED_UNUSABLE_UPDATE": 1}))
        self.assertEqual(c["same"]["5bp"]["delta_pp"], 50.0)
        st = m012.contrast(pairs, "recovery", "0s", "stable", "s")
        self.assertEqual((st["usable_pairs"], st["excluded_not_stable"]), (1, 1))
        self.assertEqual(st["same"]["5bp"]["delta_pp"], 100.0)

    def test_interval_merge_and_membership(self):
        iv = m012.merge({"X": [(10, 20), (15, 30), (40, 50)]})
        self.assertEqual(iv["X"], ([10, 40], [30, 50]))
        self.assertTrue(m012.inside(iv, "X", 30))
        self.assertFalse(m012.inside(iv, "X", 35))
        self.assertFalse(m012.inside(iv, "Y", 35))

    def test_helpers(self):
        self.assertEqual([m012.cand_bucket(n) for n in (0, 1, 2, 3, 4, 9)], ["0", "1", "2-3", "2-3", "4+", "4+"])
        self.assertTrue(m012.within(10, 20))
        self.assertFalse(m012.within(10, 23))
        self.assertFalse(m012.within(None, 1))


def repeated_fixture():
    """One symbol with a 1 s bid drop every 120 s, so later cases have earlier disturbances to match against."""
    fx = SimpleFixture(end=at(10, 50))
    fx.symbols = {"R": {}}
    drops = [at(10, 10) + k * 120 * S for k in range(15)]
    frames, t = [], fx.session_start
    while t <= fx.end:
        b = 99.50 if any(d <= t < d + S for d in drops) else 99.99
        frames.append((t, [{"T": "q", "S": "R", "bp": b, "ap": 100.01, "t": t}]))
        t += HALF
    fx.frames = frames
    return fx


def analyze_fx(fx, boot=20):
    rp = Replay(fx)
    rp._apply_until(fx.end)
    ctx = census.Context(rp, alloc.decision_window(fx))
    cands, opp = census.detect(ctx)
    frozen = json.loads(census.canonical(census.freeze(cands, opp, alloc.decision_window(fx), {})))
    ref = m012_run.load_m011(REF)
    return ctx, frozen, m012_run.analyze(ctx, frozen, cands, ref, n_boot=boot, log=lambda *a: None)


class Matching(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ctx, cls.frozen, cls.res = analyze_fx(SimpleFixture())
        cls.rctx, cls.rfrozen, cls.rres = analyze_fx(repeated_fixture())

    def test_c0_reproduces_original_market011_match(self):
        for res in (self.res, self.rres):
            for d in m012.DETECTORS:
                rep = res["detectors"][d]["market011_reproduction"]
                self.assertEqual({k: tuple(v) for k, v in rep["reproduced_counts"].items()},
                                 {k: tuple(v) for k, v in rep["original_match_counts"].items()})
                self.assertFalse(rep["reproduced"])          # synthetic data != the MARKET-011 session

    def test_c1_controls_lead_onset_and_avoid_episodes(self):
        for res, ctx, frozen in ((self.res, self.ctx, self.frozen), (self.rres, self.rctx, self.rfrozen)):
            for d in m012.DETECTORS:
                ev = {e["id"]: e for e in frozen["lists"][d][m012.CELL]["widening"]["events"]}
                clist, _ = m012.cases(ctx, frozen, d)
                iv = m012.merge(m012.episode_intervals(ctx, frozen, d, clist))
                for cs in ("C1", "C2"):
                    for p in res["detectors"][d]["_pairs"][cs]:
                        self.assertLessEqual(p["u"], ev[p["id"]]["r"] - m012.MIN_LEAD)
                        self.assertGreaterEqual(p["u"], ev[p["id"]]["r"] - m012.LOOKBACK)
                        self.assertFalse(m012.inside(iv, p["symbol"], p["u"]))
                        self.assertTrue(all(v["status"] != "CONTAMINATED_BY_CASE_ONSET" for v in p["ctrl"].values()))

    def test_c1_does_not_select_quiet_periods(self):
        ps = self.rres["detectors"]["D1"]["_pairs"]["C1"]
        self.assertTrue(ps)
        self.assertTrue(any(p["ctrl_features"]["prior60s_candidates"] > 0 for p in ps))

    def test_c2_prior_instability_matched(self):
        ps = self.rres["detectors"]["D1"]["_pairs"]["C2"]
        self.assertTrue(ps)
        clist, _ = m012.cases(self.rctx, self.rfrozen, "D1")
        feats = {c["e"]["id"]: c for c in clist}
        for p in ps:
            c = p["ctrl_features"]
            self.assertEqual(m012.cand_bucket(c["prior60s_candidates"]), p["bucket"])
            self.assertIn(p["id"], feats)
        a = self.rres["detectors"]["D1"]["control_sets"]["C2"]["adequacy"]
        self.assertEqual(a["matched"] + a["unmatched"], a["cases"])

    def test_outputs_cover_all_delays_conditions_and_strata(self):
        co = self.rres["detectors"]["D1"]["control_sets"]["C1"]
        self.assertEqual(list(co["recovery"]), [m012.dkey(d) for d in m012.DELAYS_US])
        self.assertEqual(set(co["recovery"]["1s"]), {"unconditional", "stable"})
        self.assertIn("first_recovery_sustained_10s", co["strata"]["0s"])
        self.assertIn("R", co["by_symbol"]["0s"])
        u = co["recovery"]["0s"]["unconditional"]
        self.assertIn("mechanical_oscillation", u)
        self.assertEqual(set(u["same"]), {"2bp", "5bp", "10bp", "median_case_bp", "median_control_bp"})

    def test_verdict_is_mechanical(self):
        for d in m012.DETECTORS:
            v = self.rres["detectors"][d]["decision"]
            self.assertIn(v["verdict"].split()[0], ("INCONCLUSIVE", "NOT_FALSIFIED", "PERSISTENCE_NOT_SUPPORTED"))
            self.assertIn("c2_delays_below_min_pairs", v["criteria"])
        self.assertTrue(self.res["detectors"]["D1"]["decision"]["verdict"].startswith("INCONCLUSIVE"))

    def test_review_package_has_no_prices(self):
        tmp = tempfile.mkdtemp()
        import copy
        res = copy.deepcopy(self.rres)
        path, digest, review = m012_run.finish(res, tmp, "x" * 64, self.rctx.fx, 0)
        with open(path, encoding="ascii") as f:
            text = f.read()
        self.assertNotIn('"bid"', text)
        self.assertNotIn('"ask"', text)
        self.assertEqual(sorted(os.listdir(tmp)), ["MARKET012_REVIEW.md", "MARKET012_review.json",
                                                   "pairs_local.jsonl.gz"])


class Gates(unittest.TestCase):
    def test_reference_script_pinned(self):
        tmp = tempfile.mkdtemp()
        p = os.path.join(tmp, "m.py")
        shutil.copy(REF, p)
        with open(p, "a") as f:
            f.write("\n# altered\n")
        with self.assertRaises(SystemExit):
            m012_run.load_m011(p)

    def test_archive_seal_enforced(self):
        from .test_alloc import long_fixture
        from .test_hist import make_archive
        tmp = tempfile.mkdtemp()
        arch, _, _ = make_archive(tmp, long_fixture())
        with self.assertRaises(SystemExit) as cm:
            m012_run.run(arch, os.path.join(tmp, "none.json"), tmp, REF)
        self.assertIn("seal", str(cm.exception))

    def test_launcher_manifest_verification(self):
        import importlib.util
        root = os.path.dirname(REF).rsplit(os.sep, 1)[0]
        spec = importlib.util.spec_from_file_location("launcher", os.path.join(root, "market012_local.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        from pathlib import Path
        tmp = Path(tempfile.mkdtemp())
        (tmp / "a.txt").write_bytes(b"ok")
        (tmp / "MARKET-012.sha256").write_text(mod.sha(b"ok") + "  a.txt\n")
        mod.HERE = tmp
        self.assertEqual(len(mod.verify_manifest()), 64)
        (tmp / "a.txt").write_bytes(b"changed")
        with self.assertRaises(SystemExit):
            mod.verify_manifest()


if __name__ == "__main__":
    unittest.main()
