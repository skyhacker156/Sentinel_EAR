"""Fixture tests for ar2.py. Only prefixes beginning 'AR2FIX' and fixture bootstrap seeds are used."""
import copy
import hashlib
import json
import math
import os
import shutil
import sys
import tempfile
import unittest

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ar2 as A  # noqa: E402

FX = "AR2FIX"
FXC = FXD = FXH = FX
FB = (7101, 7102, 7103)          # fixture bootstrap seeds
_TMP = tempfile.mkdtemp(prefix="ar2_test_")
A.CAL_MARKER = os.path.join(_TMP, "cal.marker")  # never the real markers
A.E1_MARKER = os.path.join(_TMP, "e1.marker")
WT3 = {str(t): 3 for t in A.CHECKPOINTS}


def armini_module():
    p = os.path.join(os.path.dirname(HERE), "armini")
    if not os.path.isfile(os.path.join(p, "armini.py")):
        return None
    sys.path.insert(0, p)
    import armini
    return armini


class Generators(unittest.TestCase):
    def test_spawn5_preserves_first_four_children(self):
        s4, s5 = np.random.SeedSequence(99).spawn(4), np.random.SeedSequence(99).spawn(5)
        for a, b in zip(s4, s5[:4]):
            np.testing.assert_array_equal(a.generate_state(4), b.generate_state(4))

    def test_F_families_identical_to_armini(self):
        am = armini_module()
        if am is None:
            self.skipTest("armini not present")
        for fam in A.F_FAMS:
            v1, t1, m1, _ = A.generate(fam, 2, FX)
            v2, t2, m2, _ = am.generate(fam, 2, FX)
            np.testing.assert_array_equal(v1, v2); np.testing.assert_array_equal(t1, t2)

    def test_H1_formula(self):
        v, test, m, tie = A.generate("H1", 4, FX)
        r = A.streams(A.seed_int("H1", 4, FX))
        a = r[0].uniform(0.70, 0.90, 100); tau = np.exp(r[0].uniform(0, math.log(10), 100))
        beta = r[0].uniform(0.5, 1.5, 100); s = r[0].uniform(0, 0.04, 100)
        z = r[2].normal(0, 1, (100, 50)); eta = r[3].normal(0, 0.005, 100)
        i = 7
        for e in (1, 24, 25, 50):
            exp = a[i] - (a[i] - 0.10) * (1 + e / tau[i]) ** (-beta[i]) + (s[i] * (1 - math.exp(-(e - 24) / 3)) if e >= 25 else 0)
            self.assertAlmostEqual(m[i, e - 1], exp, places=12)
            sig = 0.002 + 0.01 * math.exp(-e / 8)
            self.assertAlmostEqual(v[i, e - 1], min(1, max(0, exp + sig * z[i, e - 1])), places=12)
        np.testing.assert_allclose(test, m[:, -1] + eta)
        self.assertIsNone(tie)

    def test_controls_formulas_and_tie_stream(self):
        for fam in ("N1-30", "N2-30"):
            v, test, m, tie = A.generate(fam, 5, FX)
            r = A.streams(A.seed_int(fam, 5, FX))
            L = A.draw_latent(r[0]); ac = r[1].uniform(0.70, 0.90); tc = float(np.exp(r[1].uniform(math.log(2), math.log(20))))
            z = r[2].normal(0, 1, (100, 50))
            c = lambda e: ac - (ac - 0.10) * math.exp(-e / tc)  # noqa: E731
            b = lambda i, e: L["a"][i] - (L["a"][i] - 0.10) * math.exp(-e / L["tau"][i])  # noqa: E731
            for e in (1, 30):
                self.assertAlmostEqual(m[3, e - 1], c(e), places=12)
            for e in (31, 50):
                self.assertAlmostEqual(m[3, e - 1], c(30) + b(3, e) - b(3, 30), places=12)
            if fam == "N1-30":
                self.assertTrue(np.all(v[:, :30] == v[0, :30])); self.assertIsNone(tie)
            else:
                np.testing.assert_allclose(v[:, :30], np.clip(m[:, :30] + 0.01 * z[:, :30], 0, 1))
                r[3].normal(0, 0.005, 100)
                np.testing.assert_array_equal(tie, A.streams(A.seed_int(fam, 5, FX))[4].permutation(100))
            np.testing.assert_allclose(v[:, 30:], np.clip(m[:, 30:] + 0.002 * z[:, 30:], 0, 1))


