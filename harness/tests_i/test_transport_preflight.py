"""Strike I-3 Front A: read-only transport and pre-flight, OFFLINE fixtures only (no socket is ever opened)."""
import ast, glob, io, json, os, socket, tempfile, unittest
from contextlib import redirect_stdout
from helpers import NS
import preflight_fixture as PF
from sl_pt_001i import transport as TR, preflight as PRE
from sl_pt_001i.transport import ReadOnlyTransport, readonly_guard, fixture_factory, classify
from sl_pt_001i.broker import EndpointRefused

PKG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sl_pt_001i")
CRED = {"APCA-API-KEY-ID": "K-SECRET-ID-123", "APCA-API-SECRET-KEY": "S-SECRET-456"}


class NoSocket:
    """Fails the test if anything tries to open a real socket."""
    def __enter__(self):
        self._orig = socket.socket.connect
        def boom(*a, **k): raise AssertionError("network access attempted in an offline test")
        socket.socket.connect = boom
        return self
    def __exit__(self, *a):
        socket.socket.connect = self._orig


def fx_transport(fixtures):
    seen = []
    return ReadOnlyTransport(CRED, connection_factory=fixture_factory(fixtures, seen)), seen


class Guard(unittest.TestCase):
    def test_get_only(self):
        for m in ("POST", "DELETE", "PUT", "PATCH", "get"):
            with self.assertRaises(EndpointRefused): readonly_guard(m, "https://paper-api.alpaca.markets/v2/orders")

    def test_hosts_and_paths(self):
        ok = ["https://paper-api.alpaca.markets/v2/account", "https://paper-api.alpaca.markets/v2/assets/BTC%2FUSD",
              "https://paper-api.alpaca.markets/v2/orders:by_client_order_id?client_order_id=x",
              "https://data.alpaca.markets/v1beta3/crypto/us/bars?symbols=BTC%2FUSD"]
        for u in ok:
            readonly_guard("GET", u)
        bad = ["http://paper-api.alpaca.markets/v2/account", "https://api.alpaca.markets/v2/account",
               "https://paper-api.alpaca.markets:8443/v2/account", "https://u:p@paper-api.alpaca.markets/v2/account",
               "https://evil.example/v2/account", "https://paper-api.alpaca.markets.evil.example/v2/account",
               "https://data.alpaca.markets/v2/stocks/bars", "https://paper-api.alpaca.markets/v2/watchlists",
               "https://paper-api.alpaca.markets/v2/accountX"]
        for u in bad:
            with self.assertRaises(EndpointRefused, msg=u): readonly_guard("GET", u)

    def test_guard_precedes_connection(self):
        made = []
        t = ReadOnlyTransport(CRED, connection_factory=lambda h, to: made.append(h))
        with self.assertRaises(EndpointRefused): t.get("https://api.alpaca.markets/v2/account")
        self.assertEqual(made, [])


class Credentials(unittest.TestCase):
    def test_credentials_only_to_paper_host(self):
        t, seen = fx_transport({})
        with NoSocket():
            t.get("https://paper-api.alpaca.markets/v2/account")
            t.get("https://data.alpaca.markets/v1beta3/crypto/us/latest/quotes?symbols=BTC%2FUSD")
        self.assertIn("APCA-API-SECRET-KEY", seen[0]["headers"])
        self.assertFalse(any(k.lower().startswith("apca") for k in seen[1]["headers"]))
        self.assertNotIn("S-SECRET-456", json.dumps(t.log))                      # log is redacted

    def test_caller_secret_headers_refused(self):
        t, seen = fx_transport({})
        with self.assertRaises(EndpointRefused):
            t.get("https://data.alpaca.markets/v1beta3/crypto/us/bars?x=1", headers={"APCA-API-KEY-ID": "x"})
        self.assertEqual(seen, [])
        with self.assertRaises(ValueError): ReadOnlyTransport({"Authorization": "Bearer x"})

    def test_no_body_ever_sent(self):
        t, seen = fx_transport({})
        t.get("https://paper-api.alpaca.markets/v2/positions")
        self.assertEqual((seen[0]["method"], seen[0]["body"]), ("GET", None))


