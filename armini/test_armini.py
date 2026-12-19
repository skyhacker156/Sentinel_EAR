"""Fixture tests for armini.py. Never uses the experimental prefix 'ARMINI'."""
import hashlib
import math
import os
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import armini as A  # noqa: E402

FX = "FIXTURE"   # non-experimental seed prefix
FX_BOOT = 718    # non-experimental bootstrap seed
# Redirect the single-execution marker for the whole test module: tests never touch the real marker.
_TMP_STATE = tempfile.mkdtemp(prefix="armini_test_state_")
A.MARKER_PATH = os.path.join(_TMP_STATE, "never_real.marker")


class Generator(unittest.TestCase):
    def test_seed_bytes_and_streams(self):
        s = A.seed_int("F1", 1, FX)
        self.assertEqual(s, int.from_bytes(hashlib.sha256(b"FIXTURE|F1|1").digest()[:8], "big"))

    def test_stream_alignment_latent_independent_of_family(self):
        L1 = A.draw_latent(A.streams(123)[0]); L2 = A.draw_latent(A.streams(123)[0])
        for k in L1:
            np.testing.assert_array_equal(L1[k], L2[k])
        self.assertEqual(L1["f2_p"].min() >= 4 and L1["f2_p"].max() <= 12, True)
        self.assertTrue(L1["f3_r"].min() >= 15 and L1["f3_r"].max() <= 35)

    def _recompute(self, fam, g):
        r_lat, r_com, r_eps, r_eta = A.streams(A.seed_int(fam, g, FX))
        L = A.draw_latent(r_lat)
        ac = r_com.uniform(0.70, 0.90); tc = float(np.exp(r_com.uniform(math.log(2), math.log(20))))
        z = r_eps.normal(0, 1, (100, 50)); eta = r_eta.normal(0, 0.005, 100)
        return L, (ac, tc), z, eta

    def test_formulas_by_family(self):
        for fam in A.FAMILIES:
            v, test, m, L = A.generate(fam, 3, FX)
            L2, (ac, tc), z, eta = self._recompute(fam, 3)
            np.testing.assert_allclose(test, m[:, -1] + eta)
            i = 0
            a, tau = L["a"][i], L["tau"][i]
            b = lambda e: a - (a - 0.10) * math.exp(-e / tau)  # noqa: E731
            if fam == "F2":
                i = int(np.argmax(L["f2_flag"])); a, tau = L["a"][i], L["tau"][i]; p, Ln = L["f2_p"][i], L["f2_L"][i]
                for e in range(1, 51):
                    exp = b(e) if e < p else (b(p) if e < p + Ln else b(e - Ln))
                    self.assertAlmostEqual(m[i, e - 1], exp, places=12)
            elif fam == "F3":
                i = int(np.argmax(L["f3_flag"])); a, tau = L["a"][i], L["tau"][i]; r, d = L["f3_r"][i], L["f3_d"][i]
                for e in range(1, 51):
                    dec = 0 if e < r else (d * (e - r + 1) / 10 if e < r + 10 else d)
                    self.assertAlmostEqual(m[i, e - 1], b(e) - dec, places=12)
            elif fam == "F4":
                i = int(np.argmax(L["f4_flag"])); a2 = L["a"][i] + L["f4_da"][i]; t2 = L["f4_tau"][i]
                for e in (1, 10, 50):
                    self.assertAlmostEqual(m[i, e - 1], a2 - (a2 - 0.10) * math.exp(-e / t2), places=12)
            elif fam in ("N1", "N2"):
                c = lambda e: ac - (ac - 0.10) * math.exp(-e / tc)  # noqa: E731
                for e in (1, 10):
                    self.assertAlmostEqual(m[i, e - 1], c(e), places=12)
                for e in (11, 50):
                    self.assertAlmostEqual(m[i, e - 1], c(10) + b(e) - b(10), places=12)
            else:
                self.assertAlmostEqual(m[0, 24], b(25), places=12)
            # noise model
            if fam == "N1":
                self.assertTrue(np.all(v[:, :10] == v[0, :10]))
                np.testing.assert_allclose(v[:, 10:], np.clip(m[:, 10:] + 0.002 * z[:, 10:], 0, 1))
            elif fam == "N2":
                np.testing.assert_allclose(v[:, :10], np.clip(m[:, :10] + 0.01 * z[:, :10], 0, 1))
            else:
                np.testing.assert_allclose(v, np.clip(m + A.SIGMA[fam] * z, 0, 1))


