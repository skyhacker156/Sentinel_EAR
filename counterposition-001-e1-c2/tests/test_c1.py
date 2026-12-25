"""Regression fixtures for the E1-C1 corrections. Self-contained: nothing is taken from synth.py or test_quick.py."""
import datetime as dt
import hashlib
import json
import math
import os
import shutil
import socket
import sys
import tempfile
import unittest
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(ROOT, "src"), os.path.join(ROOT, "vendor")]

import cp_calendar as K  # noqa: E402
import cp_core as X  # noqa: E402
import cp_decide as D  # noqa: E402
import cp_integrity as I  # noqa: E402
import cp_main as M  # noqa: E402
import cp_report as R  # noqa: E402
import cp_stats as S  # noqa: E402


def _no_network(*_a, **_k):
    raise AssertionError("network use attempted in a test")


socket.socket.connect = socket.create_connection = socket.getaddrinfo = _no_network
DATES = K.load_sessions()
CODE = "1" * 64
KEYS = ("SYNTHETICKEY", "SYNTHETICSECRET")
OPEN = {}                                                   # month -> opening bars, one per session
_clock = K.Clock()
for _d in DATES:
    _s = dt.datetime.fromtimestamp(_clock.epoch(_d, 9, 30), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    OPEN.setdefault(_d[:7], []).append('{"t":"%s","o":7,"h":8.5,"l":6.25,"c":7.75,"v":11}' % _s)


def page(rows, token):
    return '{"bars":{"SPY":[%s]},"next_page_token":%s}' % (",".join(rows), "null" if token is None else '"%s"' % token)


class Dummy:
    """Transport that returns text. rule(month, token, nth call) -> (status, text)."""

    def __init__(self, rule=None):
        self.rule = rule or (lambda month, token, n: (200, page(OPEN[month], None)))
        self.urls = []

    def __call__(self, url, creds):
        self.urls.append(url)
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
        status, text = self.rule(q["start"][:7], q.get("page_token"), len(self.urls))
        return status, text if isinstance(text, bytes) else text.encode(), {}, 0.0


class Base(unittest.TestCase):
    def setUp(self):
        self.base = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.base)

    def fresh(self):
        self.tearDown()
        self.setUp()

    def path(self, *p):
        return os.path.join(self.base, *p)

    def read(self, *p):
        with open(self.path(*p), "rb") as f:
            return f.read()

    def write(self, data, *p):
        with open(self.path(*p), "wb") as f:
            f.write(data)

    def permit(self, stage, code=CODE):
        rec = ["STAGE=" + stage, "CODE_SHA256=" + code, "E2_PASS_COMMIT=" + "2" * 40, "FOUNDER_DISPATCH=SYNTHETIC-C1",
               "ENG_HOLDOUT_ADJUDICATION_COMMIT=" + "3" * 40]
        if stage == "E4":
            rec.append("INTEGRITY_SHA256=" + hashlib.sha256(self.read("INTEGRITY_SUMMARY.json")).hexdigest())
        self.write("\n".join(rec).encode(), stage + "_AUTHORIZATION.txt")

    def acquire(self, dummy, identity=lambda: CODE, code=CODE):
        self.permit("E3", code)
        rc, out, _ = M.run_acquire(self.base, code, KEYS, dummy, lambda s: None, identity)
        return rc, out

    def evaluate(self, identity=lambda: CODE):
        self.permit("E4")
        return M.run_evaluate(self.base, CODE, "SYNTHETIC", identity)[:2]


