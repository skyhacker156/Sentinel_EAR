"""MARKET-002-I synthetic tests. Run: py -3.12 -m unittest -v market002.test_market002"""
import hashlib
import json
import unittest

from . import fixtures as F
from . import m001, report
from .engine import ARMS, CLOSE_LOCAL, ELL, H, KAPPA, Replay, S, Sym, at, hms
from .ledger import canonical, placebo_index, verify_chain

P = at(10, 5, 14)
FOLLOW = at(10, 9, 15)
_CACHE = {}


def run(name, **kw):
    key = (name, tuple(sorted(kw.items())))
    if key not in _CACHE:
        fx = {"ex1": F.example1, "ex2": F.example2}[name]()
        _CACHE[key] = Replay(fx, **kw).run(end=at(10, 12))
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
        a = Replay(F.example1()).run(end=at(10, 12)).ledger.text()
        b = Replay(F.example1()).run(end=at(10, 12)).ledger.text()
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
        full = Replay(fx).run(end=at(10, 12)).ledger.lines
        self.assertEqual(full[:len(short)], short)

    def test_outcome_timing(self):
        o = [x for x in lines(run("ex1")) if x["type"] == "OUTCOME"]
        self.assertTrue(o and all(x["time"] == "10:11:44" for x in o))
        u = [x for x in o if x["symbol"] == "U"][0]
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
        ls = lines(Replay(fx).run(end=at(10, 12)))
        notes = [x for x in ls if x["type"] == "NOTE"]
        self.assertTrue(notes and notes[0]["symbol"] == "U")
        base = [x for x in lines(run("ex1")) if x["type"] == "OUTCOME"]
        self.assertEqual([x["SA"] for x in base], [x["SA"] for x in ls if x["type"] == "OUTCOME"])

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
        decs = [{"seq": 1, "arm": "RETAIN", "p": at(10, 0), "symbol": "A", "outcome": {"M": 5.0}},
                {"seq": 2, "arm": "REMOVE", "p": at(10, 0), "symbol": "A", "outcome": {"M": None}},
                {"seq": 3, "arm": "RETAIN", "p": at(10, 30), "symbol": "B", "outcome": {"M": 4.0}},
                {"seq": 4, "arm": "REMOVE", "p": at(10, 30), "symbol": "C", "outcome": {"M": 1.0}}]
        r = report.session_pair(decs, "RETAIN", "REMOVE", "M")
        self.assertEqual(r["missing_paired"], 1)
        self.assertEqual((r["n_x"], r["n_y"]), (1, 1))
        self.assertAlmostEqual(r["D_s"], 3.0)

    def test_session_report_ex1(self):
        rep = report.session_report(run("ex1"))
        m = [x for x in rep["pairs"] if x["pair"] == "RETAIN-REMOVE" and x["outcome"] == "M"][0]
        self.assertAlmostEqual(m["D_s"], 2.0, places=6)      # U's +10 bp over 5 resolved vs 0
        self.assertEqual(rep["O3_actual_financial_outcomes"], "none")
        agg = report.aggregate([rep, report.session_report(run("ex2"))], "RETAIN-REMOVE", "M")
        self.assertEqual(agg["sessions_included"], 2)


if __name__ == "__main__":
    unittest.main()