class RankingAndConcealment(unittest.TestCase):
    def test_doubled_midranks(self):
        np.testing.assert_array_equal(A.doubled_midranks([3, 1, 3, 2]), [3, 8, 3, 6])

    def test_ties_lowest_id(self):
        pref = np.full((100, 10), 0.5)
        self.assertEqual(A.rank_B(pref), list(range(20)))
        self.assertEqual(A.rank_C(pref), list(range(20)))
        v50 = np.zeros(100); self.assertEqual(A.final_choice(v50, [7, 3, 9]), 3)

    def test_concealment_future_irrelevant_and_prefix_only(self):
        v, test, _, _ = A.generate("F3", 1, FX)
        r1 = A.evaluate_group(v, test, 10)
        v2 = v.copy(); v2[:, 10:] = np.random.default_rng(9).random((100, 40))
        self.assertEqual(A.ranker(v2[:, :10].copy()), {"B": r1["retB"], "C": r1["retC"]})
        with self.assertRaises(ValueError):
            A.ranker(v)  # full arrays refused
        pref = v[:, :10].copy(); pref.setflags(write=False)
        A.ranker(pref)  # read-only copy accepted, cannot be modified
        self.assertFalse(pref.flags.writeable)

    def test_c_score_formula(self):
        pref = np.tile(np.linspace(0.1, 0.5, 10), (100, 1)) + np.arange(100)[:, None] * 1e-3
        V = pref[:, -1]; dv = np.diff(pref[:, 4:10], axis=1)
        S = -dv.std(axis=1); P = (dv > 0).sum(1)
        D = A.doubled_midranks(pref[:, 4]) - A.doubled_midranks(V)
        exp = 3 * A.doubled_midranks(V) + A.doubled_midranks(S) + A.doubled_midranks(P) + A.doubled_midranks(D)
        np.testing.assert_array_equal(A.c_score(pref), exp)


class Statistics(unittest.TestCase):
    def test_paired_bootstrap_shared_indices(self):
        G = np.arange(200, dtype=float); D = (np.arange(200) % 2).astype(float)
        idx = A.boot_indices(0, reps=500, seed=FX_BOOT)
        g_ci, d_ci = A.paired_boot_ci(G, D, idx)
        mg = G[idx].mean(1); md = D[idx].mean(1)
        self.assertEqual(g_ci, [float(np.quantile(mg, .025)), float(np.quantile(mg, .975))])
        self.assertEqual(d_ci, [float(np.quantile(md, .025)), float(np.quantile(md, .975))])
        c_ci, _ = A.paired_boot_ci(np.full(200, 0.3), D, idx)
        self.assertAlmostEqual(c_ci[0], 0.3); self.assertAlmostEqual(c_ci[1], 0.3)

    def test_boot_seed_children_order(self):
        child = np.random.SeedSequence(FX_BOOT).spawn(7)[5]
        exp = np.random.Generator(np.random.PCG64(child)).integers(0, 200, (3, 200))
        np.testing.assert_array_equal(A.boot_indices(5, reps=3, seed=FX_BOOT), exp)

    def test_wilson(self):
        lo, hi = A.wilson(160, 200, 0.05)
        self.assertTrue(lo < 0.8 < hi and abs(lo - 0.7393) < 1e-3)

    def test_verdict_order(self):
        V = A.verdict
        self.assertEqual(V([-0.5, -0.1], [0, 0.01], -0.3), "DEGRADES")
        self.assertEqual(V([0.1, 0.5], [0.03, 0.05], 0.3), "DEGRADES")          # FE breach beats gain
        self.assertEqual(V([0.2, 0.5], [-0.01, 0.02], 0.3), "IMPROVES")
        self.assertEqual(V([0.01, 0.09], [-0.01, 0.01], 0.05), "IMPROVES (below practical tolerance)")
        self.assertEqual(V([-0.05, 0.08], [-0.01, 0.015], 0.0), "PRACTICALLY EQUIVALENT")
        self.assertEqual(V([-0.3, 0.4], [-0.01, 0.01], 0.0), "UNRESOLVED")
        self.assertEqual(V([0.2, 0.5], [-0.01, 0.03], 0.3), "UNRESOLVED")       # gain>0 but FE upper > tol