class RepeatedTokens(Base):
    """E2 correction 1."""

    def cycle(self, tokens, sent, month="2016-01"):
        """tokens[i] is what the i-th page of the month hands back."""
        seen = []

        def rule(m, token, n):
            if m != month:
                return 200, page(OPEN[m], None)
            seen.append(token)
            if len(seen) > len(tokens):
                return 403, ""                              # reached only if a repeat leaks out
            return 200, page(OPEN[m] if len(seen) == 1 else [], tokens[len(seen) - 1])
        d = Dummy(rule)
        rc, out = self.acquire(d)
        self.assertEqual((rc, out["ended"], out["terminal"]["row"]), (10, "DUPLICATE_REQUEST", "A3"))
        self.assertEqual(len(seen), sent)
        self.assertEqual(len(set(d.urls)), len(d.urls))      # no address was used twice
        log = I.read_log(self.path("REQUEST_LOG.jsonl"))
        self.assertEqual(sum(r["e"] == "SEND" for r in log), len(d.urls))
        self.assertEqual(out["integrity"]["checks"]["I3"], "PASS")   # nothing was retried
        self.assertEqual(out["integrity"]["checks"]["I2"], "FAIL")   # and the month never finished
        self.fresh()

    def test_consecutive(self):
        self.cycle(["T", "T"], 2)

    def test_cycles(self):
        self.cycle(["T", "U", "T"], 3)
        self.cycle(["T", "U", "V", "U"], 4)
        self.cycle(["T", "U", "V", "W", "T"], 5)

    def test_later_months(self):
        self.cycle(["T", "T"], 2, "2020-03")
        self.cycle(["T", "U", "T"], 3, "2026-11")

    def test_same_token_in_every_month_is_legitimate(self):
        def rule(m, token, n):
            return 200, page(OPEN[m][:5], "T") if token is None else page(OPEN[m][5:], None)
        d = Dummy(rule)
        rc, out = self.acquire(d)
        self.assertEqual((rc, len(d.urls), out["terminal"], out["integrity"]["overall"]), (0, 262, None, "PASS"))

    def test_403_and_ceiling_still_hold(self):
        d = Dummy(lambda m, t, n: (403, "") if n == 2 else (200, page([], "T")))
        rc, out = self.acquire(d)
        self.assertEqual((rc, out["ended"], len(d.urls)), (10, "HTTP_403", 2))
        self.fresh()
        d = Dummy(lambda m, t, n: (200, page([], "t%d" % n)))    # endless, never repeating
        rc, out = self.acquire(d)
        self.assertEqual((rc, out["ended"], len(d.urls)), (10, "REQUEST_CEILING", 393))


class StrictJson(Base):
    """E2 correction 2."""
    WORDS = ("NaN", "Infinity", "-Infinity", "1e999", "-1e999")

    def test_anywhere_in_a_response(self):
        early = '{"t":"2016-01-04T09:00:00Z","o":%s,"h":1,"l":1,"c":1,"v":1},'      # before regular hours
        places = {
            "unused volume": lambda s, w: s.replace('"v":11', '"v":' + w, 1),
            "extra bar field": lambda s, w: s.replace('"v":11', '"v":11,"vw":' + w, 1),
            "nested": lambda s, w: s.replace('"v":11', '"v":11,"x":[{"y":[%s]}]' % w, 1),
            "price": lambda s, w: s.replace('"h":8.5', '"h":' + w, 1),
            "outside hours": lambda s, w: s.replace('"SPY":[', '"SPY":[' + early % w, 1),
            "top level": lambda s, w: s[:-1] + ',"note":%s}' % w,
        }
        for name, put in places.items():
            for word in self.WORDS:
                with self.subTest(name + " " + word):
                    d = Dummy(lambda m, t, n: (200, put(page(OPEN[m], None), word) if n == 1 else page(OPEN[m], None)))
                    rc, out = self.acquire(d)
                    self.assertEqual((rc, out["ended"], out["terminal"]["row"], len(d.urls)), (10, "INVALID_PAGE", "A3", 1))
                    self.assertEqual(out["integrity"]["checks"]["I2"], "FAIL")
                    self.permit("E4")
                    self.assertRaises(M.Refused, M.run_evaluate, self.base, CODE)
                    self.fresh()

    def test_first_middle_and_last_page(self):
        for bad in (1, 60, 131):
            d = Dummy(lambda m, t, n: (200, page(OPEN[m], None).replace('"v":11', '"v":NaN', 1 if n == bad else 0)))
            rc, out = self.acquire(d)
            self.assertEqual((rc, out["ended"], len(d.urls)), (10, "INVALID_PAGE", bad))
            self.assertEqual(out["integrity"]["checks"]["I2"], "FAIL")
            self.fresh()

    def test_page_with_more_to_come_stops_at_once(self):
        d = Dummy(lambda m, t, n: (200, page(OPEN[m], "T").replace('"v":11', '"v":NaN', 1)))
        self.assertEqual((self.acquire(d)[1]["ended"], len(d.urls)), ("INVALID_PAGE", 1))

    def test_decoder(self):
        good = b'{"a":[1,-0.0,1E-3,1.5e+300,"NaN","Infinity",null,true]}'
        self.assertEqual(I.strict_json(good)["a"][4:6], ["NaN", "Infinity"])        # as text these are ordinary JSON
        for bad in (b"NaN", b"[Infinity]", b"[-Infinity]", b"[1e400]", b"[nan]", b"[+1]", b"[01]", b"[1.]", b"[.5]", b"[1,]", b"{'a':1}",
                    b"[1] x", b"", b"\xef\xbb\xbf[1]", "[1]".encode("utf-16"), b'["\xff"]', b'["\n"]', b'{"a":1,"a":1}', b"[1 /*x*/]"):
            self.assertRaises(ValueError, I.strict_json, bad)

    def test_stored_page_with_matching_digest(self):
        body = b'{"bars":{"SPY":[]},"next_page_token":null,"n":NaN}'
        self.write(body, "p")
        self.assertIsNone(I.read_page(self.path("p"), hashlib.sha256(body).hexdigest()))