class Classification(unittest.TestCase):
    H = "paper-api.alpaca.markets"

    def one(self, spec, path="/v2/account", extra=None):
        fx = {self.H + path: spec}; fx.update(extra or {})
        t, seen = fx_transport(fx)
        with NoSocket():
            r = t.get("https://" + self.H + path)
        return r, seen

    def test_http_classes(self):
        for st, cls in ((401, "AUTH_FAILED"), (403, "AUTH_FAILED"), (404, "NOT_FOUND"), (429, "RATE_LIMITED"),
                        (500, "SERVER_ERROR"), (503, "SERVER_ERROR"), (400, "CLIENT_ERROR"), (200, "OK")):
            self.assertEqual(self.one({"status": st, "json": {"message": "m"}})[0].cls, cls, st)

    def test_redirect_not_followed(self):
        r, seen = self.one({"status": 302, "raw": "", "headers": {"Location": "https://evil.example/steal"}})
        self.assertEqual((r.cls, len(seen)), ("REDIRECT_REFUSED", 1))

    def test_malformed_and_incomplete(self):
        self.assertEqual(self.one({"status": 200, "raw": "<html>bad gateway</html>"})[0].cls, "MALFORMED")
        r, _ = self.one({"status": 200, "raw": json.dumps({"cash": "500", "equity": "500"}), "truncate": 10})
        self.assertEqual((r.cls, r.body), ("INCOMPLETE_RESPONSE", None))

    def test_unreachable_vs_uncertain(self):
        r, seen = self.one({"status": 200, "json": {}}, extra={self.H: {"connect_error": "refused"}})
        self.assertEqual((r.cls, seen), ("UNREACHABLE", []))                      # nothing was sent
        self.assertEqual(self.one({"send_error": "timeout"})[0].cls, "TRANSPORT_UNCERTAIN")

    def test_oversize_is_incomplete(self):
        fx = {self.H + "/v2/account": {"status": 200, "json": {"pad": "x" * 100}}}
        t = ReadOnlyTransport(CRED, connection_factory=fixture_factory(fx, []), max_bytes=50)
        self.assertEqual(t.get("https://" + self.H + "/v2/account").cls, "INCOMPLETE_RESPONSE")


