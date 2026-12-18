"""MARKET-002-I synthetic tests. Run: py -3.12 -m unittest -v market002.test_market002"""
import hashlib
import json
import unittest

from . import fixtures as F
from . import m001, report
from .engine import ARMS, CLOSE_LOCAL, ELL, H, KAPPA, Replay, S, Sym, at, hms, q60
from .ledger import canonical, placebo_index, verify_chain

P = at(10, 5, 14)
FOLLOW = at(10, 9, 15)
_CACHE = {}


def run(name, **kw):
    key = (name, tuple(sorted(kw.items())))
    if key not in _CACHE:
        fx = {"ex1": F.example1, "ex2": F.example2, "ex3": F.example3}[name]()
        _CACHE[key] = Replay(fx, **kw).run()
    return _CACHE[key]


def top5(rp, arm, p):
    el = [n for n in rp.syms if rp.score_log[(p, n)]["eligible"]]
    return set(sorted(el, key=lambda n: (-rp.arm_score(arm, rp.score_log[(p, n)]), n))[:5])


def lines(rp):
    return [json.loads(x) for x in rp.ledger.lines]


class FixtureArithmetic(unittest.TestCase):
    TARGETS = {
        "ex1": {"W": (15.0986, 0.0), "U": (14.1022, 1.3157), "H1": (30.0, 0.0), "H4": (27.0, 0.0)},
        "ex2": {"Z": (12.9459, 0.0), "Y": (12.4095, 3.0)},
    }

    def test_scores_at_p(self):
        for ex, tg in self.TARGETS.items():
            rp = run(ex)
            for n, (s_a, dr) in tg.items():
                sc = rp.score_log[(P, n)]
                self.assertTrue(sc["eligible"], n)
                self.assertAlmostEqual(sc["s_a"], s_a, places=4, msg=n)
                self.assertAlmostEqual(sc["dr"], dr, places=4, msg=n)

    def test_y_inputs(self):
        sc = run("ex2").score_log[(P, "Y")]
        self.assertEqual(sc["n5"], 4)
        self.assertEqual(sc["bn"], 8.0)
        self.assertAlmostEqual(sc["v1"], 20.0, places=9)
        self.assertAlmostEqual(sc["v2"], 6.0, places=9)
        self.assertGreaterEqual(sc["v2"], sc["floor"])

    def test_y_raw_delta_rho(self):
        import math
        self.assertAlmostEqual(math.log((20 / 6 + 0.001) / 0.101), 3.4969, places=4)

    def test_qualification_all_15_samples(self):
        expect = {"ex1": {"REMOVE": "W", "RETAIN": "U", "REVERSE": "W"},
                  "ex2": {"REMOVE": "Z", "RETAIN": "Y", "REVERSE": "Z"}}
        for ex, arms in expect.items():
            rp = run(ex)
            for arm, cand in arms.items():
                for u in range(at(10, 5), at(10, 5, 15), S):
                    self.assertEqual(top5(rp, arm, u), {"H1", "H2", "H3", "H4", cand}, (ex, arm, hms(u)))
                self.assertTrue(rp.qual_log[arm][(P, cand)])
                self.assertFalse(rp.qual_log[arm][(P - S, cand)])

    def test_y_v2_above_floor_every_sample(self):
        rp = run("ex2")
        for u in range(at(10, 5), at(10, 5, 15), S):
            sc = rp.score_log[(u, "Y")]
            self.assertAlmostEqual(sc["dr"], 3.0, places=9, msg=hms(u))
            self.assertAlmostEqual(sc["s_a"] + sc["dr"], 15.4095, places=4)

    def test_original_c2_y_history_fails(self):
        fx = F.example2()
        fx.symbols["Y"]["extras"] = [(at(10, 1, 30), 2000), (at(10, 3, 30), 150), (at(10, 4, 30), 150),
                                     (at(10, 5, 5), 300), (at(10, 6, 30), 300), (at(10, 7, 30), 100)]
        rp = Replay(fx).run(end=at(10, 5, 20))
        sc = rp.score_log[(at(10, 5), "Y")]
        self.assertAlmostEqual(sc["v2"], 3.0, places=9)
        self.assertEqual(sc["dr"], 0.0)
        self.assertNotIn("Y", top5(rp, "RETAIN", at(10, 5)))
        self.assertFalse(any(a["arm"] == "RETAIN" and a["symbol"] == "Y" and a["p"] == P
                             for a in rp.alerts.values()))