def quiet(exits, entry=None):
    """E2's session: all prices 3; long failures at k = 30, 100, 170 as far as exits are given."""
    bars = [(3.0,) * 4] * 390
    for k, x in zip((30, 100, 170), exits):
        bars[k], bars[k + 5], bars[k + 15] = (2.0,) * 4, (3.5,) * 4, (float(x),) * 4
        if entry is not None:
            bars[k + 7] = (entry,) * 4
    return bars


FLAT = [(3.0,) * 4] * 390


class DegenerateStatistics(Base):
    """E2 correction 3, on bars, then through the functions."""

    def test_three_failures_in_one_session(self):
        r, d = R.evaluate([quiet((4, 5, 11))] + [FLAT] * 9, DATES[:10])
        c = r["arms"]["C"]
        self.assertEqual((c["n"], d["row"], d["cause"]), (3, "B1", "FAILURES"))
        for name in ("C", "B6", "A", "B", "I0", "I1", "C_LONG_ONLY"):
            self.assertEqual(repr(r["arms"][name]["se"]), "UNDEFINED:SINGLE_CLUSTER")
            self.assertEqual(repr(r["arms"][name]["t"]), "UNDEFINED:SE_INVALID")
        for kappa in ("0.6", "1.0", "2.0"):
            self.assertEqual(repr(r["net"][kappa]["se"]), "UNDEFINED:SINGLE_CLUSTER")
        self.assertTrue(S.defined(c["mean"]))
        R.dumps(R.assemble(d, CODE, "SYNTHETIC", None, r))

    def test_count_gate_open_and_one_cluster(self):
        """With 3,000 failures B1 no longer stops on the count; the cluster rule must."""
        ys = [3333.3, 6666.6, 26666.7] * 1000
        t = S.mean_test(ys, [5] * 3000)
        q = dict(ORDINARY, C_mean=t["mean"], C_se=t["se"], C_t=t["t"])
        self.assertEqual((D.decide(q)["row"], D.decide(q)["cause"]), ("B1", "SE_INVALID"))

    def test_two_sessions_are_enough(self):
        t = S.mean_test([1.0, 2.0, 6.0], [0, 0, 1])
        self.assertEqual(t["mean"], 3.0)
        self.assertAlmostEqual(t["se"], math.sqrt(2))              # sums (1-3+2-3)/3 = -1 and (6-3)/3 = 1

    def test_contrast_clusters(self):
        se = lambda ys, s, f: S.contrast_test(ys, s, f)["se"]  # noqa: E731
        T, F = True, False
        self.assertEqual(se([0.1, 0.2, 0.7, 0.3], [1, 1, 1, 1], [T, T, F, F]).cause, "SINGLE_CLUSTER")
        # Two sessions, but each group sits inside one, so each session's sum is zero by construction.
        self.assertEqual(se([3333.3, 6666.6, 26666.7, 1.1, 2.2, 7.7], [1, 1, 1, 2, 2, 2], [T, T, T, F, F, F]).cause, "SINGLE_CLUSTER")
        self.assertEqual(repr(S.contrast_test([1.0, 2.0], [1, 2], [T, F])["t"]), "UNDEFINED:SE_INVALID")
        # One group spread over two sessions is the ordinary formula, unchanged.
        self.assertAlmostEqual(se([4.0, 0.0, 2.0], [1, 2, 1], [T, T, F]), math.sqrt(2))

    def test_nonfinite_return_from_bars(self):
        r, d = R.evaluate([quiet((3,), entry=1e-310), quiet((4, 5, 11))] + [FLAT] * 8, DATES[:10])
        for name in ("C", "B6", "C_LONG_ONLY"):
            for field in ("mean", "t", "share_positive", "mean_win", "mean_loss"):
                self.assertEqual(repr(r["arms"][name][field]), "UNDEFINED:NONFINITE", (name, field))
        for v in r["cost_ratio"].values():
            self.assertEqual(repr(v), "UNDEFINED:NONFINITE")
        self.assertEqual(d["row"], "B1")
        R.dumps(R.assemble(d, CODE, "SYNTHETIC", None, r))

    def test_every_nonfinite_kind_in_an_arm(self):
        for bad in (math.inf, -math.inf, math.nan):
            a = S.arm([1.0, bad, -1.0], [0, 1, 2])
            self.assertEqual({repr(a[k]) for k in ("share_positive", "mean_win", "mean_loss")}, {"UNDEFINED:NONFINITE"})

    def test_derived_overflow_is_undefined_not_a_crash(self):
        self.assertEqual(repr(S.percentile([-1.7e308, 1.7e308], 500)), "UNDEFINED:NONFINITE")
        got = R.finite_only({"a": {"b": math.inf, "c": 1}, "d": math.nan, "e": 2.5, "f": S.Undefined("X")})
        self.assertEqual((repr(got["a"]["b"]), got["a"]["c"], repr(got["d"]), got["e"], repr(got["f"])),
                         ("UNDEFINED:NONFINITE", 1, "UNDEFINED:NONFINITE", 2.5, "UNDEFINED:X"))
        ev = [X.Event(s, 30, 1, 0.0, True, 0.0, 1e-320, -1e-320, 0.0, 0.0, 0.0) for s in (0, 1)]
        r = R.compute(X.Scan(2, ev, 0), DATES[:2])
        self.assertEqual(repr(r["cost_ratio"]["1.0"]), "UNDEFINED:NONFINITE")     # 1 / 1e-320 overflows

    def test_nonfinite_input_never_decides(self):
        for bad in (math.inf, -math.inf, math.nan):
            for key, row, cost in (("C_se", "B1", "NOT_APPLIED"), ("X_mean", "B3-V", "NOT_APPLIED"), ("X_se", "B3-V", "NOT_APPLIED"),
                                   ("X_t", "B3-V", "NOT_APPLIED"), ("p975", "B4-V", "NOT_APPLIED"), ("C_h1", "B5-V", "NOT_APPLIED"),
                                   ("C_h2", "B5-V", "NOT_APPLIED"), ("C_trim", "B5-V", "NOT_APPLIED"), ("N_mean", "B6", "C0"), ("N_t", "B6", "C0"),
                                   ("N_trim", "B6", "C0"), ("S_mean", "B6", "C2-V"), ("S_t", "B6", "C2-V")):
                d = D.decide(dict(ORDINARY, **{key: bad}))
                self.assertEqual((d["row"], d["cost_row"]), (row, cost), (key, bad))
            for key in ("C_mean", "C_t"):                          # Version C has no row for this: defective evaluator, VOID
                self.assertRaises(ValueError, D.decide, dict(ORDINARY, **{key: bad}))


