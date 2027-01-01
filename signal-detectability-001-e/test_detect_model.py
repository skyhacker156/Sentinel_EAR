"""Run: python3 -B -m unittest test_detect_model -v"""
import unittest

import numpy as np

import detect_model as dm

ENVS = dm.environments(0.1)
C = dm.curves(ENVS)


class ModelTests(unittest.TestCase):
    def test_false_alarm_is_exactly_alpha_over_window(self):
        for rho in (0.0, 0.1, 0.3, 0.6):
            for e in dm.environments(rho, ns=[1, 2, 5, 32, 256]):
                self.assertAlmostEqual(e.detect(np.zeros(dm.T)), dm.ALPHA, places=9)

    def test_matches_reported_oracle_values(self):
        got = [round(100 * C[k].max(), 2) for k in dm.NAMES]
        self.assertEqual(got, [41.00, 16.23, 14.17, 29.87])

    def test_detection_monotone_in_amplitude(self):
        for e in ENVS[::17]:
            p = [e.detect(np.full(dm.T, a)) for a in (0, 1, 2, 4, 8)]
            self.assertTrue(all(b > a for a, b in zip(p, p[1:])))

    def test_delay_bounds(self):
        e = ENVS[4]
        self.assertTrue(1.0 <= e.delay(np.full(dm.T, 4.0)) <= dm.T + 1)
        self.assertAlmostEqual(e.delay(np.full(dm.T, 1e6)), 1 / e.pk.sum(), places=3)

    def test_minimax_two_by_two_known_answer(self):
        q, v = dm.minimax_regret(np.array([[1.0, 0.0], [0.0, 1.0]]))
        np.testing.assert_allclose(q, [0.5, 0.5], atol=1e-9)
        self.assertAlmostEqual(v, 0.5)

    def test_unrestricted_rule_is_a_distribution_and_matches_lp(self):
        q, v = dm.unrestricted_minimax(ENVS)
        self.assertTrue((q >= 0).all())
        self.assertAlmostEqual(q.sum(), 1.0)
        gain = np.array([1 - (1 - e.pk.sum()) ** dm.T for e in ENVS]) - dm.ALPHA
        perf = dm.ALPHA + np.diag(gain)
        _, lp = dm.minimax_regret(perf)
        self.assertAlmostEqual(v, lp, places=7)

    def test_zero_width_envelope_has_zero_regret(self):
        _, v = dm.minimax_regret(dm.envelope_scenarios(ENVS, 4, 4))
        self.assertAlmostEqual(v, 0.0, places=9)

    def test_random_targets_never_exceed_envelope_value(self):
        q, v = dm.minimax_regret(dm.envelope_scenarios(ENVS, 3, 5))
        rng = np.random.default_rng(1)
        lo = np.array([e.detect(np.full(dm.T, 3)) for e in ENVS])
        hi = np.array([e.detect(np.full(dm.T, 5)) for e in ENVS])
        for _ in range(2000):
            p = np.array([e.detect(np.full(dm.T, a)) for e, a in
                          zip(ENVS, rng.uniform(3, 5, len(ENVS)))]) if _ < 20 else \
                np.where(rng.random(len(ENVS)) < rng.random(), hi, lo)
            self.assertLessEqual(p.max() - q @ p, v + 1e-8)

    def test_probe_data_cannot_depend_on_target(self):
        # the probe curve is computed from the noise law only
        a = dm.curves(ENVS)["original"]
        b = np.array([e.detect(dm.signals(e.N)["original"]) for e in ENVS])
        np.testing.assert_allclose(a, b)


if __name__ == "__main__":
    unittest.main()
