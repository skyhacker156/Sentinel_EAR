"""MARKET-005-I synthetic tests: allocation policies A-D, analysis rules and the founder-local runner.

Synthetic data only. No network, credentials or market acquisition.
"""
import hashlib
import json
import os
import tempfile
import unittest
from collections import Counter

from . import alloc, alloc_report as AR, alloc_run, fixtures as F, hist_run
from .engine import ELLS, Replay, S, at
from .test_hist import make_archive

REF = {"example1": "c3fc52494df527da6eabaacd8de6a4958e3b396f808e24f5827cd1909ba8a811",
       "example2": "37371f304cb495f51edc828ffa611bee8cdfed67812aba2bfae20db32d8039bd",
       "example3": "32d10b143df57fad67716933dc32083dbb3ff2a6577e42ccaa52dc5aed6b97c3"}
LONG_SPREADS = {"AAPL": 1.0, "AMD": 2.0, "IWM": 4.0, "MSFT": 3.0, "NVDA": 6.0, "QQQ": 1.0, "SPY": 1.5, "TSLA": 12.0}


def long_fixture(end=at(11, 42), amp=1.0, drop=()):
    """Eight symbols whose midpoints step up and down on staggered periods, so rankings rotate for hours."""
    fx = F.Fixture("MARKET-005-I-long-rotation", end=end)
    for i, (name, sp) in enumerate(sorted(LONG_SPREADS.items())):
        m, steps, t, sign = 100.0, [], at(10, 5) + 41 * i * S, 1
        while t < end:
            m *= 1 + sign * amp * (4 + 3 * i) / 1e4
            steps.append((t, m))
            sign = -sign
            t += (180 + 23 * i) * S
        fx.add(name, price=100.0, m0=100.0, d1=0.0, d2=0.0, spread_bp=sp, base_s=10, base_size=200, steps=steps)
    fx.drop = list(drop)
    return fx


class Calendar:
    """Minimal fixture stand-in for calendar arithmetic of a full historical session."""
    session_start, end, et_date, header_seed = at(9, 30), at(16, 2), "2026-12-17", "ab" * 32


class FrozenEquivalence(unittest.TestCase):
    def test_policy_a_reproduces_frozen_ledgers_byte_for_byte(self):
        for name, ref in REF.items():
            fx = getattr(F, name)()
            a = alloc.AllocReplay(fx, "A").run().ledger.text()
            self.assertEqual(a, Replay(getattr(F, name)()).run().ledger.text(), name)
            self.assertEqual(hashlib.sha256(a.encode()).hexdigest(), ref, name)

    def test_policy_a_on_long_fixture_equals_frozen(self):
        self.assertEqual(alloc.AllocReplay(long_fixture(), "A").run().ledger.text(),
                         Replay(long_fixture()).run().ledger.text())

    def test_unknown_policy_refused(self):
        with self.assertRaises(ValueError):
            alloc.AllocReplay(long_fixture(), "E")


