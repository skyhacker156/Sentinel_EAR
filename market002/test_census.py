"""MARKET-008-I synthetic tests: detectors D1/D2, freezing, outcomes, controls and the runner.

Synthetic data only. No network, credentials or market acquisition.
"""
import gzip
import hashlib
import json
import os
import tempfile
import unittest

from . import alloc, census, census_run, hist
from .engine import Replay, S, at
from .test_alloc import long_fixture
from .test_hist import make_archive

HALF = S // 2
T_A, T_B, T_C, T_D, T_E, T_G = at(10, 10), at(10, 20), at(10, 30), at(10, 40), at(10, 50), at(12, 5, 40)


def quote(sym, t):
    """Base 99.99 / 100.01 (2 bp spread) with one scripted scenario per symbol."""
    b, a = 99.99, 100.01
    if sym in ("X", "Y"):                                         # A: abrupt bid drop for 3 s (Y 3 s later)
        t0 = T_A + (3 * S if sym == "Y" else 0)
        if t0 <= t < t0 + 3 * S:
            b = 99.50
    elif sym == "Z":                                              # B: ask moved 5 s earlier, then bid drops
        if T_B - 5 * S <= t < T_B + 3 * S:
            a = 100.10
        if T_B <= t < T_B + 3 * S:
            b = 99.50
    elif sym == "W":                                              # C: gradual bid drift, 0.03 per update
        if T_C <= t < T_C + 6 * S:
            b = 99.99 - 0.03 * ((t - T_C) // HALF + 1)
    elif sym == "V":                                              # D: bid drop after a 3 s quote silence
        if T_D <= t < T_D + 3 * S:
            b = 99.50
    elif sym == "U":                                              # E: two 1 s drops 30 s apart
        if T_E <= t < T_E + S or T_E + 30 * S <= t < T_E + 31 * S:
            b = 99.50
    elif sym == "NVDA":                                           # G: inside a motivating window
        if T_G <= t < T_G + 2 * S:
            b = 99.50
    return b, a


class SimpleFixture:
    synthetic, retrospective = True, False

    def __init__(self, end=at(12, 10)):
        self.name, self.et_date, self.header_seed = "MARKET-008-I-synthetic", "2026-12-17", "c0" * 32
        self.spec_commit = self.c1_commit = self.c2_commit = "0" * 40
        self.session_start, self.end = at(9, 30), end
        self.symbols = {s: {} for s in ("NVDA", "U", "V", "W", "X", "Y", "Z")}
        frames = []
        t = self.session_start
        while t <= end:
            msgs = []
            for s in sorted(self.symbols):
                if s == "V" and T_D - 3 * S < t < T_D:
                    continue                                       # quote silence before scenario D
                b, a = quote(s, t)
                msgs.append({"T": "q", "S": s, "bp": b, "ap": a, "t": t})
            frames.append((t, msgs))
            t += HALF
        self.frames = frames


def build():
    fx = SimpleFixture()
    rp = Replay(fx)
    rp._apply_until(fx.end)
    ctx = census.Context(rp, alloc.decision_window(fx))
    cands, opp = census.detect(ctx)
    frozen = census.freeze(cands, opp, alloc.decision_window(fx), {"et_date": fx.et_date})
    return ctx, cands, opp, frozen


class Detectors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ctx, cls.cands, cls.opp, cls.frozen = build()
        cls.frozen = json.loads(census.canonical(cls.frozen))      # as phase 2 sees it
        cls.evs = census.outcomes(cls.ctx, cls.frozen)

    def ev(self, d, sym, cell=census.PRIMARY, cl="widening"):
        return [e for e in self.frozen["lists"][d][cell][cl]["events"] if e["symbol"] == sym]

    def test_abrupt_one_sided_drop_detected_by_both(self):
        for d in census.DETECTORS:
            e = self.ev(d, "X")
            self.assertEqual(len(e), 1, d)
            self.assertEqual((e[0]["r"], e[0]["side"]), (T_A, "bid"))
            self.assertAlmostEqual(e[0]["disp_bp"], 1e4 * 0.49 / 100.0, places=3)

    def test_d2_only_when_opposite_drifted_against_history(self):
        self.assertEqual(self.ev("D1", "Z"), [])                    # ask 9 bp from its 60 s median > 2 bp tol
        z = self.ev("D2", "Z")
        self.assertEqual([e["r"] for e in z], [T_B])
        self.assertAlmostEqual(z[0]["opposite_move_bp"], 0.0)

    def test_d1_only_for_gradual_drift(self):
        self.assertEqual(self.ev("D2", "W"), [])                    # each local step 0.03 < 0.10 threshold
        w = self.ev("D1", "W")
        self.assertEqual([e["r"] for e in w], [T_C + 3 * HALF])     # fourth step: 0.12 >= 0.10

    def test_d2_requires_fresh_previous_update(self):
        self.assertEqual(self.ev("D2", "V"), [])
        self.assertEqual([e["r"] for e in self.ev("D1", "V")], [T_D])
        self.assertGreaterEqual(self.opp["D2"]["not_evaluable"].get("previous_older_than_2s", 0), 1)

    def test_refractory_and_candidates(self):
        L = self.frozen["lists"]["D1"][census.PRIMARY]["widening"]
        self.assertEqual([e["r"] for e in L["events"] if e["symbol"] == "U"], [T_E])   # second drop suppressed
        u_cands = [c for c in self.cands["D1"][census.PRIMARY]["widening"] if c["symbol"] == "U"]
        self.assertTrue(any(c["r"] >= T_E + 30 * S for c in u_cands))

    def test_cluster_across_symbols(self):
        x, y = self.ev("D1", "X")[0], self.ev("D1", "Y")[0]
        self.assertEqual(x["cluster"], y["cluster"])
        self.assertEqual(x["cluster_label"], "multi_symbol")

    def test_motivating_window_excluded_from_evidence(self):
        g = self.ev("D1", "NVDA")
        self.assertTrue(g and all(e["motivating_window"] for e in g))
        s = census.summarize_list(self.evs["D1"][census.PRIMARY]["widening"], self.frozen["opportunities"]["D1"],
                                  census.PRIMARY, "widening", True)
        self.assertNotIn("NVDA", s["by_symbol"])
        self.assertGreaterEqual(s["events_in_motivating_windows"], 1)
        cal = census.calibration(self.evs)
        self.assertTrue(any(r["symbol"] == "NVDA" for r in cal["rows"]))
        self.assertIn("CALIBRATION ONLY", cal["label"])

    def test_contraction_mechanically_infeasible_under_d1(self):
        s = census.summarize_list(self.evs["D1"][census.PRIMARY]["contraction"], self.frozen["opportunities"]["D1"],
                                  census.PRIMARY, "contraction", True)
        self.assertEqual(s["opportunities"], 0)
        self.assertTrue(s["mechanically_infeasible"])
        self.assertIsNone(s["events_per_10k_opportunities"])

    def test_d2_contraction_flags_return_of_displaced_side(self):
        cs = self.frozen["lists"]["D2"]["k2_f5"]["contraction"]["events"]
        x = [e for e in cs if e["symbol"] == "X"]
        self.assertTrue(x and all(e["follows_widening_candidate_60s"] for e in x))

    def test_frozen_lists_contain_no_outcome_information(self):
        fz = json.loads(census.canonical(build()[3]))
        for d in census.DETECTORS:
            for c in census.CELLS:
                for cl in census.CLASSES:
                    for e in fz["lists"][d][c][cl]["events"]:
                        self.assertFalse({"horizons", "evolution", "controls", "economics"} & set(e))

    def test_first_and_sustained_recovery_and_repeated_displacement(self):
        x = [e for e in self.evs["D1"][census.PRIMARY]["widening"] if e["symbol"] == "X"][0]["evolution"]
        self.assertEqual(x["first_recovery_s"], 3.0)
        self.assertEqual(x["sustained_recovery_s"], 3.0)
        self.assertEqual(x["repeated_displacements_after_first_recovery"], 0)
        self.assertTrue(x["visible_on_1s_grid"])
        self.assertEqual(x["frozen_sampler_seconds_displaced"], 3)
        u = [e for e in self.evs["D1"][census.PRIMARY]["widening"] if e["symbol"] == "U"][0]["evolution"]
        self.assertEqual(u["first_recovery_s"], 1.0)
        self.assertEqual(u["repeated_displacements_after_first_recovery"], 1)
        self.assertEqual(u["first_repeated_displacement_s"], 30.0)
        self.assertEqual(u["sustained_recovery_s"], 1.0)            # recovered for >= 10 s before the repeat

    def test_fixed_horizons_and_precedence(self):
        x = [e for e in self.evs["D1"][census.PRIMARY]["widening"] if e["symbol"] == "X"][0]["horizons"]
        self.assertEqual(set(x), {str(h) for h in census.HORIZONS})
        self.assertEqual(x["1"]["class"], "STILL_DISPLACED")        # before PERSISTENT_WIDE, which also holds
        self.assertTrue(x["1"]["persistent_wide"])
        self.assertEqual(x["5"]["class"], "RECOVERED")
        f = {"usable": True, "recovered": True, "adjusted": True, "deteriorated": False, "persistent_wide": True}
        self.assertEqual(census.classify(f), "ADJUSTED")
        self.assertEqual(census.classify(dict(f, deteriorated=True)), "DETERIORATED")
        self.assertEqual(census.classify(dict(f, recovered=False, adjusted=False, still_displaced=True)),
                         "STILL_DISPLACED")
        self.assertEqual(census.classify({"usable": False}), "UNOBSERVABLE")

    def test_controls_use_only_information_at_selection(self):
        e = [e for e in self.evs["D1"][census.PRIMARY]["widening"] if e["symbol"] == "X"][0]
        base = census.controls(self.ctx, e, [])
        t = base[0]["t"]
        past = census.controls(self.ctx, e, [{"symbol": "X", "r": t - 100 * S}])
        self.assertEqual((past[0]["status"], past[0]["reason"]), ("UNAVAILABLE", "detected_event_in_previous_300s"))
        fut = census.controls(self.ctx, e, [{"symbol": "X", "r": t + 100 * S}])
        self.assertNotEqual(fut[0].get("reason"), "detected_event_in_previous_300s")
        if fut[0]["status"] == "AVAILABLE":
            self.assertFalse(fut[0]["future_clean"])
        self.assertEqual(len(base), census.CONTROLS_PER_EVENT)       # unavailable ones are reported, not replaced


class OneSymbolFixture:
    synthetic, retrospective = True, False

    def __init__(self, fn, end):
        self.name, self.et_date, self.header_seed = "MARKET-008-I-C1", "2026-12-17", "c1" * 32
        self.spec_commit = self.c1_commit = self.c2_commit = "0" * 40
        self.session_start, self.end = at(9, 30), end
        self.symbols = {"X": {}}
        self.frames = []
        t = self.session_start
        while t <= end:
            q = fn(t)
            if q is not None:
                self.frames.append((t, [{"T": "q", "S": "X", "bp": q[0], "ap": q[1], "t": t}]))
            t += HALF


def primary_event(fn, end):
    fx = OneSymbolFixture(fn, end)
    rp = Replay(fx)
    rp._apply_until(fx.end)
    ctx = census.Context(rp, alloc.decision_window(fx))
    cands, opp = census.detect(ctx)
    fz = json.loads(census.canonical(census.freeze(cands, opp, alloc.decision_window(fx), {})))
    e = fz["lists"]["D1"][census.PRIMARY]["widening"]["events"][0]
    return ctx, e


class C1Regressions(unittest.TestCase):
    R = at(10, 10)

    # B1 ------------------------------------------------------------------------------------------------
    def test_actual_motivating_selections_are_excluded(self):
        self.assertTrue(census.motivating_selection("NVDA", at(12, 0)))      # alert 330 s before disturbance
        self.assertTrue(census.motivating_selection("AMZN", at(15, 20)))
        self.assertTrue(census.motivating_selection("NVDA", at(12, 45)))     # third: span overlaps 12:50:30
        self.assertFalse(census.motivating_selection("NVDA", at(11, 0)))
        self.assertFalse(census.motivating_selection("AMZN", at(12, 0)))
        cell = {"status": "USABLE", "mid_bp": 1.0, "long_touch_bp": 0.5}
        grid = {k: dict(cell) for k in ("30-330", "30-360", "60-330", "60-360")}
        recs = [{"policy": "B", "leg": "selected", "matched": True, "seq": i, "symbol": s, "p": p,
                 "retrospective": {"grid": grid}}
                for i, (s, p) in enumerate((("NVDA", at(12, 0)), ("AMZN", at(15, 20)), ("AAPL", at(11, 0))))]
        c = census.contamination(recs, {"D1": {}})["B"]["matched_1030_1530"]["selected"]["observer_weighted"]
        for k in grid:
            self.assertEqual(c[k]["all_legs_reference"]["n"], 3)
            self.assertEqual(c[k]["excluding_motivating"]["n"], 1)
            self.assertEqual(c[k]["excluding_census_D1_and_motivating"]["n"], 1)

    def test_motivating_candidates_cannot_suppress_admissible_detections(self):
        cands = {d: {c: {cl: [] for cl in census.CLASSES} for c in census.CELLS} for d in census.DETECTORS}
        inside, outside = at(12, 11, 50), at(12, 12, 20)                     # windows end 12:12:00 for NVDA
        self.assertTrue(census.in_motivating("NVDA", inside))
        self.assertFalse(census.in_motivating("NVDA", outside))
        cands["D1"][census.PRIMARY]["widening"] = [{"symbol": "NVDA", "r": inside}, {"symbol": "NVDA", "r": outside}]
        opp = {d: {"evaluable_updates": 1, "contraction_feasible": {c: 0 for c in census.CELLS}}
               for d in census.DETECTORS}
        L = census.freeze(cands, opp, (0, 1), {})["lists"]["D1"][census.PRIMARY]["widening"]
        ev = {e["r"]: e["motivating_window"] for e in L["events"]}
        self.assertEqual(ev, {inside: True, outside: False})                # 30 s apart, both kept
        self.assertEqual(L["events_refractory_300s_evidentiary"], 1)
        self.assertEqual(L["candidates_in_motivating_windows"], 1)

    def test_motivating_window_updates_leave_denominators(self):
        _, _, opp, _ = build()
        for d in census.DETECTORS:
            o = opp[d]
            self.assertGreater(o["motivating_window_updates"], 0)
            self.assertEqual(o["updates_scanned"],
                             o["evaluable_updates"] + sum(o["not_evaluable"].values()) + o["motivating_window_updates"])

    # B2 ------------------------------------------------------------------------------------------------
    def test_stale_interval_cannot_certify_sustained_recovery(self):
        R = self.R

        def fn(t):
            if R + S < t < R + 11 * S:
                return None                                              # no update: quote goes STALE
            return (99.50, 100.01) if R <= t < R + S else (99.99, 100.01)
        ctx, e = primary_event(fn, at(10, 20))
        self.assertEqual(e["r"], R)
        ev = census.evolve(ctx, e)
        self.assertEqual(ev["first_recovery_s"], 1.0)
        self.assertEqual(ev["sustained_recovery_s"], 11.0)               # not 1.0
        self.assertFalse(ev["sustained_recovery_censored"])

    # B3 ------------------------------------------------------------------------------------------------
    def test_confirmation_inspects_updates_beyond_300s(self):
        R = self.R

        def fn(t):
            if R <= t < R + 299 * S:
                return (99.50, 100.01)
            if R + 301 * S <= t < R + 305 * S:
                return (99.00, 100.01)                                   # deterioration at +301 s
            return (99.99, 100.01)
        ctx, e = primary_event(fn, at(10, 30))
        ev = census.evolve(ctx, e)
        self.assertEqual(ev["first_recovery_s"], 299.0)
        self.assertIsNone(ev["sustained_recovery_s"])                    # +299, +299.5, +300 all fail
        self.assertFalse(ev["sustained_recovery_censored"])
        self.assertTrue(census.sustained_at(ctx, e, R + 305 * S))

    def test_insufficient_follow_up_is_censored(self):
        R = self.R

        def fn(t):
            return (99.50, 100.01) if R <= t < R + S else (99.99, 100.01)
        ctx, e = primary_event(fn, R + 6 * S)
        ev = census.evolve(ctx, e)
        self.assertEqual(ev["first_recovery_s"], 1.0)
        self.assertIsNone(ev["sustained_recovery_s"])
        self.assertTrue(ev["sustained_recovery_censored"])


class Runner(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fx0 = long_fixture()
        fx0.extra_msgs = [(t + 300000, {"T": "q", "S": s, "bp": 99.0, "ap": 100.0001, "t": t + 300000})
                          for s, t in (("MSFT", at(10, 40, 12)), ("AAPL", at(10, 40, 14)))]
        cls.tmp = tempfile.mkdtemp()
        cls.arch, cls.seal, _ = make_archive(cls.tmp, fx0)
        fx = hist.HistFixture(cls.arch)
        cls.L = os.path.join(cls.tmp, "L")
        os.makedirs(cls.L)
        cls.H = {}
        for p in "ABC":
            t = alloc.AllocReplay(fx, p).run().ledger.text()
            with open(os.path.join(cls.L, "ledger_%s.jsonl" % p), "w", encoding="ascii", newline="\n") as f:
                f.write(t)
            cls.H[p] = hashlib.sha256(t.encode()).hexdigest()
        cls.out = os.path.join(cls.tmp, "ok")
        cls.gate, cls.res = census_run.run(cls.arch, cls.L, cls.out, cls.seal, cls.H["A"], cls.H["B"], cls.H["C"],
                                           log=lambda *a: None)

    def test_pass_frozen_hash_and_outputs(self):
        self.assertEqual(self.gate["status"], "PASS")
        self.assertEqual(self.gate["market007_consistency"]["mismatch"], 0)
        with open(os.path.join(self.out, "detections.json"), encoding="ascii") as f:
            sha = hashlib.sha256(f.read().encode("ascii")).hexdigest()
        self.assertEqual(sha, self.gate["detections_sha256"])
        with open(os.path.join(self.out, "DETECTIONS.sha256"), encoding="ascii") as f:
            self.assertTrue(f.read().startswith(sha))
        self.assertEqual(sorted(os.listdir(self.out)), ["DETECTIONS.sha256", "GATE.json", "RESULTS.md",
                                                        "detections.json", "events_outcomes.jsonl.gz",
                                                        "results.json"])
        w = self.res["detectors"]["D1"][census.PRIMARY]["widening"]
        self.assertEqual(w["evidentiary_events"], 2)
        self.assertEqual(w["evidentiary_clusters"], 1)
        self.assertIn("economics_iex_displayed", w)
        self.assertIn("CONSOLIDATED_UNKNOWN", w["economics_iex_displayed"]["label"])
        c = self.res["contamination_market007"]["B"]["full_session"]["selected"]["observer_weighted"]["30-330"]
        self.assertIn("excluding_census_D2_and_motivating", c)
        with gzip.open(os.path.join(self.out, "events_outcomes.jsonl.gz"), "rt", encoding="ascii") as f:
            self.assertIn("evolution", json.loads(f.readline()))

    def test_stops(self):
        for name, kw, frag in (("s1", dict(expect_seal="f" * 64), "seal"),
                               ("s2", dict(expect_a="0" * 64), "SHA-256")):
            out = os.path.join(self.tmp, name)
            args = dict(expect_seal=self.seal, expect_a=self.H["A"], expect_b=self.H["B"], expect_c=self.H["C"])
            args.update(kw)
            g, r = census_run.run(self.arch, self.L, out, log=lambda *a: None, **args)
            self.assertEqual((g["status"], r), ("STOP", None))
            self.assertIn(frag, g["reason"])
            self.assertEqual(os.listdir(out), ["GATE.json"])
        self.assertEqual(census_run.main(["run", "--archive", self.arch, "--ledgers", self.L, "--out",
                                          os.path.join(self.tmp, "cli"), "--expect-seal", self.seal,
                                          "--expect-ledger-a", "0" * 64]), 3)


if __name__ == "__main__":
    unittest.main()