class EpisodeCredit(unittest.TestCase):
    def test_u_counts(self):
        for ex, want in (("ex1", {"REMOVE": 4, "RETAIN": 5}), ("ex2", {"REMOVE": 5, "RETAIN": 4})):
            U, _ = m001.u_counts(run(ex), ("REMOVE", "RETAIN"), at(10, 5), at(10, 5, 15), FOLLOW)
            self.assertEqual(U, want, ex)

    def test_y_matched_not_useful(self):
        rp = run("ex2")
        self.assertEqual(m001.episodes(rp, "Y", FOLLOW), [(at(10, 5), at(10, 7))])
        self.assertIs(m001.useful30(rp, "Y", P), False)
        _, det = m001.u_counts(rp, ("RETAIN",), at(10, 5), at(10, 5, 15), FOLLOW)
        y = [d for d in det if d["symbol"] == "Y"][0]
        self.assertTrue(y["credited"])
        self.assertFalse(y["useful"])

    def test_w_false(self):
        rp = run("ex1")
        self.assertEqual(m001.episodes(rp, "W", FOLLOW), [])
        self.assertIs(m001.useful30(rp, "W", P), False)

    def test_counterexample_useful_without_episode(self):
        fx = F.Fixture("X")
        F.add_filler(fx)
        fx.add("X", price=20.0, m0=20.0, d1=1.0, d2=1.0, spread_bp=2.0, base_s=12, base_size=200,
               extras=[(at(10, 5, 20), 1000), (at(10, 5, 40), 600)])
        rp = Replay(fx).run(end=at(10, 9, 15))
        self.assertIs(m001.useful30(rp, "X", P), True)
        self.assertEqual(m001.episodes(rp, "X", FOLLOW), [])

    def test_c2_4_timing(self):
        fx = F.Fixture("T")
        F.add_filler(fx)
        fx.add("T", price=20.0, m0=20.0, d1=1.0, d2=1.0, spread_bp=2.0,
               extras=[(at(10, 5, 50), 700), (at(10, 5, 53), 700), (at(10, 5, 56), 600)])
        rp = Replay(fx).run(end=at(10, 7))
        self.assertIs(m001.useful30(rp, "T", at(10, 5, 14)), False)
        self.assertIs(m001.useful30(rp, "T", at(10, 5, 28)), True)


def long_fixture(name, end):
    fx = F.Fixture(name, end=end)
    F.add_filler(fx)
    fx.add("F2", price=20.0, m0=20.0, d1=3.0, d2=3.0, spread_bp=5.0, base_s=10, base_size=200)
    fx.add("F3", price=20.0, m0=20.0, d1=1.0, d2=1.0, spread_bp=5.0, base_s=10, base_size=200)
    return fx


class Resets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fx = long_fixture("resets", at(11, 10))
        fx.extra_msgs = [(at(10, 11), {"T": "x", "S": "F2", "i": 999998}),
                         (at(10, 20), {"T": "x", "S": "F1", "i": 999999}),
                         (at(10, 30), {"T": "s", "S": "F3", "halted": True}),
                         (at(10, 31), {"T": "s", "S": "F3", "halted": False})]
        cls.rp = Replay(fx).run()
        fx2 = long_fixture("gap", at(11, 20))
        fx2.drop = [(at(10, 30), at(10, 30, 40))]
        fx2.extra_msgs = [(at(10, 40), {"T": "r"})]
        cls.gp = Replay(fx2).run()

    def elig(self, rp, n, t):
        return rp.score_log[(t, n)]["eligible"]

    def test_unknown_correction_window(self):
        rp = self.rp
        self.assertTrue(self.elig(rp, "F1", at(10, 19, 59)))
        self.assertFalse(self.elig(rp, "F1", at(10, 20)))
        self.assertFalse(self.elig(rp, "F1", at(10, 54, 59)))
        self.assertTrue(self.elig(rp, "F1", at(10, 55)))
        self.assertTrue(self.elig(rp, "F3", at(10, 20)))          # local only

    def test_close_and_realert(self):
        ls = lines(self.rp)
        c = [x for x in ls if x["type"] == "CLOSE" and x["symbol"] == "F1" and x["time"] == "10:20:00"]
        self.assertTrue(c and all(x["cause"] == "invalidated" for x in c))
        re = [x for x in ls if x["type"] == "ALERT" and x["symbol"] == "F1" and x["time"] > "10:20:00"]
        self.assertEqual(re[0]["time"], "10:55:14")

    def test_pending_outcome_censored(self):
        o = [x for x in lines(self.rp) if x["type"] == "OUTCOME" and x["symbol"] == "F2" and x["time"] == "10:11:44"]
        self.assertTrue(o and all(x["status"] == "CORRECTION_UNRESOLVED" for x in o))
        f1 = [x for x in lines(self.rp) if x["type"] == "OUTCOME" and x["symbol"] == "F1" and x["time"] == "10:11:44"]
        self.assertTrue(f1 and all(x["status"] == "RESOLVED" for x in f1))

    def test_halt_reset(self):
        rp = self.rp
        self.assertFalse(self.elig(rp, "F3", at(10, 30)))
        self.assertFalse(self.elig(rp, "F3", at(11, 5, 59)))
        self.assertTrue(self.elig(rp, "F3", at(11, 6)))

    def test_gap_and_reconnect(self):
        gp = self.gp
        self.assertEqual(gp.gaps, [[at(10, 30, 29), at(10, 30, 40)]])
        self.assertFalse(self.elig(gp, "F1", at(10, 30, 35)))
        self.assertTrue(self.elig(gp, "F1", at(10, 29, 59)))
        # the stale-quote rule (age > 2 s at 10:30:02) removes eligibility before the 30 s gap rule declares a gap
        c = [x for x in lines(gp) if x["type"] == "CLOSE" and x["time"] == "10:30:02"]
        self.assertTrue(c and all(x["cause"] == "ineligible" for x in c))
        # reconnect at 10:40 supersedes the 10:30:40 gap reset: eligible again at 11:15:00
        self.assertFalse(self.elig(gp, "F1", at(11, 14, 59)))
        self.assertTrue(self.elig(gp, "F1", at(11, 15)))