class Ranking(unittest.TestCase):
    def test_identities_and_C_equals_armini(self):
        v, _, _, _ = A.generate("F3", 1, FX)
        for t in A.CHECKPOINTS:
            p = v[:, :t].copy()
            self.assertEqual(A.retain(p, math.inf), A.top_ids(-p[:, -1]))
        am = armini_module()
        if am is not None:
            np.testing.assert_array_equal(A.scores(v[:, :10].copy(), 3), am.c_score(v[:, :10].copy()))

    def test_ties_lowest_id_and_final_tie_order(self):
        p = np.full((100, 12), 0.4)
        for w in A.GRID:
            self.assertEqual(A.retain(p, w), list(range(20)))
        v50 = np.zeros(100)
        self.assertEqual(A.final_choice(v50, [5, 9, 2]), 2)
        perm = np.arange(100)[::-1]                       # id 99 first in order
        self.assertEqual(A.final_choice(v50, [5, 9, 2], perm), 9)
        self.assertEqual(A.final_choice(v50, range(100), perm), 99)

    def test_concealment(self):
        v, test, _, tie = A.generate("F2", 3, FX)
        aw = A.weights_by_t(WT3)
        r1 = A.evaluate_group(v, test, tie, aw)
        v2 = v.copy(); v2[:, 30:] = 0.123
        for t in A.CHECKPOINTS:
            if t <= 30:
                self.assertEqual(A.ranker(v2[:, :t].copy(), aw[t]), {a: r1["t"][t][a]["ids"] for a in r1["t"][t]})
        with self.assertRaises(ValueError):
            A.ranker(v, aw[10])


class Stats(unittest.TestCase):
    def test_strat_indices_and_bootstrap(self):
        idx = A.strat_indices(FB[0], reps=50, n=8)
        exp = np.random.Generator(np.random.PCG64(np.random.SeedSequence(FB[0]).spawn(1)[0])).integers(0, 8, (50, 5, 8))
        np.testing.assert_array_equal(idx, exp)
        X = np.arange(40, dtype=float).reshape(5, 8)
        b = A.strat_boot(X, idx)
        man = np.array([np.mean([X[f, idx[r, f]].mean() for f in range(5)]) for r in range(50)])
        np.testing.assert_allclose(b, man)

    def test_binomial_minlike(self):
        self.assertAlmostEqual(A.binom_minlike_p(0, 10, 0.5), 2 / 1024)
        self.assertAlmostEqual(A.binom_minlike_p(5, 10, 0.5), 1.0)
        self.assertGreater(A.binom_minlike_p(160, 200, 0.8), 0.5)
        self.assertLess(A.binom_minlike_p(120, 200, 0.8), 0.00625)

    def test_tests_degenerate_structural(self):
        self.assertEqual(A.test_result(np.zeros(10), "lower"), "UNRESOLVED")
        self.assertEqual(A.test_result(np.zeros(10), "lower", structural=True), "STRUCTURAL")
        self.assertEqual(A.test_result(np.linspace(-2, -1, 100), "upper"), "PASS")
        self.assertEqual(A.test_result(np.linspace(1, 2, 100), "lower"), "PASS")

    def test_decision_precedence(self):
        d = A.decide
        self.assertEqual(d("PASS", "PASS", "PASS", True), "CROSSOVER CONFIRMED")
        self.assertEqual(d("PASS", "PASS", "FAIL", True), "DECLINE CONFIRMED, REVERSAL UNRESOLVED")
        self.assertEqual(d("PASS", "PASS", "PASS", False), "INCONCLUSIVE — FE gate blocked")
        self.assertEqual(d("PASS", "UNRESOLVED", "PASS", True), "INCONCLUSIVE")
        self.assertEqual(d("FAIL", "PASS", "PASS", True), "INCONCLUSIVE")

    def test_attribution(self):
        self.assertTrue(A.attribution(math.inf, "PASS", [-5, -1])[0].startswith("baseline selected"))
        self.assertTrue("equals C" in A.attribution(3, "STRUCTURAL", [0, 1])[0])
        both = A.attribution(9, "PASS", [-0.05, -0.01])
        self.assertIn("selected weight 9 outperforms C at t=20", both)
        self.assertIn("selected rule non-inferior to B within 0.10 pp", both)
        self.assertIn("selected rule underperforms B", both)
        self.assertEqual(A.attribution(6, "FAIL", [-1, 1]), ["no claim"])


