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


class C2Manifest(unittest.TestCase):
    """AR-MINI-002-I1-C2 blocker 1: the manifest authenticates the calibration inputs."""

    def _cal(self, edit=None, gen=None, n=2):
        """Calibrate on AR2FIX; edit(fam, rows) may alter rows after the retention seal."""
        orig, kept = A.collect, {}

        def col(fam, prefix, k, arm_w, g=None):
            rows = orig(fam, prefix, k, arm_w, g)
            if edit:
                edit(fam, rows)
            kept[fam] = rows
            return rows
        A.collect = col
        try:
            return A.calibrate(prefix=FX, n=n, gen=gen) + (kept,)
        finally:
            A.collect = orig

    @staticmethod
    def _flat(fam, rows, offs=(0.0, 0.0), only=None):
        for r, o in zip(rows, offs):
            for t in r["t"]:
                for a in r["t"][t]:
                    r["t"][t][a]["test"] = 0.5 + (o if a != "B" and (only is None or fam == only) else 0.0)

    def test_deterministic_and_independent_reconstruction(self):
        c1, t1, m1, kept = self._cal()
        c2, t2, m2, _ = self._cal()
        self.assertEqual((c1, t1, m1), (c2, t2, m2))
        recs = []
        for f in ("F1", "F2", "F3", "F4", "F5"):
            for g in (1, 2):
                for t in (6, 10, 12, 15, 18, 20, 30):
                    x = kept[f][g - 1]; b = x["t"][t]["B"]["test"]
                    ws = [[str(w), x["t"][t]["D%d" % w]["test"].hex(), (100.0 * (x["t"][t]["D%d" % w]["test"] - b)).hex()]
                          for w in (1, 2, 3, 4, 6, 9, 15)] + [["inf", b.hex(), (0.0).hex()]]
                    recs.append({"family": f, "group": g, "checkpoint": t, "retention_seal": x["seal"], "test_B": b.hex(),
                                 "weights": ws})
        doc = {"schema": "AR2-DEV-MANIFEST-1", "prefix": FX, "groups_per_family": 2, "families": ["F1", "F2", "F3", "F4", "F5"],
               "checkpoints": [6, 10, 12, 15, 18, 20, 30], "grid": ["1", "2", "3", "4", "6", "9", "15", "inf"], "records": recs}
        self.assertEqual(m1, hashlib.sha256(json.dumps(doc, sort_keys=True, separators=(",", ":")).encode()).hexdigest())

    def test_offsetting_group_gains_change_manifest_not_means(self):
        d = 1 / 64                                         # exact in binary, so pooled means are identical
        base = self._cal(lambda f, r: self._flat(f, r))
        pair = self._cal(lambda f, r: self._flat(f, r, (d, -d)))
        swap = self._cal(lambda f, r: self._flat(f, r, (-d, d)))
        other = self._cal(lambda f, r: self._flat(f, r, (d, -d), only="F4"))
        for x in (pair, swap, other):
            self.assertEqual(base[0], x[0]); self.assertEqual(base[1], x[1])          # weights and table equal
            for f in A.F_FAMS:                                                        # retention seals equal
                self.assertEqual([r["seal"] for r in base[3][f]], [r["seal"] for r in x[3][f]])
        self.assertEqual(len({base[2], pair[2], swap[2], other[2]}), 4)

    def test_fixed_prefix_changed_test_values(self):
        def gen(f, g, p):
            v, test, m, tie = A.generate(f, g, p)
            return v, (test[::-1].copy() if (f, g) == ("F2", 1) else test), m, tie
        a, b = self._cal(), self._cal(gen=gen)
        self.assertEqual([r["seal"] for r in a[3]["F2"]], [r["seal"] for r in b[3]["F2"]])
        self.assertNotEqual(a[2], b[2])

    def test_single_weight_and_B_shift_are_bound(self):
        base = self._cal(lambda f, r: self._flat(f, r))

        def one(f, rows):
            self._flat(f, rows)
            if f == "F5":
                rows[1]["t"][30]["D15"]["test"] = float(np.nextafter(0.5, 0))        # one ulp, one weight

        def shift(f, rows):
            self._flat(f, rows)
            for a in rows[0]["t"][6]:
                rows[0]["t"][6][a]["test"] = 0.75                                     # gains stay 0, inputs differ
        self.assertNotEqual(base[2], self._cal(one)[2])
        self.assertNotEqual(base[2], self._cal(shift)[2])

    def test_load_seal_requires_manifest(self):
        d = tempfile.mkdtemp(prefix="ar2_seal_")
        try:
            good = {"protocol_sha256": A.PROTOCOL_SHA256, "code_sha256": A.code_sha(), "weights": dict(WT3),
                    "dev_manifest_sha256": "ab" * 32, "dev_manifest_schema": "AR2-DEV-MANIFEST-1"}

            def load(**kw):
                s = {k: v for k, v in dict(good, **kw).items() if v is not None}
                p = os.path.join(d, "s.json"); h = A.write_json(p, s)
                return A.load_seal(p, h), p, h
            self.assertIsNone(load()[0][1])
            mk = os.path.join(d, "e1.m")
            for kw in ({"dev_manifest_sha256": None}, {"dev_manifest_sha256": ""}, {"dev_manifest_sha256": "AB" * 32},
                       {"dev_manifest_sha256": "ab" * 32 + "\n"}, {"dev_manifest_sha256": 7},
                       {"dev_manifest_schema": None}, {"dev_manifest_schema": "other"}):
                (w, why), p, h = load(**kw)
                self.assertIsNone(w); self.assertIn("manifest", why)
                self.assertEqual(A.cmd_e1(p, h, os.path.join(d, "o"), marker=mk), 2)
            self.assertFalse(os.path.exists(mk)); self.assertFalse(os.path.exists(os.path.join(d, "o")))
        finally:
            shutil.rmtree(d, ignore_errors=True)