class LedgerAndReplay(unittest.TestCase):
    def test_deterministic(self):
        a = Replay(F.example1()).run().ledger.text()
        b = Replay(F.example1()).run().ledger.text()
        self.assertEqual(a, b)
        self.assertEqual(hashlib.sha256(a.encode()).hexdigest(), hashlib.sha256(b.encode()).hexdigest())

    def test_serialization_and_chain(self):
        rp = run("ex1")
        for line in rp.ledger.lines:
            line.encode("ascii")
            self.assertNotIn(" ", line.replace(" ignored", "").replace("late correction", ""))
            self.assertEqual(canonical(json.loads(line)), line)
        self.assertTrue(verify_chain(rp.ledger.lines))
        bad = list(rp.ledger.lines)
        obj = json.loads(bad[3])
        obj["symbol"] = "XX"
        bad[3] = canonical(obj)
        self.assertFalse(verify_chain(bad))

    def test_no_future_leakage(self):
        short = Replay(F.example1()).run(end=at(10, 9)).ledger.lines
        fx = F.example1()
        fx.extra_msgs = [(at(10, 9, 30), {"T": "t", "S": "U", "i": 10 ** 7, "p": 50.0, "s": 99999}),
                         (at(10, 10), {"T": "r"})]
        full = Replay(fx).run().ledger.lines
        self.assertEqual(full[:len(short)], short)

    def test_outcome_timing(self):
        o = [x for x in lines(run("ex1")) if x["type"] == "OUTCOME" and x["ref"] <= 15]
        self.assertTrue(all(x["time"] == "10:11:44" for x in o if x["ell_s"] == 30))
        self.assertTrue(all(x["time"] == "10:12:14" for x in o if x["ell_s"] == 60))
        self.assertEqual(sum(1 for x in o if x["ell_s"] == 30), sum(1 for x in o if x["ell_s"] == 60))
        for ell in (30, 60):
            u = [x for x in o if x["symbol"] == "U" and x["ell_s"] == ell][0]
            self.assertEqual(u["M_bp"], "10.0000")

    def test_event_order(self):
        rank = {"HEADER": 0, "CLOSE": 1, "ALERT": 2, "OUTCOME": 3, "NOTE": 4}
        for ex in ("ex1", "ex2"):
            prev = None
            for x in lines(run(ex))[1:]:
                key = (x["t_us"] if x["type"] != "NOTE" else x["t_us"], )
                cur = (x["time"][:8], rank[x["type"]])
                if prev and prev[0] == cur[0]:
                    self.assertLessEqual(prev[1], cur[1])
                prev = cur

    def test_arm_order_within_alerts(self):
        ls = [x for x in lines(run("ex1")) if x["type"] == "ALERT" and x["time"] == "10:05:14"]
        self.assertEqual([x["arm"] for x in ls], ["REMOVE"] * 5 + ["RETAIN"] * 5 + ["REVERSE"] * 5)
        self.assertEqual([x["rank"] for x in ls[:5]], [1, 2, 3, 4, 5])

    def test_arm_independence(self):
        drop = {"seq", "hash", "prev_hash", "placebo", "placebo_outcome", "t_us", "ref"}
        alone = [{k: v for k, v in x.items() if k not in drop} for x in lines(run("ex1", arms=("REMOVE",)))
                 if x.get("arm") == "REMOVE"]
        joint = [{k: v for k, v in x.items() if k not in drop} for x in lines(run("ex1"))
                 if x.get("arm") == "REMOVE"]
        self.assertEqual(alone, joint)

    def test_placebo(self):
        d = hashlib.sha256(("2026-12-14|" + F.SEED + "|7").encode()).digest()
        self.assertEqual(placebo_index("2026-12-14", F.SEED, 7, 3), int.from_bytes(d[:8], "big") % 3)
        self.assertIsNone(placebo_index("2026-12-14", F.SEED, 7, 0))
        a = [x for x in lines(run("ex1")) if x["type"] == "ALERT" and x["time"] == "10:05:14"]
        self.assertTrue(all(x["placebo"] == "F1" for x in a))

    def test_correction_cutoff(self):
        sym = Sym("C")
        sym.add_trade(at(10, 0), 1, 10.0, 100)
        cut = at(10, 1)
        sym.corr.append((cut, 0, 0, 10.0))
        self.assertEqual(sym.window(at(9, 59), at(10, 0), cut)[1], 0)
        sym2 = Sym("D")
        sym2.add_trade(at(10, 0), 1, 10.0, 100)
        sym2.corr.append((cut + 1, 0, 0, 10.0))
        self.assertEqual(sym2.window(at(9, 59), at(10, 0), cut)[1], 100)

    def test_late_correction_note(self):
        fx = F.example1()
        tid = [m["i"] for (t, ms) in fx.frames if t == at(10, 6, 30) for m in ms
               if m["T"] == "t" and m["S"] == "U" and m["s"] == 2400][0]
        fx.extra_msgs = [(at(10, 11, 44) + 1, {"T": "x", "S": "U", "i": tid})]
        ls = lines(Replay(fx).run())
        notes = [x for x in ls if x["type"] == "NOTE"]
        self.assertTrue(notes and notes[0]["symbol"] == "U" and notes[0]["ell_s"] == 30)
        base = [x for x in lines(run("ex1")) if x["type"] == "OUTCOME" and x["ell_s"] == 30]
        self.assertEqual([x["SA"] for x in base], [x["SA"] for x in ls if x["type"] == "OUTCOME" and x["ell_s"] == 30])

    def test_admissibility_boundary(self):
        self.assertTrue(at(15, 54, 30) + ELL + H <= CLOSE_LOCAL)
        self.assertFalse(at(15, 54, 31) + ELL + H <= CLOSE_LOCAL)


