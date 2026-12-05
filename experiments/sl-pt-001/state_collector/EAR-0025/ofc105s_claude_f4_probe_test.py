"""Claude OFC-105 (Saturday resumption) F-4 probes D1-D8 against Codex a31158a.

New angles beyond C1-C12 (missing-proof and contradictory residual classification).
Offline, synthetic StubBroker only. From the candidate harness:
    ORACLE_DIR=<tools> PYTHONPATH=.:tests_i python -B ofc105s_claude_f4_probe_test.py

Each test asserts the SAFE expectation. A failure is a finding, not a test bug.
Tests named *_accepted document behaviour the verifier currently ACCEPTS; they pass
when the forgery is accepted and are reported as residuals, not as passes of a control.
"""
from fractions import Fraction as F
import json, os, sys, unittest

sys.path.insert(0, os.environ["ORACLE_DIR"])
from ofc105_claude_c8_adversarial_test import C8, rechain
from sl_pt_001i.journal import Journal
from sl_pt_001i.p21_closure import verify_fixture_bundle, write_fixture_bundle

EXIT_NO = dict(approve=lambda p: p.approval_token if p.side == "BUY" else "NO")


def rows(folder):
    return Journal(str(folder / "journal.jsonl")).records


def relabel(folder, state, exposure, dust="0", unresolved_exposure=None):
    """Rewrite residual state and the closure/result exposure labels consistently, then re-chain."""
    def ed(t, b):
        if t == "P21_RESIDUAL":
            b["state"] = state
        if t == "CLOSURE":
            b["exposure_state"] = b["position_state"] = exposure
            b["dust_btc"] = dust
            if unresolved_exposure:
                b["unresolved_exposure"] = unresolved_exposure
        return b
    def red(res):
        res["closure"]["exposure_state"] = res["closure"]["position_state"] = exposure
        res["closure"]["dust_btc"] = dust
        res["closure"]["p21_residual_state"] = state
        if unresolved_exposure:
            res["closure"]["unresolved_exposure"] = unresolved_exposure
    return ed, red