def ones(k, n=200):
    x = np.zeros(n, dtype=np.int64); x[:k] = 1
    return x


class C2Gate(unittest.TestCase):
    """AR-MINI-002-I1-C2 blocker 2: exact inclusive FE gates for C10, D20 and H1."""

    @staticmethod
    def _idx(n_fam=None):
        """100 resamples: ten identity, ninety replacing index 0 by 199 (in each family)."""
        i = np.tile(np.arange(200), (100, n_fam, 1) if n_fam else (100, 1))
        i[10:, ..., 0] = 199
        return i

    def test_exact_quantile_and_adjacent_counts(self):
        T = A.fe_gate_totals
        r = T([15] * 90 + [20] * 10, 20, 1000)
        self.assertEqual((r["pass"], r["upper95"], r["observed_diff"], r["failure_type"]), (True, 0.02, 0.02, None))
        self.assertEqual(T([15] * 90 + [19] * 10, 19, 1000)["pass"], True)
        r = T([15] * 90 + [21] * 10, 21, 1000)
        self.assertEqual((r["pass"], r["failure_type"]), (False, "observed_breach"))
        r = T([15] * 90 + [21] * 10, 20, 1000)              # observed exactly 0.02 is not a breach
        self.assertEqual((r["pass"], r["failure_type"]), (False, "uncertain_bound"))
        r = T([20] * 95 + [21] * 5, 20, 1000)               # position 94.05: 20.05/1000, smallest step above
        self.assertEqual((r["pass"], r["exact"]["upper95_total_x20"]), (False, 401))
        self.assertTrue(T([19] * 95 + [20] * 5, 20, 1000)["pass"])
        self.assertTrue(T([4] * 100, 4, 200)["pass"]); self.assertFalse(T([5] * 100, 5, 200)["pass"])
        self.assertTrue(T([-3] * 100, -3, 200)["pass"])

    def test_matches_numpy_linear_quantile(self):
        rng = np.random.default_rng(FB[0])
        for reps in (1, 2, 21, 100, 777, 10000):
            x = rng.integers(-30, 60, reps)
            self.assertAlmostEqual(A.fe_gate_totals(x, 0, 1000)["upper95"], float(np.quantile(x, 0.95)) / 1000, places=12)

    def test_totals_match_family_mean_bootstrap_and_reject_floats(self):
        rng = np.random.default_rng(FB[1])
        D = rng.integers(-1, 2, (5, 8)); idx = A.strat_indices(FB[0], reps=50, n=8)
        np.testing.assert_allclose(A.fe_boot_totals(D, idx) / 40, A.strat_boot(D.astype(float), idx), atol=1e-15)
        with self.assertRaises(TypeError):
            A.fe_boot_totals(D.astype(float), idx)

    def _confirm(self, c10=(1, 1, 7, 7, 4), d20=(1, 1, 7, 7, 4)):
        """Otherwise confirmed crossover with prescribed paired FE vectors."""
        aw = A.weights_by_t({str(t): 9 for t in A.CHECKPOINTS})
        real, tmpl = A.collect, A.collect("F1", FX, 1, aw)[0]
        saved = (A.collect, A.strat_indices, A.n2_check)

        def col(fam, prefix, n, arm_w, gen=None):
            if fam not in A.F_FAMS:
                return real(fam, prefix, 3, arm_w, gen)
            f, rows = A.F_FAMS.index(fam), []
            fe = {("C", 10): ones(c10[f]), ("D", 20): ones(d20[f])}
            for g in range(200):
                r = dict(tmpl, t={t: {a: dict(tmpl["t"][t][a], fe=0, test=0.5) for a in A.ARMS} for t in A.CHECKPOINTS})
                r["t"][10]["C"]["test"] = 0.51 + g * 1e-5
                r["t"][20]["C"]["test"] = 0.49 - g * 1e-5
                for (a, t), x in fe.items():
                    r["t"][t][a]["fe"] = int(x[g])
                rows.append(r)
            return rows
        A.collect = col
        A.strat_indices = lambda *a, **k: self._idx(5)
        A.n2_check = lambda *a, **k: ("PASS", {})
        try:
            return A.confirm({str(t): 9 for t in A.CHECKPOINTS}, conf_prefix=FX, ctrl_prefix=FX, n_conf=200, n_ctrl=3,
                             boot_conf=FB[0], boot_n2=FB[1], reps=100)
        finally:
            A.collect, A.strat_indices, A.n2_check = saved

    def test_confirmation_equality_passes_c10_and_d20(self):
        r = self._confirm()
        self.assertEqual([r["tests"][k] for k in ("T1", "T2", "T3")], ["PASS"] * 3)
        for g in ("C10_FE_gate", "D20_FE_gate"):
            self.assertEqual((r[g]["pass"], r[g]["upper95"], r[g]["observed_diff"]), (True, 0.02, 0.02))
        self.assertEqual(r["decision"], "CROSSOVER CONFIRMED")
        self.assertTrue(r["threshold_flags"]["C10_FE_gate_pass"] and r["threshold_flags"]["D20_FE_gate_pass"])

    def test_confirmation_adjacent_counts(self):
        r = self._confirm(c10=(1, 1, 7, 7, 5), d20=(1, 1, 7, 7, 3))              # C10 21/1000, D20 19/1000
        self.assertEqual(r["decision"], "INCONCLUSIVE — FE gate blocked")
        self.assertEqual(r["C10_FE_gate"]["failure_type"], "observed_breach"); self.assertTrue(r["D20_FE_gate"]["pass"])
        r = self._confirm(c10=(1, 1, 7, 7, 3), d20=(1, 1, 7, 7, 5))              # and the reverse
        self.assertEqual(r["decision"], "CROSSOVER CONFIRMED")
        self.assertTrue(r["C10_FE_gate"]["pass"]); self.assertFalse(r["D20_FE_gate"]["pass"])

    def test_h1_equality_and_adjacent(self):
        aw = A.weights_by_t(WT3)
        tmpl = A.collect("H1", FX, 1, aw)[0]
        saved = (A.collect, A.group_indices)
        A.group_indices = lambda *a, **k: self._idx()
        try:
            for k, ok, verdict in ((3, True, "AGREES"), (4, True, "AGREES"), (5, False, "UNRESOLVED")):
                def col(fam, prefix, n, arm_w, gen=None, k=k):
                    rows = []
                    for g in range(200):
                        r = dict(tmpl, t={t: {a: dict(tmpl["t"][t][a], fe=0, test=0.5) for a in A.ARMS} for t in A.CHECKPOINTS})
                        r["t"][10]["C"].update(fe=int(g < k)); r["t"][20]["C"]["test"] = 0.49 - g * 1e-5
                        rows.append(r)
                    return rows
                A.collect = col
                h = A.transfer({"decision": "CROSSOVER CONFIRMED"}, WT3, hold_prefix=FX, n=200, boot=FB[2], reps=100)
                self.assertEqual((h["C10_FE_gate"]["pass"], h["C10_FE_gate"]["upper95"], h["transfer"]), (ok, k / 200, verdict))
        finally:
            A.collect, A.group_indices = saved