class Matching(unittest.TestCase):
    def test_tie_order(self):
        dx = [{"seq": 1, "p": at(10, 0), "symbol": "A"}]
        dy = [{"seq": 2, "p": at(10, 0, 14), "symbol": "A"}, {"seq": 3, "p": at(10, 0, 10), "symbol": "A"}]
        pairs, ex, ey = report.match(dx, dy)
        self.assertEqual([(x["seq"], y["seq"]) for x, y in pairs], [(1, 3)])
        self.assertEqual([y["seq"] for y in ey], [2])

    def test_window_inclusive_15s(self):
        dx = [{"seq": 1, "p": at(10, 0), "symbol": "A"}]
        self.assertEqual(len(report.match(dx, [{"seq": 2, "p": at(10, 0, 15), "symbol": "A"}])[0]), 1)
        self.assertEqual(len(report.match(dx, [{"seq": 2, "p": at(10, 0, 15) + 1, "symbol": "A"}])[0]), 0)

    def test_paired_exclusion(self):
        o = lambda m: {"outcomes": {ELL: {"M": m, "status": "RESOLVED" if m is not None else "MISSING_EXIT"}}}
        decs = [dict({"seq": 1, "arm": "RETAIN", "p": at(10, 0), "symbol": "A"}, **o(5.0)),
                dict({"seq": 2, "arm": "REMOVE", "p": at(10, 0), "symbol": "A"}, **o(None)),
                dict({"seq": 3, "arm": "RETAIN", "p": at(10, 30), "symbol": "B"}, **o(4.0)),
                dict({"seq": 4, "arm": "REMOVE", "p": at(10, 30), "symbol": "C"}, **o(1.0))]
        r = report.session_pair(decs, "RETAIN", "REMOVE", "M")
        self.assertEqual(r["missing_paired"], 1)
        self.assertEqual((r["n_x"], r["n_y"]), (1, 1))
        self.assertAlmostEqual(r["D_s"], 3.0)

    def test_session_report_ex1(self):
        rep = report.session_report(run("ex1"), window=(at(10, 5), at(10, 5, 15)))
        m = [x for x in rep["pairs"] if x["pair"] == "RETAIN-REMOVE" and x["outcome"] == "M" and x["ell_s"] == 30][0]
        self.assertAlmostEqual(m["D_s"], 2.0, places=6)      # U's +10 bp over 5 resolved vs 0
        self.assertEqual(rep["O3_actual_financial_outcomes"], "none")
        agg = report.aggregate([rep, report.session_report(run("ex2"), window=(at(10, 5), at(10, 5, 15)))],
                               "RETAIN-REMOVE", "M")
        self.assertEqual(agg["sessions_included"], 2)