class F4Probe(C8):
    # ---------- missing / misbound proof
    def test_D1_latest_observation_grid_field_substituted_refused(self):
        """Proof is bound by digest to the latest P21_METADATA; changing the bound observation's grid
        field in the journal (raw asset untouched) must break the audit, not move the grid."""
        folder = self.bundle()
        last = max(r["seq"] for r in rows(folder) if r["type"] == "P21_METADATA")
        n = {"i": -1}
        def ed(t, b):
            n["i"] += 1
            if n["i"] == last:
                b["observation"]["fields"]["min_trade_increment"] = "0.0000000001"
            return b
        rechain(folder, ed)
        self.refuses(folder)

    def test_D2_proof_bound_to_superseded_observation_refused(self):
        folder = self.bundle()
        first = next(r["body"]["observation_digest"] for r in rows(folder) if r["type"] == "P21_METADATA")
        def ed(t, b):
            if t == "P21_RESIDUAL":
                b["grid_observation_digest"] = first
            return b
        rechain(folder, ed)
        self.refuses(folder)

    def test_D3_proof_with_wrong_quantity_increment_refused(self):
        folder = self.bundle()
        def ed(t, b):
            if t == "P21_RESIDUAL":
                b["quantity_increment"] = "0.0000000001"
            return b
        rechain(folder, ed)
        self.refuses(folder)

    def test_D4_partial_proof_each_field_alone_refused(self):
        for keep in ("grid_observation_digest", "reconcile_seq", "quantity_increment"):
            with self.subTest(keep=keep):
                folder = self.bundle()
                def ed(t, b, keep=keep):
                    if t == "P21_RESIDUAL":
                        for k in ("grid_observation_digest", "reconcile_seq", "quantity_increment"):
                            if k != keep:
                                b.pop(k, None)
                    return b
                rechain(folder, ed)
                self.refuses(folder)

    # ---------- contradictory classification
    def test_D5_sellable_relabelled_dust_refused(self):
        """Grid-sized eligible inventory (exit declined) relabelled BELOW_QUANTITY_FLOOR/DUST with
        a forged proof and dust quantity; would upgrade INCOMPLETE toward a dust disposition."""
        folder = self.bundle(**EXIT_NO)
        held = next(r["body"]["held_btc"] for r in rows(folder) if r["type"] == "P21_RESIDUAL")
        ed, red = relabel(folder, "BELOW_QUANTITY_FLOOR", "DUST", dust=held, unresolved_exposure="yes")
        rechain(folder, ed, red)
        self.refuses(folder)

    def test_D6_metadata_backdated_check_time_refused_or_bounded(self):
        """Move checked time far past metadata age: honest label ELIGIBLE must now contradict."""
        folder = self.bundle(**EXIT_NO)
        def ed(t, b):
            if t == "P21_RESIDUAL":
                b["checked_utc_ns"] = str(int(b["checked_utc_ns"]) + 10**15)
                b["checked_mono_ns"] = str(int(b["checked_mono_ns"]) + 10**15)
            return b
        rechain(folder, ed)
        self.refuses(folder)

    def test_D7_residual_quote_not_bound_to_journal_accepted(self):
        """RESIDUAL (non-blocking): the quote carried in P21_RESIDUAL is not cross-checked against
        any journaled market evidence (e.g. the EXIT PROPOSAL limit). A re-chained forger can flip
        SELLABLE <-> UNRESOLVED by editing only the embedded quote and labels. Disposition is
        unchanged (ROUND_TRIP_INCOMPLETE) and entries/operational closure stay 'no'."""
        folder = self.bundle(**EXIT_NO)
        base = verify_fixture_bundle(folder)["disposition"]
        def ed0(t, b):
            if t == "P21_RESIDUAL":
                b["quote"] = {"bid": "1", "ask": "2", "t_ns": b["quote"]["t_ns"]}
            return b
        ed1, red = relabel(folder, "BELOW_NOTIONAL_FLOOR", "UNRESOLVED")
        rechain(folder, lambda t, b: ed1(t, ed0(t, b)), red)
        r = verify_fixture_bundle(folder)          # accepted today
        self.assertEqual(r["disposition"], base)
        self.assertEqual(base, "ROUND_TRIP_INCOMPLETE")

    def test_D8_zero_inventory_residual_row_not_policy_bound_accepted(self):
        """RESIDUAL (nit): for exact-zero inventory the P21_RESIDUAL observation_digest is not checked
        (_derive_residual returns before reading it). Policy digest and any stray proof are still
        caught by audit() (first draft of this probe was wrong on those; corrected in place).
        Disposition is unaffected: flat is proven by fills and reconciliation."""
        folder = self.bundle(fee=False)
        def ed(t, b):
            if t == "P21_RESIDUAL":
                b["observation_digest"] = "f" * 64
            return b
        rechain(folder, ed)
        r = verify_fixture_bundle(folder)          # accepted today
        self.assertEqual(r["disposition"], "ROUND_TRIP_COMPLETED")


class F5Race(C8):
    """F-5 (new). Safe expectation: an HONEST run always produces a certifiable closure.
    The engine evaluates residual_state() separately for exposure_state, position_state and
    P21_RESIDUAL.state and then reads the clock again for checked_utc_ns. With a clock that
    advances on read (any real clock), a closure straddling the 15 s quote-freshness boundary
    yields contradictory labels and the verifier refuses an honest bundle. Fails closed; all
    suite clocks are frozen, so no existing test can observe it. EXPECTED TO FAIL at a31158a."""
    NS = 10**9

    def _closure_with_ticking_clock(self, extra_ns):
        self.build(fee_rate=F(0), fee_in_btc=False)
        self.engine.check_feasibility("D11R", "3000", "3000")
        eng, clk = self.engine, self.clock
        base_cls, orig = type(clk), eng.closure

        class Tick(base_cls):
            def __call__(self):
                self.t += 1
                return self.t

        def closure():
            clk.t += extra_ns
            clk.__class__ = Tick
            try:
                return orig()
            finally:
                clk.__class__ = base_cls
        eng.closure = closure
        out = eng.run(EXIT_NO["approve"])
        import tempfile
        from pathlib import Path
        folder = Path(tempfile.mkdtemp()) / "bundle"
        write_fixture_bundle(eng, out, folder)
        return folder

    def test_R1_honest_closure_at_quote_boundary_is_certifiable(self):
        refused = []
        for d in range(-40, 4):
            folder = self._closure_with_ticking_clock(13 * self.NS + d)
            try:
                verify_fixture_bundle(folder)
            except Exception as e:
                refused.append((d, str(e)))
        self.assertEqual(refused, [], f"{len(refused)}/44 honest bundles refused")


if __name__ == "__main__":
    unittest.main(verbosity=2)
