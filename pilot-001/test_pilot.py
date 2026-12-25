"""Offline tests for PILOT-001 on synthetic bars. Any network use raises."""
import contextlib
import io
import json
import os
import random
import shutil
import socket
import sys
import tempfile
import unittest
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pilot as P  # noqa: E402

I, X = P.I, P.X


def _no(*_a, **_k):
    raise AssertionError("network use attempted in a test")


socket.socket.connect = socket.create_connection = socket.getaddrinfo = _no
CODE, KEYS = "a" * 64, ("SYNTHETICKEYID", "SYNTHETICSECRET")


def session(seed):
    r, p, out = random.Random(seed), 60000, []
    for _ in range(390):
        q = [p]
        for _ in range(6):
            q.append(q[-1] + r.randrange(-6, 7))
        out.append((q[0] / 100, max(q) / 100, min(q) / 100, q[-1] / 100))
        p = q[-1]
    return out


TABLE = {d: session(i) for i, d in enumerate(P.SESSIONS)}


def page(date, change=None):
    rows = [{"t": "%sT%02d:%02d:00Z" % (date, *divmod(870 + m, 60)), "o": b[0], "h": b[1], "l": b[2], "c": b[3], "v": 9}
            for m, b in enumerate(TABLE[date])]
    doc = {"bars": {"SPY": rows}, "next_page_token": None}
    if change:
        change(doc)
    return json.dumps(doc).encode()


class Fake:
    def __init__(self, fault=None):
        self.fault, self.urls = fault or {}, []

    def __call__(self, url, creds):
        self.urls.append(url)
        date = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))["start"][:10]
        f = self.fault.get(len(self.urls))
        if isinstance(f, BaseException):
            raise f
        if isinstance(f, tuple):
            return f[0], f[1], {}, 0.0
        return 200, page(date, f), {}, 0.0