class LatencySensitivity(unittest.TestCase):
    """B2: declared 60 s sensitivity alongside the 30 s primary."""

    def test_admissibility_l60(self):
        rp = run("ex1")
        sym = "F1"
        self.assertEqual(rp.outcome(sym, at(15, 54, 1), 100.0, 60 * S)["status"], "INADMISSIBLE")
        self.assertNotEqual(rp.outcome(sym, at(15, 54, 0), 100.0, 60 * S)["status"], "INADMISSIBLE")
        self.assertNotEqual(rp.outcome(sym, at(15, 54, 30), 100.0, 30 * S)["status"], "INADMISSIBLE")
        self.assertEqual(rp.outcome(sym, at(15, 54, 31), 100.0, 30 * S)["status"], "INADMISSIBLE")

    def test_l60_cutoff(self):
        fx = F.example1()
        tid = [m["i"] for (t, ms) in fx.frames if t == at(10, 7, 30) for m in ms
               if m["T"] == "t" and m["S"] == "U" and m["s"] == 600][0]
        fx.extra_msgs = [(at(10, 12, 14) + 1, {"T": "x", "S": "U", "i": tid})]
        ls = lines(Replay(fx).run())
        notes = [x for x in ls if x["type"] == "NOTE"]
        # the 10:07:30 trade lies in both windows; l=30 cutoff (10:11:44) and l=60 cutoff (10:12:14) have passed
        self.assertEqual(sorted({x["ell_s"] for x in notes}), [30, 60])
        rp = Replay(F.example1())
        rp.fx.extra_msgs = [(at(10, 12, 14), {"T": "x", "S": "U", "i": tid})]
        rp.frames = rp.fx.frames
        rp.run()
        sym = rp.syms["U"]
        t1, t2 = at(10, 6, 14), at(10, 11, 14)
        self.assertEqual(sym.window(t1, t2, t2 + KAPPA)[1] + 600, sym.window(t1, t2, t2 + KAPPA - 1)[1])


class OutcomeEvidence(unittest.TestCase):
    """B3: quotes, receipts, ages and cutoffs recorded for the decision and its placebo."""

    def test_evidence_fields(self):
        for x in [x for x in lines(run("ex1")) if x["type"] == "OUTCOME"]:
            for rec in (x, x.get("placebo_outcome")):
                self.assertIsNotNone(rec)
                ell = rec["ell_s"] * S
                self.assertEqual(rec["t2_us"] - rec["t1_us"], H)
                self.assertEqual(rec["cutoff_us"] - rec["t2_us"], KAPPA)
                for side, t in (("entry", rec["t1_us"]), ("exit", rec["t2_us"])):
                    q = rec[side]
                    self.assertLessEqual(q["receipt_us"], t)
                    self.assertEqual(q["age_us"], t - q["receipt_us"])
                    self.assertTrue(q["fresh"] and q["valid"])
                    self.assertLess(float(q["bid"]), float(q["ask"]))
            self.assertEqual(x["t_us"], x["cutoff_us"])

    def test_stale_entry_recorded(self):
        rp = run("ex1")
        o = rp.outcome("F1", at(10, 12), 100.0, 30 * S)     # entry 10:12:30 fresh; exit after quotes end 10:13
        self.assertEqual(o["status"], "MISSING_EXIT")
        self.assertTrue(o["entry"]["fresh"])
        self.assertFalse(o["exit"]["fresh"])
        self.assertGreater(o["exit"]["age"], 2 * S)


