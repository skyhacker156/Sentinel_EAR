"""Claude OFC-108 F-5 probes R2/R3 (Claude-authored; not self-certifying).

R2: honest closures scanned ns-by-ns across the quote (UTC) and metadata (monotonic) freshness
    boundaries, with independent UTC and monotonic clocks that advance on EVERY read. For every
    bundle: (a) Codex p21_closure certifies it, (b) Claude's standalone verifier agrees,
    (c) the recorded P21_RESIDUAL.state equals an independent recomputation from the recorded
    snapshot and the journaled quote / observation times (no freshness bypass), and
    (d) both ELIGIBLE and UNRESOLVED labels occur, transitioning exactly once at the limit.
R3: the recorded snapshot is the one classification instant: exposure, position, sellable and
    residual labels are mutually consistent in every scanned bundle.

From the candidate harness:
    ORACLE_DIR=<ofc107 tools> PYTHONPATH=.:tests_i:<this dir> python -B -m unittest ofc108_claude_f5_probe_test
"""
from fractions import Fraction as F
from pathlib import Path
import os, subprocess, sys, tempfile, unittest

sys.path.insert(0, os.environ["ORACLE_DIR"])
from ofc105_claude_c8_adversarial_test import C8
from sl_pt_001i.journal import Journal
from sl_pt_001i.p21_closure import verify_fixture_bundle, write_fixture_bundle

NS = 10**9
EXIT_NO = lambda p: p.approval_token if p.side == "BUY" else "NO"
VERIFIER = os.path.join(os.environ["ORACLE_DIR"], "ofc107_p21_closure_verifier.py")
POS = {"EXACT_ZERO": "FLAT", "ELIGIBLE_RESIDUAL": "SELLABLE", "BELOW_QUANTITY_FLOOR": "DUST"}


class Ticker:
    def __init__(self, t): self.t = t
    def __call__(self):
        self.t += 1
        return self.t


class F5(C8):
    def _run(self, boundary, d):
        self.build(fee_rate=F(0), fee_in_btc=False)
        eng = self.engine
        eng.check_feasibility("D11R", "3000", "3000")
        orig = eng.closure

        def closure():
            obs, q = eng.latest_observation, eng.classification_quote
            age_q, age_m = eng.policy.freshness_s * NS, eng.policy.metadata_age_s * NS
            if boundary == "quote":       # UTC crosses quote limit; metadata comfortably fresh
                utc = q.t_ns + age_q + d
                mono = int(obs["received_mono_ns"]) + 1000
            else:                         # monotonic crosses metadata limit; quote fresh in UTC
                utc = max(q.t_ns, int(obs["received_utc_ns"])) + 1000
                mono = int(obs["received_mono_ns"]) + age_m + d
            eng.clock, eng.monotonic = Ticker(utc - 5), Ticker(mono - 5)   # reads before the snapshot advance both clocks
            return orig()
        eng.closure = closure
        out = eng.run(EXIT_NO)
        folder = Path(tempfile.mkdtemp()) / "bundle"
        write_fixture_bundle(eng, out, folder)
        return eng, folder

    @staticmethod
    def _expected(rows, policy):
        r = rows[-1]["body"]
        obs = [x["body"] for x in rows if x["type"] == "P21_METADATA"][-1]
        utc, mono = int(r["checked_utc_ns"]), int(r["checked_mono_ns"])
        lim_m = int(policy["metadata_age_s"]) * NS
        if not (0 <= utc - int(obs["received_utc_ns"]) <= lim_m and 0 <= mono - int(obs["received_mono_ns"]) <= lim_m):
            return "METADATA_UNRESOLVED"
        if not 0 <= utc - int(r["quote"]["t_ns"]) <= int(policy["freshness_s"]) * NS:
            return "QUOTE_UNRESOLVED"
        return "ELIGIBLE_RESIDUAL"

    def _scan(self, boundary):
        seq, problems = [], []
        for d in range(-30, 31):
            eng, folder = self._run(boundary, d)
            rows = Journal(str(folder / "journal.jsonl")).records
            policy = [x for x in rows if x["type"] == "P21_POLICY"][-1]["body"]["policy"]
            res, clo = rows[-1]["body"], rows[-2]["body"]
            try:
                verify_fixture_bundle(folder)
                codex = True
            except Exception as e:
                codex = False
                problems.append((d, "codex refused", str(e)))
            sa = subprocess.run([sys.executable, "-I", "-B", VERIFIER, str(folder)], capture_output=True).returncode == 0
            if sa != codex:
                problems.append((d, "verifiers disagree", codex, sa))
            exp = self._expected(rows, policy)
            if res["state"] != exp:
                problems.append((d, "state", res["state"], "expected", exp))
            pos = POS.get(res["state"], "UNRESOLVED")
            if not (clo["exposure_state"] == clo["position_state"] == pos):          # R3
                problems.append((d, "labels", clo["exposure_state"], clo["position_state"], res["state"]))
            sellable_ok = (clo["sellable_btc"] not in ("0", "UNKNOWN")) == (res["state"] == "ELIGIBLE_RESIDUAL")
            if not sellable_ok:
                problems.append((d, "sellable", clo["sellable_btc"], res["state"]))
            seq.append(res["state"])
        flips = sum(1 for a, b in zip(seq, seq[1:]) if a != b)
        return seq, flips, problems

    def test_R2_quote_boundary(self):
        seq, flips, problems = self._scan("quote")
        self.assertEqual(problems, [])
        self.assertEqual((seq[0], seq[-1], flips), ("ELIGIBLE_RESIDUAL", "QUOTE_UNRESOLVED", 1), seq)

    def test_R2_metadata_boundary(self):
        seq, flips, problems = self._scan("metadata")
        self.assertEqual(problems, [])
        self.assertEqual((seq[0], seq[-1], flips), ("ELIGIBLE_RESIDUAL", "METADATA_UNRESOLVED", 1), seq)


if __name__ == "__main__":
    unittest.main(verbosity=2)
