"""Offline tests for every rule, boundary and failure path. Synthetic data; network calls raise."""
import contextlib
import hashlib
import io
import itertools
import json
import math
import os
import random
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth
import oracle
import numpy as np

import cp_acquire as A
import cp_calendar as K
import cp_const as C
import cp_core as X
import cp_decide as D
import cp_integrity as I
import cp_main as M
import cp_report as R
import cp_stats as S
import probe

synth.block_network()
SESS, CLOCK = K.load_sessions(), K.Clock()
CODE = "a" * 64
U = S.Undefined
GOLDEN = "42034af00fca2cd895c202b63c7cc158340ef298a82a8df9b0fec517d314aadb"
GOLDEN_E1 = "f1f1ad143591cd5c42d023ecef0d7825eeecd70900d8b31274e61377079a5fc6"


class Calendar(unittest.TestCase):
    def test_universe(self):
        self.assertEqual((len(SESS), SESS[0], SESS[-1]), (2246, "2016-01-04", "2024-12-31"))
        for d in ("2016-11-25", "2018-12-24", "2024-07-03", "2024-12-24", "2018-12-05", "2025-01-09", "2022-06-20", "2021-12-24"):
            self.assertNotIn(d, SESS)
        for d in ("2021-07-02", "2021-12-31", "2016-12-23", "2020-03-18", "2021-06-18", "2022-12-23"):
            self.assertIn(d, SESS)
        self.assertEqual(M.sha(os.path.join(K.DATA, "SESSIONS.txt")), "7b3b18a8ecf99a522de94d637d62c58f29361541dcbb53d49f4e3a03c2702c76")   # protocol 1
        self.assertEqual(((len(SESS) + 1) // 2, SESS[1122], SESS[1123]), (1123, "2020-07-01", "2020-07-02"))
        self.assertEqual(S.halves([1.0, 5.0], [1122, 1123], len(SESS)), (1.0, 5.0))      # the code splits at the same place

    def test_altered_list_is_rejected(self):
        old, tmp = K.DATA, tempfile.mkdtemp()
        try:
            shutil.copy(os.path.join(old, "CALENDAR.json"), tmp)
            with open(os.path.join(tmp, "SESSIONS.txt"), "w") as f:
                f.write("\n".join(SESS[:-1]))
            K.DATA = tmp
            self.assertRaises(ValueError, K.load_sessions)
        finally:
            K.DATA = old
            shutil.rmtree(tmp)

    def test_clock_across_dst(self):
        for date, utc in (("2016-03-11", "14:30"), ("2016-03-14", "13:30"), ("2026-10-30", "13:30"), ("2026-11-02", "14:30")):
            t = CLOCK.epoch(date, 9, 30)
            self.assertEqual(K.iso(t), "%sT%s:00Z" % (date, utc))
            self.assertEqual(CLOCK.locate(t), (K.day_number(date), 0))
            self.assertEqual(CLOCK.locate(t - 60)[1], -1)
            self.assertEqual(CLOCK.locate(t + 389 * 60)[1], 389)

    def test_intervals(self):
        iv = K.intervals(CLOCK)
        self.assertEqual((len(iv), iv[0][0], iv[-1][0]), (108, "2016-01", "2024-12"))
        self.assertTrue(all(b[1] == a[2] + 60 for a, b in zip(iv, iv[1:])))
        self.assertEqual((K.iso(iv[0][1]), K.iso(iv[-1][2])), ("2016-01-04T05:00:00Z", "2025-01-01T04:59:00Z"))
        self.assertEqual(C.WINDOW, (K.iso(iv[0][1]), K.iso(iv[-1][2])))


def read(path, mode="rb", **kw):
    with open(path, mode, **kw) as f:
        return f.read()


def breakout(k=30, d=1, back=True, **at):
    """Flat session whose bar k closes beyond the range; bar k+5 closes back inside or not."""
    bars = synth.flat()
    synth.put(bars, k, c=100 + d * 1.0)
    for m in range(k + 1, k + 16):
        px = 100.0 if back else 100 + d * 1.2
        bars[m] = (px, px + 0.1, px - 0.1, px)
    return bars


class ScanRules(unittest.TestCase):
    def one(self, bars):
        ev, ex = X.scan_session(0, bars)
        return [(e.k, e.d, e.F) for e in ev], ex

    def test_first_and_last_signal_minute(self):
        self.assertEqual(self.one(breakout(30)), ([(30, 1, True)], 0))
        self.assertEqual(self.one(breakout(374, -1)), ([(374, -1, True)], 0))
        for k in (29, 375):
            bars = synth.flat()
            synth.put(bars, k, h=101.0, c=101.0)
            self.assertEqual(self.one(bars), ([], 0))

    def test_equality_at_level_is_no_signal(self):
        for d in (1, -1):
            bars = synth.flat()
            synth.put(bars, 40, c=100 + d * 0.5)
            self.assertEqual(self.one(bars), ([], 0))
            synth.put(bars, 40, c=math.nextafter(100 + d * 0.5, 100 + d))
            self.assertEqual(len(self.one(bars)[0]), 1)

    def test_range_uses_30_bars_and_excludes_signal_bar(self):
        bars = breakout(60)
        synth.put(bars, 30, h=105.0)                      # k-30, inside the window
        self.assertEqual(self.one(bars)[0], [])
        bars = breakout(60)
        synth.put(bars, 29, h=105.0)                      # k-31, outside it
        self.assertEqual(self.one(bars)[0], [(60, 1, True)])
        bars = breakout(60)
        synth.put(bars, 60, h=109.0)                      # the signal bar's own high does not count
        self.assertEqual(self.one(bars)[0], [(60, 1, True)])

    def test_failure_flag_boundary(self):
        for d in (1, -1):
            lvl = 100 + d * 0.5
            for close, fail in ((lvl, False), (math.nextafter(lvl, 100), True), (math.nextafter(lvl, 100 + d), False)):
                bars = breakout(40, d)
                synth.put(bars, 45, c=close)
                self.assertEqual(self.one(bars)[0], [(40, d, fail)])

    def test_stride_after_recorded_and_excluded(self):
        for gone in (None, 41, 55):
            bars = synth.flat(half=0.5)
            for m in range(40, 390):                      # rising steps: every bar breaks out
                px = 101.0 + m
                bars[m] = (px, px, px, px)
            if gone:
                bars[gone] = None
            ev, ex = self.one(bars)
            ks = [k for k, _, _ in ev]
            self.assertEqual(ex, 1 if gone else 0)
            if gone is None:
                self.assertEqual(ks[:3], [40, 56, 72])
            elif gone == 41:
                self.assertEqual(ks[0], 72)               # windows holding minute 41 end at 71
            else:
                self.assertEqual(ks[0], 86)               # stride resumes at 56, minute 55 blocks up to 85

    def test_missing_in_lookback_and_at_signal(self):
        for gone, found in ((30, 0), (60, 0), (29, 1), (76, 1)):
            bars = breakout(60)
            bars[gone] = None
            self.assertEqual(len(self.one(bars)[0]), found, gone)

    def test_missing_at_last_followup_bar(self):
        bars = breakout(60)
        bars[75] = None
        self.assertEqual(self.one(bars), ([], 1))

    def test_usable_session(self):
        for n, late, ok in ((7, False, True), (8, False, False), (5, True, False), (4, True, True)):
            bars = synth.flat()
            for m in (range(385, 385 + n) if late else range(n)):
                bars[m] = None
            self.assertEqual(X.usable(bars), ok)

    def test_unusable_session_gives_no_events(self):
        bad = breakout(60)
        for m in range(100, 108):
            bad[m] = None
        r = X.scan_all([bad, breakout(60)])
        self.assertEqual((r.usable, [e.s for e in r.events]), (1, [1]))


class Returns(unittest.TestCase):
    def test_hand_computed(self):
        for d in (1, -1):
            bars = breakout(60, d)
            p = lambda x: 100 + d * x  # noqa: E731
            hi = {1: "h", -1: "l"}[d]
            synth.put(bars, 62, o=p(0.9))
            synth.put(bars, 63, **{hi: p(2.0)})           # failure-window extreme
            synth.put(bars, 66, **{hi: p(9.0)})           # k+6: in neither window
            synth.put(bars, 67, o=p(0.2))
            synth.put(bars, 70, **{hi: p(3.2)})           # worst point while held
            synth.put(bars, 75, c=p(-0.8))
            e = X.scan_session(0, bars)[0][0]
            q = lambda a, b, s: s * (b - a) / a * 1e4  # noqa: E731
            for got, want in ((e.A, q(p(.9), p(-.8), d)), (e.B6, q(p(.2), p(-.8), -d)), (e.up, q(p(.2), p(-.8), 1)),
                              (e.I0, q(p(1.0), p(-.8), -d)), (e.I1, q(p(2.0), p(-.8), -d)), (e.MAE, q(p(.2), p(3.2), d))):
                self.assertAlmostEqual(got, want, places=9)
            self.assertGreater(e.B6, 0)
            self.assertGreater(e.MAE, 0)

    def test_scan_matches_second_implementation(self):
        rng, rnd = np.random.default_rng(5), random.Random(5)
        table = []
        for i in range(60):
            bars = synth.walk(rng)
            for m in rnd.sample(range(390), i % 9):
                bars[m] = None
            table.append(bars)
        r, o = X.scan_all(table), oracle.scan(table)
        self.assertEqual((r.usable, r.excluded), (o[0], o[2]))
        self.assertEqual([(e.s, e.k, e.d, e.F) for e in r.events], [e[:4] for e in o[1]])
        for e, x in zip(r.events, o[1]):
            self.assertAlmostEqual(e.B6, float(oracle.b6(x)), places=9)


class Statistics(unittest.TestCase):
    def test_hand_computed_cluster_se(self):
        t = S.mean_test([1.0, 3.0, 5.0, 7.0], [0, 0, 1, 1])      # psi sums -1 and +1
        self.assertEqual((t["mean"], t["se"], t["t"]), (4.0, math.sqrt(2), 4 / math.sqrt(2)))
        x = S.contrast_test([4.0, 1.0, 2.0, 1.0], [0, 0, 1, 1], [True, False, True, False])
        self.assertEqual(x["mean"], 2.0)                          # C 4,2; H 1,1; sums +0.5 and -0.5
        self.assertAlmostEqual(x["se"], math.sqrt(0.5))
        shared = S.contrast_test([4.0, 3.0, 2.0, 1.0], [0, 0, 1, 1], [True, False, True, False])
        self.assertAlmostEqual(shared["mean"], 1.0)               # common shocks cancel: covariance kept
        self.assertEqual(shared["se"].cause, "SE_ZERO")

    def test_undefined_rules(self):
        self.assertEqual(S.mean([]).cause, "EMPTY_SET")
        for bad in (math.inf, math.nan):
            self.assertEqual(S.mean([1.0, bad]).cause, "NONFINITE")
        self.assertEqual(S.mean([1e308, 1e308]).cause, "NONFINITE")
        one = S.mean_test([1.0, 2.0, 4.0], [3, 3, 3])
        self.assertEqual((one["se"].cause, one["t"].cause), ("SINGLE_CLUSTER", "SE_INVALID"))
        self.assertEqual(S.clustered_se([(0, 1e-12), (1, 0.0)]).cause, "SE_ZERO")
        self.assertEqual(S.clustered_se([(0, 1.0001e-12), (1, 0.0)]), 1.0001e-12)
        self.assertEqual(S.clustered_se([(0, 1e200), (1, 0.0)]).cause, "SE_NONFINITE")
        self.assertEqual(S.clustered_se([(0, math.inf), (1, 0.0)]).cause, "SE_NONFINITE")
        self.assertFalse(S.defined(S.contrast_test([1.0], [0], [True])["mean"]))
        self.assertFalse(S.defined(S.contrast_test([1.0], [0], [False])["mean"]))
        self.assertFalse(S.defined(S.contrast_test([1e308, -1e308], [0, 1], [True, False])["mean"]))
        self.assertFalse(S.defined(S.trimmed([1.0, 2.0], [0, 0])))
        self.assertFalse(S.defined(S.trimmed([1e308, 1e308], [0, 0])))
        self.assertEqual(S.clustered_se([(s, 1e154) for s in range(3)]).cause, "SE_NONFINITE")
        self.assertEqual(S.t_ratio(1e300, 1e-11).cause, "NONFINITE")
        for op in (lambda: U("X") > 0, lambda: 0 < U("X"), lambda: bool(U("X")), lambda: U("X") <= 1.0):
            self.assertRaises(TypeError, op)

    def test_percentile(self):
        x = [float(i * i) for i in range(10000)]
        self.assertEqual(S.percentile(x[::-1], 975), x[9749] + 0.025 * (x[9750] - x[9749]))
        self.assertEqual(S.percentile([1.0, 2.0, 9.0], 500), 2.0)
        self.assertEqual(S.percentile([7.0], 990), 7.0)
        self.assertEqual(S.percentile([], 500).cause, "EMPTY_SET")
        self.assertEqual(S.percentile([1.0, math.nan], 500).cause, "NONFINITE")
        rnd = random.Random(1)
        for n in (2, 3, 41, 1000):
            v = [rnd.gauss(0, 1) for _ in range(n)]
            for p in (500, 950, 975, 990):
                self.assertAlmostEqual(S.percentile(v, p), float(np.percentile(v, p / 10)), places=12)

    def test_random_control_reproduces_frozen_array(self):
        up = [random.Random(2).gauss(0, 5) for _ in range(37)]    # odd width: chunks start mid-buffer
        whole = np.random.default_rng(20261224).integers(0, 2, size=(10000, 37), dtype=np.int64)
        draws = [math.fsum((1 if b else -1) * y for b, y in zip(row, up)) / 37 for row in whole.tolist()]
        got = S.random_control(up, draws[17])
        self.assertEqual(got["p975"], S.percentile(draws, 975))
        self.assertEqual(got["rank"], sum(d < draws[17] for d in draws))   # strictly below
        self.assertEqual(got, S.random_control(up, draws[17], chunk=333))
        self.assertEqual(S.random_control([], 1.0)["p975"].cause, "EMPTY_SET")
        self.assertEqual(S.random_control([1e308, 1e308], 1.0)["p975"].cause, "NONFINITE_DRAW")
        self.assertEqual(S.random_control([1.0], U("X"))["rank"].cause, "MEAN_UNDEFINED")

    def test_halves_put_odd_middle_first(self):
        self.assertEqual(S.halves([1.0, 2.0, 3.0], [0, 2, 3], 5), (1.5, 3.0))
        self.assertEqual(S.halves([1.0, 2.0, 3.0], [0, 2, 3], 4), (1.0, 2.5))
        self.assertEqual(S.halves([1.0], [0], 4)[1].cause, "EMPTY_SET")

    def test_trim_count_and_ties(self):
        for g, drop in ((100, 1), (101, 2), (200, 2), (201, 3)):
            ys = [float(s) for s in range(g)]
            self.assertAlmostEqual(S.trimmed(ys, list(range(g))), sum(range(g - drop)) / (g - drop))
        # Sessions 4 and 9 tie on sum 6; session 4 (earlier) goes, leaving session 9's two events.
        self.assertEqual(S.trimmed([6.0, 3.0, 3.0], [4, 9, 9]), 3.0)
        # Ranked by session sum, not by event size.
        self.assertEqual(S.trimmed([5.0, 4.0, 4.0], [0, 1, 1]), 5.0)

    def test_arm(self):
        a = S.arm([2.0, 0.0, -4.0, 4.0], [0, 1, 2, 3])
        self.assertEqual((a["n"], a["share_positive"], a["mean_win"], a["mean_loss"]), (4, 0.5, 3.0, -4.0))
        self.assertEqual(repr(S.arm([1.0], [0])["mean_loss"]), "UNDEFINED:EMPTY_SET")

    def test_all_statistics_match_second_implementation(self):
        rng = np.random.default_rng(11)
        table = [synth.walk(rng) for _ in range(61)]
        for i in range(0, 61, 3):                             # scattered gaps, so some signals are excluded
            for m in (110 + i, 200, 290 - i):
                table[i][m] = None
        scan = X.scan_all(table)
        r, o = R.compute(scan, SESS[:61]), oracle.statistics(oracle.scan(table)[1], 61)
        q = R.quantities(r)
        pairs = [("C_mean", "C"), ("C_se", "C_se"), ("X_mean", "X"), ("X_se", "X_se"), ("C_h1", "h1"), ("C_h2", "h2"),
                 ("C_trim", "trim0"), ("p975", "p975"), ("N_trim", "trim1.0")]
        for a, b in pairs:
            self.assertTrue(math.isclose(q[a], o[b], rel_tol=1e-9, abs_tol=1e-11), (a, q[a], o[b]))
        self.assertEqual(r["control"]["rank"], o["rank"])
        arms, ev = r["arms"], scan.events
        groups = {"A": [e.A for e in ev], "B": [-e.A for e in ev], "B6": [e.B6 for e in ev], "C": [e.B6 for e in ev if e.F],
                  "H": [e.B6 for e in ev if not e.F], "I0": [e.I0 for e in ev if e.F], "I1": [e.I1 for e in ev if e.F],
                  "C_LONG_ONLY": [e.B6 for e in ev if e.F and e.d < 0]}
        for name, ys in groups.items():
            self.assertEqual(arms[name]["n"], len(ys))
            self.assertTrue(math.isclose(arms[name]["mean"], sum(ys) / len(ys), rel_tol=1e-9, abs_tol=1e-11), name)
        n = r["counts"]
        self.assertGreater(scan.excluded, 0)
        self.assertEqual((n["signals"], n["events"], n["failures"] + n["holds"]), (len(ev) + scan.excluded, len(ev), len(ev)))
        self.assertAlmostEqual(r["failure_rate"], n["failures"] / n["events"])
        for kappa in ("0.6", "2.0"):
            self.assertTrue(math.isclose(r["net"][kappa]["trimmed"], o["trim" + kappa], rel_tol=1e-9, abs_tol=1e-11))
            self.assertTrue(math.isclose(r["net"][kappa]["mean"], o["C"] - float(kappa), rel_tol=1e-9, abs_tol=1e-11))
            self.assertTrue(math.isclose(r["net"][kappa]["se"], o["C_se"], rel_tol=1e-9))


GOOD = {"n_sessions": 100, "n_usable": 98, "n_fail": 3000, "n_hold": 1, "C_mean": 3.0, "C_se": 0.5, "C_t": 2.24,
        "X_mean": 1.0, "X_se": 0.1, "X_t": 2.24, "p975": 2.9, "C_h1": 1e-9, "C_h2": 1e-9, "C_trim": 1e-9,
        "N_mean": 2.0, "N_se": 0.5, "N_t": 2.24, "N_h1": 1e-9, "N_h2": 1e-9, "N_trim": 1e-9,
        "S_mean": 1.0, "S_se": 0.5, "S_t": 2.24}
LOW = math.nextafter(2.24, 0)


class Decisions(unittest.TestCase):
    def row(self, **kw):
        d = D.decide(dict(GOOD, **kw))
        return d["row"], d["cost_row"]

    def test_every_threshold_at_its_boundary(self):
        u, na = U("X"), "NOT_APPLIED"
        self.assertEqual(self.row(), ("B6", "C3"))
        cases = [
            ({"n_usable": 97}, "B1"), ({"n_fail": 2999}, "B1"), ({"C_se": u, "C_t": u}, "B1"),
            ({"C_se": math.nextafter(0.5, 1)}, "B1"), ({"C_mean": 0.0}, "B2"), ({"C_mean": -1.0}, "B2"), ({"C_t": LOW}, "B2"),
            ({"n_hold": 0, "X_mean": u, "X_se": u, "X_t": u}, "B3-V"), ({"X_se": u, "X_t": u}, "B3-V"), ({"X_t": u}, "B3-V"),
            ({"X_mean": 0.0}, "B3"), ({"X_t": LOW}, "B3"), ({"p975": u}, "B4-V"), ({"p975": 3.0}, "B4"),
            ({"C_h1": u}, "B5-V"), ({"C_h2": u}, "B5-V"), ({"C_trim": u}, "B5-V"),
            ({"C_h1": 0.0}, "B5"), ({"C_h2": 0.0}, "B5"), ({"C_trim": 0.0}, "B5"),
            ({"C_h1": 0.0, "C_trim": u}, "B5-V")]
        for kw, want in cases:
            self.assertEqual(self.row(**kw), (want, na), kw)
        self.assertEqual(self.row(n_sessions=2246, n_usable=2202)[0], "B6")   # 220200 >= 220108
        self.assertEqual(self.row(n_sessions=2246, n_usable=2201)[0], "B1")

    def test_cost_rows(self):
        u = U("X")
        for k in ("N_mean", "N_se", "N_t", "N_h1", "N_h2", "N_trim"):
            self.assertEqual(self.row(**{k: u}), ("B6", "C0"))
        for kw in ({"N_mean": 0.0}, {"N_t": LOW}, {"N_h1": 0.0}, {"N_h2": 0.0}, {"N_trim": 0.0}):
            self.assertEqual(self.row(**kw), ("B6", "C1"))
        for k in ("S_mean", "S_se", "S_t"):
            self.assertEqual(self.row(**{k: u}), ("B6", "C2-V"))
            self.assertEqual(self.row(**{k: u, "N_t": LOW}), ("B6", "C1"))
            self.assertEqual(self.row(**{k: u, "N_se": u}), ("B6", "C0"))
        for kw in ({"S_mean": 0.0}, {"S_t": LOW}):
            self.assertEqual(self.row(**kw), ("B6", "C2"))

    def test_all_state_combinations(self):
        u = U("X")
        dims = {
            "cover": {"ok": {}, "bad": {"n_usable": 97}}, "count": {"ok": {}, "bad": {"n_fail": 2999}},
            "se": {"ok": {}, "big": {"C_se": 0.51}, "undef": {"C_se": u, "C_t": u}},
            "mean": {"+": {}, "0": {"C_mean": 0.0}, "-": {"C_mean": -1.0}}, "t": {"ok": {}, "low": {"C_t": LOW}},
            "holds": {"some": {}, "none": {"n_hold": 0}},
            "x": {"ok": {}, "zero": {"X_mean": 0.0}, "low": {"X_t": LOW}, "undef": {"X_se": u, "X_t": u}},
            "p": {"ok": {}, "equal": {"p975": 3.0}, "undef": {"p975": u}},
            "h1": {"ok": {}, "zero": {"C_h1": 0.0}, "undef": {"C_h1": u}},
            "h2": {"ok": {}, "zero": {"C_h2": 0.0}, "undef": {"C_h2": u}},
            "trim": {"ok": {}, "zero": {"C_trim": 0.0}, "undef": {"C_trim": u}}}
        n, seen = 0, set()
        for combo in itertools.product(*(v.items() for v in dims.values())):
            q, state = dict(GOOD), {}
            for name, (val, kw) in zip(dims, combo):
                state[name] = val
                for k, v in kw.items():
                    if S.defined(q[k]):
                        q[k] = v
            row = D.decide(q)["row"]
            self.assertEqual(row, oracle.expected_row(state), state)
            seen.add(row)
            n += 1
        self.assertEqual((n, len(seen)), (46656, 9))

    def test_precedence(self):
        bad = dict(GOOD, n_usable=0)
        flags = lambda **kw: D.decide(bad, **kw)["row"]  # noqa: E731
        self.assertEqual(flags(), "B1")
        self.assertEqual(flags(integrity_ok=False), "A3")
        self.assertEqual(flags(integrity_ok=False, e0_ok=False), "A2")
        self.assertEqual(flags(integrity_ok=False, e0_ok=False, design_ok=False), "A1")
        self.assertEqual(flags(integrity_ok=False, e0_ok=False, design_ok=False, deviations=["X"]), "A4")
        self.assertEqual(D.decide(GOOD, deviations=["X"])["class"], "VOID")
        self.assertEqual(D.decide(None, integrity_ok=False)["row"], "A3")      # B is not looked at

    def test_deadlines(self):
        self.assertTrue(D.design_deadline_met(C.DESIGN_PASS_DATE))
        self.assertTrue(D.design_deadline_met("2027-02-19"))
        self.assertFalse(D.design_deadline_met("2027-02-20"))
        self.assertFalse(D.a5_partial("2027-03-19"))
        self.assertTrue(D.a5_partial("2027-03-20"))


def run_events(spec, usable=2246):
    r = R.compute(X.Scan(usable, synth.events(spec), 0), SESS)
    return r, D.decide(R.quantities(r))


def base_spec(rev=3.0, hold=0.0, n=2000, noise=4.0, seed=3, sessions=2246):
    """Per session: two failures and one hold, independent noise."""
    rnd = random.Random(seed)
    f = rev if callable(rev) else (lambda s: rev)
    out = []
    for s in sorted(rnd.sample(range(sessions), n)):
        out += [(s, True, f(s) + rnd.gauss(0, noise)), (s, True, f(s) + rnd.gauss(0, noise)), (s, False, hold + rnd.gauss(0, noise))]
    return out


class EventPipelines(unittest.TestCase):
    """Real statistics, not hand-set ones, driving each reachable row."""

    def check(self, spec, row, cause=None, cost="NOT_APPLIED", usable=2246):
        r, d = run_events(spec, usable)
        self.assertEqual((d["row"], d["cost_row"]), (row, cost), (d, r["arms"]["C"]))
        if cause:
            self.assertEqual(d["cause"], cause)
        R.dumps(R.assemble(d, CODE, "SYNTHETIC", None, r))
        return r

    def test_b1_causes(self):
        self.check(base_spec(), "B1", "COVERAGE", usable=2201)
        self.check(base_spec(n=1499), "B1", "FAILURES")
        self.check([], "B1", "FAILURES")
        self.check([(7, True, float(i % 5)) for i in range(3000)], "B1", "SE_INVALID")       # one session
        self.check([(i, True, 2.0) for i in range(2200)] + [(2245, True, 2.0)] * 800, "B1", "SE_INVALID")
        self.check(base_spec(noise=40.0), "B1", "SE_LARGE")

    def test_b2(self):
        self.check(base_spec(rev=-1.0), "B2", "MEAN")
        self.check(base_spec(rev=0.05), "B2")

    def test_b3(self):
        self.check(base_spec(rev=3.0, hold=3.5), "B3", "MEAN")
        self.check(base_spec(rev=3.0, hold=2.95), "B3")
        self.check([e for e in base_spec() if e[1]], "B3-V")

    def test_b4(self):
        # Pairs that nearly cancel within a session: tiny clustered SE, large random-sign spread.
        rnd, spec = random.Random(4), []
        for s in range(1600):
            z = rnd.choice((-1, 1)) * 60
            spec += [(s + 500, True, 0.2 + z + rnd.gauss(0, .5)), (s + 500, True, 0.2 - z), (s + 500, False, -1 + rnd.gauss(0, 1))]
        r = self.check(spec, "B4")
        self.assertGreater(r["arms"]["C"]["t"], 2.24)

    def test_b5(self):
        self.check(base_spec(rev=3.0, sessions=1123, n=1123), "B1", "FAILURES")
        spec = [(s, f, y) for s, f, y in base_spec(rev=3.0, sessions=1123, n=1123) for _ in (0, 1)]
        self.check(spec, "B5-V", "SECOND_HALF")
        self.check([(s + 1123, f, y) for s, f, y in spec], "B5-V", "FIRST_HALF")
        self.check(base_spec(rev=lambda s: 4.0 if s < 1123 else -1.0), "B5", "SECOND_HALF")
        self.check(base_spec(rev=lambda s: -1.0 if s < 1123 else 4.0), "B5", "FIRST_HALF")
        few = set(range(5, 2246, 100))
        spec = [(s, f, y + (90.0 if f and s in few else 0.0)) for s, f, y in
                [(s, f, (-0.3 if f else -2.5) + random.Random(s * 7 + i).gauss(0, 1)) for s in range(2246) for i, f in enumerate((True, True, False))]]
        self.check(spec, "B5", "TRIMMED")

    def test_b6_cost_labels(self):
        self.check(base_spec(rev=1.0), "B6", cost="C1")
        self.check(base_spec(rev=1.8), "B6", cost="C2")
        r = self.check(base_spec(rev=3.0), "B6", cost="C3")
        self.assertEqual(r["control"]["rank"], 10000)
        self.check(base_spec(rev=lambda s: 4.0 if s < 1123 else 0.6), "B6", cost="C1")   # net half fails


def one_bar_rows():
    b = (100.0, 101.0, 99.0, 100.5)
    return [(CLOCK.epoch(d, 9, 30), synth.bar(CLOCK.epoch(d, 9, 30), b)) for d in SESS]


ROWS = one_bar_rows()
MONTHS = [x[0] for x in K.intervals(CLOCK)]


class Stage(unittest.TestCase):
    def setUp(self):
        self.base = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.base)

    def auth(self, stage, **kw):
        rec = {"STAGE": stage, "CODE_SHA256": CODE, "E2_PASS_COMMIT": "b" * 40, "FOUNDER_DISPATCH": "SYNTHETIC-TEST",
               "ENG_HOLDOUT_ADJUDICATION_COMMIT": "c" * 40}
        if stage == "E4":
            p = os.path.join(self.base, "INTEGRITY_SUMMARY.json")
            rec["INTEGRITY_SHA256"] = M.sha(p) if os.path.exists(p) else "d" * 64
        rec.update(kw)
        with open(os.path.join(self.base, stage + "_AUTHORIZATION.txt"), "w", encoding="ascii", newline="\r\n") as f:
            f.write("".join("%s=%s\n" % kv for kv in rec.items() if kv[1] is not None))

    def acquire(self, venue):
        self.auth("E3")
        rc, out, _ = M.run_acquire(self.base, CODE, ("K" * 20, "S" * 40), venue, lambda s: None, lambda: CODE)
        return rc, out

    def fails(self, venue, ended, checks, calls=None):
        rc, out = self.acquire(venue)
        self.assertEqual((rc, out["ended"], out["terminal"]["row"], out["terminal"]["class"]), (10, ended, "A3", "NO_CONCLUSION"))
        got = out["integrity"]["checks"]
        self.assertEqual({k for k, v in got.items() if v == "FAIL"}, set(checks), got)
        if calls:
            self.assertEqual(venue.calls, calls)
        self.auth("E4")
        self.assertRaises(M.Refused, M.run_evaluate, self.base, CODE)            # B is never evaluated
        return out


class Acquisition(Stage):
    def test_complete_run_then_evaluation(self):
        v = synth.Venue(ROWS, lambda m: 3)
        rc, out = self.acquire(v)
        self.assertEqual((rc, v.calls, out["integrity"]["counts"]["requests"]), (0, 324, 324))   # exactly the ceiling
        self.assertEqual(out["integrity"]["counts"]["bars_in_sessions"], 2246)
        self.auth("E4")
        rc, d, _ = M.run_evaluate(self.base, CODE, "SYNTHETIC", lambda: CODE)
        # One bar a session: integrity passes, every session is unusable, so B1 and not A3.
        self.assertEqual((rc, d["row"], d["cause"]), (0, "B1", "COVERAGE"))
        first = read(os.path.join(self.base, "REPORT.json"))
        self.assertRaises(M.Refused, M.run_evaluate, self.base, CODE, "SYNTHETIC", lambda: CODE)
        self.assertRaises(M.Refused, M.run_acquire, self.base, CODE, ("K" * 20, "S" * 40), v, lambda s: None, lambda: CODE)
        self.assertEqual(v.calls, 324)
        self.assertEqual(first, read(os.path.join(self.base, "REPORT.json")))

    def test_no_secret_reaches_disk(self):
        kid, sec = "KEYID" + "7" * 15, "SECRET" + "9" * 34
        self.auth("E3")
        M.run_acquire(self.base, CODE, (kid, sec), synth.Venue(ROWS), lambda s: None, lambda: CODE)
        for folder, _, files in os.walk(self.base):
            for name in files:
                data = read(os.path.join(folder, name))
                self.assertFalse(kid.encode() in data or sec.encode() in data, name)

    def test_request_325_is_never_sent(self):
        v = synth.Venue(ROWS, lambda m: 4 if m == "2024-12" else 3)
        self.fails(v, "REQUEST_CEILING", {"I2"}, calls=324)

    def test_strict_403_stop(self):
        for n in (1, 2, 200, 324):
            with self.subTest(n):
                v = synth.Venue(ROWS, lambda m: 3, {n: (403, b'{"message":"forbidden."}')})
                self.fails(v, "HTTP_403", {"I2"} if n > 321 else {"I1", "I2"}, calls=n)
                self.tearDown()
                self.setUp()

    def test_other_bad_responses_stop_without_retry(self):
        ok = b'{"bars":{},"next_page_token":null}'
        cases = [((401, b""), "NOT_HTTP_200"), ((429, b""), "NOT_HTTP_200"), ((500, b""), "NOT_HTTP_200"), ((204, ok), "NOT_HTTP_200"),
                 (("REDIRECT_REJECTED", b""), "NOT_HTTP_200"), ((None, b""), "NOT_HTTP_200"),
                 ((200, b"<html>"), "INVALID_PAGE"), ((200, b'{"bars":{}}'), "INVALID_PAGE"), ((200, b'{"next_page_token":null}'), "INVALID_PAGE"),
                 ((200, b'{"bars":[],"next_page_token":null}'), "INVALID_PAGE"), ((200, b'{"bars":{},"next_page_token":7}'), "INVALID_PAGE")]
        for fault, ended in cases:
            with self.subTest(fault):
                self.fails(synth.Venue(ROWS, faults={5: fault}), ended, {"I1", "I2"}, calls=5)
                self.tearDown()
                self.setUp()

    def test_crash_and_interrupt_spend_the_acquisition(self):
        for exc in (RuntimeError("x"), KeyboardInterrupt()):
            rc, out = self.acquire(synth.Venue(ROWS, faults={3: exc}))
            self.assertEqual((rc, out["ended"], out["terminal"]["row"]), (10, "INTERNAL_ERROR", "A3"))
            self.assertRaises(M.Refused, self.acquire, synth.Venue(ROWS))
            self.tearDown()
            self.setUp()

    def test_page_for_other_symbol(self):
        def swap(doc):
            doc["bars"] = {"QQQ": doc["bars"]["SPY"]}
        self.fails(synth.Venue(ROWS, faults={1: swap}), "COMPLETE", {"I2"})

    def test_guard_refuses_wrong_shape(self):
        good = "https://data.alpaca.markets/v2/stocks/bars?symbols=SPY&feed=sip&adjustment=raw&timeframe=1Min&start=2024-12-01T05:00:00Z&end=2025-01-01T04:59:00Z"
        v = synth.Venue(ROWS)
        for bad in (good.replace("sip", "iex"), good.replace("raw", "all"), good.replace("1Min", "5Min"), good.replace("SPY", "QQQ"),
                    good.replace("bars", "quotes"), good.replace("https", "http"), good.replace("data.", "api.")):
            g = A.Guard(v, os.path.join(self.base, "log"))
            g.begin("x")
            self.assertRaises(A.Halt, g, bad, None)
            self.assertRaises(A.Halt, g, good + "&start=x", None)     # stays shut afterwards
        self.assertEqual(v.calls, 0)

    def ask(self, start, end):
        v = synth.Venue(ROWS)
        g = A.Guard(v, os.path.join(self.base, "log"))
        g.begin("x")
        q = "".join("&%s=%s" % kv for kv in (("start", start), ("end", end)) if kv[1] is not None)
        try:
            g("https://data.alpaca.markets/v2/stocks/bars?symbols=SPY&feed=sip&adjustment=raw&timeframe=1Min" + q, None)
        except A.Halt as e:
            self.assertEqual((str(e), v.calls, os.path.exists(os.path.join(self.base, "log"))), ("REQUEST_SHAPE", 0, False))
        return v.calls

    def test_nothing_outside_the_authorized_period_is_sent(self):
        lo, hi = C.WINDOW
        self.assertEqual([self.ask(lo, "2016-02-01T04:59:00Z"), self.ask("2024-12-01T05:00:00Z", hi)], [1, 1])    # the first and last months
        os.remove(os.path.join(self.base, "log"))
        for start, end in (("2024-12-01T05:00:00Z", "2025-01-01T05:00:00Z"), ("2016-01-04T04:59:00Z", hi), ("2025-01-02T14:30:00Z", "2025-01-02T21:00:00Z"),
                           ("2026-11-30T05:00:00Z", "2026-12-01T04:59:00Z"), ("2026-12-01T14:30:00Z", "2026-12-01T20:59:00Z"),      # holdout; pilot date
                           (hi, lo), (None, hi), (lo, None), (None, None), ("", hi), (lo, "")):
            self.assertEqual(self.ask(start, end), 0, (start, end))

    def test_a_wrong_end_date_cannot_open_the_seal(self):
        """If LAST_DATE were ever wrong, the written-out window still stops the first request past 2024."""
        old, C.LAST_DATE = C.LAST_DATE, "2026-11-30"
        try:
            v = synth.Venue(ROWS)
            self.assertEqual(A.acquire(probe, None, os.path.join(self.base, "raw"), os.path.join(self.base, "log"), CLOCK, v, lambda s: None), "REQUEST_SHAPE")
            self.assertEqual(v.calls, 108)
        finally:
            C.LAST_DATE = old

    def test_partly_filled_pages_end_at_a3(self):
        """Every month is complete within 324 only if pages are full enough. Here they are not."""
        v = synth.Venue(ROWS, lambda m: 4)
        out = self.fails(v, "REQUEST_CEILING", {"I1"}, calls=324)          # 81 months finished, 27 never asked for
        self.assertEqual(out["integrity"]["checks"]["I3"], "PASS")       # the ceiling was respected, not raised


class Integrity(Stage):
    def data_fault(self, change, checks, page=1):
        """The response is complete, but its content breaks the given check."""
        def f(doc):
            change(doc["bars"]["SPY"])
        self.fails(synth.Venue(ROWS, faults={page: f}), "COMPLETE", checks)

    def test_i5(self):
        def setter(i, value):
            return lambda b: b[i].__setitem__("t", value(b))
        cases = {
            "unparsable": setter(1, lambda b: "2016-01-05 14:30:00"), "wrong type": setter(1, lambda b: 5),
            "hour 24": setter(1, lambda b: "2016-01-05T24:30:00Z"), "offset form": setter(1, lambda b: "2016-01-05T14:30:00+00:00"),
            "off the minute": setter(1, lambda b: "2016-01-05T14:30:01Z"), "sub-second": setter(1, lambda b: "2016-01-05T14:30:00.5Z"),
            "outside interval": setter(-1, lambda b: "2016-02-01T14:30:00Z")}
        for name, change in cases.items():
            with self.subTest(name):
                out = {"I5"} if name in ("off the minute", "sub-second") else {"I5", "I6"}
                self.data_fault(change, out)
                self.tearDown()
                self.setUp()

    def test_i5_after_the_last_interval(self):
        """In order and on the minute, but beyond the requested end."""
        self.data_fault(lambda b: b.append(dict(b[-1], t="2025-01-02T14:30:00Z")), {"I5"}, page=108)      # a sealed session, if ever returned, ends the study at A3

    def test_i5_before_the_first_interval(self):
        self.data_fault(lambda b: b.insert(0, dict(b[0], t="2016-01-01T14:30:00Z")), {"I5"})

    def test_i5_duplicate_and_reversed(self):
        for change in (lambda b: b.insert(1, dict(b[0])), lambda b: b.reverse()):
            self.data_fault(change, {"I5"})
            self.tearDown()
            self.setUp()

    def test_i5_duplicate_across_pages(self):
        def f(doc):
            doc["bars"]["SPY"].insert(0, ROWS[9][1])
        v = synth.Venue(ROWS, lambda m: 2, {2: f})
        self.fails(v, "COMPLETE", {"I5"})

    def test_i6_session_without_regular_bars(self):
        self.data_fault(lambda b: b.pop(3), {"I6"})
        self.tearDown()
        self.setUp()
        for hhmm in ("14:29", "21:00"):                     # 09:29 and 16:00 New York are outside m 0..389
            self.data_fault(lambda b: b[3].__setitem__("t", b[3]["t"][:11] + hhmm + ":00Z"), {"I6"})
            self.tearDown()
            self.setUp()

    def test_i7(self):
        bads = [{"o": 0}, {"l": -1.0}, {"c": "100"}, {"h": None}, {"o": True}, {"h": 100.4}, {"l": 100.1}, {"o": 98.9}, {"c": 101.1},
                {"h": 10 ** 400},
                dict.fromkeys("ohlc", 0), dict.fromkeys("ohlc", True), dict.fromkeys("ohlc", -5.0)]
        for kw in bads:
            with self.subTest(kw):
                self.data_fault(lambda b: b[2].update(kw), {"I7"})
                self.tearDown()
                self.setUp()

    def test_missing_field_is_structure(self):
        self.data_fault(lambda b: b[2].pop("c"), {"I2"})

    def test_bad_price_outside_sessions_is_tolerated(self):
        t = CLOCK.epoch("2016-01-04", 8, 0)
        hol = CLOCK.epoch("2016-11-25", 10, 0)
        rows = sorted(ROWS + [(t, synth.bar(t, (0, 0, 0, 0))), (hol, synth.bar(hol, (0, 0, 0, 0)))], key=lambda r: r[0])
        rc, out = self.acquire(synth.Venue(rows))
        n = out["integrity"]["counts"]
        self.assertEqual((rc, n["bars_outside_hours"], n["bars_other_dates"]), (0, 1, 1))

    def test_empty_page_with_null_bars(self):
        rows = [r for r in ROWS]
        def f(doc):
            doc["bars"] = None
        rc, _ = self.acquire(synth.Venue(rows, lambda m: 2, {2: f}))
        self.assertEqual(rc, 10)                            # accepted as a page; the lost sessions fail I6

    def test_log_rules(self):
        self.acquire(synth.Venue(ROWS, lambda m: 2))
        raw, log = os.path.join(self.base, "raw"), I.read_log(os.path.join(self.base, "REQUEST_LOG.jsonl"))
        failed = lambda lg: {k for k, v in I.check(raw, lg, SESS, CLOCK)[0]["checks"].items() if v == "FAIL"}  # noqa: E731
        copy = lambda: json.loads(json.dumps(log))  # noqa: E731
        self.assertEqual(failed(copy()), set())
        for key in ("feed", "adjustment", "timeframe", "symbols"):
            x = copy()
            x[100]["params"][key] = "other"
            self.assertEqual(failed(x), {"I4"})
        x = copy()
        x.append(dict(x[0], seq=999))                       # a repeated request is a retry
        self.assertIn("I3", failed(x))
        x = copy()
        for r in x:
            if r["e"] == "SEND" and r["interval"] == "2016-02":
                r["params"]["start"] = "2016-02-01T05:01:00Z"
        self.assertIn("I1", failed(x))                      # one-minute gap
        self.assertIn("I1", failed([r for r in x if r["e"] == "RECV" or r["interval"] != "2024-12"]))
        x = copy()
        x[3]["status"] = 403
        self.assertIn("I2", failed(x))
        x = copy()
        x[2]["params"]["page_token"] = "zz"
        self.assertIn("I2", failed(x))                      # broken token chain
        x = [r for r in copy() if not (r["e"] == "SEND" and r["interval"] == "2016-01" and r["page"] == 2)]
        self.assertIn("I2", failed(x))                      # chain does not end in null
        for value in (None, "soon"):
            x = copy()
            x[0]["params"]["start"] = value                 # unreadable interval
            self.assertEqual(failed(x), {"I1", "I2"})
        self.assertEqual(failed([]), {"I1", "I2", "I4"})
        many = copy() + [dict(log[0], seq=1000 + i, interval="z%d" % i) for i in range(200)]
        self.assertIn("I3", failed(many))

    def test_altered_raw_file(self):
        self.acquire(synth.Venue(ROWS))
        p = os.path.join(self.base, "raw", "2016-01", "bars_p001.json")
        with open(p, "ab") as f:
            f.write(b" ")
        self.auth("E4")
        self.assertRaises(M.Refused, M.run_evaluate, self.base, CODE, "SYNTHETIC", lambda: CODE)    # refused, unspent
        self.assertFalse(os.path.exists(os.path.join(self.base, "E4.lock")))
        raw, log = os.path.join(self.base, "raw"), I.read_log(os.path.join(self.base, "REQUEST_LOG.jsonl"))
        self.assertEqual(I.check(raw, log, SESS, CLOCK)[0]["checks"]["I2"], "FAIL")
        os.remove(p)
        self.assertIsNone(I.read_page(p, "0"))

    def test_timestamp_parser_agrees_with_probe(self):
        for s in ("2016-01-04T14:30:00Z", "2024-02-29T23:59:59.123456789Z", "2026-11-30T21:00:00.000Z"):
            sec, whole = I.parse_ts(s)
            self.assertEqual(probe.parse_ts(s) // 10**9, sec)
            self.assertEqual(whole, probe.parse_ts(s) % 10**9 == 0)
        for s in ("2023-02-29T00:00:00Z", "2016-01-04T14:60:00Z", "2016-01-04T14:30:00z", "2016-01-04T14:30:00Z\n", None, 1):
            self.assertRaises(ValueError, I.parse_ts, s)

    def test_duplicate_json_key(self):
        p = os.path.join(self.base, "x")
        body = b'{"bars":null,"bars":null,"next_page_token":null}'
        with open(p, "wb") as f:
            f.write(body)
        self.assertIsNone(I.read_page(p, M.sha(p)))


class Gates(Stage):
    def refused(self, stage, text):
        with self.assertRaises(M.Refused) as c:
            M.preflight(self.base, stage, CODE)
        self.assertIn(text, str(c.exception))
        self.assertFalse(os.path.exists(os.path.join(self.base, stage + ".lock")))

    def test_locked_by_default(self):
        self.refused("E3", "missing")
        self.refused("E4", "missing")

    def test_authorization_record(self):
        for kw in ({"E2_PASS_COMMIT": None}, {"ENG_HOLDOUT_ADJUDICATION_COMMIT": None}, {"ENG_HOLDOUT_ADJUDICATION_COMMIT": "none"},
                   {"FOUNDER_DISPATCH": "x"}, {"STAGE": "E4"}, {"EXTRA": "1"}, {"E2_PASS_COMMIT": "B" * 40}):
            self.auth("E3", **kw)
            self.refused("E3", "incomplete or malformed")
        self.auth("E3", CODE_SHA256="e" * 64)
        self.refused("E3", "different code")
        p = os.path.join(self.base, "E3_AUTHORIZATION.txt")
        self.auth("E3")
        text = read(p, "r", encoding="ascii")
        with open(p, "w", encoding="utf-16") as f:
            f.write(text)
        self.refused("E3", "not plain ASCII")
        with open(p, "w", encoding="ascii") as f:
            f.write(text + "STAGE=E3\n")
        self.refused("E3", "incomplete or malformed")
        self.auth("E3")
        M.preflight(self.base, "E3", CODE)

    def test_existing_artifacts_block(self):
        self.auth("E3")
        for name in ("E3.lock", "raw", "REQUEST_LOG.jsonl", "INTEGRITY_SUMMARY.json", "E4.lock", "REPORT.json"):
            p = os.path.join(self.base, name)
            open(p, "w").close()
            with self.assertRaises(M.Refused):
                M.preflight(self.base, "E3", CODE)
            os.remove(p)
        M.preflight(self.base, "E3", CODE)
        old = M.MIN_FREE
        try:
            M.MIN_FREE = 1 << 62
            self.refused("E3", "free")
        finally:
            M.MIN_FREE = old

    def test_consume_is_atomic(self):
        M.consume(self.base, "E3", CODE)
        self.assertRaises(M.Refused, M.consume, self.base, "E3", CODE)

    def test_evaluation_gate(self):
        self.auth("E4")
        self.refused("E4", "no completed acquisition")
        self.acquire(synth.Venue(ROWS))
        self.auth("E4", INTEGRITY_SHA256="0" * 64)
        self.refused("E4", "not the authorized one")
        open(os.path.join(self.base, "REPORT.json"), "w").close()
        self.auth("E4")
        self.refused("E4", "already exists")

    def test_code_changed_or_defect_is_void(self):
        def refuse():
            raise M.Refused("x")
        for identity in (lambda: "f" * 64, refuse):
            self.acquire(synth.Venue(ROWS))
            self.auth("E4")
            rc, d, _ = M.run_evaluate(self.base, CODE, "SYNTHETIC", identity)
            self.assertEqual((rc, d["row"], d["cause"]), (11, "A4", "CODE_CHANGED"))
            self.tearDown()
            self.setUp()
        self.acquire(synth.Venue(ROWS))
        self.auth("E4")
        old = R.evaluate
        try:
            R.evaluate = lambda *_: 1 / 0
            rc, d, _ = M.run_evaluate(self.base, CODE, "SYNTHETIC", lambda: CODE)
        finally:
            R.evaluate = old
        self.assertEqual((rc, d["row"], d["cause"]), (11, "A4", "EVALUATOR_DEFECT"))
        self.assertRaises(M.Refused, M.run_evaluate, self.base, CODE)                 # spent

    def test_credentials(self):
        env = {"APCA_API_KEY_ID": "K" * 20, "APCA_API_SECRET_KEY": "S" * 40, "X": "1"}
        self.assertEqual(M.credentials(env), ("K" * 20, "S" * 40))
        self.assertEqual(env, {"X": "1"})
        for a, b in (("", "S" * 40), ("K" * 20, ""), ("K K" * 9, "S" * 40), ("K" * 20, "S" * 39 + "\x16"), ("K" * 7, "S" * 40)):
            env = {"APCA_API_KEY_ID": a, "APCA_API_SECRET_KEY": b}
            self.assertRaises(M.Refused, M.credentials, env)
            self.assertEqual(env, {})

    def test_code_identity(self):
        root = os.path.join(self.base, "pkg")
        for sub in ("src", "vendor", "data"):
            os.makedirs(os.path.join(root, sub))
            open(os.path.join(root, sub, "a"), "w").close()
        def manifest():
            with open(os.path.join(root, M.MANIFEST), "w", newline="\n") as f:
                for sub in ("src", "vendor", "data"):
                    f.write("%s  %s/a\n" % (M.sha(os.path.join(root, sub, "a")), sub))
        self.assertRaises(M.Refused, M.code_identity, root)                          # no manifest
        manifest()
        self.assertEqual(M.code_identity(root), M.sha(os.path.join(root, M.MANIFEST)))
        open(os.path.join(root, "src", "numpy.py"), "w").close()
        self.assertRaises(M.Refused, M.code_identity, root)                          # unlisted file
        os.remove(os.path.join(root, "src", "numpy.py"))
        with open(os.path.join(root, "src", "a"), "w") as f:
            f.write("x")
        self.assertRaises(M.Refused, M.code_identity, root)                          # altered file
        os.remove(os.path.join(root, "src", "a"))
        self.assertRaises(M.Refused, M.code_identity, root)                          # missing file

    def test_environment(self):
        M.check_environment()
        for name, bad in (("PYTHON", (3, 11)), ("NUMPY", "0"), ("TZDATA", "0"), ("SEED", 1), ("SESSIONS_COUNT", 1)):
            old = getattr(C, name)
            try:
                setattr(C, name, bad)
                self.assertRaises((M.Refused, ValueError), M.check_environment)
            finally:
                setattr(C, name, old)

    def test_command_line(self):
        for argv in (["x"], ["x", "trade"], ["x", "acquire", "extra"]):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(M.main(argv), 2)
            self.assertIn("REFUSED", out.getvalue())

    def cli(self, *argv):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            rc = M.main(["cp_main.py"] + list(argv))
        return rc, out.getvalue()

    def test_command_line_stages(self):
        """The real entry point, with the code hash, home folder and transport replaced."""
        saved = {k: os.environ.get(k) for k in ("USERPROFILE", "HOME", "APCA_API_KEY_ID", "APCA_API_SECRET_KEY")}
        old = M.code_identity, probe.http_get, A.SLEEP_S, probe.SLEEP_S, M.run_evaluate
        home, self.base = self.base, os.path.join(self.base, "SentinelRuns", M.FOLDER)
        os.makedirs(self.base)
        try:
            M.code_identity, probe.http_get, A.SLEEP_S, probe.SLEEP_S = lambda: CODE, synth.Venue(ROWS), 0, 0
            os.environ["USERPROFILE"] = home
            self.assertEqual(self.cli("identity"), (0, "CODE_SHA256=%s\n" % CODE))
            self.assertEqual(self.cli("preflight-E3")[0], 2)
            self.auth("E3")
            self.assertEqual(self.cli("preflight-E3"), (0, "PREFLIGHT OK\n"))
            for k in ("APCA_API_KEY_ID", "APCA_API_SECRET_KEY"):
                os.environ.pop(k, None)
            self.assertEqual(self.cli("acquire")[0], 2)                               # no keys: nothing spent
            self.assertFalse(os.path.exists(os.path.join(self.base, "E3.lock")))
            os.environ["APCA_API_KEY_ID"], os.environ["APCA_API_SECRET_KEY"] = "K" * 20, "S" * 40
            rc, text = self.cli("acquire")
            self.assertEqual(rc, 0)
            self.assertIn("RESULT: INTEGRITY PASS", text)
            self.assertNotIn("APCA_API_KEY_ID", os.environ)
            os.environ["APCA_API_KEY_ID"], os.environ["APCA_API_SECRET_KEY"] = "K" * 20, "S" * 40
            self.assertEqual(self.cli("acquire")[0], 2)                               # second run
            self.auth("E4")
            M.run_evaluate = lambda base, code: old[4](base, code, "SYNTHETIC", lambda: CODE)
            rc, text = self.cli("evaluate")
            self.assertEqual(rc, 0)
            self.assertIn("ROW B1 | NO_CONCLUSION", text)
            os.environ.pop("USERPROFILE"), os.environ.pop("HOME", None)
            self.assertEqual(self.cli("preflight-E3")[0], 2)                          # no home folder
        finally:
            M.code_identity, probe.http_get, A.SLEEP_S, probe.SLEEP_S, M.run_evaluate = old
            for k, v in saved.items():
                os.environ.pop(k, None)
                if v is not None:
                    os.environ[k] = v
            self.base = home

    def test_environment_details(self):
        import importlib.metadata as md
        import cp_calendar
        real = md.version

        def absent(name):
            raise md.PackageNotFoundError(name)
        old_epoch, old_rng = cp_calendar.Clock.epoch, M.RNG_GOLDEN
        try:
            md.version = absent
            self.assertRaises(M.Refused, M.check_environment)
            md.version = real
            M.RNG_GOLDEN = "0"
            self.assertRaises(M.Refused, M.check_environment)
            M.RNG_GOLDEN = old_rng
            cp_calendar.Clock.epoch = lambda *a: 0
            self.assertRaises(M.Refused, M.check_environment)
        finally:
            md.version, cp_calendar.Clock.epoch, M.RNG_GOLDEN = real, old_epoch, old_rng


class Output(unittest.TestCase):
    def report(self):
        r, d = run_events(base_spec(n=40))
        return R.assemble(d, CODE, "SYNTHETIC", None, r)

    def test_deterministic_and_undefined_written(self):
        a = R.dumps(self.report())
        self.assertEqual(a, R.dumps(self.report()))
        self.assertIn(b'"UNDEFINED:EMPTY_SET"', a)          # the long-only arm is empty here

    def test_golden_report(self):
        """Prices from integer steps, so every platform must give the same bytes."""
        table = [synth.cents(i) for i in range(400)]
        table[7][200] = table[9][350] = None
        r, d = R.evaluate(table, SESS[:400])
        data = R.dumps(R.assemble(d, CODE, "SYNTHETIC", None, r))
        self.assertEqual(hashlib.sha256(data).hexdigest(), GOLDEN)
        # Without the custody field, and with C's version and protocol pins put back, the bytes are those of E1.
        old = json.loads(data)
        self.assertIsNone(old.pop("custody"))
        old["version"] = "MARKET-COUNTERPOSITION-001-E1 v1"
        old["protocol_commit"] = "ed4205912b1648d210592dfec0148f30b6018beb"
        old["protocol_sha256"] = "9a55663c8b809ddbb5ee23fa4f9b0b2dd0105aa23f7efa1576e42e77c694e8e3"
        old["stopping_sha256"] = "e9fbbdbb22c7aef44f5580dae8ad115f107853f06b8b4bce3ec7e1aa7ee4d6da"
        old = (json.dumps(old, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("ascii")
        self.assertEqual(hashlib.sha256(old).hexdigest(), GOLDEN_E1)

    def test_schema_blocks_anything_else(self):
        def put(path, v):
            rep = R.plain(self.report())
            x = rep
            for k in path[:-1]:
                x = x[k]
            x[path[-1]] = v
            return rep
        for path, v in ((("price",), 1.0), (("results", "counts", "failures"), 1.5), (("results", "counts", "failures"), -1), (("results", "counts", "failures"), True),
                        (("results", "failure_rate"), "SPY 401.2"), (("results", "failure_rate"), math.nan), (("results", "failure_rate"), None),
                        (("decision", "label"), "edge"), (("code_sha256",), "zz"), (("statements",), []), (("results", "control", "draws"), 9),
                        (("results", "arms", "C", "dates"), "2016")):
            self.assertRaises(ValueError, R.dumps, put(path, v))
        rep = R.plain(self.report())
        del rep["results"]["mae"]
        self.assertRaises(ValueError, R.dumps, rep)

    def test_zero_ratio(self):
        r, _ = run_events([(1, True, 0.0), (2, True, 0.0)])
        self.assertEqual(r["cost_ratio"]["1.0"].cause, "ZERO_DENOMINATOR")
        r, _ = run_events([(1, True, 4.0), (2, True, -4.0)])
        self.assertEqual(r["cost_ratio"]["1.0"], 0.25)


class Pins(unittest.TestCase):
    def test_constants(self):
        self.assertEqual((C.LOOKBACK, C.K_FIRST, C.K_LAST, C.CONFIRM, C.ENTRY, C.EXIT, C.STRIDE), (30, 30, 374, 5, 7, 15, 16))
        self.assertEqual((C.DRAWS, C.SEED, C.T_MIN, C.SE_ZERO, C.KAPPAS), (10000, 20261224, 2.24, 1e-12, (0.6, 1.0, 2.0)))
        self.assertEqual((C.MIN_FAILURES, C.MAX_SE, C.COVER_NUM, C.MAX_REQUESTS, C.MAX_MISSING, C.LATE_BAR_M), (3000, 0.5, 98, 324, 7, 385))
        self.assertEqual((C.SYMBOL, C.FEED, C.ADJUSTMENT, C.TIMEFRAME, C.PAGE_LIMIT), ("SPY", "sip", "raw", "1Min", 10000))
        self.assertEqual(M.sha(os.path.join(synth.ROOT, "vendor", "probe.py")), C.PROBE_SHA256)
        self.assertEqual((probe.HOST, probe.FEED), ("data.alpaca.markets", "sip"))


if __name__ == "__main__":
    unittest.main(verbosity=1)