class Example3(unittest.TestCase):
    """B4: values pre-registered in MARKET-002-I-C1_EXAMPLE3_EXPECTED.md before execution."""
    W = (at(10, 5), at(10, 5, 15))

    def test_scores(self):
        rp = run("ex3")
        self.assertAlmostEqual(rp.score_log[(P, "P")]["s_a"], 15.0986, places=4)
        self.assertAlmostEqual(rp.score_log[(P, "P")]["dr"], 0.0, places=9)
        self.assertAlmostEqual(rp.score_log[(P, "Q")]["s_a"], 14.1022, places=4)
        self.assertAlmostEqual(rp.score_log[(P, "Q")]["dr"], -1.3157, places=4)
        self.assertAlmostEqual(rp.arm_score("REVERSE", rp.score_log[(P, "Q")]), 15.4179, places=4)

    def test_selection_15_samples(self):
        rp = run("ex3")
        for u in range(at(10, 5), at(10, 5, 15), S):
            self.assertEqual(top5(rp, "REMOVE", u), {"H1", "H2", "H3", "H4", "P"})
            self.assertEqual(top5(rp, "RETAIN", u), {"H1", "H2", "H3", "H4", "P"})
            self.assertEqual(top5(rp, "REVERSE", u), {"H1", "H2", "H3", "H4", "Q"})
        fifth = {x["arm"]: x["symbol"] for x in lines(rp) if x["type"] == "ALERT" and x["time"] == "10:05:14"
                 and x["rank"] == 5}
        self.assertEqual(fifth, {"REMOVE": "P", "RETAIN": "P", "REVERSE": "Q"})

    def test_outcomes(self):
        o = {(x["arm"], x["symbol"], x["ell_s"]): x for x in lines(run("ex3"))
             if x["type"] == "OUTCOME" and x["time"] in ("10:11:44", "10:12:14")}
        q30, q60 = o[("REVERSE", "Q", 30)], o[("REVERSE", "Q", 60)]
        self.assertEqual((q30["M_bp"], q30["signed_bp"], q30["SA"]), ("20.0000", "-20.0000", 1))
        self.assertEqual(q30["o2_bp"]["0"], {"mid": "-20.0000", "touch": "-21.9958"})
        self.assertEqual(q30["o2_bp"]["1"], {"mid": "-33.3333", "touch": "-35.3291"})
        self.assertEqual(q30["o2_bp"]["2"], {"mid": "-46.6667", "touch": "-48.6625"})
        self.assertEqual((q60["M_bp"], q60["SA"]), ("20.0000", 0))
        for arm in ("REMOVE", "RETAIN"):
            for ell in (30, 60):
                self.assertEqual((o[(arm, "P", ell)]["M_bp"], o[(arm, "P", ell)]["SA"]), ("0.0000", 0))
        self.assertEqual(q30["placebo_outcome"]["status"], "RESOLVED")

    def test_session_statistics(self):
        rep = report.session_report(run("ex3"), window=self.W)
        get = lambda pair, k, e: [r for r in rep["pairs"] if r["pair"] == pair and r["outcome"] == k
                                  and r["ell_s"] == e][0]["D_s"]
        self.assertAlmostEqual(get("REVERSE-REMOVE", "M", 30), 4.0, places=9)
        self.assertAlmostEqual(get("REVERSE-REMOVE", "SA", 30), 0.2, places=9)
        self.assertAlmostEqual(get("RETAIN-REMOVE", "M", 30), 0.0, places=9)
        self.assertAlmostEqual(get("RETAIN-REMOVE", "SA", 30), 0.0, places=9)
        self.assertAlmostEqual(get("REVERSE-REMOVE", "M", 60), 4.0, places=9)
        self.assertAlmostEqual(get("REVERSE-REMOVE", "SA", 60), 0.0, places=9)

    def test_documented_deviation_unwindowed(self):
        # Not pre-registered: REVERSE's sixth alert (P at 10:06:14, after Q closes at 10:06:00) resolves
        # at l=30 within the fixture, so the unwindowed session mean is 20/6.
        rep = report.session_report(run("ex3"))
        d = [r for r in rep["pairs"] if r["pair"] == "REVERSE-REMOVE" and r["outcome"] == "M"
             and r["ell_s"] == 30][0]["D_s"]
        self.assertAlmostEqual(d, 20.0 / 6.0, places=9)


_SID = [0]


