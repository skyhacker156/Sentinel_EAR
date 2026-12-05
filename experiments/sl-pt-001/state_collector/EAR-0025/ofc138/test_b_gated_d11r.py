#!/usr/bin/env python3
"""OFC-138 FD-B-1 gated GET-only D11R: offline acceptance tests (Claude-authored; author execution only).

Network edges only are replaced: the preflight ReadOnlyTransport uses the committed offline fixture connection;
the sealed asset GET reaches a loopback TLS fixture (test patches: f3_transport resolver -> loopback, default TLS
context -> test CA); the clock passed to the unchanged run_check is the fixture's. A process-wide guard refuses and
records any non-loopback connect or DNS lookup. No credentials, broker contact or orders.
    PYTHONPATH=<harness>:<harness>/tests_i:<ofc110_f3 reference dir> python -B test_b_gated_d11r.py
"""
import copy
import hashlib
import json
import os
import socket
import ssl
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import fixtures as X
from helpers import bound_domain
from test_ofc103_p21 import raw as p21_raw
from sl_pt_001i.p21 import freeze
from sl_pt_001i import binding as BD
from sl_pt_001i import d11r_f3 as B
from sl_pt_001i import f3_provenance_live as PV
from sl_pt_001i import f3_transport as T
from sl_pt_001i import preflight as P
from sl_pt_001i.transport import ReadOnlyTransport, fixture_factory, readonly_guard
from sl_pt_001i.broker import EndpointRefused

NS = 10 ** 9
HARNESS = Path(P.__file__).resolve().parent.parent
FX0 = json.loads((HARNESS / "tests_i" / "fixtures" / "preflight_offline.json").read_text())
NOW = int(FX0["now_ns"])
K_ACCT, K_ASSET = "paper-api.alpaca.markets/v2/account", "paper-api.alpaca.markets/v2/assets/BTC%2FUSD"
LEGACY_ASSET = FX0["fixtures"][K_ASSET]["json"]                   # min_order_size 0.0001: ABOVE the P2.1 CAP
P21_ASSET = json.loads(p21_raw())                                  # the accepted P2.1 test asset (within CAP)


def fixtures_with(asset):
    fx = copy.deepcopy(FX0)
    fx["fixtures"][K_ASSET]["json"] = asset
    fx["fixtures"][K_ACCT]["json"].update(cash="3000", equity="3000", buying_power="3000",
                                          non_marginable_buying_power="3000")
    return fx


FX = fixtures_with(P21_ASSET)
ACCT_BODY = FX["fixtures"][K_ACCT]["json"]
ACCT = ACCT_BODY["id"]
ASSET = json.dumps(P21_ASSET).encode()
COMMIT = "c" * 40
SECRET = "B138-SECRET-NEVER-PERSISTED"
CREDS = {"APCA-API-KEY-ID": "B138-KEY-ID", "APCA-API-SECRET-KEY": SECRET}

LOOP = {"127.0.0.1", "::1", "localhost"}
BLOCKED, _orig = [], {}


def _guard_connect(name):
    def connect(self, addr):
        host = addr[0] if isinstance(addr, tuple) else addr
        if host not in LOOP:
            BLOCKED.append((name, host))
            raise OSError("network guard: non-loopback connect refused")
        return _orig[name](self, addr)
    return connect


def _guard_gai(host, *a, **k):
    if host is not None and host not in LOOP:
        BLOCKED.append(("getaddrinfo", host))
        raise socket.gaierror("network guard: non-loopback lookup refused")
    return _orig["getaddrinfo"](host, *a, **k)


def setUpModule():
    _orig.update(connect=socket.socket.connect, connect_ex=socket.socket.connect_ex, getaddrinfo=socket.getaddrinfo)
    socket.socket.connect, socket.socket.connect_ex = _guard_connect("connect"), _guard_connect("connect_ex")
    socket.getaddrinfo = _guard_gai


def tearDownModule():
    socket.socket.connect, socket.socket.connect_ex = _orig["connect"], _orig["connect_ex"]
    socket.getaddrinfo = _orig["getaddrinfo"]