ORDINARY = {"n_sessions": 2721, "n_usable": 2721, "n_fail": 3000, "n_hold": 3000, "C_mean": 5.0, "C_se": 0.4, "C_t": 12.5,
            "X_mean": 5.0, "X_se": 0.5, "X_t": 10.0, "p975": 0.5, "C_h1": 5.0, "C_h2": 5.0, "C_trim": 4.0,
            "N_mean": 4.0, "N_se": 0.4, "N_t": 10.0, "N_h1": 4.0, "N_h2": 4.0, "N_trim": 3.0, "S_mean": 3.0, "S_se": 0.4, "S_t": 7.5}


class CodeBinding(Base):
    """Safeguard 4."""

    def test_changed_before_the_start(self):
        self.permit("E3")
        d = Dummy()
        self.assertRaises(M.Refused, M.run_acquire, self.base, CODE, KEYS, d, lambda s: None, lambda: "9" * 64)
        self.assertEqual((d.urls, os.path.exists(self.path("E3.lock"))), ([], False))

    def test_changed_during_the_run_overrides_pass_and_a3(self):
        def refuse():
            raise M.Refused("checksum mismatch")
        for rule, inner in ((None, "PASS"), (lambda m, t, n: (403, ""), "FAIL")):
            for late in (lambda: "9" * 64, refuse):
                calls = []

                def identity():
                    calls.append(1)
                    return CODE if len(calls) == 1 else late()
                rc, out = self.acquire(Dummy(rule), identity)
                self.assertEqual((rc, out["integrity"]["overall"]), (11, inner))
                self.assertEqual((out["terminal"]["row"], out["terminal"]["class"], out["terminal"]["cause"]), ("A4", "VOID", "CODE_CHANGED"))
                self.permit("E4")
                self.assertRaises(M.Refused, M.run_evaluate, self.base, CODE)     # even with I1 to I7 all PASS
                self.assertFalse(os.path.exists(self.path("E4.lock")))
                self.fresh()

    def test_failure_without_deviation_is_a3(self):
        rc, out = self.acquire(Dummy(lambda m, t, n: (403, "")))
        self.assertEqual((rc, out["terminal"]["row"], out["terminal"]["class"]), (10, "A3", "NO_CONCLUSION"))

    def test_real_files_altered_mid_run(self):
        pkg = self.path("pkg")
        for sub in ("src", "vendor", "data"):
            shutil.copytree(os.path.join(ROOT, sub), os.path.join(pkg, sub), ignore=shutil.ignore_patterns("__pycache__"))
        with open(os.path.join(pkg, M.MANIFEST), "w", newline="\n") as f:
            for sub in ("src", "vendor", "data"):
                for name in sorted(os.listdir(os.path.join(pkg, sub))):
                    f.write("%s  %s/%s\n" % (M.sha(os.path.join(pkg, sub, name)), sub, name))
        code = M.code_identity(pkg)

        def rule(m, t, n):
            if n == 70:
                with open(os.path.join(pkg, "src", "cp_core.py"), "a") as f:
                    f.write("# altered\n")
            return 200, page(OPEN[m], None)
        rc, out = self.acquire(Dummy(rule), lambda: M.code_identity(pkg), code)
        self.assertEqual((rc, out["terminal"]["cause"], out["integrity"]["overall"]), (11, "CODE_CHANGED", "PASS"))