class Structural(unittest.TestCase):
    def tree(self, name):
        with open(os.path.join(PKG, name), encoding="utf-8") as f:
            return ast.parse(f.read())

    def test_no_order_capable_names_or_mutating_methods(self):
        forbidden = {"AlpacaPaperClient", "StubBroker", "Engine", "submit_order", "refuse_transport", "run_mode_a",
                     "HTTPConnection"}
        for name in ("preflight.py", "transport.py"):
            tr = self.tree(name)
            names = {n.id for n in ast.walk(tr) if isinstance(n, ast.Name)} | \
                    {n.attr for n in ast.walk(tr) if isinstance(n, ast.Attribute)} | \
                    {a.name for n in ast.walk(tr) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
            self.assertFalse(names & forbidden, (name, names & forbidden))
            lits = {n.value for n in ast.walk(tr) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
            self.assertFalse(lits & {"POST", "DELETE", "PUT", "PATCH"}, name)

    def test_only_get_literal_reaches_http_client(self):
        calls = [n for n in ast.walk(self.tree("transport.py")) if isinstance(n, ast.Call)
                 and isinstance(n.func, ast.Attribute) and n.func.attr == "request" and isinstance(n.func.value, ast.Name)
                 and n.func.value.id == "conn"]
        self.assertEqual(len(calls), 1)
        a0 = calls[0].args[0]
        self.assertTrue(isinstance(a0, ast.Constant) and a0.value == "GET")
        self.assertFalse(any(k.arg == "body" for k in calls[0].keywords))


class ReadOnlyEntryPointRuntime(unittest.TestCase):
    """Strike I-4 §3: no read-only command can reach an order-capable client, at run time as well as in the AST."""
    def test_no_order_capable_object_used_by_any_command(self):
        from unittest import mock
        from sl_pt_001i import broker as BR, longitudinal as LG
        FIX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "preflight_offline.json")
        d = tempfile.mkdtemp()
        boom = mock.Mock(side_effect=AssertionError("order-capable client touched by a read-only command"))
        with mock.patch.object(BR.AlpacaPaperClient, "__init__", boom), mock.patch.object(BR.StubBroker, "__init__", boom), \
                NoSocket(), redirect_stdout(io.StringIO()):
            PRE.main(["check", "--offline-fixture", FIX, "--out", d])
            PRE.main(["scan", "--offline-fixture", FIX, "--out", d])
            scan = glob.glob(os.path.join(d, "scan_*", "scan_report.json"))[0]
            PRE.main(["outcomes", "--scan-report", scan, "--offline-fixture", FIX, "--out", d])
            LG.main(["package", "--scan-report", scan, "--out", d])
        boom.assert_not_called()

    def test_longitudinal_module_has_no_network_path(self):
        with open(os.path.join(PKG, "longitudinal.py"), encoding="utf-8") as f:
            tr = ast.parse(f.read())
        mods = {a.name for n in ast.walk(tr) if isinstance(n, ast.Import) for a in n.names} | \
               {n.module for n in ast.walk(tr) if isinstance(n, ast.ImportFrom) and n.module}
        self.assertFalse(mods & {"transport", "broker", "http.client", "socket", "urllib.request", "ssl"}, mods)


class PreflightOffline(unittest.TestCase):
    def run_check(self, mutate=None, scenario="ok"):
        fx = PF.build(scenario=scenario)
        if mutate:
            mutate(fx["fixtures"])
        t, seen = fx_transport(fx["fixtures"])
        with NoSocket():
            rep = PRE.run_check(t, int(fx["now_ns"]), fx["probe_coid"])
        self.assertTrue(all(s["method"] == "GET" and s["body"] is None for s in seen))
        return rep, seen

    def test_pass(self):
        rep, seen = self.run_check()
        self.assertEqual(rep["verdict"], "PREFLIGHT_PASS", rep["failed"])
        self.assertEqual(rep["proposed_policy"]["fields"]["max_buy_reservation"], "25")
        self.assertTrue(rep["proposed_policy"]["status"].startswith("PROPOSED"))
        blob = json.dumps(rep)
        self.assertNotIn("S-SECRET-456", blob); self.assertNotIn("K-SECRET-ID-123", blob)
        self.assertNotIn("PAFAKE000", blob)                                         # account number hashed

    def test_failures_detected(self):
        P = PF.P
        cases = {
            "account": lambda f: f[P + "/v2/account"]["json"].update(trading_blocked=True),
            "no open orders": lambda f: f.__setitem__(P + "/v2/orders?status=open&limit=500",
                                                       {"status": 200, "json": [{"client_order_id": "x", "status": "new"}]}),
            "never-used COID returns NOT_FOUND": lambda f: f.__setitem__(
                [k for k in f if "by_client_order_id" in k][0], {"status": 200, "json": {"id": "O1"}}),
            "account multiplier 1 and shorting off": lambda f: f[P + "/v2/account"]["json"].update(multiplier="2"),
            "asset BTC/USD metadata": lambda f: f[P + "/v2/assets/BTC%2FUSD"]["json"].update(min_trade_increment="0"),
            "positions identity": lambda f: f.__setitem__(P + "/v2/positions", {"status": 200, "json": [
                {"symbol": "BTCUSD", "asset_class": "crypto", "qty": "1"}, {"symbol": "BTC/USD", "asset_class": "crypto", "qty": "1"}]}),
        }
        for check, mut in cases.items():
            rep, _ = self.run_check(mut)
            self.assertEqual(rep["verdict"], "PREFLIGHT_FAIL", check); self.assertIn(check, rep["failed"])

    def test_auth_failure_everywhere_fails_closed(self):
        def deny(f):
            for k in list(f):
                if k.startswith(PF.P):
                    f[k] = {"status": 401, "json": {"message": "unauthorized"}}
        rep, _ = self.run_check(deny)
        self.assertEqual(rep["verdict"], "PREFLIGHT_FAIL")
        self.assertIsNone(rep["proposed_policy"])
        self.assertIn("never-used COID returns NOT_FOUND", rep["failed"])           # a 401 is not a 404


class ScanOffline(unittest.TestCase):
    def scan(self, scenario="ok"):
        fx = PF.build(scenario=scenario)
        t, seen = fx_transport(fx["fixtures"])
        with NoSocket():
            rep, sc = PRE.run_scan(t, int(fx["now_ns"]))
        return rep, sc

    def test_complete_population_and_record(self):
        rep, sc = self.scan()
        self.assertEqual(rep["assets_listed"], len(sc["population"]))              # every listed asset retained
        self.assertEqual(rep["population_record"]["data_class"], "PROSPECTIVE_REALTIME")
        self.assertEqual(len(rep["population_record"]["members"]), rep["assets_listed"])
        self.assertTrue(all(a["pagination"] == "COMPLETE" for a in rep["acquisition"]))

    def test_missing_token_withholds_batch(self):
        rep, sc = self.scan("token_missing")
        self.assertEqual(rep["acquisition"][0]["pagination"], "INCOMPLETE_TOKEN_MISSING")
        self.assertEqual(sc["result"], "INSUFFICIENT_COVERAGE")
        self.assertEqual(sc["coverage"]["valid"], 0)


class CLI(unittest.TestCase):
    FIX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "preflight_offline.json")

    def test_fixture_file_is_current(self):
        with open(self.FIX, encoding="utf-8") as f:
            self.assertEqual(json.load(f), json.loads(json.dumps(PF.build())))

    def test_offline_cli_writes_hashed_artifacts(self):
        d = tempfile.mkdtemp()
        with NoSocket(), redirect_stdout(io.StringIO()) as out:
            PRE.main(["check", "--offline-fixture", self.FIX, "--out", d])
            PRE.main(["scan", "--offline-fixture", self.FIX, "--out", d])
        self.assertIn("PREFLIGHT_PASS", out.getvalue())
        for sums in glob.glob(os.path.join(d, "*", "SHA256SUMS.txt")):
            import hashlib
            with open(sums) as fh:
                lines = fh.read().split("\n")
            for line in lines:
                if line:
                    h, name = line.split("  ")
                    with open(os.path.join(os.path.dirname(sums), name), "rb") as f:
                        self.assertEqual(hashlib.sha256(f.read()).hexdigest(), h)
        self.assertEqual(len(glob.glob(os.path.join(d, "*", "SHA256SUMS.txt"))), 2)

    def test_out_inside_repo_refused(self):
        with self.assertRaises(SystemExit):
            PRE.main(["check", "--offline-fixture", self.FIX, "--out", os.path.join(PRE.REPO_ROOT, "runs")])

    def test_live_without_keys_refused_before_io(self):
        env = {k: os.environ.pop(k) for k in (PRE.ENV_KEY, PRE.ENV_SECRET) if k in os.environ}
        try:
            with NoSocket(), self.assertRaises(SystemExit) as e:
                PRE.main(["check", "--live-read-only", "--out", tempfile.mkdtemp()])
            self.assertIn("APCA_API_KEY_ID", str(e.exception.code))
        finally:
            os.environ.update(env)

    def test_live_outcomes_loads_no_credentials(self):
        env = {k: os.environ.pop(k) for k in (PRE.ENV_KEY, PRE.ENV_SECRET) if k in os.environ}
        try:
            args = type("A", (), {"offline_fixture": None, "command": "outcomes"})()
            t, _, source, _ = PRE.build_transport(args)
            self.assertEqual((t._cred, source), ({}, "LIVE_READ_ONLY_DATA_KEYLESS"))
            with self.assertRaises(EndpointRefused): t.get("https://api.alpaca.markets/v2/account")
        finally:
            os.environ.update(env)

    def test_mode_required(self):
        with redirect_stdout(io.StringIO()), self.assertRaises(SystemExit):
            import contextlib
            with contextlib.redirect_stderr(io.StringIO()):
                PRE.main(["check", "--out", tempfile.mkdtemp()])