class Controls(unittest.TestCase):
    def rows(self, fam, n=8):
        out = []
        for g in range(1, n + 1):
            v, test, _, _ = A.generate(fam, g, FX)
            out.append(A.evaluate_group(v, test, 10))
        return out

    def test_n1_pass_and_invalid(self):
        r = self.rows("N1")
        self.assertTrue(all(x["retB"] == list(range(20)) and x["retC"] == list(range(20)) for x in r))
        self.assertEqual(A.check_n1(r, required=len(r))[0], "PASS")
        ok = r[0]
        cases = {
            "shifted_both": dict(ok, retB=list(range(1, 21)), retC=list(range(1, 21)), same_sets=True, G=0.0),
            "missing": dict(ok, retB=list(range(19))),
            "duplicate": dict(ok, retC=[0] + list(range(19))),
            "unequal": dict(ok, retC=list(range(19)) + [25]),
            "nonzero_gain": dict(ok, G=1e-12),
        }
        for name, row in cases.items():
            rows = [ok] * 7 + [row]
            self.assertEqual(A.check_n1(rows, required=8)[0], "INVALID_PIPELINE", name)
        self.assertEqual(A.check_n1([], required=8)[0], "INVALID_PIPELINE")
        self.assertEqual(A.check_n1(r[:-1], required=len(r))[0], "INVALID_PIPELINE")
        self.assertEqual(A.check_n1(r, required=0)[0], "INVALID_PIPELINE")
        self.assertEqual(A.check_n1([ok] * 200)[0], "PASS")          # E1 default requires exactly 200
        self.assertEqual(A.check_n1([ok] * 199)[0], "INVALID_PIPELINE")

    def test_reviewer_stub_ranker_rejected_and_halts_first(self):
        seen = []
        orig_rank, orig_gen = A.ranker, A.generate

        def stub(prefix):
            return {"B": list(range(1, 21)), "C": list(range(1, 21))}

        def gen(fam, g, prefix=A.PREFIX):
            seen.append(fam)
            return orig_gen(fam, g, prefix)
        A.ranker, A.generate = stub, gen
        try:
            res = A.run(prefix=FX, n_groups=3, boot_seed=FX_BOOT)
        finally:
            A.ranker, A.generate = orig_rank, orig_gen
        self.assertEqual(res["N1_check"], "INVALID_PIPELINE")
        self.assertTrue(res["status"].startswith("INVALID_PIPELINE"))
        self.assertEqual(set(seen), {"N1"})                     # no other family generated
        self.assertEqual(res["families"], {})                   # no F verdicts or summaries
        self.assertNotIn("N2_check", res)

    def test_n2_handling(self):
        idx = A.boot_indices(6, n=200, reps=500, seed=FX_BOOT)
        good = [{"G": float(x), "b": int(i % 5 != 0), "c": int(i % 5 != 1)} for i, x in
                enumerate(np.random.default_rng(1).normal(0, 1, 200))]
        st, det = A.check_n2(good, idx)
        self.assertEqual(st, "PASS")
        bad = [dict(r, b=0) for r in good]  # FE_B = 0 -> far from 0.80
        self.assertEqual(A.check_n2(bad, idx)[0], "NEGATIVE_CONTROL_REJECTED")
        shifted = [dict(r, G=r["G"] + 5) for r in good]
        self.assertEqual(A.check_n2(shifted, idx)[0], "NEGATIVE_CONTROL_REJECTED")

    def test_small_end_to_end_fixture_and_fields(self):
        res = A.run(prefix=FX, n_groups=12, boot_seed=FX_BOOT)
        self.assertEqual(res["N1_check"], "PASS")
        for k in ("elapsed_s_perf_counter", "cpu_s_process_time_total",
                  "cscore_t10_elapsed_s_perf_counter", "cscore_t10_cpu_s_process_time"):
            self.assertIn(k, res)
        self.assertEqual(res["epochs_B_C"], 1800)
        self.assertNotIn("verdict", res["families"]["N1"]["t10"])
        self.assertNotIn("verdict", res["families"]["F1"]["t20_descriptive"])
        t = res["families"]["F1"]["t10"]
        for k in ("FE_B_wilson95", "FE_C_wilson95"):
            lo, hi = t[k]; self.assertTrue(0 <= lo <= hi <= 1)
        self.assertEqual(list(res["families"]), ["N1", "F1", "F2", "F3", "F4", "F5", "N2"])

    def test_bootstrap_child_mapping_preserved(self):
        rows = [{"G": float(i), "b": i % 2, "c": (i + 1) % 2, "RB": 0.0, "RC": 0.0, "hash": "x"} for i in range(10)]
        _, idx = A.summarize_family(5, rows, False, FX_BOOT)
        np.testing.assert_array_equal(idx, A.boot_indices(5, n=10, seed=FX_BOOT))

    def test_n2_literal_constants(self):
        self.assertEqual((A.N2_ALPHA_WILSON, A.N2_Q_LO, A.N2_Q_HI), (0.0167, 0.00833, 0.99167))
        self.assertEqual(A.FE_REPORT_ALPHA, 0.05)