PKI = X.make_pki()
CA = os.path.join(PKI, "ca.pem")
_real_ctx = ssl.create_default_context


class Gate(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.home, self.prior = bound_domain(ACCT, str(self.tmp / "private"))
        self.out = self.tmp / "out"
        self.out.mkdir()
        self.asset = ASSET
        self.fx = FX
        self.transport_built = []

        def serve(c, wrap):
            t = wrap()
            X.drain_request(t)
            t.sendall(X.response(body=self.asset))
            time.sleep(0.05)
        self.server = X.Server(PKI, serve)
        self.addCleanup(self.server.close)

        def build_transport(args):
            self.transport_built.append(1)
            t = ReadOnlyTransport(CREDS, connection_factory=fixture_factory(self.fx["fixtures"], []))
            return t, NOW, "LIVE_READ_ONLY_PAPER", self.fx.get("probe_coid")
        for p in (mock.patch.object(T, "system_resolver", lambda h, port: [("127.0.0.1", self.server.port)]),
                  mock.patch.object(T.ssl, "create_default_context", lambda *a, **k: _real_ctx(cafile=CA)),
                  mock.patch.object(P, "build_transport", build_transport),
                  mock.patch.object(B, "_now", lambda: NOW),
                  mock.patch.object(B, "code_commit", lambda harness: COMMIT),
                  mock.patch.object(BD, "default_home", lambda: self.home)):
            p.start()
            self.addCleanup(p.stop)

    def release(self, **over):
        rec = dict(dict(gate="FD-B-2", scope="D11R_READ_ONLY_ONE_RUN", candidate_commit=COMMIT,
                        issued_utc="2026-12-05T17:00:00Z"), **over)
        path = self.tmp / f"release-{len(list(self.tmp.glob('release-*')))}.json"
        path.write_bytes(json.dumps(rec, sort_keys=True).encode())
        return str(path), hashlib.sha256(path.read_bytes()).hexdigest()

    def main(self, path=None, sha=None, extra=()):
        argv = ["check", "--live-read-only", "--p21", "--out", str(self.out), "--prior-report", self.prior]
        if path:
            argv += ["--release-record", path]
        if sha:
            argv += ["--release-sha256", sha]
        return P.main(argv + list(extra))

    def registry(self):
        return Path(BD._paths(self.home)["registry"]).read_bytes()

    def report(self):
        reports = list(self.out.rglob("preflight_report.json"))
        self.assertEqual(len(reports), 1)
        return reports[0]

    def clear_out(self):
        for f in self.out.rglob("*"):
            f.unlink() if f.is_file() else None
        for d in sorted(self.out.rglob("*"), reverse=True):
            d.rmdir()

    def refused_before_io(self, fn, needle):
        before = self.registry()
        with self.assertRaisesRegex(SystemExit, needle):
            fn()
        self.assertEqual(self.transport_built, [])                             # no credential load, no broker I/O
        self.assertEqual(self.server.accepts, 0)
        self.assertEqual(self.registry(), before)
        self.assertFalse(list(self.out.rglob("*")))

    # ---- release gate (all refusals precede credentials and I/O)
    def test_B01_no_release_refused_offline_only(self):
        self.refused_before_io(lambda: self.main(), "offline-only")
        self.assertFalse((Path(self.home) / "releases").exists())

    def test_B02_invalid_releases_refused(self):
        p, h = self.release()
        cases = [(p, "0" * 64), (p, "XYZ"), (p, None)]
        for over in (dict(gate="FD-B-3"), dict(scope="D11R_MANY"), dict(extra="x"),
                     dict(candidate_commit="d" * 40), dict(candidate_commit="short")):
            cases.append(self.release(**over))
        for body in (b'{"gate":"FD-B-2","gate":"FD-B-2","scope":"D11R_READ_ONLY_ONE_RUN","candidate_commit":"'
                     + COMMIT.encode() + b'","issued_utc":"2026-12-05T17:00:00Z"}',
                     json.dumps(dict(gate="FD-B-2", scope="D11R_READ_ONLY_ONE_RUN", candidate_commit=COMMIT,
                                     issued_utc="2026-12-05 17:00")).encode()):
            f = self.tmp / f"odd-{len(cases)}.json"
            f.write_bytes(body)
            cases.append((str(f), hashlib.sha256(body).hexdigest()))
        notjson = self.tmp / "notjson"
        notjson.write_bytes(b"not json")
        cases.append((str(notjson), hashlib.sha256(b"not json").hexdigest()))
        for path, sha in cases:
            with self.subTest(path=path, sha=sha):
                self.refused_before_io(lambda: self.main(path, sha), "refused")
        self.assertFalse((Path(self.home) / "releases").exists() and list((Path(self.home) / "releases").iterdir()))

    def test_B03_p21_only_live_check_without_sizing(self):
        p, h = self.release()
        for argv in (["scan", "--live-read-only", "--p21", "--out", str(self.out)],
                     ["check", "--offline-fixture", "x.json", "--p21", "--out", str(self.out)],
                     ["check", "--live-read-only", "--p21", "--out", str(self.out), "--minimum-profile",
                      P.CONSERVATIVE_PROFILE, "--release-record", p, "--release-sha256", h]):
            with self.subTest(argv=argv[0:3]):
                self.refused_before_io(lambda: P.main(argv), "offline-only")

    def test_B04_running_commit_must_be_clean_exact(self):
        repo = self.tmp / "repo"
        repo.mkdir()
        g = lambda *a: subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, check=True).stdout.strip()
        g("init", "-q"); (repo / "f.txt").write_text("a"); g("add", "f.txt")
        g("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", "x")
        mock.patch.stopall()
        try:
            self.assertEqual(B.code_commit(repo), g("rev-parse", "HEAD"))
            (repo / "f.txt").write_text("modified")
            with self.assertRaisesRegex(SystemExit, "modified tracked files"):
                B.code_commit(repo)
        finally:
            self.setUp()

    # ---- one released run
    def test_B05_released_run_pass_public_private_receipt(self):
        p, h = self.release()
        before = json.loads(self.registry())
        self.main(p, h)
        rep_path = self.report()
        rep = json.loads(rep_path.read_bytes())
        self.assertEqual(rep["verdict"], "PREFLIGHT_PASS", rep["failed"])
        f3 = [c for c in rep["checks"] if c["check"] == B.CHECK]
        self.assertEqual([c["result"] for c in f3], ["PASS"])
        self.assertEqual([c["result"] for c in rep["checks"] if c["check"] == B.CHECK_P21], ["PASS"])
        store = Path(self.home) / "f3_provenance"
        raw_files = list(store.glob("*.raw"))
        self.assertEqual(len(raw_files), 1)
        independent = freeze(rep["data"]["account"]["cash"], rep["data"]["account"]["equity"], raw_files[0].read_bytes())
        self.assertEqual(rep["proposed_policy"]["kind"], "P21_ENVELOPE_POLICY")
        self.assertEqual(rep["proposed_policy"]["digest"], independent.digest())       # downstream D2R input
        self.assertEqual(rep["proposed_policy"]["fields"], independent.fields())
        self.assertNotEqual(rep["legacy_proposed_policy"]["digest"], independent.digest())  # legacy != adopted
        self.assertTrue(rep["legacy_proposed_policy"]["status"].startswith("LEGACY"))
        self.assertEqual(rep["data"]["execution_readiness"]["policy_digest"], independent.digest())
        self.assertEqual([c["result"] for c in rep["checks"] if c["check"] == "Mode A size fits proposed R7/R8"],
                         ["INFO"])
        proj = rep["data"]["f3_d11r"]["s11_public_projection"]
        self.assertEqual(set(proj), PV.OBS_KEYS)
        self.assertEqual((proj["schema"], proj["source"], proj["endpoint"]), (PV.OBS_SCHEMA, "ALPACA_PAPER", PV.ENDPOINT))
        self.assertEqual(self.server.accepts, 1)                               # exactly one sealed GET
        self.assertTrue(all(r["method"] == "GET" for r in rep["requests"]))
        raw = rep_path.read_bytes()
        for leak in (ACCT, ACCT_BODY["account_number"], SECRET, "B138-KEY-ID", "fixture-0001", "peer_ip"):
            self.assertNotIn(leak.encode(), raw, leak)
        rec_file = store / f"{proj['provenance_sha256']}.json"
        record = json.loads(rec_file.read_bytes())
        self.assertEqual(record["response_headers"].get("x-request-id"), "fixture-0001")
        self.assertEqual(record["binding_verified"], "yes")
        self.assertEqual(record["policy_digest"], independent.digest())               # provenance -> P2.1 policy
        self.assertTrue(PV.verify_pair(proj, record, (store / f"{record['body_sha256']}.raw").read_bytes(),
                                       normalize=__import__("sl_pt_001i.p21", fromlist=["x"]).normalize_asset,
                                       journal_seq=0, expect={"stage": "D11R", "side": "BUY", "proposal_id": "",
                                                              "policy_digest": independent.digest()}))
        after = json.loads(self.registry())
        self.assertEqual(set(after["d11_receipts"]) - set(before["d11_receipts"]), {BD.file_sha256(str(rep_path))})
        self.assertEqual({k: after["d11_receipts"][k] for k in before["d11_receipts"]}, before["d11_receipts"])
        self.assertEqual({k: v for k, v in after.items() if k != "d11_receipts"},
                         {k: v for k, v in before.items() if k != "d11_receipts"})
        self.assertTrue((Path(self.home) / "releases" / f"{h}.consumed").exists())
        everything = [f for f in Path(self.tmp).rglob("*") if f.is_file()]
        self.assertEqual([str(f) for f in everything if SECRET.encode() in f.read_bytes()], [])
        # one run per release
        self.transport_built.clear()
        accepts, snapshot = self.server.accepts, self.registry()
        with self.assertRaisesRegex(SystemExit, "already used"):
            self.main(p, h)
        self.assertEqual((self.transport_built, self.server.accepts, self.registry()), ([], accepts, snapshot))

    def test_B06_wrong_account_binding_fails_without_receipt(self):
        self.home, self.prior = bound_domain("B138-OTHER-ACCOUNT", str(self.tmp / "other"))
        p, h = self.release()
        before = self.registry()
        self.main(p, h)
        rep = json.loads(self.report().read_bytes())
        self.assertEqual(rep["verdict"], "PREFLIGHT_FAIL")
        self.assertIn(B.CHECK, rep["failed"])
        self.assertIsNone(rep["data"]["f3_d11r"]["s11_public_projection"])
        self.assertEqual([c["detail"] for c in rep["checks"] if c["check"] == B.CHECK],
                         ["live account binding not verified"])
        self.assertEqual(self.registry(), before)                              # no receipt on FAIL

    def test_B07_sealed_asset_disagreement_fails_without_receipt(self):
        changed = dict(P21_ASSET, min_order_size="0.000030")             # within CAP, differs from request 2
        self.asset = json.dumps(changed).encode()
        p, h = self.release()
        before = self.registry()
        self.main(p, h)
        rep = json.loads(self.report().read_bytes())
        self.assertEqual(rep["verdict"], "PREFLIGHT_FAIL")
        self.assertIn("disagrees", json.dumps([c for c in rep["checks"] if c["check"] == B.CHECK]))
        self.assertEqual(self.registry(), before)

    def test_B10_above_cap_asset_refused_under_adopted_policy(self):
        self.fx, self.asset = fixtures_with(LEGACY_ASSET), json.dumps(LEGACY_ASSET).encode()   # both readings agree
        p, h = self.release()
        before = self.registry()
        self.main(p, h)
        rep = json.loads(self.report().read_bytes())
        self.assertEqual(rep["verdict"], "PREFLIGHT_FAIL")
        p21 = [c for c in rep["checks"] if c["check"] == B.CHECK_P21]
        self.assertEqual(p21[0]["result"], "FAIL")
        self.assertIn("outside the adopted P2.1 envelope", p21[0]["detail"])
        self.assertIsNone(rep["proposed_policy"])
        self.assertIsNotNone(rep["legacy_proposed_policy"].get("digest"))     # legacy kept, not operative
        self.assertEqual(self.registry(), before)

    def test_B13_infeasible_under_adopted_policy_refused(self):
        fx = fixtures_with(P21_ASSET)                                           # within CAP, but a $100 account:
        fx["fixtures"][K_ACCT]["json"].update(cash="100", equity="100", buying_power="100",
                                              non_marginable_buying_power="100")  # R exceeds R7 (5% of equity)
        self.fx = fx
        p, h = self.release()
        before = self.registry()
        self.main(p, h)
        rep = json.loads(self.report().read_bytes())
        self.assertEqual(rep["verdict"], "PREFLIGHT_FAIL")
        p21 = [c for c in rep["checks"] if c["check"] == B.CHECK_P21]
        self.assertEqual((p21[0]["result"], p21[0]["detail"]), ("FAIL", "feasibility cash or R7/R8/R12 failure"))
        self.assertIsNone(rep["proposed_policy"])
        self.assertEqual(self.registry(), before)                              # no receipt on FAIL

    def crossing_clock(self, before_s, after_s):
        """Injectable clock: quote age before_s until the sealed GET returns, after_s afterwards (B-140-1)."""
        q_t = NOW - 2 * NS                                                   # fixture quote is 2.0 s old at NOW
        state = {"after": False}
        real_get = B.f3_transport.alpaca_asset_get

        def sealed_get(*a, **k):
            r = real_get(*a, **k)
            state["after"] = True
            return r
        for p in (mock.patch.object(B, "_now", lambda: q_t + int((after_s if state["after"] else before_s) * NS)),
                  mock.patch.object(B.f3_transport, "alpaca_asset_get", sealed_get)):
            p.start()
            self.addCleanup(p.stop)

    def test_B14_quote_freshness_crossing_during_sealed_get(self):
        self.crossing_clock(14.9, 15.1)                                      # stale only after the sealed receipt
        p, h = self.release()
        before = self.registry()
        self.main(p, h)
        rep = json.loads(self.report().read_bytes())
        self.assertEqual([c["result"] for c in rep["checks"] if c["check"] == "quote age <= 15 s"], ["PASS"])
        p21 = [c for c in rep["checks"] if c["check"] == B.CHECK_P21]
        self.assertEqual((p21[0]["result"], p21[0]["detail"]), ("FAIL", "feasibility quote invalid or stale"))
        self.assertEqual(rep["verdict"], "PREFLIGHT_FAIL")
        self.assertIsNone(rep["proposed_policy"])
        self.assertEqual(self.registry(), before)                              # no receipt
        self.assertEqual(self.server.accepts, 1)

    def test_B14b_exact_freshness_boundary_passes(self):
        self.crossing_clock(14.9, 15.0)                                      # predicate is age <= freshness_s
        p, h = self.release()
        before = json.loads(self.registry())
        self.main(p, h)
        rep_path = self.report()
        rep = json.loads(rep_path.read_bytes())
        self.assertEqual(rep["verdict"], "PREFLIGHT_PASS", rep["failed"])
        after = json.loads(self.registry())
        self.assertEqual(set(after["d11_receipts"]) - set(before["d11_receipts"]), {BD.file_sha256(str(rep_path))})

    def test_B11_concurrent_invocation_refused_before_any_effect(self):
        lock = BD.acquire_authority(self.home)
        try:
            p, h = self.release()
            self.refused_before_io(lambda: self.main(p, h), "authority lock")
            self.assertFalse((Path(self.home) / "releases" / f"{h}.consumed").exists())
        finally:
            BD.release_authority(lock)
        self.assertFalse(Path(BD._paths(self.home)["lock"]).exists())

    def test_B12_public_failure_detail_is_bounded(self):
        p, h = self.release()
        with mock.patch.object(PV, "provenance_record", side_effect=ValueError("PRIVATE peer 198.51.100.7 req-xyz")):
            self.main(p, h)
        rep = self.report().read_bytes()
        self.assertIn(b"provenance validation failed", rep)
        self.assertNotIn(b"PRIVATE", rep)
        self.clear_out()
        p, h = self.release(issued_utc="2026-12-05T17:00:01Z")              # a distinct release (one run each)
        with mock.patch.object(B, "operative_p21", side_effect=RuntimeError("PRIVATE-TEXT account 00000000")):
            self.main(p, h)
        rep = self.report().read_bytes()
        self.assertIn(b"internal error (details withheld)", rep)
        self.assertNotIn(b"PRIVATE-TEXT", rep)
        self.clear_out()
        p, h = self.release(issued_utc="2026-12-05T17:00:02Z")
        leak = B.f3_transport.TransportFailure("PRIVATE-PEER 198.51.100.7", "reset")
        with mock.patch.object(B.f3_transport, "alpaca_asset_get", side_effect=leak):
            self.main(p, h)
        rep = self.report().read_bytes()
        self.assertIn(b"sealed GET TransportFailure", rep)               # transport failure: type label only
        self.assertNotIn(b"PRIVATE-PEER", rep)
        self.assertFalse(Path(BD._paths(self.home)["lock"]).exists())        # lock released on every path

    # ---- structural read-only, origin, credentials, execution refusal
    def test_B08_no_write_capability_and_fixed_origin(self):
        for mod in ("d11r_f3.py", "f3_provenance_live.py"):
            src = (HARNESS / "sl_pt_001i" / mod).read_text()
            for needle in ('"POST"', '"DELETE"', '"PUT"', '"PATCH"', "http.client", "urllib.request", "import socket",
                           "requests", "os.environ", "getenv", "APCA_"):
                self.assertNotIn(needle, src, f"{mod}: {needle}")
        tsrc = (HARNESS / "sl_pt_001i" / "f3_transport.py").read_text()
        self.assertEqual(tsrc.count('f"GET {target} HTTP/1.1'), 1)
        for m in ("POST", "DELETE", "PUT", "PATCH"):
            self.assertNotIn(f'"{m} ', tsrc)
            with self.assertRaises(EndpointRefused):
                readonly_guard(m, "https://paper-api.alpaca.markets/v2/orders")
        with self.assertRaises(EndpointRefused):
            readonly_guard("GET", "https://api.alpaca.markets/v2/account")      # LIVE host refused
        self.assertEqual((T.ORIGIN_HOST, T.ORIGIN_TARGET, T.ORIGIN_PORT), ("paper-api.alpaca.markets",
                                                                            "/v2/assets/BTC%2FUSD", 443))
        self.assertEqual((PV.HOST, PV.ENDPOINT), (T.ORIGIN_HOST, T.ORIGIN_TARGET))

    def test_B09_execution_routes_still_refused(self):
        from sl_pt_001i import mode_a, f3_operational as OP
        with self.assertRaisesRegex(SystemExit, "offline-only"):
            mode_a.main(["run", "--p21", "--live", "--paper-orders-authorized", "--preflight-report", "unused",
                         "--journal-dir", "unused", "--adopt-policy-digest", "unused"])
        from sl_pt_001i.lifecycle import GovernanceRefusal
        with self.assertRaises(GovernanceRefusal):
            with OP.f3_invocation(None, mock.MagicMock(), None, str(self.tmp), self.prior, {}, home=self.home,
                                  monotonic=time.monotonic_ns):
                pass
        code = "import sys, sl_pt_001i.preflight; sys.exit(1 if 'sl_pt_001i.d11r_f3' in sys.modules else 0)"
        env = {k: v for k, v in os.environ.items() if k in ("PATH", "PYTHONPATH", "SYSTEMROOT", "TEMP", "TMP")}
        self.assertEqual(subprocess.run([os.sys.executable, "-B", "-c", code], env=env).returncode, 0)


class Z_NetworkGuard(unittest.TestCase):
    def test_Z1_guard_live(self):
        n = len(BLOCKED)
        with self.assertRaises(OSError):
            socket.create_connection(("203.0.113.9", 443), timeout=1)
        self.assertEqual(len(BLOCKED), n + 1)
        BLOCKED.pop()

    def test_Z2_zero_non_loopback_attempts(self):
        self.assertEqual(BLOCKED, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