if __name__ == "__main__":
    unittest.main()


class ResumeFromRecordedPreflight(unittest.TestCase):
    """Pass criterion: resume_authority() succeeds from the values the pre-flight recorded (offline replay)."""
    def test_resume_from_report(self):
        from fractions import Fraction as F
        from sl_pt_001i.lifecycle import Engine, Policy, freeze_policy_from_account
        from sl_pt_001i.ledger import Ledger
        from sl_pt_001i.journal import Journal
        fx = PF.build(); t, _ = fx_transport(fx["fixtures"])
        rep = PRE.run_check(t, int(fx["now_ns"]), fx["probe_coid"])
        d = rep["data"]

        class Recorded:                                     # read-only replay of recorded responses
            def get_account(self): return {"cash": d["account"]["cash"]}
            def get_positions(self):
                q = d["positions"]["btc_qty"]
                return [{"symbol": "BTCUSD", "asset_class": "crypto", "qty": q}] if F(q) else []
            def list_open_orders(self): return list(d["open_orders"])
            def list_all_orders(self, after_iso=None, limit=500): return []
        pol = freeze_policy_from_account(d["account"]["cash"], d["account"]["equity"], d["asset"])
        self.assertEqual(pol.digest(), rep["proposed_policy"]["digest"])
        eng = Engine(Ledger(F(0)), Journal(os.path.join(tempfile.mkdtemp(), "j.jsonl")), Recorded(), pol,
                     lambda: int(fx["now_ns"]), lambda: 0)
        eng.resume_authority()
        self.assertEqual((eng.authority, eng.ledger.cash), ("ACTIVE", F("500")))
        self.assertEqual(len(rep["responses"]), len(rep["requests"]))
        self.assertTrue(all(len(x["sha256"]) == 64 for x in rep["responses"] if x["class"] not in ("UNREACHABLE",)
                            and not x["url"].endswith("/v2/account")))     # EAR-0021 F05: account body hash omitted