class LogCustody(Base):
    """Safeguard 5."""

    def test_recorded_digest_is_checkable_with_any_hash_tool(self):
        rc, out = self.acquire(Dummy())
        data = self.read("REQUEST_LOG.jsonl")
        self.assertEqual(out["custody"], {"request_log_sha256": hashlib.sha256(data).hexdigest(), "request_log_records": 262})
        self.assertEqual(json.loads(self.read("INTEGRITY_SUMMARY.json"))["custody"], out["custody"])
        self.assertEqual(self.evaluate()[0], 0)
        self.assertEqual(json.loads(self.read("REPORT.json"))["custody"], out["custody"])
        # Every page on disk is bound through the log.
        for r in map(json.loads, data.splitlines()):
            if r["e"] == "SEND":
                name = self.read("raw", r["interval"], "bars_p%03d.json" % r["page"])
            else:
                self.assertEqual(hashlib.sha256(name).hexdigest(), r["sha256"])

    def test_page_and_log_changed_together(self):
        """E2's substitution: same counts, matching page digest. It reached B1 before."""
        self.acquire(Dummy())
        log = self.read("REQUEST_LOG.jsonl")
        first = self.path("raw", "2016-01", "bars_p001.json")
        with open(first, "rb") as f:
            old = f.read()
        new = old.replace(b"7.75", b"7.70")
        with open(first, "wb") as f:
            f.write(new)
        self.write(log.replace(hashlib.sha256(old).hexdigest().encode(), hashlib.sha256(new).hexdigest().encode()), "REQUEST_LOG.jsonl")
        self.permit("E4")
        with self.assertRaises(M.Refused) as c:
            M.run_evaluate(self.base, CODE, "SYNTHETIC", lambda: CODE)
        self.assertIn("request log differs", str(c.exception))
        self.assertFalse(os.path.exists(self.path("E4.lock")))                    # nothing spent
        gate = M.preflight                                                        # past the gate, the read itself still catches it
        summary = json.loads(self.read("INTEGRITY_SUMMARY.json"))
        try:
            M.preflight = lambda *a: summary
            rc, d = self.evaluate()
        finally:
            M.preflight = gate
        self.assertEqual((rc, d["row"], d["class"], d["cause"]), (11, "A4", "VOID", "CUSTODY_BROKEN"))
        self.assertIsNone(json.loads(self.read("REPORT.json"))["results"])

    def test_gate_reads_each_field_of_the_summary(self):
        """Each condition alone closes E4, even if a summary was edited so that the others look right."""
        self.acquire(Dummy())
        good = json.loads(self.read("INTEGRITY_SUMMARY.json"))
        failed = dict(good["integrity"], overall="FAIL")
        for change in ({"integrity": failed}, {"integrity": None}, {"terminal": D.decide(integrity_ok=False)},
                       {"code_sha256": "8" * 64}, {"custody": None}):
            self.write(json.dumps(dict(good, **change)).encode(), "INTEGRITY_SUMMARY.json")
            self.permit("E4")
            self.assertRaises(M.Refused, M.preflight, self.base, "E4", CODE)
        self.write(json.dumps(good).encode(), "INTEGRITY_SUMMARY.json")
        self.permit("E4")
        M.preflight(self.base, "E4", CODE)

    def test_log_missing_or_extended(self):
        self.acquire(Dummy())
        log = self.read("REQUEST_LOG.jsonl")
        self.permit("E4")
        self.write(log + b"\n", "REQUEST_LOG.jsonl")
        self.assertRaises(M.Refused, M.preflight, self.base, "E4", CODE)
        os.remove(self.path("REQUEST_LOG.jsonl"))
        self.assertRaises(M.Refused, M.preflight, self.base, "E4", CODE)
        self.write(log, "REQUEST_LOG.jsonl")
        M.preflight(self.base, "E4", CODE)                                        # the original bytes are accepted

    def test_log_changed_before_the_summary_is_written(self):
        real = I.check

        def tamper(*a):
            res = real(*a)
            with open(self.path("REQUEST_LOG.jsonl"), "ab") as f:
                f.write(b"\n")
            return res
        try:
            I.check = tamper
            rc, out = self.acquire(Dummy())
        finally:
            I.check = real
        self.assertEqual((rc, out["terminal"]["row"], out["terminal"]["cause"]), (11, "A4", "CUSTODY_BROKEN"))

    def test_failed_acquisition_also_records_custody(self):
        rc, out = self.acquire(Dummy(lambda m, t, n: (403, "")))
        self.assertEqual(out["custody"]["request_log_sha256"], hashlib.sha256(self.read("REQUEST_LOG.jsonl")).hexdigest())

    def test_shared_files_hold_no_restricted_content(self):
        def rule(m, token, n):
            return 200, page(OPEN[m][:5], "TOKENabc") if token is None else page(OPEN[m][5:], None)
        self.acquire(Dummy(rule))
        self.evaluate()
        for name in ("INTEGRITY_SUMMARY.json", "REPORT.json"):
            text = self.read(name).decode()
            for word in KEYS + ("TOKENabc", "page_token", "alpaca.markets", "7.75", "8.5", "6.25", "T14:30", "2016-01-04T"):
                self.assertNotIn(word, text)
        log = self.read("REQUEST_LOG.jsonl").decode()
        for word in KEYS + ("7.75", "8.5", "6.25"):
            self.assertNotIn(word, log)


if __name__ == "__main__":
    unittest.main(verbosity=1)
