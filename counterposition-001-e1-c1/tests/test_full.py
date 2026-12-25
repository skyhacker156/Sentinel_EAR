"""Full-size synthetic scenarios: 2,721 sessions of 390 bars. A few minutes. Prints a summary for the record."""
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth
import oracle
import numpy as np

import cp_calendar as K
import cp_const as C
import cp_core as X
import cp_main as M
import cp_report as R

synth.block_network()
SESS = K.load_sessions()


def table(seed, change=lambda s, b: b):
    rng = np.random.default_rng(seed)
    return [change(s, synth.walk(rng)) for s in range(len(SESS))]


def show(name, r, d):
    c, x = r["arms"]["C"], r["contrast"]
    f = lambda v: "%7.3f" % v if isinstance(v, float) else repr(v)  # noqa: E731
    print("%-28s %-4s %-11s %-8s n=%d mean=%s se=%s t=%s | C-H=%s t=%s | I0=%s I1=%s | net1.0=%s" % (
        name, d["row"], d["cause"], d["cost_row"], c["n"], f(c["mean"]), f(c["se"]), f(c["t"]), f(x["mean"]), f(x["t"]),
        f(r["arms"]["I0"]["mean"]), f(r["arms"]["I1"]["mean"]), f(r["net"]["1.0"]["mean"])), flush=True)


class Full(unittest.TestCase):
    def go(self, name, tab, row, cost="NOT_APPLIED"):
        r, d = R.evaluate(tab, SESS)
        show(name, r, d)
        self.assertEqual((d["row"], d["cost_row"]), (row, cost))
        return r

    def test_no_edge_and_illusion(self):
        for seed in (101, 102, 103):
            r = self.go("no edge, seed %d" % seed, table(seed), "B2")
            for arm in ("I0", "I1"):                          # false measures look strong on pure noise
                self.assertGreater(r["arms"][arm]["mean"], 2.0)
                self.assertGreater(r["arms"][arm]["t"], 10.0)
            self.assertLess(abs(r["arms"]["C"]["t"]), 3.0)

    def test_planted_after_failures(self):
        for bp, cost in ((0.8, "C1"), (1.7, "C2"), (3.0, "C3")):
            r = self.go("planted %.1f bp, failures" % bp, table(201, lambda s, b: synth.plant(b, bp)), "B6", cost)
            self.assertLess(abs(r["arms"]["C"]["mean"] - bp), 4 * r["arms"]["C"]["se"])

    def test_planted_everywhere(self):
        self.go("planted 3 bp, both groups", table(202, lambda s, b: synth.plant(b, 3.0, 3.0)), "B3")

    def test_planted_first_half_only(self):
        self.go("planted 4 / -1.5 bp by half", table(203, lambda s, b: synth.plant(b, 4.0 if s < 1361 else -1.5)), "B5")

    def test_missing_minutes(self):
        def holes(n_bad):
            def f(s, b):
                b = list(b)
                for m in range(100, 108 if s < n_bad else 107):
                    b[m] = None
                return b
            return f
        self.go("54 sessions missing 8", table(204, holes(54)), "B2")
        self.go("55 sessions missing 8", table(204, holes(55)), "B1")

    def test_second_implementation_full_size(self):
        tab = table(205, lambda s, b: synth.plant(b, 1.0))
        scan, o = X.scan_all(tab), oracle.scan(tab)
        self.assertEqual([(e.s, e.k, e.d, e.F) for e in scan.events], [e[:4] for e in o[1]])

    def test_end_to_end(self):
        """Fake venue -> pages on disk -> integrity -> evaluation, with extended hours and early-close days present."""
        clock, tab = K.Clock(), table(206, lambda s, b: synth.plant(b, 3.0))
        rows = synth.rows_from(tab, SESS, clock)
        for date in ("2016-01-04", "2016-11-25", "2020-06-01"):
            for minute in (0, 1, 2):
                t = clock.epoch(date, 8, minute)
                rows.append((t, synth.bar(t, (1.0, 1.0, 1.0, 1.0))))
        rows.sort(key=lambda r: r[0])
        get = synth.Venue(rows, lambda label: 2)
        base, code = tempfile.mkdtemp(), "a" * 64
        try:
            auth = {"STAGE": "E3", "CODE_SHA256": code, "E2_PASS_COMMIT": "b" * 40, "FOUNDER_DISPATCH": "SYNTHETIC-TEST",
                    "ENG_HOLDOUT_ADJUDICATION_COMMIT": "c" * 40}

            def write(rec):
                with open(os.path.join(base, rec["STAGE"] + "_AUTHORIZATION.txt"), "w", encoding="ascii") as f:
                    f.write("".join("%s=%s\n" % kv for kv in rec.items()))
            write(auth)
            rc, out, digest = M.run_acquire(base, code, ("K" * 20, "S" * 40), get, lambda s: None, lambda: code)
            print("end to end acquisition:", rc, out["integrity"]["counts"], flush=True)
            self.assertEqual((rc, out["integrity"]["counts"]["requests"]), (0, 262))
            write(dict(auth, STAGE="E4", INTEGRITY_SHA256=digest))
            rc, d, digest = M.run_evaluate(base, code, "SYNTHETIC", lambda: code)
            self.assertEqual((rc, d["row"], d["cost_row"]), (0, "B6", "C3"))
            r, d2 = R.evaluate(tab, SESS)
            show("end to end, planted 3.0 bp", r, d2)
            integ = dict(out["integrity"])
            self.assertEqual(M.sha(os.path.join(base, "REPORT.json")), digest)
            self.assertEqual(M.hashlib.sha256(R.dumps(R.assemble(d2, code, "SYNTHETIC", integ, r, out["custody"]))).hexdigest(), digest)
            if len(sys.argv) > 1 and sys.argv[1].endswith(".json"):
                shutil.copy(os.path.join(base, "REPORT.json"), sys.argv[1])
        finally:
            shutil.rmtree(base)


if __name__ == "__main__":
    unittest.main(argv=sys.argv[:1], verbosity=1)
