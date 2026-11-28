"""Directive §5: longitudinal A/B/C comparator records; §3: outcome follow-up at 5/15/30 min. Offline only."""
import io, json, os, tempfile, time, unittest


def jload(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def jdump(x, p):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(x, f)

from contextlib import redirect_stdout
from unittest import mock
from helpers import NS
import preflight_fixture as PF
from test_transport_preflight import fx_transport, NoSocket
from sl_pt_001i import preflight as PRE, longitudinal as LG

REF = [{"ref": "Sentinel_SITF:SL-MI-002 memo", "digest": "2606c92"}]


def scan_and_outcomes(scenario="ok"):
    fx = PF.build(scenario=scenario)
    t, _ = fx_transport(fx["fixtures"])
    with NoSocket():
        rep, sc = PRE.run_scan(t, int(fx["now_ns"]))
        t2, _ = fx_transport(fx["fixtures"])
        out = PRE.run_outcomes(t2, int(fx["outcomes_now_ns"]), rep)
    return rep, out


class Comparators(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rep, cls.out = scan_and_outcomes()
        cls.pop = cls.rep["population_record"]; cls.obs = int(cls.pop["observed_ns"])

    def b(self, delay_s=60, **kw):
        sy = [m["symbol"] for m in self.pop["members"] if m["status"] in ("RANKED", "EXCLUDED")]
        st = {s: {"stance": "FAVOR" if i % 2 == 0 else "AVOID", "rationale": "example"} for i, s in enumerate(sy)}
        args = dict(comparator="B", assessor="EXAMPLE_PLACEHOLDER", committed_ns=self.obs + delay_s * NS, stances=st)
        args.update(kw)
        return LG.manual_assessment(**args)

    def test_A_is_mechanical_from_population(self):
        a = LG.conventional_assessment(self.pop)
        for m in self.pop["members"]:
            want = {"RANKED": "FAVOR", "EXCLUDED": "AVOID"}.get(m["status"])
            self.assertEqual(a["stances"].get(m["symbol"], {}).get("stance"), want, m["symbol"])

    def test_scan_report_carries_A_only_record(self):
        self.assertEqual(sorted(self.rep["longitudinal_record"]["comparators"]), ["A"])
        self.assertEqual(self.rep["longitudinal_record"]["evaluation"]["superiority_claim"], "NONE")

    def test_validation(self):
        with self.assertRaises(ValueError): self.b(history_refs=REF)                       # B is fresh
        with self.assertRaises(ValueError): self.b(comparator="C")                         # C must cite history
        with self.assertRaises(ValueError): self.b(comparator="C", history_refs=[{"ref": "x"}])   # needs digest
        with self.assertRaises(ValueError): self.b(stances={"BTC/USD": {"stance": "BUY"}})
        with self.assertRaises(ValueError): self.b(informed_by=["B"])
        A = LG.conventional_assessment(self.pop)
        with self.assertRaises(ValueError): LG.longitudinal_record(self.pop, [self.b()])  # A required
        with self.assertRaises(ValueError): LG.longitudinal_record(self.pop, [A, self.b(), self.b()])
        with self.assertRaises(ValueError):
            LG.longitudinal_record(self.pop, [A, self.b(stances={"NOPE/USD": {"stance": "FAVOR"}})])
        tampered = self.b(); tampered["stances"] = dict(tampered["stances"], **{"BTC/USD": {"stance": "FAVOR", "rationale": "x"}})
        with self.assertRaises(ValueError): LG.longitudinal_record(self.pop, [A, tampered])

    def test_horizon_eligibility_by_commit_time(self):
        A = LG.conventional_assessment(self.pop)
        rec = LG.longitudinal_record(self.pop, [A, self.b(delay_s=6 * 60),
                                                self.b(comparator="C", history_refs=REF, delay_s=40 * 60, informed_by=["A"])])
        self.assertEqual(rec["comparators"]["A"]["horizon_eligibility"], {"5": "PROSPECTIVE", "15": "PROSPECTIVE", "30": "PROSPECTIVE"})
        self.assertEqual(rec["comparators"]["B"]["horizon_eligibility"]["5"], "LATE_NOT_PROSPECTIVE")
        self.assertEqual(rec["comparators"]["B"]["horizon_eligibility"]["15"], "PROSPECTIVE")
        self.assertEqual(set(rec["comparators"]["C"]["horizon_eligibility"].values()), {"LATE_NOT_PROSPECTIVE"})

    def test_shared_outcomes_and_descriptive_tally(self):
        A = LG.conventional_assessment(self.pop)
        rec = LG.longitudinal_record(self.pop, [A, self.b(delay_s=6 * 60)])
        tal = LG.descriptive_tally(rec, self.out["outcome_record"])
        self.assertEqual((tal["kind"], tal["superiority_claim"]), ("DESCRIPTIVE_ONLY", "NONE"))
        self.assertEqual(tal["tally"]["B"]["5"], {"status": "LATE_NOT_PROSPECTIVE"})
        nA = sum(v["n"] for v in tal["tally"]["A"]["15"].values())
        self.assertEqual(nA, len(A["stances"]))                                   # every assessed member observed
        other = scan_and_outcomes()[1]["outcome_record"]
        self.assertEqual(other["record_id"], self.out["outcome_record"]["record_id"])   # deterministic
        bad = dict(self.out["outcome_record"], parent_record_id="x")
        with self.assertRaises(ValueError): LG.descriptive_tally(rec, bad)


class Outcomes(unittest.TestCase):
    def test_rejected_members_are_followed_up(self):
        rep, out = scan_and_outcomes()
        rec = out["outcome_record"]
        excl = [m for m in rec["members"] if m["status"] == "EXCLUDED"]
        self.assertTrue(excl)
        self.assertTrue(all(m["outcomes"]["30"]["status"] == "OBSERVED" for m in excl))
        self.assertTrue(all(m["outcomes"]["5"]["status"] == "NOT_APPLICABLE"
                            for m in rec["members"] if m["reference_close"] is None))

    def test_not_matured(self):
        fx = PF.build(); t, _ = fx_transport(fx["fixtures"])
        rep, _ = PRE.run_scan(t, int(fx["now_ns"]))
        r = PRE.run_outcomes(t, int(rep["population_record"]["observed_ns"]) - 1, rep)
        self.assertEqual(r["result"], "NOT_MATURED")

    def test_partial_maturity_stays_pending(self):
        fx = PF.build(); t, _ = fx_transport(fx["fixtures"])
        rep, _ = PRE.run_scan(t, int(fx["now_ns"]))
        r = PRE.run_outcomes(t, int(fx["now_ns"]) + 10 * 60 * NS, rep)              # 10 min later: no fixture page
        rec = r["outcome_record"]
        self.assertTrue(all(m["outcomes"]["30"]["status"] == "PENDING" for m in rec["members"] if m["reference_close"]))


class CLI(unittest.TestCase):
    def test_attach_commits_at_run_time_and_tally(self):
        fx = PF.build(); d = tempfile.mkdtemp()
        FIX = os.path.join(d, "fx.json"); jdump(fx, FIX)
        with NoSocket(), redirect_stdout(io.StringIO()):
            PRE.main(["scan", "--offline-fixture", FIX, "--out", d])
        scan = [os.path.join(r, f) for r, _, fs in os.walk(d) for f in fs if f == "scan_report.json"][0]
        with NoSocket(), redirect_stdout(io.StringIO()):
            PRE.main(["outcomes", "--scan-report", scan, "--offline-fixture", FIX, "--out", d])
        outrep = [os.path.join(r, f) for r, _, fs in os.walk(d) for f in fs if f == "outcome_report.json"][0]
        spec = os.path.join(d, "B.json")
        jdump({"comparator": "B", "assessor": "EXAMPLE_PLACEHOLDER", "committed_ns": "1",       # ignored: backdating
               "stances": {"BTC/USD": {"stance": "NEUTRAL", "rationale": "example"}}}, spec)
        obs = int(jload(scan)["population_record"]["observed_ns"])
        with mock.patch.object(time, "time_ns", return_value=obs + 6 * 60 * NS), redirect_stdout(io.StringIO()) as o:
            LG.main(["attach", "--scan-report", scan, "--assessment", spec, "--out", d])
        lpath = o.getvalue().split("\n")[0]
        rec = jload(lpath)
        self.assertEqual(rec["comparators"]["B"]["committed_ns"], str(obs + 6 * 60 * NS))   # run time, not self-reported
        self.assertEqual(rec["comparators"]["B"]["horizon_eligibility"]["5"], "LATE_NOT_PROSPECTIVE")
        with redirect_stdout(io.StringIO()) as o:
            LG.main(["tally", "--longitudinal", lpath, "--outcome-report", outrep])
        self.assertEqual(json.loads(o.getvalue())["superiority_claim"], "NONE")


if __name__ == "__main__":
    unittest.main()