class Pipeline(unittest.TestCase):
    def test_n1_pass_and_stub_failure_halts_first(self):
        res = A.confirm(WT3, conf_prefix=FXC, ctrl_prefix=FX, n_conf=4, n_ctrl=3, boot_conf=FB[0], boot_n2=FB[1], reps=50)
        self.assertEqual(res["N1_check"], "PASS")
        seen = []
        orig = A._rank

        def stub(p, w):
            out, keys = orig(p, w); out["C"] = list(range(1, 21)); return out, keys

        def gen(f, g, pfx):
            seen.append(f); return A.generate(f, g, pfx)
        A._rank = stub
        try:
            bad = A.confirm(WT3, conf_prefix=FXC, ctrl_prefix=FX, n_conf=4, n_ctrl=3, boot_conf=FB[0], boot_n2=FB[1],
                            reps=50, gen=gen)
        finally:
            A._rank = orig
        self.assertEqual(bad["N1_check"], "INVALID_PIPELINE")
        self.assertEqual(set(seen), {"N1-30"})
        self.assertNotIn("decision", bad)

    def test_n1_requires_count(self):
        self.assertEqual(A.n1_check([], 3)[0], "INVALID_PIPELINE")

    def test_calibration_tie_to_larger_weight(self):
        orig = A.collect

        def flat(fam, prefix, n, arm_w, gen=None):
            rows = orig(fam, prefix, n, arm_w, gen)
            for r in rows:
                for t in r["t"]:
                    for a in r["t"][t]:
                        r["t"][t][a]["test"] = 0.5   # every weight ties at gain 0
            return rows
        A.collect = flat
        try:
            chosen, table, man = A.calibrate(prefix=FXD, n=2)
        finally:
            A.collect = orig
        self.assertTrue(all(math.isinf(w) for w in chosen.values()))
        self.assertEqual(len(man), 64)


class StagesAndMarkers(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="ar2_stage_")
        self.cal_m, self.e1_m = os.path.join(self.d, "c.m"), os.path.join(self.d, "e.m")
        self.orig = (A.calibrate, A.confirm, A.transfer, A.generate)

    def tearDown(self):
        A.calibrate, A.confirm, A.transfer, A.generate = self.orig
        shutil.rmtree(self.d, ignore_errors=True)

    def _seal(self):
        A.calibrate = lambda: ({str(t): 3 for t in A.CHECKPOINTS}, {}, "0" * 64)
        out = os.path.join(self.d, "cal")
        self.assertEqual(A.cmd_cal(out, marker=self.cal_m), 0)
        p = os.path.join(out, "AR2_CAL_SEAL.json")
        return p, A.file_sha(p)

    def test_cal_single_use(self):
        self._seal()
        self.assertEqual(A.cmd_cal(os.path.join(self.d, "cal2"), marker=self.cal_m), 2)

    def test_e1_rejects_bad_seals(self):
        p, h = self._seal()
        self.assertEqual(A.cmd_e1(p, "f" * 64, os.path.join(self.d, "o1"), marker=self.e1_m), 2)
        self.assertEqual(A.cmd_e1(os.path.join(self.d, "missing.json"), h, os.path.join(self.d, "o2"), marker=self.e1_m), 2)
        with open(p) as f:
            s = json.load(f)
        s["code_sha256"] = "0" * 64
        p2 = os.path.join(self.d, "seal2.json")
        with open(p2, "w") as f:
            json.dump(s, f)
        self.assertEqual(A.cmd_e1(p2, A.file_sha(p2), os.path.join(self.d, "o3"), marker=self.e1_m), 2)
        self.assertFalse(os.path.exists(self.e1_m))      # no marker consumed by refusals

    def test_e1_single_use_and_confirmation_sealed_before_h1(self):
        p, h = self._seal()
        order = []

        def conf(wt):
            order.append("confirm")
            return {"status": "CONFIRMATION_SEALED", "decision": "CROSSOVER CONFIRMED"}

        def tr(c, wt):
            order.append("h1")
            self.assertTrue(os.path.isfile(os.path.join(self.d, "e1a", "AR2_CONFIRMATION.json")))
            self.assertTrue(os.path.isfile(os.path.join(self.d, "e1a", "AR2_CONFIRMATION.json.sha256")))
            return {"transfer": "UNRESOLVED"}
        A.confirm, A.transfer = conf, tr
        self.assertEqual(A.cmd_e1(p, h, os.path.join(self.d, "e1a"), marker=self.e1_m), 0)
        self.assertEqual(order, ["confirm", "h1"])
        self.assertEqual(A.cmd_e1(p, h, os.path.join(self.d, "e1b"), marker=self.e1_m), 2)
        self.assertEqual(order, ["confirm", "h1"])

    def test_transfer_skipped_without_qualified_decline(self):
        called = []
        A.generate = lambda *a: called.append(a)
        r = A.transfer({"decision": "INCONCLUSIVE"}, WT3)
        self.assertEqual(r["transfer"], "UNRESOLVED"); self.assertFalse(called)

    def test_small_end_to_end_fixture(self):
        res = A.confirm(WT3, conf_prefix=FXC, ctrl_prefix=FX, n_conf=6, n_ctrl=4, boot_conf=FB[0], boot_n2=FB[1], reps=200)
        self.assertEqual(res["status"], "CONFIRMATION_SEALED")
        self.assertEqual(res["tests"]["T4"], "STRUCTURAL")       # w20 = 3 -> D = C
        h = A.transfer({"decision": "CROSSOVER CONFIRMED"}, WT3, hold_prefix=FXH, n=6, boot=FB[2], reps=200)
        self.assertIn(h["transfer"], ("AGREES", "DISAGREES", "UNRESOLVED"))

    def test_real_markers_untouched(self):
        self.assertTrue(A.CAL_MARKER.startswith(_TMP) and A.E1_MARKER.startswith(_TMP))