def fake_session(d, placebo=0.0, n_disc=12, miss=(0, 0), unexplained=0, version="v1", synthetic=False,
                 sid=None, date=None, total=40):
    if sid is None:
        _SID[0] += 1
        sid = hashlib.sha256(str(_SID[0]).encode()).hexdigest()
        date = date or "2027-%02d-%02d" % (1 + _SID[0] // 28 % 12, 1 + _SID[0] % 28)
    row = {"pair": "RETAIN-REMOVE", "outcome": "M", "ell_s": 30, "D_s": d, "placebo_diff": placebo,
           "discordant_resolved": n_disc,
           "missing_by_arm": {"RETAIN": {"resolved_or_missing": total, "missing": miss[0], "unexplained": unexplained},
                              "REMOVE": {"resolved_or_missing": total, "missing": miss[1], "unexplained": 0}}}
    return {"synthetic": synthetic, "retrospective": False, "rule_version": version, "pairs": [row],
            "session_id": sid, "et_date": date}


class EvidenceGate(unittest.TestCase):
    """B1: MARKET-002-B sections 7-8 enforced before any comparative result."""

    def test_synthetic_refused(self):
        g = report.comparative_report([report.session_report(run("ex1"))], "RETAIN-REMOVE", ell=ELL)
        self.assertEqual(g["status"], "REFUSED_SYNTHETIC")
        self.assertNotIn("D", g)
        dgn = report.synthetic_diagnostic([report.session_report(run("ex1"))], "RETAIN-REMOVE", ell=ELL)
        self.assertIn("SYNTHETIC DIAGNOSTIC", dgn["label"])

    def test_insufficient_sessions(self):
        g = report.comparative_report([fake_session(1.0) for _ in range(19)], "RETAIN-REMOVE", ell=ELL)
        self.assertEqual(g["status"], "INSUFFICIENT")
        self.assertNotIn("D", g)

    def test_insufficient_discordant(self):
        g = report.comparative_report([fake_session(1.0, n_disc=9) for _ in range(20)], "RETAIN-REMOVE", ell=ELL)
        self.assertEqual(g["status"], "INSUFFICIENT")
        self.assertTrue(any("discordant" in r for r in g["reasons"]))

    def test_insufficient_missing_rate(self):
        g = report.comparative_report([fake_session(1.0, miss=(8, 8)) for _ in range(20)], "RETAIN-REMOVE", ell=ELL)
        self.assertEqual(g["status"], "INSUFFICIENT")

    def test_reportable(self):
        g = report.comparative_report([fake_session(1.0 + 0.1 * i) for i in range(20)], "RETAIN-REMOVE", ell=ELL)
        self.assertEqual(g["status"], "REPORTABLE")
        self.assertAlmostEqual(g["D"], 1.95, places=9)
        self.assertEqual(g["O3_actual_financial_outcomes"], "none")

    def test_stop_rule_change(self):
        ss = [fake_session(1.0) for _ in range(19)] + [fake_session(1.0, version="v2")]
        self.assertEqual(report.comparative_report(ss, "RETAIN-REMOVE", ell=ELL)["status"], "STOP")

    def test_stop_missing_gap(self):
        ss = [fake_session(1.0, miss=(3, 0), unexplained=1) for _ in range(20)]
        g = report.comparative_report(ss, "RETAIN-REMOVE", ell=ELL)
        self.assertEqual(g["status"], "STOP")
        ok = [fake_session(1.0, miss=(3, 0), unexplained=0) for _ in range(20)]
        self.assertEqual(report.comparative_report(ok, "RETAIN-REMOVE", ell=ELL)["status"], "REPORTABLE")

    def test_stop_placebo_sign(self):
        ss = [fake_session(1.0, placebo=2.0) for _ in range(20)]
        g = report.comparative_report(ss, "RETAIN-REMOVE", ell=ELL)
        self.assertEqual(g["status"], "STOP")
        self.assertNotIn("D", g)


class GateIdentityAndScope(unittest.TestCase):
    """MARKET-002-I-C2: unique session identity; discordant counts only from included sessions."""

    def test_duplicate_sessions_rejected(self):
        one = fake_session(1.0)
        g = report.comparative_report([dict(one) for _ in range(20)], "RETAIN-REMOVE", ell=ELL)
        self.assertEqual(g["status"], "STOP")
        self.assertNotIn("D", g)

    def test_distinct_sessions_accepted(self):
        g = report.comparative_report([fake_session(1.0) for _ in range(20)], "RETAIN-REMOVE", ell=ELL)
        self.assertEqual(g["status"], "REPORTABLE")

    def test_same_date_different_id_rejected(self):
        ss = [fake_session(1.0) for _ in range(20)]
        ss[5]["et_date"] = ss[4]["et_date"]
        self.assertEqual(report.comparative_report(ss, "RETAIN-REMOVE", ell=ELL)["status"], "STOP")

    def test_invalid_identity_rejected(self):
        ss = [fake_session(1.0) for _ in range(20)]
        ss[0]["session_id"] = None
        self.assertEqual(report.comparative_report(ss, "RETAIN-REMOVE", ell=ELL)["status"], "STOP")
        ss = [fake_session(1.0) for _ in range(20)]
        ss[0]["et_date"] = ""
        self.assertEqual(report.comparative_report(ss, "RETAIN-REMOVE", ell=ELL)["status"], "STOP")

    def test_real_session_ids_distinct(self):
        a, b = report.session_report(run("ex1")), report.session_report(run("ex2"))
        self.assertEqual(len(a["session_id"]), 64)
        self.assertNotEqual(a["session_id"], b["session_id"])

    def test_excluded_session_does_not_count(self):
        ss = [fake_session(1.0, n_disc=9) for _ in range(20)] + [fake_session(None, n_disc=20)]
        g = report.comparative_report(ss, "RETAIN-REMOVE", ell=ELL)
        self.assertEqual(g["status"], "INSUFFICIENT")
        self.assertEqual(g["counts"]["discordant_resolved"], 180)
        self.assertEqual(g["counts"]["discordant_in_excluded_sessions"], 20)

    def test_included_sessions_reach_threshold(self):
        ss = [fake_session(1.0, n_disc=10) for _ in range(20)] + [fake_session(None, n_disc=20)]
        g = report.comparative_report(ss, "RETAIN-REMOVE", ell=ELL)
        self.assertEqual(g["status"], "REPORTABLE")
        self.assertEqual(g["counts"]["discordant_resolved"], 200)
        self.assertEqual(g["counts"]["sessions_included"], 20)
        self.assertEqual(g["counts"]["sessions_supplied"], 21)

    def test_missingness_surveillance_includes_excluded(self):
        base = [fake_session(1.0, n_disc=10) for _ in range(20)]
        self.assertEqual(report.comparative_report(base, "RETAIN-REMOVE", ell=ELL)["status"], "REPORTABLE")
        bad = fake_session(None, n_disc=20, miss=(200, 0), unexplained=1, total=200)
        g = report.comparative_report(base + [bad], "RETAIN-REMOVE", ell=ELL)
        self.assertEqual(g["status"], "STOP")
        self.assertTrue(any("missing-outcome" in r for r in g["reasons"]))


class GateIntegrity(unittest.TestCase):
    """MARKET-002-I-C3: one comparison row per session and identity; canonical dates and hex IDs."""

    def base(self):
        return [fake_session(1.0, n_disc=10) for _ in range(20)]

    def test_positive_control(self):
        g = report.comparative_report(self.base(), "RETAIN-REMOVE", ell=ELL)
        self.assertEqual(g["status"], "REPORTABLE")
        self.assertEqual(g["counts"]["sessions_included"], 20)

    def test_one_session_twenty_rows(self):
        one = fake_session(1.0, n_disc=10)
        one["pairs"] = [dict(one["pairs"][0]) for _ in range(20)]
        g = report.comparative_report([one], "RETAIN-REMOVE", ell=ELL)
        self.assertEqual(g["status"], "STOP")
        self.assertNotIn("D", g)

    def test_duplicate_row_with_different_values(self):
        ss = self.base()
        extra = dict(ss[3]["pairs"][0], D_s=-5.0)
        ss[3]["pairs"].append(extra)
        self.assertEqual(report.comparative_report(ss, "RETAIN-REMOVE", ell=ELL)["status"], "STOP")

    def test_missing_row(self):
        ss = self.base()
        ss[7]["pairs"] = []
        self.assertEqual(report.comparative_report(ss, "RETAIN-REMOVE", ell=ELL)["status"], "STOP")

    def test_other_rows_do_not_interfere(self):
        ss = self.base()
        for s_ in ss:
            s_["pairs"].append(dict(s_["pairs"][0], ell_s=60))
            s_["pairs"].append(dict(s_["pairs"][0], outcome="SA"))
        self.assertEqual(report.comparative_report(ss, "RETAIN-REMOVE", ell=ELL)["status"], "REPORTABLE")

    def test_real_reports_have_one_row_each(self):
        rep = report.session_report(run("ex1"))
        keys = [(r["pair"], r["outcome"], r["ell_s"]) for r in rep["pairs"]]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(len(keys), 3 * 2 * 2)

    def test_invalid_dates(self):
        for bad in ("2027-02-30", "2027-1-05", "20270105", "2027-13-01", "2027-00-10", " 2027-01-05",
                    "2027-01-05T00:00", "2027-01-0x", None, 20270105):
            ss = self.base()
            ss[0]["et_date"] = bad
            self.assertEqual(report.comparative_report(ss, "RETAIN-REMOVE", ell=ELL)["status"], "STOP", repr(bad))

    def test_valid_leap_date(self):
        ss = self.base()
        ss[0]["et_date"] = "2028-02-29"
        self.assertEqual(report.comparative_report(ss, "RETAIN-REMOVE", ell=ELL)["status"], "REPORTABLE")

    def test_invalid_ids(self):
        good = ss_id = hashlib.sha256(b"x").hexdigest()
        for bad in (good.upper(), "g" * 64, good[:63], good + "0", " " + good[1:], None, 12):
            ss = self.base()
            ss[0]["session_id"] = bad
            self.assertEqual(report.comparative_report(ss, "RETAIN-REMOVE", ell=ELL)["status"], "STOP", repr(bad))
        ss = self.base()
        ss[0]["session_id"] = ss_id
        self.assertEqual(report.comparative_report(ss, "RETAIN-REMOVE", ell=ELL)["status"], "REPORTABLE")

    def test_validators(self):
        self.assertTrue(report.valid_iso_date("2026-12-14"))
        self.assertFalse(report.valid_iso_date("2026-02-29"))
        self.assertTrue(report.valid_session_id(report.session_report(run("ex1"))["session_id"]))


if __name__ == "__main__":
    unittest.main()