class C2N1Terminal(unittest.TestCase):
    """AR-MINI-002-I1-C2 blocker 3: every N1-30 failure publishes a hashed INVALID_PIPELINE."""

    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="ar2_n1_")
        self.saved = (A.collect, A.confirm, A.transfer)
        self.real_confirm, self.seen = A.confirm, []

    def tearDown(self):
        A.collect, A.confirm, A.transfer = self.saved
        shutil.rmtree(self.d, ignore_errors=True)

    def _run(self, edit):
        """Drive cmd_e1 itself (temporary marker, AR2FIX) with N1-30 rows malformed by edit(rows)."""
        real = self.saved[0]

        def col(fam, prefix, n, arm_w, gen=None):
            self.seen.append(fam)
            return edit(real(fam, prefix, n, arm_w, gen))
        A.collect = col
        A.confirm = lambda wt: self.real_confirm(wt, conf_prefix=FX, ctrl_prefix=FX, n_conf=3, n_ctrl=3,
                                                 boot_conf=FB[0], boot_n2=FB[1], reps=20)
        A.transfer = lambda *a, **k: self.fail("H1 reached after INVALID_PIPELINE")
        seal = os.path.join(self.d, "seal.json")
        h = A.write_json(seal, {"protocol_sha256": A.PROTOCOL_SHA256, "code_sha256": A.code_sha(), "weights": dict(WT3),
                                "dev_manifest_sha256": "ab" * 32, "dev_manifest_schema": "AR2-DEV-MANIFEST-1"})
        out, mk = os.path.join(self.d, "out"), os.path.join(self.d, "m")
        self.assertEqual(A.cmd_e1(seal, h, out, marker=mk), 0)
        p = os.path.join(out, "AR2_CONFIRMATION.json")
        with open(p + ".sha256") as f:
            self.assertEqual(f.read().split()[0], A.file_sha(p))
        with open(p, encoding="utf-8") as f:
            r = json.load(f)
        self.assertEqual(r["N1_check"], "INVALID_PIPELINE")
        self.assertEqual(r["status"], "INVALID_PIPELINE: halted after N1-30")
        self.assertNotIn("decision", r); self.assertEqual(set(self.seen), {"N1-30"})
        self.assertEqual((r["cal_seal_sha256"], r["code_sha256"]), (h, A.code_sha()))
        self.assertEqual(sorted(os.listdir(out)), ["AR2_CONFIRMATION.json", "AR2_CONFIRMATION.json.sha256"])
        before = A.file_sha(p)                                                # no rerun, first result preserved
        self.assertEqual(A.cmd_e1(seal, h, os.path.join(self.d, "again"), marker=mk), 2)
        self.assertEqual(len(self.seen), 1); self.assertEqual(A.file_sha(p), before)
        self.assertFalse(os.path.exists(os.path.join(self.d, "again")))
        return r

    def test_missing_D_at_checkpoint_18(self):
        def e(rows):
            del rows[1]["t"][18]["D"]; return rows
        self.assertEqual(self._run(e)["N1_detail"]["bad"], [[2, 18, "arms", ["B", "C"]]])

    def test_missing_checkpoint_and_mixed_keys(self):
        def e(rows):
            rows[0]["t"]["30"] = rows[0]["t"].pop(30); rows[1]["t"][10][7] = {}; return rows
        bad = self._run(e)["N1_detail"]["bad"]
        self.assertEqual([b[:2] for b in bad], [[1, "checkpoints"], [2, 10]])

    def test_malformed_cells(self):
        def e(rows):
            rows[0]["t"][6]["C"] = None; rows[0]["t"][10]["D"]["ids"] = np.arange(20)
            rows[1]["t"] = None; rows[2]["t"][20] = []
            rows[0]["t"][12]["D"]["test"] = float("nan")
            for a in "BCD":
                rows[0]["t"][15][a]["test"] = "0.5"
            return rows
        bad = self._run(e)["N1_detail"]["bad"]
        for x in ([1, 6, "C", "ids"], [1, 6, "C", "gain"], [1, 10, "D", "ids"], [1, 12, "D", "gain"], [1, 15, "B", "gain"],
                  [2, "checkpoints", None], [3, 20, "arms", None]):
            self.assertIn(x, bad)

    def test_wrong_ids_and_row_count(self):
        def e(rows):
            rows[2]["t"][30]["B"]["ids"] = list(range(1, 21)); return rows
        self.assertEqual(self._run(e)["N1_detail"]["bad"], [[3, 30, "B", "ids"]])

    def test_short_rows(self):
        self.assertEqual(self._run(lambda rows: rows[:2])["N1_detail"]["rows"], 2)

    def test_exception_while_collecting(self):
        def e(rows):
            raise KeyError("D")
        self.assertEqual(self._run(e)["N1_detail"]["exception"], {"step": "collect", "type": "KeyError", "message": "'D'"})

    def test_missing_diagnostics_after_exact_rows(self):
        def e(rows):
            del rows[0]["diag"]; return rows
        self.assertEqual(self._run(e)["N1_detail"]["exception"]["step"], "diagnostics")