class SingleExecution(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.mkdtemp(prefix="armini_marker_")
        self.orig_marker, self.orig_run = A.MARKER_PATH, A.run
        A.MARKER_PATH = os.path.join(self.state, "sub", "AR-MINI-001.marker")
        self.calls = 0

    def tearDown(self):
        A.MARKER_PATH, A.run = self.orig_marker, self.orig_run

    def stub_run(self, fail=False):
        def f(*a, **k):
            self.calls += 1
            if fail:
                raise RuntimeError("simulated failure")
            return {"status": "STUB"}
        return f

    def test_two_destinations_one_entry(self):
        A.run = self.stub_run()
        d1, d2 = os.path.join(self.state, "out1"), os.path.join(self.state, "out2")
        self.assertEqual(A.main(["armini.py", d1]), 0)
        self.assertEqual(A.main(["armini.py", d2]), 2)
        self.assertEqual(self.calls, 1)
        self.assertTrue(os.path.exists(A.MARKER_PATH))
        self.assertFalse(os.path.exists(d2))

    def test_marker_kept_after_failure(self):
        A.run = self.stub_run(fail=True)
        d1, d2 = os.path.join(self.state, "f1"), os.path.join(self.state, "f2")
        with self.assertRaises(RuntimeError):
            A.main(["armini.py", d1])
        self.assertTrue(os.path.exists(A.MARKER_PATH))
        A.run = self.stub_run()
        self.assertEqual(A.main(["armini.py", d2]), 2)
        self.assertEqual(self.calls, 1)

    def test_existing_output_refused_without_reserving(self):
        A.run = self.stub_run()
        self.assertEqual(A.main(["armini.py", self.state]), 2)
        self.assertFalse(os.path.exists(A.MARKER_PATH))
        self.assertEqual(self.calls, 0)

    def test_real_marker_path_untouched(self):
        real = os.path.join(os.path.expanduser("~"), ".sentinel_markers",
                            "AR-MINI-001_%s_I1-C1.marker" % A.PROTOCOL_SHA256[:16])
        self.assertNotEqual(A.MARKER_PATH, real)


if __name__ == "__main__":
    unittest.main(verbosity=1)
