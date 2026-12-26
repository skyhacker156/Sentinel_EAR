"""Offline synthetic tests for probe.py (no Alpaca requests, no real credentials).

R1-R4 are regression tests reproducing MARKET-014-A-V findings 1-4.
The R1 test uses a loopback-only HTTP server (127.0.0.1) to serve a 302.
"""
import http.server
import json
import os
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe  # noqa: E402

CREDS = ("dummy-id", "dummy-secret")


def bar(t):
    return {"t": t, "o": 1, "h": 1, "l": 1, "c": 1, "v": 1, "n": 1, "vw": 1}


def minutes(start_h, start_m, n):
    out = []
    for i in range(n):
        m = start_m + i
        out.append("2026-12-15T%02d:%02d:00Z" % (start_h + m // 60, m % 60))
    return out


class FakeAPI:
    """Bars: 4 pages (SPY 300+90, QQQ 300+90). Quotes: 2 pages per symbol."""

    def __init__(self, quote_codes=("P", "Q", "Z", "K"), bars_status=200, quotes_status=200, qpages=2,
                 body_override=None, spy_bars=None, message=b"subscription does not permit querying recent SIP data",
                 headers=None):
        self.calls, self.codes, self.qpages = [], quote_codes, qpages
        self.bars_status, self.quotes_status = bars_status, quotes_status
        self.body_override = body_override or {}
        self.spy_bars = spy_bars
        self.message, self.headers = message, headers or {}

    def __call__(self, url, creds):
        self.calls.append(url)
        assert "feed=sip" in url and "iex" not in url
        q = dict(p.split("=", 1) for p in url.split("?", 1)[1].split("&"))
        tok = q.get("page_token")
        kind = "bars" if "/bars?" in url else "quotes"
        st = self.bars_status if kind == "bars" else self.quotes_status
        if st != 200:
            return st, json.dumps({"message": self.message.decode()}).encode(), dict(self.headers), 0.01
        key = (kind, tok)
        if key in self.body_override:
            return 200, self.body_override[key], dict(self.headers), 0.01
        if kind == "bars":
            ts = minutes(14, 30, 390)
            spy = self.spy_bars if self.spy_bars is not None else ts
            pages = {None: ("SPY", spy[:300], "b1"), "b1": ("SPY", spy[300:], "b2"), "b2": ("QQQ", ts[:300], "b3"),
                     "b3": ("QQQ", ts[300:], None)}
            sym, chunk, nxt = pages[tok]
            return 200, json.dumps({"bars": {sym: [bar(t) for t in chunk]}, "next_page_token": nxt}).encode(), \
                dict(self.headers), 0.01
        idx = int(tok[1:]) if tok else 0
        sym = "SPY" if idx < self.qpages else "QQQ"
        qs = [{"t": "2026-12-15T17:00:%02d.%09dZ" % (i % 60, i), "ax": self.codes[i % len(self.codes)],
               "bx": self.codes[(i + 1) % len(self.codes)], "z": "B" if sym == "SPY" else "C", "c": ["R"]}
              for i in range(idx * 10, idx * 10 + 10)]
        qs.sort(key=lambda d: d["t"])
        nxt = "q%d" % (idx + 1) if idx + 1 < 2 * self.qpages else None
        return 200, json.dumps({"quotes": {sym: qs}, "next_page_token": nxt}).encode(), dict(self.headers), 0.01


def run(fake):
    with tempfile.TemporaryDirectory() as d:
        return probe.run_probe(CREDS, d, get=fake, sleep=lambda s: None)


class Baseline(unittest.TestCase):
    def test_happy_path(self):
        res = run(FakeAPI())
        self.assertTrue(all(x == "PASS" for x in res["verdicts"].values()), res["verdicts"])
        self.assertEqual(res["bar_checks"]["symbols"]["SPY"]["regular_minute_starts"], 390)

    def test_iex_only_codes_fail_identity(self):
        self.assertEqual(run(FakeAPI(quote_codes=("V",)))["verdicts"]["FEED_IDENTITY_SIP"], "FAIL")

    def test_page_cap_truncation(self):
        old = probe.BARS["max_pages"], probe.QUOTES["max_pages"]
        probe.BARS["max_pages"], probe.QUOTES["max_pages"] = 2, 1
        try:
            v = run(FakeAPI())["verdicts"]
        finally:
            probe.BARS["max_pages"], probe.QUOTES["max_pages"] = old
        self.assertEqual(v["PAGINATION"], "PARTIAL")
        self.assertEqual(v["QUOTES_COMPLETE_WITHIN_CAP"], "FAIL")
        self.assertEqual(v["COVERAGE_BARS"], "FAIL")

    def test_request_ceilings_preserved(self):
        self.assertEqual((probe.BARS["max_pages"], probe.QUOTES["max_pages"]), (4, 40))
        self.assertEqual((probe.BARS["limit"], probe.QUOTES["limit"], probe.SLEEP_S), (500, 10000, 0.4))
        f = FakeAPI(body_override={("bars", "b1"): json.dumps({"bars": {}, "next_page_token": "b1"}).encode(),
                                   ("quotes", "q1"): json.dumps({"quotes": {}, "next_page_token": "q1"}).encode()})
        # repeating tokens: bars stop at 4 calls (state TRUNCATED_AT_CAP) -> quotes still allowed (all OK)
        res = run(f)
        self.assertEqual(res["bars"]["requests"], 4)
        self.assertEqual(res["bars"]["state"], "TRUNCATED_AT_CAP")
        self.assertEqual(res["quotes"]["requests"], 40)

    def test_refuses_non_sip_and_foreign_params(self):
        for kind, params in (("bars", {"feed": "iex"}), ("bars", {"feed": "sip", "evil": "1"}),
                             ("orders", {"feed": "sip"}), ("bars", {"feed": "sip", "page_token": "a b"})):
            with self.assertRaises(probe.Refused):
                probe.build_url(kind, params)

    def test_no_credentials_refused(self):
        os.environ.pop("APCA_API_KEY_ID", None); os.environ.pop("APCA_API_SECRET_KEY", None)
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(probe.main(["probe.py", os.path.join(d, "out")]), 2)
            self.assertFalse(os.path.exists(os.path.join(d, "out")))

    def test_existing_output_refused(self):
        os.environ["APCA_API_KEY_ID"] = "x"; os.environ["APCA_API_SECRET_KEY"] = "y"
        try:
            with tempfile.TemporaryDirectory() as d:
                self.assertEqual(probe.main(["probe.py", d]), 2)
        finally:
            os.environ.pop("APCA_API_KEY_ID"); os.environ.pop("APCA_API_SECRET_KEY")


class _Redirector(http.server.BaseHTTPRequestHandler):
    hits = []

    def do_GET(self):
        _Redirector.hits.append(self.path)
        self.send_response(302)
        self.send_header("Location", "http://example.invalid/steal")
        self.end_headers()

    def log_message(self, *a):
        pass


class R1Redirect(unittest.TestCase):
    def test_redirect_rejected_without_follow(self):
        srv = http.server.HTTPServer(("127.0.0.1", 0), _Redirector)
        th = threading.Thread(target=srv.handle_request, daemon=True); th.start()
        _Redirector.hits.clear()
        followed = []
        orig = probe.NoRedirect.redirect_request

        def spy(self, *a):
            followed.append(a[-1])
            return orig(self, *a)
        probe.NoRedirect.redirect_request = spy
        try:
            st, body, hdrs, _ = probe.http_get("http://127.0.0.1:%d/v2/stocks/bars" % srv.server_port, CREDS)
        finally:
            probe.NoRedirect.redirect_request = orig
            srv.server_close()
        self.assertEqual(st, "REDIRECT_REJECTED")
        self.assertEqual(body, b"")
        self.assertEqual(len(_Redirector.hits), 1)           # no second request anywhere
        self.assertEqual(followed, ["http://example.invalid/steal"])  # handler saw it and refused

    def test_opener_has_no_following_handler(self):
        self.assertFalse(any(type(h) is probe.urllib.request.HTTPRedirectHandler for h in probe.OPENER.handlers))

    def test_redirect_category_fails_and_stops(self):
        def get(url, creds):
            return "REDIRECT_REJECTED", b"", {}, 0.0
        with tempfile.TemporaryDirectory() as d:
            res = probe.run_probe(CREDS, d, get=get, sleep=lambda s: None)
        self.assertEqual(res["bars"]["categories"], ["REDIRECT_REJECTED"])
        self.assertEqual(res["quotes"]["state"], "NOT_REQUESTED")
        self.assertEqual(res["verdicts"]["ENTITLEMENT_BARS"], "FAIL")


class R2Pagination(unittest.TestCase):
    def test_truncated_json_on_last_quote_page_fails(self):
        res = run(FakeAPI(body_override={("quotes", "q3"): b"{"}))
        v = res["verdicts"]
        self.assertEqual(res["quotes"]["state"], "FAILED")
        for k in ("ENTITLEMENT_QUOTES", "FEED_IDENTITY_SIP", "QUOTES_COMPLETE_WITHIN_CAP", "TIMESTAMP_INTEGRITY"):
            self.assertEqual(v[k], "FAIL", k)

    def test_missing_token_key_or_bad_structure_fails(self):
        for body in (json.dumps({"bars": {"SPY": []}}).encode(),
                     json.dumps({"bars": {"XYZ": []}, "next_page_token": None}).encode(),
                     json.dumps({"bars": [1], "next_page_token": None}).encode(),
                     json.dumps([]).encode()):
            res = run(FakeAPI(body_override={("bars", "b1"): body}))
            self.assertEqual(res["bars"]["state"], "FAILED")
            self.assertEqual(res["verdicts"]["PAGINATION"], "FAIL")
            self.assertEqual(res["verdicts"]["COVERAGE_BARS"], "FAIL")
            self.assertEqual(res["quotes"]["state"], "NOT_REQUESTED")

    def test_bars_403_stops_before_quotes(self):
        f = FakeAPI(bars_status=403)
        res = run(f)
        self.assertFalse(any("/quotes?" in u for u in f.calls))
        v = res["verdicts"]
        self.assertEqual(v["ENTITLEMENT_BARS"], "FAIL")
        self.assertEqual(v["QUOTES_COMPLETE_WITHIN_CAP"], "NOT_RUN")
        self.assertEqual(v["ENTITLEMENT_QUOTES"], "NOT_RUN")
        self.assertNotIn("PASS", [v[k] for k in ("PAGINATION", "TIMESTAMP_INTEGRITY", "COVERAGE_BARS")])

    def test_quotes_403_fails_completeness(self):
        v = run(FakeAPI(quotes_status=403))["verdicts"]
        self.assertEqual(v["ENTITLEMENT_QUOTES"], "FAIL")
        self.assertEqual(v["QUOTES_COMPLETE_WITHIN_CAP"], "FAIL")


class R3Time(unittest.TestCase):
    def test_garbage_suffix_timestamp_fails(self):
        for bad in ("2026-12-15T17:00:00.000000000XZ", "2026-12-15T17:00:00.0000000001Z",
                    "2026-12-15T17:00:00+01:00", "2026-12-15T17:00:00.Z", "2026-12-15 17:00:00Z"):
            with self.assertRaises(ValueError):
                probe.parse_ts(bad)
        ts = minutes(14, 30, 390)
        ts[5] = ts[5].replace(":00Z", ":00.000000000XZ")
        v = run(FakeAPI(spy_bars=ts))["verdicts"]
        self.assertEqual(v["TIMESTAMP_INTEGRITY"], "FAIL")
        self.assertEqual(v["COVERAGE_BARS"], "FAIL")
        q = {("quotes", None): json.dumps({"quotes": {"SPY": [{"t": "2026-12-15T17:00:00.000000000XZ", "ax": "P", "bx": "Q",
                                                                "z": "B"}]}, "next_page_token": "q1"}).encode()}
        self.assertEqual(run(FakeAPI(body_override=q))["verdicts"]["TIMESTAMP_INTEGRITY"], "FAIL")

    def test_closing_boundary_not_counted(self):
        ts = minutes(14, 30, 390)  # 14:30..20:59
        spy = ts[:280] + ts[290:300]           # drop ten bars from page b1
        spy += ts[300:389] + ["2026-12-15T21:00:00Z"]  # move final 20:59 to 21:00Z
        res = run(FakeAPI(spy_bars=spy))
        s = res["bar_checks"]["symbols"]["SPY"]
        self.assertEqual(s["regular_minute_starts"], 379)
        self.assertEqual(res["verdicts"]["COVERAGE_BARS"], "FAIL")

    def test_nanoseconds_exact(self):
        self.assertEqual(probe.parse_ts("2026-12-15T17:00:00.000000001Z") - probe.parse_ts("2026-12-15T17:00:00Z"), 1)


class R4Sanitized(unittest.TestCase):
    def _dump(self, res):
        return json.dumps(res)

    def test_error_text_never_copied(self):
        f = FakeAPI(bars_status=403, message=b"CANARY dummy-secret 123.45")
        s = self._dump(run(f))
        for bad in ("CANARY", "dummy-secret", "123.45"):
            self.assertNotIn(bad, s)
        self.assertIn("FORBIDDEN", s)

    def test_headers_validated(self):
        f = FakeAPI(headers={"Content-Type": "text/html; CANARY", "X-RateLimit-Remaining": "199 CANARY",
                             "X-RateLimit-Limit": "200"})
        res = run(f)
        h = res["bars"]["pages"][0]["headers"]
        self.assertEqual(h, {"Content-Type": "OTHER", "X-RateLimit-Limit": 200})
        self.assertNotIn("CANARY", self._dump(res))

    def test_codes_tapes_fields_validated(self):
        q = {("quotes", None): json.dumps({"quotes": {"SPY": [
            {"t": "2026-12-15T17:00:00Z", "ax": "CANARY", "bx": "412.33", "z": "dummy-secret", "c": ["R"]}]},
            "next_page_token": "q1"}).encode()}
        b = {("bars", None): json.dumps({"bars": {"SPY": [dict(bar("2026-12-15T14:30:00Z"), CANARY=1)]},
                                         "next_page_token": "b1"}).encode()}
        q.update(b)
        res = run(FakeAPI(body_override=q))
        s = self._dump(res)
        for bad in ("CANARY", "412.33", "dummy-secret"):
            self.assertNotIn(bad, s)
        self.assertEqual(res["quote_checks"]["symbols"]["SPY"]["invalid_exchange_codes"], 2)
        self.assertEqual(res["quote_checks"]["symbols"]["SPY"]["invalid_tapes"], 1)
        self.assertEqual(res["bar_checks"]["symbols"]["SPY"]["bars_with_unexpected_fields"], 1)
        self.assertEqual(res["verdicts"]["FEED_IDENTITY_SIP"], "FAIL")

    def test_summary_has_no_price_values(self):
        s = self._dump(run(FakeAPI()))
        for k in ('"o"', '"ap"', '"bp"', '"vw"', '"as"', '"bs"'):
            self.assertNotIn(k, s)


class C2Residual(unittest.TestCase):
    def test_terminal_page_missing_requested_key_fails(self):
        body = json.dumps({"bars": {"SPY": []}, "next_page_token": None}).encode()
        res = run(FakeAPI(body_override={("quotes", "q3"): body}))
        self.assertEqual(res["quotes"]["state"], "FAILED")
        self.assertEqual(res["verdicts"]["QUOTES_COMPLETE_WITHIN_CAP"], "FAIL")
        self.assertEqual(res["verdicts"]["ENTITLEMENT_QUOTES"], "FAIL")
        null_ok = json.dumps({"quotes": None, "next_page_token": None}).encode()
        self.assertEqual(run(FakeAPI(body_override={("quotes", "q3"): null_ok}))["quotes"]["state"], "COMPLETE")

    def test_default_http_get_sanitizes_headers_once(self):
        import email.message

        class Resp:
            status = 200

            def __init__(self, body):
                self.body = body
                self.headers = email.message.Message()
                self.headers["Content-Type"] = "application/json; charset=utf-8"
                self.headers["X-RateLimit-Limit"] = "200"
                self.headers["X-RateLimit-Remaining"] = "199 CANARY"

            def read(self):
                return self.body

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        calls = []

        def fake_open(req, timeout=None):
            calls.append(req.full_url)
            kind = "bars" if "/bars?" in req.full_url else "quotes"
            return Resp(json.dumps({kind: {}, "next_page_token": None}).encode())

        orig = probe.OPENER.open
        probe.OPENER.open = fake_open
        try:
            with tempfile.TemporaryDirectory() as d:
                res = probe.run_probe(CREDS, d, sleep=lambda s: None)  # default http_get
        finally:
            probe.OPENER.open = orig
        self.assertEqual(len(calls), 2)
        h = res["bars"]["pages"][0]["headers"]
        self.assertEqual(h, {"Content-Type": "application/json", "X-RateLimit-Limit": 200})
        self.assertNotIn("CANARY", json.dumps(res))


if __name__ == "__main__":
    unittest.main(verbosity=1)