class C1Corrections(unittest.TestCase):
    """AR-MINI-002-I1-C1 regression fixtures."""

    @classmethod
    def setUpClass(cls):
        aw = A.weights_by_t({str(t): 9 for t in A.CHECKPOINTS})
        cls.good = A.collect("N1-30", FX, 3, aw)

    def fresh(self):
        return copy.deepcopy(self.good)

    def test_n1_good_passes(self):
        self.assertEqual(A.n1_check(self.fresh(), 3)[0], "PASS")

    def test_n1_missing_arm_at_one_checkpoint(self):
        rows = self.fresh(); del rows[1]["t"][18]["D"]
        st, det = A.n1_check(rows, 3)
        self.assertEqual(st, "INVALID_PIPELINE"); self.assertEqual(det["bad"][0][2], "arms")

    def test_n1_missing_checkpoint(self):
        rows = self.fresh(); del rows[0]["t"][30]
        self.assertEqual(A.n1_check(rows, 3)[0], "INVALID_PIPELINE")

    def test_n1_extra_arm(self):
        rows = self.fresh(); rows[2]["t"][10]["E"] = dict(rows[2]["t"][10]["B"])
        self.assertEqual(A.n1_check(rows, 3)[0], "INVALID_PIPELINE")

    def test_n1_wrong_ids_and_nonzero_gain(self):
        rows = self.fresh(); rows[0]["t"][6]["C"]["ids"] = list(range(1, 21))
        self.assertEqual(A.n1_check(rows, 3)[0], "INVALID_PIPELINE")
        rows = self.fresh(); rows[0]["t"][20]["D"]["test"] += 1e-12
        self.assertEqual(A.n1_check(rows, 3)[0], "INVALID_PIPELINE")
        rows = self.fresh(); del rows[0]["t"][12]["B"]["test"]
        self.assertEqual(A.n1_check(rows, 3)[0], "INVALID_PIPELINE")

    def test_n1_row_count(self):
        self.assertEqual(A.n1_check(self.fresh()[:2], 3)[0], "INVALID_PIPELINE")

    def test_seed_labels_exact(self):
        self.assertEqual(A.seed_int("N2-30", 7, FX),
                         int.from_bytes(hashlib.sha256(b"AR2FIX|N2-30|7").digest()[:8], "big"))
        bad = [("N1_30", 1, FX), ("F1", 1, "AR2FIX-CONF"), ("H1", 1, "AR2CONF"), ("F1", 1, "AR2HOLD"),
               ("F1", 1, "AR2CTRL"), ("N1-30", 1, "AR2DEV"), ("F1", 0, FX), ("F1", 101, "AR2DEV"),
               ("F1", "1", FX), ("F1", 201, "AR2CONF")]
        for k, g, pfx in bad:
            with self.assertRaises(ValueError):
                A.generate(k, g, pfx)           # refused before any seed is derived

    def test_diagnostics_clipping_and_final_ties(self):
        v = np.full((100, 50), 0.5); v[:, 10:] = 0.6
        v[0, 2] = 1.0; v[1, 3] = 0.0; v[2, 40] = 1.0                 # 2 inside t=10, 1 after
        v[5, 49] = v[7, 49] = 0.9                                     # top v50 tie
        r = A.evaluate_group(v, np.zeros(100), None, A.weights_by_t(WT3))
        self.assertEqual(r["diag"][10]["clipped_in_prefix"], 2)
        self.assertEqual(r["diag"][10]["clipped_after_cutoff"], 1)
        self.assertTrue(r["final_tie"])
        for t in A.CHECKPOINTS:
            self.assertEqual(sorted(r["t"][t]), ["B", "C", "D"])
            self.assertEqual(sorted(r["diag"][t]["score_sd"]), ["B", "C", "D"])

    def test_family_summary_and_flags(self):
        sm = A.summarize(self.good)
        self.assertEqual(sorted(sm["t"]), sorted(str(t) for t in A.CHECKPOINTS))
        for t, d in sm["t"].items():
            self.assertEqual(sorted(d["arms"]), ["B", "C", "D"])
            for a in "BCD":
                self.assertEqual(d["arms"][a]["retention_tie_share"], 1.0)   # N1 prefix fully tied
            self.assertEqual(d["clipped_in_prefix_total"], 0)
            self.assertEqual("TIE_SENSITIVE" in d, int(t) in A.PRIMARY)
            if int(t) in A.PRIMARY:
                self.assertTrue(d["TIE_SENSITIVE"])

    def test_confirmation_reports_sections_6_and_8(self):
        A.timing_reset()
        res = A.confirm(WT3, conf_prefix=FX, ctrl_prefix=FX, n_conf=4, n_ctrl=3, boot_conf=FB[0], boot_n2=FB[1], reps=100)
        self.assertEqual(sorted(res["diagnostics"]), sorted(list(A.F_FAMS) + ["N1-30", "N2-30"]))
        self.assertEqual(sorted(res["family_estimates_pp"]), sorted(A.F_FAMS))
        for k in ("SMALL_CHANGE_MARGIN", "TIE_SENSITIVE_pooled", "TIE_SENSITIVE_by_family", "C10_FE_gate_pass",
                  "D20_FE_gate_pass", "N1_check", "N2_check"):
            self.assertIn(k, res["threshold_flags"])
        tr = A.timing_report()
        for t in A.CHECKPOINTS:
            for arm in "CD":
                self.assertGreater(tr["score_%s_t%d" % (arm, t)]["calls"], 0)
                self.assertIn("process_time_s", tr["score_%s_t%d" % (arm, t)])
        for k in ("generate_N1-30", "generate_N2-30", "generate_F1", "generate_F5", "bootstrap", "evaluate_total",
                  "evaluation_bookkeeping_excl_scoring"):
            self.assertIn(k, tr)
        self.assertEqual(tr["score_C_t10"]["calls"], 3 + 3 + 5 * 4)

    def test_h1_diagnostics_and_timing(self):
        A.timing_reset()
        h = A.transfer({"decision": "DECLINE CONFIRMED, REVERSAL UNRESOLVED"}, WT3, hold_prefix=FX, n=4, boot=FB[2], reps=100)
        self.assertTrue(h["C10_FE_gate"]["reported_separately"])
        self.assertEqual(h["diagnostics"]["n_groups"], 4)
        self.assertIn("generate_H1", A.timing_report())

    def test_calibration_timing(self):
        A.timing_reset()
        A.calibrate(prefix=FX, n=1)
        tr = A.timing_report()
        self.assertIn("calibration_total", tr)
        self.assertIn("score_D15_t20", tr)


if __name__ == "__main__":
    unittest.main(verbosity=1)
