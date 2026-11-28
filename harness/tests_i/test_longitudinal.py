"""Longitudinal A/B/C records with Strike I-4 §5 admissibility controls; outcome follow-up. Offline only."""
import io, json, os, tempfile, time, unittest
from contextlib import redirect_stdout
from unittest import mock
from helpers import NS
import preflight_fixture as PF
from test_transport_preflight import fx_transport, NoSocket
from sl_pt_001i import preflight as PRE, longitudinal as LG

REF = [{"ref": "Sentinel_SITF:SL-MI-002 memo", "digest": "2606c92"}]
EXPO = "model training data and prior chat context not controlled; no web access during assessment [UNV]"


def jload(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def jdump(x, p):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(x, f)


def scan_and_outcomes():
    fx = PF.build()
    t, _ = fx_transport(fx["fixtures"])
    with NoSocket():
        rep, sc = PRE.run_scan(t, int(fx["now_ns"]))
        t2, _ = fx_transport(fx["fixtures"])
        out = PRE.run_outcomes(t2, int(fx["outcomes_now_ns"]), rep)
    return rep, out


class Admissibility(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rep, cls.out = scan_and_outcomes()
        cls.pop = cls.rep["population_record"]; cls.pkg = cls.rep["information_package_digest"]
        cls.cut = int(cls.pop["information_cutoff_ns"]); cls.dl = int(cls.rep["longitudinal_record"]["decision_deadline_ns"])

    def a(self):
        return LG.conventional_assessment(self.pop, self.pkg)

    def m(self, comparator="B", at=None, info=None, expo=EXPO, refs=(), stances=None):
        sy = [m["symbol"] for m in self.pop["members"] if m["status"] in ("RANKED", "EXCLUDED")]
        st = stances or {s: {"stance": "FAVOR" if i % 2 == 0 else "AVOID", "rationale": "example"} for i, s in enumerate(sy)}
        info = info if info is not None else [{"kind": "COMMON_PACKAGE", "digest": self.pkg}] + \
            ([{"kind": "SENTINEL_HISTORY", "digest": r.get("digest", "-")} for r in refs] if comparator == "C" else [])
        return LG.manual_assessment(comparator, "EXAMPLE_PLACEHOLDER", self.cut + 60 * NS if at is None else at, st,
                                    info, expo, refs)

    def rec(self, *xs):
        return LG.longitudinal_record(self.pop, [self.a(), *xs], self.pkg, self.dl)

    def test_common_cutoff_package_and_deadline_recorded(self):
        lr = self.rep["longitudinal_record"]
        self.assertEqual(lr["common_information_cutoff_ns"], self.pop["information_cutoff_ns"])
        self.assertEqual(lr["common_information_package_digest"], self.pkg)
        self.assertEqual(int(lr["decision_deadline_ns"]) - self.cut, LG.DECISION_WINDOW_S * NS)
        self.assertEqual(lr["evaluation_start_ns"], lr["decision_deadline_ns"])
        self.assertEqual(sorted(lr["comparators"]), ["A"]); self.assertIn("DEFERRED", self.rep["b_c_status"])
        self.assertIn("not informational independence", lr["integrity_note"])

    def test_package_digest_is_reproducible(self):
        pkg = LG.information_package(self.pop, self.rep["scan"])
        self.assertEqual(pkg["package_digest"], self.pkg)

    def test_admissible_before_deadline(self):
        r = self.rec(self.m(), self.m("C", refs=REF))
        self.assertEqual((r["comparators"]["B"]["admissibility"], r["comparators"]["C"]["admissibility"]),
                         ("ADMISSIBLE", "ADMISSIBLE"))

    def test_fourteen_minute_assessment_is_inadmissible_but_retained(self):
        r = self.rec(self.m(at=self.cut + 14 * 60 * NS))                     # GPT's example: no 15-min credit
        b = r["comparators"]["B"]
        self.assertEqual(b["admissibility"], "INADMISSIBLE"); self.assertIn("deadline", b["inadmissible_reasons"][0])
        self.assertEqual(len(b["stances"]), len(self.m()["stances"]))                     # retained in full
        tal = LG.descriptive_tally(r, self.out["comparison_outcome_record"])
        self.assertEqual(tal["tally"]["B"]["status"], "INADMISSIBLE")

    def test_other_inadmissibility_reasons(self):
        cases = {"package": self.m(info=[{"kind": "COMMON_PACKAGE", "digest": "0" * 64}]),
                 "extra": self.m(info=[{"kind": "COMMON_PACKAGE", "digest": self.pkg}, {"kind": "LIVE_NEWS", "digest": "x"}]),
                 "history to B": self.m(info=[{"kind": "COMMON_PACKAGE", "digest": self.pkg}, {"kind": "SENTINEL_HISTORY", "digest": "x"}]),
                 "exposure": self.m(expo="  ")}
        for name, x in cases.items():
            self.assertEqual(self.rec(x)["comparators"]["B"]["admissibility"], "INADMISSIBLE", name)

    def test_structural_validation(self):
        with self.assertRaises(ValueError): self.m(refs=REF)                       # B gets no history
        with self.assertRaises(ValueError): self.m("C")                            # C records its references
        with self.assertRaises(ValueError): self.m("C", refs=[{"ref": "x"}])
        with self.assertRaises(ValueError): self.m(stances={"BTC/USD": {"stance": "BUY"}})
        with self.assertRaises(ValueError): LG.longitudinal_record(self.pop, [self.m()], self.pkg, self.dl)   # A required
        with self.assertRaises(ValueError): self.rec(self.m(), self.m())
        with self.assertRaises(ValueError): self.rec(self.m(stances={"NOPE/USD": {"stance": "FAVOR"}}))
        t = self.m(); t["stances"] = dict(t["stances"], **{"BTC/USD": {"stance": "FAVOR", "rationale": "x"}})
        with self.assertRaises(ValueError): self.rec(t)
        with self.assertRaises(ValueError): LG.longitudinal_record(self.pop, [self.a()], self.pkg, self.cut - 1)

    def test_comparison_outcomes_start_at_deadline(self):
        c = self.out["comparison_outcome_record"]; o = self.out["outcome_record"]
        self.assertEqual(int(c["evaluation_start_ns"]), self.dl)
        ref_c = {m["symbol"]: m["reference_close"] for m in c["members"]}
        ref_o = {m["symbol"]: m["reference_close"] for m in o["members"]}
        self.assertTrue(any(ref_c[s] != ref_o[s] for s in ref_c if ref_o[s] is not None))   # re-referenced at deadline
        self.assertTrue(all(m["outcomes"]["30"]["status"] == "OBSERVED" for m in c["members"] if m["reference_close"]))
        r = self.rec(self.m())
        with self.assertRaises(ValueError): LG.descriptive_tally(r, o)                        # scan-referenced: refused
        tal = LG.descriptive_tally(r, c)
        self.assertEqual((tal["kind"], tal["superiority_claim"]), ("DESCRIPTIVE_ONLY", "NONE"))
        self.assertEqual(sum(v["n"] for v in tal["tally"]["A"]["15"].values()), len(self.a()["stances"]))


class Outcomes(unittest.TestCase):
    def test_rejected_members_followed_and_kinds_distinguished(self):
        rep, out = scan_and_outcomes()
        rec = out["outcome_record"]
        excl = [m for m in rec["members"] if m["status"] == "EXCLUDED"]
        self.assertTrue(excl and all(m["outcomes"]["30"]["status"] == "OBSERVED" for m in excl))
        o = excl[0]["outcomes"]["15"]
        self.assertNotEqual(o["gross_return"], o["net_of_estimated_cost"])
        self.assertEqual(set(out["outcome_kinds"]), {"gross_return", "net_of_estimated_cost", "executable_assumptions",
                                                     "data_limitations", "paper_fills"})

    def test_scan_records_counts_timestamps_and_timing(self):
        rep, _ = scan_and_outcomes()
        self.assertEqual((rep["assets_listed"], rep["eligible"]), (10, 8))
        self.assertEqual(set(rep["market_data_timestamps"]), set(rep["scan"]["universe"]))
        self.assertTrue(rep["timing"]["latency_ms"] and rep["timing"]["scan_wall_s"] >= 0)
        self.assertTrue(all("elapsed_ms" in r for r in rep["responses"]))

    def test_not_matured_and_partial(self):
        fx = PF.build(); t, _ = fx_transport(fx["fixtures"])
        rep, _ = PRE.run_scan(t, int(fx["now_ns"]))
        self.assertEqual(PRE.run_outcomes(t, int(fx["now_ns"]) - 1, rep)["result"], "NOT_MATURED")
        r = PRE.run_outcomes(t, int(fx["now_ns"]) + 10 * 60 * NS, rep)
        self.assertTrue(all(m["outcomes"]["30"]["status"] == "PENDING" for m in r["outcome_record"]["members"] if m["reference_close"]))


class CLI(unittest.TestCase):
    def test_package_attach_at_run_time_and_tally(self):
        fx = PF.build(); d = tempfile.mkdtemp(); FIX = os.path.join(d, "fx.json"); jdump(fx, FIX)
        with NoSocket(), redirect_stdout(io.StringIO()):
            PRE.main(["scan", "--offline-fixture", FIX, "--out", d])
        find = lambda n: [os.path.join(r, f) for r, _, fs in os.walk(d) for f in fs if f == n][0]
        scan = find("scan_report.json")
        with NoSocket(), redirect_stdout(io.StringIO()):
            PRE.main(["outcomes", "--scan-report", scan, "--offline-fixture", FIX, "--out", d])
        with redirect_stdout(io.StringIO()) as o:
            LG.main(["package", "--scan-report", scan, "--out", d])
        pkg = jload(o.getvalue().split("\n")[0])
        spec = os.path.join(d, "B.json")
        jdump({"comparator": "B", "assessor": "EXAMPLE_PLACEHOLDER", "committed_ns": "1",       # ignored: no backdating
               "information_supplied": [{"kind": "COMMON_PACKAGE", "digest": pkg["package_digest"]}],
               "uncontrolled_exposure": EXPO, "stances": {"BTC/USD": {"stance": "NEUTRAL", "rationale": "example"}}}, spec)
        cut = int(jload(scan)["population_record"]["information_cutoff_ns"])
        for delay, want in ((60, "ADMISSIBLE"), (14 * 60, "INADMISSIBLE")):
            with mock.patch.object(time, "time_ns", return_value=cut + delay * NS), redirect_stdout(io.StringIO()) as o:
                LG.main(["attach", "--scan-report", scan, "--assessment", spec, "--out", d])
            rec = jload(o.getvalue().split("\n")[0])
            self.assertEqual(rec["comparators"]["B"]["committed_ns"], str(cut + delay * NS))
            self.assertEqual(rec["comparators"]["B"]["admissibility"], want)
        lpath = o.getvalue().split("\n")[0]
        with redirect_stdout(io.StringIO()) as o:
            LG.main(["tally", "--longitudinal", lpath, "--outcome-report", find("outcome_report.json")])
        self.assertEqual(json.loads(o.getvalue())["superiority_claim"], "NONE")


if __name__ == "__main__":
    unittest.main()
