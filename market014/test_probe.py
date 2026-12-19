"""Offline synthetic tests for probe.py (no network, no credentials)."""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe  # noqa: E402


def bar(t):
    return {"t": t, "o": 1, "h": 1, "l": 1, "c": 1, "v": 1, "n": 1, "vw": 1}


def minutes(start_h, start_m, n):
    out = []
    for i in range(n):
        m = start_m + i
        out.append("2026-12-15T%02d:%02d:00Z" % (start_h + m // 60, m % 60))
    return out


class FakeAPI:
    def __init__(self, quote_codes=("P", "Q", "Z", "K"), status=200, quote_pages=2):
        self.calls, self.codes, self.status, self.qpages = [], quote_codes, status, quote_pages

    def __call__(self, url, creds):
        self.calls.append(url)
        assert "feed=sip" in url and "iex" not in url
        q = dict(p.split("=", 1) for p in url.split("?", 1)[1].split("&"))
        if self.status != 200:
            return self.status, json.dumps({"message": "subscription does not permit querying recent SIP data"}).encode(), {}, 0.01
        tok = q.get("page_token")
        if "/bars?" in url:
            ts = minutes(14, 30, 390)
            pages = {None: ("SPY", ts[:300], "b1"), "b1": ("SPY", ts[300:], "b2"), "b2": ("QQQ", ts[:300], "b3"),
                     "b3": ("QQQ", ts[300:], None)}
            sym, chunk, nxt = pages[tok]
            return 200, json.dumps({"bars": {sym: [bar(t) for t in chunk]}, "next_page_token": nxt}).encode(), {}, 0.01
        idx = int(tok[1:]) if tok else 0
        sym = "SPY" if idx < self.qpages else "QQQ"
        qs = [{"t": "2026-12-15T17:00:%02d.%09dZ" % (i % 60, i), "ax": self.codes[i % len(self.codes)],
               "bx": self.codes[(i + 1) % len(self.codes)], "z": "B" if sym == "SPY" else "C", "c": ["R"]}
              for i in range(idx * 10, idx * 10 + 10)]
        qs.sort(key=lambda d: d["t"])
        nxt = "q%d" % (idx + 1) if idx + 1 < 2 * self.qpages else None
        return 200, json.dumps({"quotes": {sym: qs}, "next_page_token": nxt}).encode(), {}, 0.01


def run_with(fake, bars_cap=4, quotes_cap=40):
    with tempfile.TemporaryDirectory() as d:
        raw = os.path.join(d, "raw"); os.makedirs(raw)
        bp, btr = probe.fetch_paged("bars", {"symbols": "SPY,QQQ", "timeframe": "1Min", "start": probe.BARS["start"],
                                             "end": probe.BARS["end"], "limit": 500, "feed": "sip", "adjustment": "raw"},
                                    bars_cap, ("k", "s"), raw, get=fake, sleep=lambda s: None)
        qp, qtr = probe.fetch_paged("quotes", {"symbols": "SPY,QQQ", "start": probe.QUOTES["start"], "end": probe.QUOTES["end"],
                                               "limit": 10000, "feed": "sip"}, quotes_cap, ("k", "s"), raw, get=fake,
                                    sleep=lambda s: None)
        res = {"bars": probe.summarize("bars", bp, btr), "quotes": probe.summarize("quotes", qp, qtr)}
        if all(r["status"] == 200 for r, _ in bp):
            res["bar_checks"] = probe.check_bars(bp)
        if all(r["status"] == 200 for r, _ in qp):
            res["quote_checks"] = probe.check_quotes(qp)
        return res, probe.verdicts(res)


class T(unittest.TestCase):
    def test_happy_path(self):
        res, v = run_with(FakeAPI())
        self.assertTrue(all(x == "PASS" for x in v.values()), v)
        self.assertEqual(res["bar_checks"]["symbols"]["SPY"]["count"], 390)

    def test_iex_only_codes_fail_identity(self):
        _, v = run_with(FakeAPI(quote_codes=("V",)))
        self.assertEqual(v["FEED_IDENTITY_SIP"], "FAIL")

    def test_403_entitlement_fail(self):
        res, v = run_with(FakeAPI(status=403))
        self.assertEqual(v["ENTITLEMENT_BARS"], "FAIL")
        self.assertIn("subscription", res["bars"]["pages"][0]["message"])

    def test_page_cap_truncation(self):
        _, v = run_with(FakeAPI(), bars_cap=2, quotes_cap=1)
        self.assertEqual(v["PAGINATION"], "PARTIAL")
        self.assertEqual(v["QUOTES_COMPLETE_WITHIN_CAP"], "FAIL")

    def test_refuses_non_sip_and_foreign_params(self):
        with self.assertRaises(probe.Refused):
            probe.build_url("bars", {"feed": "iex"})
        with self.assertRaises(probe.Refused):
            probe.build_url("bars", {"feed": "sip", "evil": "1"})
        with self.assertRaises(probe.Refused):
            probe.build_url("orders", {"feed": "sip"})

    def test_timestamp_parse_nanoseconds(self):
        self.assertEqual(probe.parse_ts("2026-12-15T17:00:00.000000001Z") - probe.parse_ts("2026-12-15T17:00:00Z"), 1)
        with self.assertRaises(ValueError):
            probe.parse_ts("2026-12-15T17:00:00+01:00")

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

    def test_summary_has_no_price_fields(self):
        res, _ = run_with(FakeAPI())
        for sym in res["bar_checks"]["symbols"].values():
            sym.pop("fields")  # schema field NAMES only; values are never copied
        s = json.dumps(res)
        for k in ('"o"', '"c":', '"ap"', '"bp"', '"vw"'):
            self.assertNotIn(k, s)


if __name__ == "__main__":
    unittest.main(verbosity=1)