class FirstScanCutoffDefect(unittest.TestCase):
    """2026-11-29 first live scan: the cutoff was the acquisition START, so quotes that arrived during acquisition
    (BTC/USD +0.98 s, ETH +0.01 s, SOL +1.9 s, LINK +2.66 s, SUSHI +0.22 s, TRUMP +2.63 s) were rejected as future."""
    def build(self, quote_offset_s):
        fx = PF.build(); now = int(fx["now_ns"])
        for k, v in fx["fixtures"].items():
            if "/latest/quotes" in k:
                for q in v["json"]["quotes"].values():
                    q["t"] = PF.iso(now + quote_offset_s * NS) if quote_offset_s >= 0 else q["t"]
        return fx, now

    def test_quotes_arriving_during_acquisition_are_not_future(self):
        fx, now = self.build(1)                                         # quote stamped 1 s after the start
        t, _ = fx_transport(fx["fixtures"])
        rep, sc = PRE.run_scan(t, now, clock=lambda: now + 3 * NS)      # acquisition ended 3 s after start
        self.assertEqual(sc["coverage"]["rejected_future_observations"], 0)
        self.assertNotIn("BTC/USD reference unavailable", sc.get("reason", ""))
        self.assertEqual(rep["timing"]["acquisition_span_s"], 3.0)
        self.assertEqual(rep["population_record"]["information_cutoff_ns"], str(now + 3 * NS))

    def test_defect_reproduced_with_start_cutoff(self):
        fx, now = self.build(1)
        t, _ = fx_transport(fx["fixtures"])
        rep, sc = PRE.run_scan(t, now)                                  # old behaviour: cutoff = start
        self.assertGreater(sc["coverage"]["rejected_future_observations"], 0)
        self.assertEqual(sc["result"], "INSUFFICIENT_COVERAGE")

    def test_true_future_still_rejected(self):
        fx, now = self.build(10)                                        # stamped after acquisition ended
        t, _ = fx_transport(fx["fixtures"])
        rep, sc = PRE.run_scan(t, now, clock=lambda: now + 3 * NS)
        self.assertGreater(sc["coverage"]["rejected_future_observations"], 0)

    def test_clock_skew_evidence(self):
        ok = [{"headers": {"date": "Sun, 29 Nov 2026 03:16:14 GMT"}, "received_ns": str(1795922174_900_000_000)}]
        self.assertEqual(PRE.clock_skew(ok)["status"], "OK")
        bad = [{"headers": {"date": "Sun, 29 Nov 2026 03:16:14 GMT"}, "received_ns": str(1795922164_000_000_000)}]
        self.assertEqual(PRE.clock_skew(bad)["status"], "CLOCK_SKEW_SUSPECTED")
        self.assertEqual(PRE.clock_skew([])["status"], "UNKNOWN")

    def test_first_live_scan_responses_show_no_skew(self):
        # the four Date headers and receive order recorded in the real first scan are consistent with a correct clock:
        # cutoff 03:16:13.749 local; first response Date 03:16:14; quotes response Date 03:16:16
        cut = 1795922173.749
        from email.utils import parsedate_to_datetime
        self.assertLess(abs(parsedate_to_datetime("Sun, 29 Nov 2026 03:16:14 GMT").timestamp() - cut), 1.5)