class Pilot(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.base = os.path.join(self.home, "SentinelRuns", P.FOLDER)

    def tearDown(self):
        shutil.rmtree(self.home)

    def go(self, fake, identity=lambda: CODE):
        return P.run(self.base, CODE, KEYS, fake, lambda s: None, identity)

    def again(self):
        self.tearDown()
        self.setUp()

    def test_complete_run_matches_the_verified_scan(self):
        f = Fake()
        rc, out = self.go(f)
        self.assertEqual((rc, out["ended"], out["requests"], len(f.urls), len(set(f.urls))), (0, "COMPLETE", 10, 10, 10))
        for r in out["sessions"]:
            ev, ex = X.scan_session(0, TABLE[r["date"]])
            self.assertEqual((r["breakouts"], r["failures"], r["holds"], r["excluded"]),
                             (len(ev) + ex, sum(e.F for e in ev), sum(not e.F for e in ev), ex))
        self.assertGreater(out["totals"]["failures"], 20)
        self.assertEqual(out["totals"]["usable_sessions"], 10)
        self.assertEqual(out["log_sha256"], P.sha(os.path.join(self.base, "REQUEST_LOG.jsonl")))

    def test_requests_are_the_ten_planned_ones(self):
        f = Fake()
        self.go(f)
        for url, date in zip(f.urls, P.SESSIONS):
            q = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
            self.assertEqual((q["symbols"], q["feed"], q["adjustment"], q["timeframe"], q["start"], q["end"]),
                             ("SPY", "sip", "raw", "1Min", date + "T14:30:00Z", date + "T20:59:00Z"))
            self.assertTrue(url.startswith("https://data.alpaca.markets/v2/stocks/bars?"))
        self.assertEqual(P.SESSIONS, ("2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04", "2026-12-07", "2026-12-08",
                                      "2026-12-09", "2026-12-10", "2026-12-11", "2026-12-14"))

    def test_no_return_is_ever_calculated(self):
        seen, real = [], X.rho
        try:
            X.rho = spy = lambda *a: seen.append(a) or 1.0
            self.go(Fake())
            self.assertEqual(seen, [])
            self.assertIs(X.rho, spy)                            # put back afterwards
        finally:
            X.rho = real
        kept, scan = [], X.scan_session
        try:
            X.scan_session = lambda *a: kept.append(scan(*a)) or kept[-1]
            P.count_events(TABLE["2026-12-01"])
        finally:
            X.scan_session = scan
        for e in kept[0][0]:
            self.assertEqual((e.A, e.B6, e.up, e.I0, e.I1, e.MAE), (None,) * 6)

    def test_nothing_shown_reveals_direction_or_price(self):
        with contextlib.redirect_stdout(io.StringIO()) as shown:
            rc, out = self.go(Fake())
            P.show(out)
        with open(os.path.join(self.base, "PILOT_SUMMARY.json")) as f:
            text = f.read() + shown.getvalue()
        for word in ("60", "bp", "mean", "gross", "net", "profit", "up ", "down", "long", "short", "SYNTHETIC"):
            if word != "60":
                self.assertNotIn(word, text.replace(P.LABEL, ""))
        for b in TABLE["2026-12-01"][:50]:
            self.assertNotIn(str(b[3]), text)
        # Mirror every price: directions flip, and the summary must not change at all.
        old = dict(TABLE)
        self.again()
        try:
            for d in TABLE:
                TABLE[d] = [(1200 - o, 1200 - l, 1200 - h, 1200 - c) for o, h, l, c in TABLE[d]]
            _, flipped = self.go(Fake())
        finally:
            TABLE.update(old)
        self.assertEqual(flipped["sessions"], out["sessions"])

    def test_publishing_anything_else_is_refused(self):
        _, out = self.go(Fake())
        for bad in (dict(out, mean=1), dict(out, seconds={"acquisition": 1.0, "processing": 0.1, "x": 1.0})):
            self.assertRaises(ValueError, P.conceal_check, bad)
        for k, v in (("mean_return", 1), ("failures", 1.5), ("failures", -1), ("failures", "3")):
            bad = json.loads(json.dumps(out))
            bad["sessions"][0][k] = v
            self.assertRaises(ValueError, P.conceal_check, bad)

    def test_403_and_other_failures_stop_at_once(self):
        cases = [((403, b"{}"), "HTTP_403"), ((401, b""), "NOT_HTTP_200"), ((429, b""), "NOT_HTTP_200"), ((500, b""), "NOT_HTTP_200"),
                 ((None, b""), "NOT_HTTP_200"), (("REDIRECT_REJECTED", b""), "NOT_HTTP_200"), ((200, b"<html>"), "INVALID_PAGE")]
        for fault, ended in cases:
            for n in (1, 6, 10):
                f = Fake({n: fault})
                rc, out = self.go(f)
                self.assertEqual((rc, out["ended"], len(f.urls), out["sessions"], out["totals"]), (10, ended, n, [], None))
                self.assertRaises(P.Refused, self.go, Fake())    # no second attempt
                self.again()

    def test_crash_and_interrupt_spend_the_attempt(self):
        for exc in (RuntimeError("x"), KeyboardInterrupt()):
            f = Fake({3: exc})
            rc, out = self.go(f)
            self.assertEqual((rc, out["ended"], len(f.urls)), (10, "TRANSPORT_ERROR", 3))
            self.assertRaises(P.Refused, self.go, Fake())
            self.again()

    def test_second_page_is_not_followed(self):
        f = Fake({2: lambda d: d.update(next_page_token="abc")})
        rc, out = self.go(f)
        self.assertEqual((rc, out["ended"], len(f.urls)), (10, "UNEXPECTED_SECOND_PAGE", 2))

    def test_invalid_data(self):
        def at(i, **kw):
            return lambda d: d["bars"]["SPY"][i].update(kw)
        changes = [at(5, t="2026-12-03T14:35:30Z"), at(5, t="2026-12-03T14:34:00Z"), at(0, t="2026-12-03T14:29:00Z"), at(389, t="2026-12-03T21:00:00Z"),
                   at(5, t="2026-11-30T15:00:00Z"), at(5, h=1), at(5, c="x"), at(5, v=float("nan")), at(5, l=-1), at(5, t="bad")]
        for c in changes + [lambda d: d["bars"].update(SPY=[]), lambda d: d["bars"]["SPY"][5].pop("c")]:
            rc, out = self.go(Fake({3: c}))
            self.assertEqual((rc, out["sessions"], out["totals"]), (10, [], None))
            self.assertIn(out["ended"], ("INVALID_DATA", "INVALID_PAGE"))
            self.again()

    def test_missing_minutes_are_counted_not_filled(self):
        def drop(n):
            return lambda d: d["bars"].update(SPY=d["bars"]["SPY"][:100] + d["bars"]["SPY"][100 + n:])
        rc, out = self.go(Fake({1: drop(7), 2: drop(8)}))
        a, b = out["sessions"][:2]
        self.assertEqual((rc, a["missing_minutes"], a["usable"], b["missing_minutes"], b["usable"], b["breakouts"]), (0, 7, True, 8, False, 0))
        self.assertEqual(out["totals"]["usable_sessions"], 9)

    def test_excluded_events_match_the_verified_scan(self):
        gaps, total = {i: 60 + 25 * i for i in range(1, 11)}, 0
        fault = {i: (lambda g: lambda d: d["bars"]["SPY"].pop(g))(g) for i, g in gaps.items()}
        _, out = self.go(Fake(fault))
        for i, r in enumerate(out["sessions"], 1):
            bars = list(TABLE[r["date"]])
            bars[gaps[i]] = None
            ev, ex = X.scan_session(0, bars)
            self.assertEqual((r["breakouts"], r["excluded"]), (len(ev) + ex, ex))
            total += ex
        self.assertGreater(total, 0)

    def test_each_safeguard_holds_alone(self):
        os.makedirs(self.base)                                   # the folder lock, without preflight's help
        gate, count = P.preflight, P.count_events
        try:
            P.preflight = lambda b: None
            f = Fake()
            self.assertRaises(P.Refused, self.go, f)
            self.assertEqual(f.urls, [])
            self.again()
            P.preflight = gate
            P.count_events = lambda b: dict(count(b), mean_return=1)
            self.assertRaises(ValueError, self.go, Fake())       # the output check, before anything is written
            self.assertFalse(os.path.exists(os.path.join(self.base, "PILOT_SUMMARY.json")))
        finally:
            P.preflight, P.count_events = gate, count
        path = os.path.join(self.home, "page")
        with open(path, "wb") as f:
            f.write(page("2026-12-01", lambda d: d.update(next_page_token="x")))
        self.assertIsNone(P.load(path, P.sha(path), "2026-12-01"))

    def test_guard_allows_only_the_plan(self):
        good = "https://data.alpaca.markets/v2/stocks/bars?" + urllib.parse.urlencode(P.params("2026-12-01"))
        bads = [good.replace("2026-12-01", d) for d in ("2026-11-30", "2025-01-02", "2024-12-31", "2026-12-02", "2026-12-15")]
        bads += [good.replace(a, b) for a, b in (("SPY", "QQQ"), ("sip", "iex"), ("20%3A59", "23%3A59"), ("bars?", "quotes?"), ("data.", "api."), ("https", "http"))]
        for bad in bads + [good + "&page_token=x"]:
            f = Fake()
            g = P.Guard(f, os.path.join(self.home, "log"))
            self.assertRaises(P.Halt, g, bad, None)
            self.assertRaises(P.Halt, g, good, None)             # stays shut
            self.assertEqual(f.urls, [])
        g = P.Guard(Fake(), os.path.join(self.home, "log"))
        for d in P.SESSIONS:
            g("https://data.alpaca.markets/v2/stocks/bars?" + urllib.parse.urlencode(P.params(d)), None)
        self.assertRaises(P.Halt, g, good, None)                 # an eleventh request

    def test_formal_study_folder_is_untouched(self):
        formal = os.path.join(self.home, "SentinelRuns", "MARKET_COUNTERPOSITION_001")
        os.makedirs(formal)
        self.go(Fake())
        self.assertEqual((os.listdir(formal), sorted(os.listdir(os.path.dirname(formal)))), ([], ["MARKET_COUNTERPOSITION_001", P.FOLDER]))

    def test_no_key_on_disk(self):
        self.go(Fake())
        for folder, _, files in os.walk(self.home):
            for n in files:
                with open(os.path.join(folder, n), "rb") as f:
                    data = f.read()
                self.assertFalse(any(k.encode() in data for k in KEYS), n)

    def test_code_change(self):
        self.assertRaises(P.Refused, self.go, Fake(), lambda: "b" * 64)
        self.assertFalse(os.path.exists(self.base))
        calls = []
        rc, out = self.go(Fake(), lambda: calls.append(1) or (CODE if len(calls) == 1 else "b" * 64))
        self.assertEqual((rc, out["ended"], out["sessions"]), (10, "CODE_CHANGED", []))

    def test_code_identity(self):
        root = os.path.join(self.home, "pkg")
        os.makedirs(os.path.join(root, "verified"))
        for n in ("pilot.py", "verified/a.py"):
            with open(os.path.join(root, n), "w") as f:
                f.write("x")
        def manifest():
            with open(os.path.join(root, P.MANIFEST), "w", newline="\n") as f:
                for n in ("pilot.py", "verified/a.py"):
                    f.write("%s  %s\n" % (P.sha(os.path.join(root, n)), n))
        self.assertRaises(P.Refused, P.code_identity, root)
        manifest()
        self.assertEqual(P.code_identity(root), P.sha(os.path.join(root, P.MANIFEST)))
        for n in ("verified/numpy.py", "json.py"):
            p = os.path.join(root, n)
            open(p, "w").close()
            self.assertRaises(P.Refused, P.code_identity, root)
            os.remove(p)
        with open(os.path.join(root, "verified", "a.py"), "w") as f:
            f.write("y")
        self.assertRaises(P.Refused, P.code_identity, root)

    def test_credentials_and_command_line(self):
        for a, b in (("", "S" * 40), ("K" * 20, ""), ("K K" * 9, "S" * 40), ("K" * 20, "\x16")):
            env = {"APCA_API_KEY_ID": a, "APCA_API_SECRET_KEY": b}
            self.assertRaises(P.Refused, P.credentials, env)
            self.assertEqual(env, {})
        old, saved = (P.code_identity, P.probe.http_get, P.SLEEP_S, P.probe.SLEEP_S, P.run.__defaults__), dict(os.environ)
        fake = Fake()

        def cli(*a):
            with contextlib.redirect_stdout(io.StringIO()) as s:
                return P.main(["pilot.py"] + list(a)), s.getvalue()
        try:
            P.code_identity, P.probe.http_get, P.SLEEP_S, P.probe.SLEEP_S = lambda: CODE, fake, 0, 0
            P.run.__defaults__ = (None, lambda s: None, P.code_identity)
            os.environ["USERPROFILE"] = self.home
            os.environ.pop("APCA_API_KEY_ID", None)
            self.assertEqual(cli("trade")[0], 2)
            self.assertIn("PREFLIGHT OK", cli("preflight")[1])
            self.assertEqual((cli("run")[0], os.path.exists(self.base)), (2, False))       # no key: nothing spent
            os.environ["APCA_API_KEY_ID"], os.environ["APCA_API_SECRET_KEY"] = KEYS
            rc, text = cli("run")
            self.assertEqual((rc, len(fake.urls)), (0, 10))
            self.assertIn("ENDED: COMPLETE", text)
            self.assertEqual((cli("preflight")[0], cli("run")[0], len(fake.urls)), (2, 2, 10))
        finally:
            P.code_identity, P.probe.http_get, P.SLEEP_S, P.probe.SLEEP_S, P.run.__defaults__ = old
            os.environ.clear()
            os.environ.update(saved)


if __name__ == "__main__":
    unittest.main()