class Slots(unittest.TestCase):
    def test_full_session_and_matched_budget(self):
        fx = Calendar()
        self.assertEqual(alloc.slots(fx, "A"), 42)                    # 7 session-hours x 6
        self.assertEqual(alloc.slots(fx, "B"), 36)                    # 36 ten-minute blocks
        self.assertEqual(alloc.slots(fx, "C"), 36)
        self.assertIsNone(alloc.slots(fx, "D"))
        for p in "ABC":
            self.assertEqual(alloc.slots(fx, p, alloc.MATCHED), 30, p)   # 10:30-15:30, five complete hours
        self.assertEqual(alloc.decision_window(fx), (at(10, 5), at(15, 54, 30)))

    def test_c_draws_are_calendar_only(self):
        fx = Calendar()
        d = alloc.c_draws(fx)
        self.assertEqual(len(d), 36)
        lo, hi = alloc.decision_window(fx)
        for k, t in d.items():
            self.assertTrue(lo <= t <= hi and (t - fx.session_start) // alloc.BLOCK10 == k)
            self.assertEqual(t % S, 0)
        # different market content, same calendar -> identical draws
        self.assertEqual(alloc.c_draws(long_fixture()), alloc.c_draws(long_fixture(amp=2.5)))


class Policies(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fx = long_fixture()
        cls.rp = {p: alloc.AllocReplay(cls.fx, p).run() for p in alloc.POLICIES}
        cls.res = {p: AR.analyze_policy(cls.rp[p], p, 40) for p in alloc.POLICIES}

    def _alerts(self, p):
        return list(self.rp[p].alerts.values())

    def test_a_budget_per_session_hour(self):
        c = Counter((a["arm"], (a["p"] - self.fx.session_start) // alloc.HOUR) for a in self._alerts("A"))
        self.assertTrue(c and max(c.values()) == 6)

    def test_b_at_most_one_per_block_no_carry_over(self):
        c = Counter((a["arm"], (a["p"] - self.fx.session_start) // alloc.BLOCK10) for a in self._alerts("B"))
        self.assertTrue(c and max(c.values()) == 1)
        self.assertLess(len(self._alerts("B")), len(self._alerts("A")))

    def test_c_only_at_drawn_seconds_shared_by_observers(self):
        draws = set(self.rp["C"].draws.values())
        al = self._alerts("C")
        self.assertTrue(al)
        self.assertTrue(all(a["p"] in draws for a in al))
        by_arm = {arm: {a["p"] for a in al if a["arm"] == arm} for arm in ("REMOVE", "RETAIN", "REVERSE")}
        self.assertTrue(all(v <= draws for v in by_arm.values()))

    def test_c_no_opportunity_recorded_never_redrawn(self):
        fx0 = long_fixture()
        k, t = sorted(alloc.c_draws(fx0).items())[4]
        fx = long_fixture(drop=[(t - 60 * S, t + 5 * S)])             # feed gap covering the draw
        rp = alloc.AllocReplay(fx, "C").run()
        self.assertEqual(rp.draws, alloc.c_draws(fx0))                 # the gap does not move the draw
        no = [x for x in rp.no_opp if x[2] == k]
        self.assertEqual(sorted(x[0] for x in no), ["REMOVE", "RETAIN", "REVERSE"])
        self.assertTrue(all(x[3] == "none_qualified" and x[1] == t for x in no))
        blk = [a for a in rp.alerts.values() if (a["p"] - fx.session_start) // alloc.BLOCK10 == k]
        self.assertEqual(blk, [])                                     # nothing later in the block: no redraw
        recs = [json.loads(x) for x in rp.ledger.lines if '"NO_OPPORTUNITY"' in x]
        self.assertTrue(all(r["redrawn"] is False for r in recs))
        # exactly one decision record (ALERT or NO_OPPORTUNITY) per observer per stepped block
        dec = Counter()
        for a in rp.alerts.values():
            dec[(a["arm"], (a["p"] - fx.session_start) // alloc.BLOCK10)] += 1
        for x in rp.no_opp:
            dec[(x[0], x[2])] += 1
        stepped = [b for b, tt in rp.draws.items() if tt <= fx.end]
        self.assertEqual(set(dec), {(arm, b) for arm in ("REMOVE", "RETAIN", "REVERSE") for b in stepped})
        self.assertEqual(set(dec.values()), {1})

    def test_d_unbudgeted_with_frozen_cooldown(self):
        d = self._alerts("D")
        self.assertGreater(len(d), 2 * len(self._alerts("A")))
        last = {}
        for a in sorted(d, key=lambda x: x["p"]):
            k = (a["arm"], a["symbol"])
            if k in last:
                self.assertGreaterEqual(a["p"] - last[k], 300 * S)
            last[k] = a["p"]
        self.assertFalse(self.res["D"]["gate_eligible"])
        self.assertIn("DIAGNOSTIC_ONLY", self.res["D"]["diagnostics"]["label"])

    def test_non_a_ledgers_declare_policy(self):
        for p in "BCD":
            self.assertEqual(json.loads(self.rp[p].ledger.lines[1])["policy"], p)

    def test_utilization_reported_separately(self):
        u = self.res["A"]["observers"]["REMOVE"]["utilization"]
        self.assertEqual(set(u), {"full_session", "matched_1030_1530"})
        self.assertEqual(u["full_session"]["slots"], 18)               # fixture ends 11:42: 3 session-hours
        self.assertEqual(u["matched_1030_1530"]["slots"], 12)
        self.assertIn("no_opportunity", self.res["C"]["observers"]["REMOVE"]["utilization"]["full_session"])

    def test_spread_restrictions_preserved(self):
        cells = self.res["A"]["observers"]["REMOVE"]["windows"]["full_session"]["30"]["spread_restrictions"]
        self.assertIn("RETROSPECTIVE_DIAGNOSTIC", cells["label"])
        keys = {"%dbp_%s" % (c, leg) for c in (2, 5, 10, 20, 50) for leg in ("both", "selected", "placebo")}
        self.assertEqual(set(cells["cells"]), keys)
        n = [cells["cells"]["%dbp_both" % c]["n_pairs"] for c in (2, 5, 10, 20, 50)]
        self.assertEqual(n, sorted(n))
        for c in (2, 5, 10, 20, 50):
            self.assertLessEqual(cells["cells"]["%dbp_both" % c]["n_pairs"],
                                 cells["cells"]["%dbp_selected" % c]["n_pairs"])

    def test_fill_is_not_called_a_bound(self):
        f = self.res["A"]["observers"]["REMOVE"]["windows"]["full_session"]["30"]["fill_sensitivity"]
        self.assertIn("NOT mathematical bounds", f["label"])
        self.assertFalse(any("bound" in k or "worst" in k for k in f))

    def test_reseed_posthoc_consistency(self):
        r = self.res["A"]["observers"]["REMOVE"]["windows"]["full_session"]["30"]["placebo_reseeds"]
        self.assertEqual(r["posthoc_mismatch"], 0)
        self.assertEqual(r["n_reseeds"], 40)

    def test_results_serialize(self):
        json.dumps(self.res, default=str)


def row(sel, plc, ms, mp, p=at(10, 40), ell=ELLS[0]):
    st = {ell: "RESOLVED" if ms is not None else "MISSING_EXIT"}
    return {"seq": 0, "arm": "REMOVE", "p": p, "sel": sel, "plc": plc, "hour": 1, "min_since_renewal": 10.0,
            "sel_spread": 1.0, "plc_spread": 1.0, "due": True, "M_sel": {ell: ms}, "M_plc": {ell: mp},
            "st_sel": st, "st_plc": {ell: "RESOLVED" if mp is not None else ("NO_PLACEBO" if plc is None
                                                                             else "MISSING_EXIT")},
            "SA_sel": {ell: None}, "SA_plc": {ell: None}}


class Rules(unittest.TestCase):
    ELL = ELLS[0]

    def test_missingness_gap_forces_descriptive_only(self):
        rows = [row("AAPL", "SPY", 5.0, 6.0) for _ in range(18)] + [row("AAPL", "SPY", 5.0, None) for _ in range(2)]
        c = AR.cell(Calendar(), rows, self.ELL, ["AAPL", "SPY"], {}, 0, "A")
        self.assertEqual(c["missingness"]["gap_pp"], 10.0)
        self.assertTrue(c["interpretation"].startswith("DESCRIPTIVE_ONLY"))
        rows2 = [row("AAPL", "SPY", 5.0, 6.0) for _ in range(20)]
        c2 = AR.cell(Calendar(), rows2, self.ELL, ["AAPL", "SPY"], {}, 0, "A")
        self.assertTrue(c2["interpretation"].startswith("EXPLORATORY_NO_INFERENCE"))

    def test_no_placebo_counts_as_placebo_missing(self):
        m = AR.missingness([row("AAPL", None, 5.0, None)], self.ELL)
        self.assertEqual((m["placebo_missing"], m["no_placebo"], m["gap_pp"]), (1, 1, 100.0))

    def test_composition_controls_both_legs_and_lists_unsupported(self):
        pr = [row("AAPL", "SPY", 4.0, 10.0), row("SPY", "AAPL", 8.0, 2.0), row("TSLA", "SPY", 30.0, 6.0)]
        c = AR.composition(pr, self.ELL, ["AAPL", "NVDA", "SPY", "TSLA"])
        self.assertEqual(c["support_symbols"], ["AAPL", "SPY"])
        self.assertEqual(c["unsupported_symbols"], {"NVDA": "neither", "TSLA": "selected_only"})
        # AAPL: 4 - 2 = 2; SPY: 8 - mean(10, 6) = 0 -> equal-weight mean 1.0 (TSLA leg excluded)
        self.assertEqual(c["delta_bp"], 1.0)
        self.assertEqual(c["n_unsupported_combinations"], 12 - 3)
        self.assertIn("NVDA>TSLA", c["unsupported_combinations"])
        self.assertNotIn("AAPL>SPY", c["unsupported_combinations"])

    def test_same_symbol_control_never_substitutes(self):
        class Stub:
            fx = Calendar()
            score_log = {}                                             # symbol ineligible everywhere

            def outcome(self, *a, **k):
                raise AssertionError("no outcome may be computed for an unavailable match")
        lo, hi = alloc.decision_window(Stub.fx)
        r = AR._psym(Stub(), "A", {"p": at(11, 0), "symbol": "AAPL", "arm": "REMOVE"}, 7, lo, hi)
        self.assertEqual((r["status"], r["reason"]), ("UNAVAILABLE", "ineligible_at_draw"))
        s = AR.psym_summary([dict(row("AAPL", "SPY", 5.0, 6.0), psym=r)], self.ELL)
        self.assertEqual((s["available"], s["unavailable"], s["n_complete"]), (0, 1, 0))
        self.assertIsNone(s["delta_bp"])


class Runner(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.arch, cls.seal, _ = make_archive(cls.tmp, long_fixture())
        _, _, text, _ = hist_run.derive(cls.arch, 30)
        cls.text, cls.ref = text, hashlib.sha256(text.encode()).hexdigest()

    def test_gate_pass_then_alternatives(self):
        out = os.path.join(self.tmp, "ok")
        gate, res = alloc_run.run(self.arch, out, self.seal, self.ref, n_reseeds=10, log=lambda *a: None)
        self.assertEqual(gate["status"], "PASS")
        with open(os.path.join(out, "ledger_A.jsonl"), encoding="ascii") as f:
            self.assertEqual(f.read(), self.text)
        self.assertEqual(set(res["policies"]), set("ABCD"))
        self.assertEqual(res["slots_per_observer"]["A"]["full_session"], 42)
        self.assertEqual(res["slots_per_observer"]["B"]["matched_1030_1530"], 30)
        self.assertEqual(sorted(os.listdir(out)), ["GATE.json", "RESULTS.md", "ledger_A.jsonl", "ledger_B.jsonl",
                                                   "ledger_C.jsonl", "ledger_D.jsonl", "results.json"])

    def test_wrong_reference_ledger_stops_before_alternatives(self):
        out = os.path.join(self.tmp, "stop")
        gate, res = alloc_run.run(self.arch, out, self.seal, "0" * 64, log=lambda *a: None)
        self.assertEqual((gate["status"], res), ("STOP", None))
        self.assertEqual(os.listdir(out), ["GATE.json"])
        self.assertEqual(alloc_run.main(["run", "--archive", self.arch, "--out", os.path.join(self.tmp, "s2"),
                                         "--expect-seal", self.seal, "--expect-ledger", "0" * 64]), 3)

    def test_wrong_seal_stops(self):
        out = os.path.join(self.tmp, "seal")
        gate, _ = alloc_run.run(self.arch, out, "f" * 64, self.ref, log=lambda *a: None)
        self.assertEqual(gate["status"], "STOP")
        self.assertNotIn("arm_a_ledger_sha256", gate)
        self.assertEqual(os.listdir(out), ["GATE.json"])


if __name__ == "__main__":
    unittest.main()