class C3Terminal(unittest.TestCase):
    """AR-MINI-002-I1-C3: section 9 terminal records. Fault injection with stubs; no fixture depends on another."""

    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="ar2_c3_")
        self.m, self.out = os.path.join(self.d, "mk", "x.marker"), os.path.join(self.d, "out")
        self.names = ("calibrate", "confirm", "transfer", "collect", "write_json", "_write_partial", "reserve", "say")
        self.saved = {n: getattr(A, n) for n in self.names}
        self.calls = []
        A.calibrate = self._stub("cal", ({str(t): 3 for t in A.CHECKPOINTS}, {}, "ab" * 32))
        A.confirm = lambda wt: (self.calls.append("confirm"),
                                {"status": "CONFIRMATION_SEALED", "decision": "CROSSOVER CONFIRMED"})[1]
        A.transfer = self._stub("h1", {"transfer": "AGREES"})

    def tearDown(self):
        for n, f in self.saved.items():
            setattr(A, n, f)
        shutil.rmtree(self.d, ignore_errors=True)

    def _stub(self, name, value):
        def f(*a, **k):
            self.calls.append(name)
            return dict(value) if isinstance(value, dict) else value
        return f

    def _boom(self, exc=RuntimeError("injected")):
        def f(*a, **k):
            self.calls.append("boom"); raise exc
        return f

    def _fail_write(self, part, exc=OSError(28, "No space left on device")):
        """Storage fault for every partial file whose name contains part."""
        real = self.saved["_write_partial"]

        def f(path, data):
            if part in os.path.basename(path):
                with open(path, "wb") as h:
                    h.write(data[:5])
                raise exc
            return real(path, data)
        return f

    def _cal(self, out=None):
        return A.cmd_cal(out or self.out, marker=self.m)

    def _e1(self, out=None):
        p = os.path.join(self.d, "seal.json")
        if not os.path.exists(p):
            self.saved["write_json"](p, {"protocol_sha256": A.PROTOCOL_SHA256, "code_sha256": A.code_sha(), "weights": dict(WT3),
                                         "dev_manifest_sha256": "ab" * 32, "dev_manifest_schema": "AR2-DEV-MANIFEST-1"})
        self.seal_sha = A.file_sha(p)
        return A.cmd_e1(p, self.seal_sha, out or self.out, marker=self.m)

    def _record(self, stage, phase, etype, path=None):
        p = path or os.path.join(self.out, "AR2_TERMINAL_ERROR.json")
        with open(p + ".sha256") as f:
            self.assertEqual(f.read(), "%s  %s\n" % (A.file_sha(p), os.path.basename(p)))
        with open(p, encoding="utf-8") as f:
            r = json.load(f)
        self.assertEqual((r["record_type"], r["stage"], r["phase"], r["error"]["type"]), ("EXECUTION_FAILURE", stage, phase, etype))
        self.assertEqual((r["marker_consumed"], r["rerun_permitted"], r["scientific_result"]), (True, False, None))
        self.assertEqual((r["protocol_sha256"], r["code_sha256"]), (A.PROTOCOL_SHA256, A.code_sha()))
        self.assertFalse({"decision", "transfer", "status", "tests"} & set(r))
        self.assertTrue(os.path.isfile(self.m))
        if stage == "E1":
            self.assertEqual(r["cal_seal_sha256"], self.seal_sha)
        return r

    def _no_retry(self, run):
        n, before = len(self.calls), self._tree()
        self.assertEqual(run(os.path.join(self.d, "again")), 2)
        self.assertEqual(len(self.calls), n); self.assertEqual(self._tree(), before)

    def _tree(self):
        return {os.path.join(r, f): A.file_sha(os.path.join(r, f)) for r, _, fs in os.walk(self.d) for f in fs}

    def test_cal_failure(self):
        A.calibrate = self._boom()
        self.assertEqual(self._cal(), 3)
        r = self._record("CAL", "calibration", "RuntimeError")
        self.assertEqual((r["error"]["message"], r["published_results"]), ("injected", {})); self.assertNotIn("confirmation", r)
        self.assertEqual(sorted(os.listdir(self.out)), ["AR2_TERMINAL_ERROR.json", "AR2_TERMINAL_ERROR.json.sha256"])
        self._no_retry(self._cal)

    def test_cal_seal_write_failure_leaves_no_partial_seal(self):
        for part in ("AR2_CAL_SEAL.json.partial", "AR2_CAL_SEAL.json.sha256.partial"):
            with self.subTest(part):
                self.m = os.path.join(self.d, part, "m"); self.out = os.path.join(self.d, "o" + part)
                A._write_partial = self._fail_write(part)
                self.assertEqual(self._cal(), 3)
                self.assertEqual(self._record("CAL", "calibration_seal", "OSError")["published_results"], {})
                self.assertEqual(len(os.listdir(self.out)), 2)

    def test_operator_interrupt_and_exit(self):
        for i, exc in enumerate((KeyboardInterrupt(), SystemExit(0), MemoryError())):
            with self.subTest(type(exc).__name__):
                self.m = os.path.join(self.d, "m%d" % i); self.out = os.path.join(self.d, "o%d" % i)
                A.calibrate = self._boom(exc)
                self.assertEqual(self._cal(), 3); self._record("CAL", "calibration", type(exc).__name__)

    def test_e1_post_n1_failure_through_real_confirm(self):
        real, conf = self.saved["collect"], self.saved["confirm"]
        A.confirm = lambda wt: conf(wt, conf_prefix=FX, ctrl_prefix=FX, n_conf=2, n_ctrl=2, boot_conf=FB[0], boot_n2=FB[1], reps=20)
        for i, bad in enumerate(("N2-30", "F3")):
            with self.subTest(bad):
                self.m = os.path.join(self.d, "m%d" % i); self.out = os.path.join(self.d, "o%d" % i)

                def col(fam, *a, **k):
                    if fam == bad:
                        raise ZeroDivisionError("injected in " + fam)
                    return real(fam, *a, **k)
                A.collect = col
                self.assertEqual(self._e1(), 3)
                r = self._record("E1", "confirmation", "ZeroDivisionError")
                self.assertEqual((r["confirmation"], r["h1_transfer"]), ("NOT PUBLISHED", "NOT AVAILABLE - EXECUTION_FAILURE"))
                self.assertFalse(os.path.exists(os.path.join(self.out, "AR2_CONFIRMATION.json")))
                self.assertNotIn("h1", self.calls); self._no_retry(self._e1)

    def test_n1_error_stays_invalid_pipeline_but_interrupt_is_execution_failure(self):
        conf = self.saved["confirm"]
        A.confirm = lambda wt: conf(wt, conf_prefix=FX, ctrl_prefix=FX, n_conf=2, n_ctrl=2, boot_conf=FB[0], boot_n2=FB[1], reps=20)
        A.collect = self._boom(KeyError("D"))
        self.assertEqual(self._e1(), 0)
        with open(os.path.join(self.out, "AR2_CONFIRMATION.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["N1_check"], "INVALID_PIPELINE")
        self.assertFalse(os.path.exists(os.path.join(self.out, "AR2_TERMINAL_ERROR.json")))
        self.m, self.out = os.path.join(self.d, "m2"), os.path.join(self.d, "o2")
        A.collect = self._boom(KeyboardInterrupt())
        self.assertEqual(self._e1(), 3); self._record("E1", "confirmation", "KeyboardInterrupt")

    def test_confirmation_write_failure(self):
        A._write_partial = self._fail_write("AR2_CONFIRMATION.json.sha256")
        self.assertEqual(self._e1(), 3)
        self.assertEqual(self._record("E1", "confirmation_seal", "OSError")["confirmation"], "NOT PUBLISHED")
        self.assertEqual(len(os.listdir(self.out)), 2); self.assertNotIn("h1", self.calls)

    def test_h1_failures_preserve_sealed_confirmation(self):
        p = lambda: os.path.join(self.out, "AR2_CONFIRMATION.json")  # noqa: E731
        snap = {}

        def boom(*a, **k):
            snap["h"] = A.file_sha(p()); raise FloatingPointError("injected")
        for i, phase in enumerate(("h1_transfer", "h1_seal")):
            with self.subTest(phase):
                self.m = os.path.join(self.d, "m%d" % i); self.out = os.path.join(self.d, "o%d" % i)
                if phase == "h1_transfer":
                    A.transfer = boom
                else:
                    A.transfer = lambda *a, **k: (snap.update(h=A.file_sha(p())), {"transfer": "AGREES"})[1]
                    A._write_partial = self._fail_write("AR2_H1_TRANSFER.json")
                self.assertEqual(self._e1(), 3)
                r = self._record("E1", phase, "FloatingPointError" if phase == "h1_transfer" else "OSError")
                self.assertEqual((r["confirmation"], r["h1_transfer"]), ("STANDS AS SEALED", "NOT AVAILABLE - EXECUTION_FAILURE"))
                self.assertEqual(r["published_results"], {"AR2_CONFIRMATION.json": {"sha256": snap["h"], "sidecar_matches": True}})
                self.assertEqual(A.file_sha(p()), snap["h"])
                with open(p(), encoding="utf-8") as f:
                    self.assertEqual(json.load(f)["decision"], "CROSSOVER CONFIRMED")
                self.assertFalse(os.path.exists(os.path.join(self.out, "AR2_H1_TRANSFER.json")))
                self._no_retry(self._e1)

    def test_fallback_beside_marker(self):
        with open(os.path.join(self.d, "file"), "w"):
            pass
        self.out = os.path.join(self.d, "file", "out")                 # directory cannot be created
        self.assertEqual(self._cal(), 3)
        self._record("CAL", "create_output", "NotADirectoryError" if os.name != "nt" else "FileNotFoundError",
                     self.m + ".terminal_error.json")
        self._no_retry(self._cal)

    def test_fallback_when_output_not_writable(self):
        A.calibrate = self._boom(); A._write_partial = self._fail_write("AR2_TERMINAL_ERROR")
        self.assertEqual(self._cal(), 3)
        self._record("CAL", "calibration", "RuntimeError", self.m + ".terminal_error.json"); self.assertEqual(os.listdir(self.out), [])

    def test_no_storage_prints_record(self):
        lines = []
        A.calibrate = self._boom(); A._write_partial = self._fail_write("")
        A.say = lambda *a: lines.append(a)
        self.assertEqual(self._cal(), 3)
        self.assertEqual(json.loads(lines[0][1])["record_type"], "EXECUTION_FAILURE")
        self.assertEqual(lines[1][1], hashlib.sha256(lines[0][1].encode()).hexdigest()); self.assertTrue(os.path.isfile(self.m))

    def test_marker_note_failure_is_consumed_and_recorded(self):
        real = A.os.fsync
        A.os.fsync = self._boom(OSError(5, "I/O error"))
        try:
            with self.assertRaises(A.MarkerIncomplete):
                A.reserve(os.path.join(self.d, "probe"))
        finally:
            A.os.fsync = real

        def res(path):
            self.saved["reserve"](path); raise A.MarkerIncomplete("OSError")
        A.reserve = res
        self.assertEqual(self._cal(), 3)
        self._record("CAL", "reserve_marker", "MarkerIncomplete", self.m + ".terminal_error.json")
        self.assertFalse(os.path.exists(self.out)); A.reserve = self.saved["reserve"]; self._no_retry(self._cal)

    def test_failure_before_reservation_consumes_nothing(self):
        A.reserve = self._boom(PermissionError("injected"))
        with self.assertRaises(PermissionError):
            self._cal()
        self.assertFalse(os.path.exists(self.m)); self.assertFalse(os.path.exists(self.out))

    def test_dead_console_does_not_fail_a_finished_run(self):
        real = sys.stdout

        class Dead:
            def write(self, *a):
                raise BrokenPipeError()
            flush = write
        sys.stdout = Dead()
        try:
            rc = self._e1()
        finally:
            sys.stdout = real
        self.assertEqual(rc, 0)
        self.assertEqual(sorted(f for f in os.listdir(self.out) if f.endswith(".json")), ["AR2_CONFIRMATION.json", "AR2_H1_TRANSFER.json"])

    def test_interrupt_after_last_result_is_not_a_failure(self):
        def say(*a):
            if a[0] == last:
                raise KeyboardInterrupt()
        A.say = say
        for i, (last, run, status) in enumerate((("CAL SEAL SHA256", self._cal, None), ("H1 SHA256", self._e1, "CONFIRMATION_SEALED"),
                                                 ("CONFIRMATION SHA256", self._e1, "INVALID_PIPELINE: halted after N1-30"))):
            with self.subTest(last):
                self.m = os.path.join(self.d, "m%d" % i); self.out = os.path.join(self.d, "o%d" % i)
                A.confirm = lambda wt: {"status": status, "decision": "CROSSOVER CONFIRMED"}
                self.assertEqual(run(), 0)
                self.assertFalse(os.path.exists(os.path.join(self.out, "AR2_TERMINAL_ERROR.json")))

    def test_published_results_never_replaced(self):
        p = os.path.join(self.d, "r.json"); h = A.publish(p, {"a": 1})
        with self.assertRaises(FileExistsError):
            A.publish(p, {"a": 2})
        self.assertEqual(A.file_sha(p), h)

    def test_scientific_outcomes_write_no_terminal_record(self):
        for i, dec in enumerate(("INCONCLUSIVE", "DESCRIPTIVE_ONLY (CONTROL_REJECTED): INCONCLUSIVE")):
            self.m = os.path.join(self.d, "m%d" % i); self.out = os.path.join(self.d, "o%d" % i)
            A.confirm = lambda wt, dec=dec: {"status": "CONFIRMATION_SEALED", "decision": dec}
            A.transfer = self.saved["transfer"]
            self.assertEqual(self._e1(), 0)
            self.assertFalse(os.path.exists(os.path.join(self.out, "AR2_TERMINAL_ERROR.json")))
            with open(os.path.join(self.out, "AR2_H1_TRANSFER.json"), encoding="utf-8") as f:
                self.assertEqual(json.load(f)["transfer"], "UNRESOLVED")

    def test_marker_identity_unchanged_by_amendment(self):
        with open(os.path.join(HERE, "ar2.py"), encoding="utf-8") as f:
            src = f.read()
        self.assertEqual(A.MARKER_PROTOCOL_ID, "5397c223b87e8bbe")
        self.assertEqual(src.count('.marker" % MARKER_PROTOCOL_ID'), 2)


class C4Publication(unittest.TestCase):
    """AR-MINI-002-I1-C4: declared terminal publication, digest ledger and interruption boundaries (stubs only)."""

    CAL, CONF, H1 = "AR2_CAL_SEAL.json", "AR2_CONFIRMATION.json", "AR2_H1_TRANSFER.json"
    _stub, _boom, _fail_write = C3Terminal._stub, C3Terminal._boom, C3Terminal._fail_write
    _cal, _e1, _record, _no_retry, _tree = (C3Terminal._cal, C3Terminal._e1, C3Terminal._record, C3Terminal._no_retry,
                                            C3Terminal._tree)

    def setUp(self):
        C3Terminal.setUp(self)
        self.sys = (A.os.replace, A.file_sha, A.os.lstat)
        self.k = 0

    def tearDown(self):
        A.os.replace, A.file_sha, A.os.lstat = self.sys
        C3Terminal.tearDown(self)

    def _fresh(self):
        """New marker and output directory, all patches removed."""
        A.os.replace, A.file_sha, A.os.lstat = self.sys
        for n in ("say", "_write_partial"):
            setattr(A, n, self.saved[n])
        self.k += 1
        self.m, self.out = os.path.join(self.d, "m%d" % self.k), os.path.join(self.d, "o%d" % self.k)

    def _replace(self, name, when, exc):
        """Raise exc immediately before or after the final rename of name."""
        real = self.sys[0]

        def f(a, b):
            hit = os.path.basename(b) == name
            if hit and when == "before":
                raise exc
            real(a, b)
            if hit:
                raise exc
        A.os.replace = f

    def _deny(self, name):
        real = self.sys[1]

        def f(p):
            if os.path.basename(p) == name:
                raise PermissionError("reread denied")
            return real(p)
        A.file_sha = f

    def _outcomes(self):
        """(label, terminal file, runner) for CAL and each kind of E1 completion."""
        def e1(status, decision):
            def go(out=None):
                A.confirm = lambda wt: {"status": status, "decision": decision}
                return self._e1(out)
            return go
        return (("CAL", self.CAL, self._cal),
                ("E1", self.CONF, e1("INVALID_PIPELINE: halted after N1-30", None)),
                ("E1", self.H1, e1("CONFIRMATION_SEALED", "CROSSOVER CONFIRMED")),
                ("E1", self.H1, e1("CONFIRMATION_SEALED", "INCONCLUSIVE")))

    def _intact(self, name):
        p = os.path.join(self.out, name); h = self.sys[1](p)
        with open(p + ".sha256") as f:
            self.assertEqual(f.read(), "%s  %s\n" % (h, name))
        return h

    def _read(self):
        with open(os.path.join(self.out, "AR2_TERMINAL_ERROR.json"), encoding="utf-8") as f:
            return json.load(f)

    def test_before_terminal_rename_is_failure(self):
        for stage, name, run in self._outcomes():
            for exc in (KeyboardInterrupt(), OSError(5, "I/O error")):
                with self.subTest(name=name, exc=type(exc).__name__):
                    self._fresh(); self._replace(name, "before", exc)
                    self.assertEqual(run(), 3)
                    r = self._record(stage, {self.CAL: "calibration_seal", self.CONF: "confirmation_seal", self.H1: "h1_seal"}[name],
                                     type(exc).__name__)
                    self.assertEqual(r["declared_terminal"], name)
                    self.assertEqual(r["publication_status"][name], {"status": "NOT_PUBLISHED", "sha256": None})
                    self.assertFalse([f for f in os.listdir(self.out) if f.startswith(name)])
                    self._no_retry(run)

    def test_after_terminal_rename_is_complete(self):               # Codex finding 1, plus CAL and H1
        for stage, name, run in self._outcomes():
            for exc in (KeyboardInterrupt(), OSError(5, "late error")):
                with self.subTest(name=name, exc=type(exc).__name__):
                    self._fresh(); self._replace(name, "after", exc)
                    self.assertEqual(run(), 0)
                    self._intact(name); self.assertNotIn("AR2_TERMINAL_ERROR.json", os.listdir(self.out))
                    self._no_retry(run)

    def test_after_rename_with_reread_denied_is_indeterminate(self):
        for stage, name, run in self._outcomes():
            with self.subTest(name=name):
                self._fresh(); self._replace(name, "after", KeyboardInterrupt()); self._deny(name)
                self.assertEqual(run(), 3)
                r, h = self._read(), self._intact(name)              # the file survives; publication is not claimed
                self.assertEqual(r["publication_status"][name],
                                 {"status": "INDETERMINATE", "sha256": h, "recheck": "UNAVAILABLE: PermissionError"})
                self.assertNotIn(name, r["published_results"])
                if name == self.CONF:
                    self.assertEqual(r["confirmation"], "PUBLICATION STATUS INDETERMINATE")
                if name == self.H1:
                    self.assertEqual(r["h1_transfer"], "PUBLICATION STATUS INDETERMINATE")
                    self.assertEqual(r["confirmation"], "STANDS AS SEALED")
                A.file_sha = self.sys[1]; self._no_retry(run)

    def test_error_after_publication_returned_needs_no_reread(self):
        for (stage, name, run), word in zip(self._outcomes(), ("CAL SEAL SHA256", "CONFIRMATION SHA256", "H1 SHA256", "H1 SHA256")):
            with self.subTest(name=name):
                self._fresh(); self._deny(name); lines = []

                def say(*a, word=word):
                    lines.append(a)
                    if a[0] == word:
                        raise KeyboardInterrupt()
                A.say = say
                self.assertEqual(run(), 0)
                self.assertEqual(lines[-1], ("COMPLETED", stage, name, "SHA256", self._intact(name), "PUBLISHED_RECHECK_UNAVAILABLE"))
                self.assertNotIn("AR2_TERMINAL_ERROR.json", os.listdir(self.out))

    def test_interrupt_after_nonterminal_confirmation_is_failure(self):
        self._replace(self.CONF, "after", KeyboardInterrupt())
        self.assertEqual(self._e1(), 3)
        r = self._record("E1", "confirmation_seal", "KeyboardInterrupt")
        self.assertEqual((r["declared_terminal"], r["confirmation"]), (self.H1, "STANDS AS SEALED"))
        self.assertEqual(r["publication_status"][self.CONF]["status"], "PUBLISHED_RECHECKED")
        self.assertEqual(r["publication_status"][self.H1]["status"], "NOT_PUBLISHED")
        self._intact(self.CONF); self.assertNotIn("h1", self.calls)

    def test_h1_failure_with_confirmation_reread_denied(self):      # Codex finding 2
        A.transfer = self._boom(); self._deny(self.CONF)
        self.assertEqual(self._e1(), 3)
        r, h = self._read(), self._intact(self.CONF)
        self.assertEqual(r["confirmation"], "STANDS AS SEALED - RECHECK UNAVAILABLE")
        self.assertEqual(r["publication_status"][self.CONF],
                         {"status": "PUBLISHED_RECHECK_UNAVAILABLE", "sha256": h, "recheck": "UNAVAILABLE: PermissionError"})
        self.assertEqual(r["published_results"], {self.CONF: {"sha256": h, "sidecar_matches": None}})
        self.assertEqual((r["phase"], r["h1_transfer"]), ("h1_transfer", "NOT AVAILABLE - EXECUTION_FAILURE"))
        A.file_sha = self.sys[1]; self._no_retry(self._e1)

    def test_altered_or_missing_result_is_never_claimed(self):
        for what in ("altered", "missing", "sidecar_missing"):
            with self.subTest(what):
                self._fresh(); seen = {}

                def tr(*a, what=what, **k):
                    p = os.path.join(self.out, self.CONF); seen["h"] = A.file_sha(p)
                    if what == "altered":
                        with open(p, "a") as f:
                            f.write(" ")
                    else:
                        os.remove(p + (".sha256" if what == "sidecar_missing" else ""))
                    raise RuntimeError("injected")
                A.transfer = tr
                self.assertEqual(self._e1(), 3)
                r = self._read()
                self.assertEqual(r["publication_status"][self.CONF],
                                 {"status": "INDETERMINATE", "sha256": seen["h"], "recheck": "MISMATCH" if what == "altered" else "MISSING"})
                self.assertEqual((r["confirmation"], r["published_results"]), ("PUBLICATION STATUS INDETERMINATE", {}))

    def test_unknown_presence_is_not_absence(self):
        real = self.sys[2]
        p = os.path.join(self.d, "r.json"); h = A.write_json(p, {"a": 1})

        def lstat(q, *a, **k):
            if os.path.basename(str(q)) in ("r.json", self.H1):
                raise PermissionError("stat denied")
            return real(q, *a, **k)
        A.os.lstat = lstat
        self.assertEqual(A.presence(p), "unknown")
        with self.assertRaises(FileExistsError):
            A.publish(p, {"a": 2})                                  # cannot prove the name is free
        A.os.lstat = real; self.assertEqual(self.sys[1](p), h)
        orig = self.sys[0]

        def rep(a, b):                                              # stat becomes unavailable as the rename completes
            orig(a, b)
            if os.path.basename(b) == self.H1:
                A.os.lstat = lstat
                raise KeyboardInterrupt()
        A.os.replace = rep
        self.assertEqual(self._e1(), 3)
        A.os.lstat = real
        self._intact(self.H1)                                       # sidecar of a possibly published result is kept
        self.assertEqual(self._read()["publication_status"][self.H1]["status"], "INDETERMINATE")

    def test_terminal_not_declared_before_outcome_known(self):
        A.confirm = self._boom()
        self.assertEqual(self._e1(), 3)
        r = self._record("E1", "confirmation", "RuntimeError")
        self.assertIsNone(r["declared_terminal"])
        self.assertEqual({x["status"] for x in r["publication_status"].values()}, {"NOT_PUBLISHED"})


class C5SingleAssessment(unittest.TestCase):
    """AR-MINI-002-I1-C5: one publication assessment governs disposition and record (stubs only)."""

    CAL, CONF, H1 = C4Publication.CAL, C4Publication.CONF, C4Publication.H1
    setUp, tearDown = C4Publication.setUp, C4Publication.tearDown
    _stub, _boom, _cal, _e1 = C3Terminal._stub, C3Terminal._boom, C3Terminal._cal, C3Terminal._e1
    _record, _no_retry, _tree = C3Terminal._record, C3Terminal._no_retry, C3Terminal._tree
    _fresh, _replace, _outcomes, _intact, _read = (C4Publication._fresh, C4Publication._replace, C4Publication._outcomes,
                                                   C4Publication._intact, C4Publication._read)

    def _deny_calls(self, name, which):
        """Deny only the numbered rereads (1-based) of name; returns the list of rereads seen."""
        real, seen = self.sys[1], []

        def f(p):
            if os.path.basename(p) == name:
                seen.append(name)
                if len(seen) in which:
                    raise PermissionError("transient denial")
            return real(p)
        A.file_sha = f
        return seen

    def test_one_shot_denial_is_consistently_indeterminate(self):       # Codex C4-V reproduction
        for stage, name, run in self._outcomes():
            with self.subTest(name=name):
                self._fresh(); self._replace(name, "after", KeyboardInterrupt()); seen = self._deny_calls(name, {1})
                self.assertEqual(run(), 3)
                self.assertEqual(len(seen), 1)                          # assessed once, not sampled again
                r = self._record(stage, {self.CAL: "calibration_seal", self.CONF: "confirmation_seal", self.H1: "h1_seal"}[name],
                                 "KeyboardInterrupt")
                h = self._intact(name)
                self.assertEqual(r["declared_terminal"], name)
                self.assertEqual(r["publication_status"][name],
                                 {"status": "INDETERMINATE", "sha256": h, "recheck": "UNAVAILABLE: PermissionError"})
                self.assertNotIn(name, r["published_results"])
                if name != self.CAL:
                    self.assertEqual(r["confirmation" if name == self.CONF else "h1_transfer"], "PUBLICATION STATUS INDETERMINATE")
                if name == self.H1:
                    self.assertEqual(r["confirmation"], "STANDS AS SEALED")
                self._no_retry(run)

    def test_verified_first_assessment_completes(self):
        for stage, name, run in self._outcomes():
            with self.subTest(name=name):
                self._fresh(); self._replace(name, "after", KeyboardInterrupt()); seen = self._deny_calls(name, {2, 3})
                self.assertEqual((run(), len(seen)), (0, 1))
                self._intact(name); self.assertNotIn("AR2_TERMINAL_ERROR.json", os.listdir(self.out))

    def test_one_shot_denial_of_sealed_confirmation_during_h1_failure(self):
        A.transfer = self._boom(); seen = self._deny_calls(self.CONF, {1})
        self.assertEqual((self._e1(), len(seen)), (3, 1))
        r, h = self._record("E1", "h1_transfer", "RuntimeError"), self._intact(self.CONF)
        self.assertEqual(r["confirmation"], "STANDS AS SEALED - RECHECK UNAVAILABLE")
        self.assertEqual(r["published_results"], {self.CONF: {"sha256": h, "sidecar_matches": None}})


if __name__ == "__main__":
    unittest.main(verbosity=1)
