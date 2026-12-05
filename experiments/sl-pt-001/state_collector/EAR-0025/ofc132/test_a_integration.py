#!/usr/bin/env python3
"""OFC-132 FD-A-1 offline integration acceptance tests (Claude-authored; author execution only).

Builds the F-3 engine ONLY through sl_pt_001i.f3_operational.f3_invocation with the sealed adapter over loopback TLS.
Loopback routing is done by the PRODUCT offline boundary (local_endpoint, OFC-133 A-G1); the only test patch is the
default TLS context -> test CA. Real clocks, a synthetic StubBroker and a synthetic FD-2 domain. A process-wide network guard refuses and records any non-loopback connect or DNS lookup.
    PYTHONPATH=<harness>:<harness>/tests_i:<ofc110_f3 reference dir> python -B test_a_integration.py
Needs the openssl executable (test PKI). No broker, no credentials, no network. About 3 minutes: A01 includes the
real-time Mode A hold of one governed synthetic round trip (real clocks are required by the sealed transport).
"""
import hashlib
import json
import os
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

import fixtures as X                                    # reference v2 loopback fixtures (ofc110_f3)
from helpers import Market, bound_domain, make
from test_ofc103_p21 import raw
from sl_pt_001i import binding as BD
from sl_pt_001i import f3_operational as OP
from sl_pt_001i import f3_transport as T
from sl_pt_001i.lifecycle import GovernanceRefusal
from sl_pt_001i.p21 import freeze
from sl_pt_001i.p21_evidence import audit, load_provenance

NS = 10**9
ACCT, OTHER = "A132-SYNTHETIC-ACCOUNT", "A132-OTHER-ACCOUNT"
SECRET = "A132-SECRET-NEVER-PERSISTED"
CREDS = {"APCA-API-KEY-ID": "A132-KEY-ID", "APCA-API-SECRET-KEY": SECRET}
REQ = "fixture-0001"            # the reference fixture's X-Request-ID (first value of a repeated header is kept)
ORIG_RESOLVER = T.system_resolver               # the real resolver; probes compare identity and never call it
TRANSPORT_SHA256 = "f8d09c4402edcb512bf44beab75903ba12705f8f3b5410b758b4ae91e9a4b693"   # reference v2 deadline_get

# ---------------------------------------------------------------- process-wide network guard
LOOP = {"127.0.0.1", "::1", "localhost"}
BLOCKED, PROBED = [], []
_orig = {}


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
    socket.socket.connect = _guard_connect("connect")
    socket.socket.connect_ex = _guard_connect("connect_ex")
    socket.getaddrinfo = _guard_gai


def tearDownModule():
    socket.socket.connect, socket.socket.connect_ex = _orig["connect"], _orig["connect_ex"]
    socket.getaddrinfo = _orig["getaddrinfo"]


PKI = X.make_pki()
CA = os.path.join(PKI, "ca.pem")
_real_ctx = ssl.create_default_context


class RealClock:
    def __call__(self):
        return time.time_ns()

    def sleep(self, s):
        time.sleep(s)


class A(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.home, self.report = bound_domain(ACCT, str(self.tmp / "private"))
        self.root = str(self.tmp / "state")
        os.makedirs(self.root)
        _, self.broker, _, _, _ = make(resume=False)
        self.account = ACCT
        self.broker.get_account = lambda: dict(type(self.broker).get_account(self.broker), id=self.account)
        self.market = Market(RealClock())
        self.market.bar = (time.time_ns() // (60 * NS)) * 60 * NS

        def serve(c, wrap):
            t = wrap()
            X.drain_request(t)
            t.sendall(X.response(body=raw()))
            time.sleep(0.05)
        self.server = X.Server(PKI, serve)
        self.addCleanup(self.server.close)
        p = mock.patch.object(T.ssl, "create_default_context", lambda *a, **k: _real_ctx(cafile=CA))
        p.start()
        self.addCleanup(p.stop)

    def invocation(self, **kw):
        return OP.f3_invocation(freeze("3000", "3000", raw()), self.broker, self.market, self.root, self.report,
                                CREDS, home=self.home, monotonic=time.monotonic_ns,
                                **dict(dict(d11r=True, execution_fixture=True,
                                            local_endpoint=("127.0.0.1", self.server.port)), **kw))

    def registry(self):
        return Path(BD._paths(self.home)["registry"]).read_bytes()

    def locks(self):
        state = Path(self.root) / f"sl_pt_001i_state_{OP.STATE_SOURCE}" / "state.lock"
        return Path(BD._paths(self.home)["lock"]).exists(), state.exists()

    def submits(self):
        return [c for c in self.broker.calls if c[0] == "submit"]

    # ---- A1-A3: governed synthetic round trip through the factory, private projection
    def test_A01_round_trip_through_factory_private_projection(self):
        with self.invocation() as e:
            self.assertEqual(self.locks(), (True, True))                       # held during the invocation
            report = e.renew(self.home, self.report, ACCT, self.tmp / "tier", "3000", "3000")
            out = e.run(lambda p: p.approval_token)
            self.assertEqual(out["milestone"], "ROUND_TRIP_COMPLETED")
            self.assertEqual(len(self.submits()), 2)                          # synthetic StubBroker submits only
            private = Path(e.journal.path).parent / "f3_private_provenance"
            files = list(private.iterdir())
            self.assertEqual(len(files), e.adapter.calls)
            store = load_provenance(e.journal, private)                         # reader accepts the persisted store
            audit(e.journal, e.raw_assets, f3=True, provenance=store)
            public = [Path(e.journal.path).read_bytes(), report.read_bytes()]
            for data in public:
                self.assertNotIn(REQ.encode(), data)
                self.assertNotIn(b'"record"', data)
                self.assertNotIn(b"peer_ip", data)
            self.assertTrue(all(json.loads(f.read_bytes())["response_headers"].get("x-request-id") == REQ
                                for f in files))
            self.assertNotIn(SECRET, repr(e.adapter))
            state = Path(e.journal.path).parent
        self.assertEqual(self.locks(), (False, False))                         # released on normal exit
        self.assertEqual(self._leaks(state), [])                               # credentials never persisted

    def _leaks(self, state):
        persisted = [p for root in (state, self.tmp / "tier", Path(self.home)) for p in Path(root).rglob("*")
                     if p.is_file()]
        self.assertTrue(persisted)
        return [str(p) for p in persisted if SECRET.encode() in p.read_bytes()]

    # ---- lock lifetime
    def test_A02_lock_excludes_second_invocation_and_survives_its_refusal(self):
        with self.invocation():
            with self.assertRaises(GovernanceRefusal):
                with self.invocation():
                    pass
            self.assertEqual(self.locks(), (True, True))                       # first holder's locks intact
        self.assertEqual(self.locks(), (False, False))

    def test_A03_locks_released_when_body_raises(self):
        with self.assertRaises(RuntimeError):
            with self.invocation():
                raise RuntimeError("synthetic failure inside invocation")
        self.assertEqual(self.locks(), (False, False))

    # ---- A1 refusals: account / root / retired root / held state lock; nothing leaks
    def _refused(self, exc=GovernanceRefusal):
        before = self.registry()
        with self.assertRaises(exc):
            with self.invocation():
                self.fail("body must not run")
        self.assertEqual(self.locks(), (False, False))
        self.assertEqual(self.registry(), before)
        self.assertEqual(self.submits(), [])

    def test_A04_account_mismatch_refused_before_engine(self):
        self.account = OTHER
        self._refused()

    def test_A05_mismatched_and_retired_roots_refused(self):
        with self.invocation():
            pass                                                               # first use registers this root
        other = str(self.tmp / "other")
        os.makedirs(other)
        root, self.root = self.root, other
        self._refused()
        self.root = root
        reg = BD.load_registry(self.home)
        reg["retired_roots"].append(os.path.realpath(root))
        BD.save_registry(self.home, reg)
        self._refused()

    def _held_state_lock(self):
        d = Path(self.root) / f"sl_pt_001i_state_{OP.STATE_SOURCE}"
        d.mkdir(exist_ok=True)
        held = d / "state.lock"
        held.write_text("held by another invocation\n")
        with self.assertRaises(SystemExit):
            with self.invocation():
                self.fail("body must not run")
        self.assertTrue(held.exists())                                         # the other holder's lock remains
        self.assertFalse(Path(BD._paths(self.home)["lock"]).exists())          # our authority lock released
        held.unlink()

    def test_A06_held_state_lock_refused_and_authority_released(self):
        # (a) first use: bind_execution registers the root BEFORE the state lock (mode_a order) -- the only change
        before = json.loads(self.registry())
        self._held_state_lock()
        after = json.loads(self.registry())
        self.assertIsNone(before["paper"])
        self.assertEqual(after["paper"]["root"], os.path.realpath(self.root))
        self.assertEqual({k: v for k, v in after.items() if k != "paper"}, {k: v for k, v in before.items() if k != "paper"})
        # (b) root already registered: refusal leaves the registry byte-identical
        snapshot = self.registry()
        self._held_state_lock()
        self.assertEqual(self.registry(), snapshot)

    # ---- A1: fresh verifier before every observation and send; negative control without wiring
    def test_A07_account_change_blocks_observation_and_send(self):
        with self.invocation() as e:
            e.renew(self.home, self.report, ACCT, self.tmp / "tier", "3000", "3000")
            p = e._proposal("BUY")
            e.record_proposal(p)
            a = e.approve(p, p.approval_token)
            self.account = OTHER
            calls = e.adapter.calls
            with self.assertRaises(GovernanceRefusal):
                e._proposal("BUY")
            with self.assertRaises(GovernanceRefusal):
                e.execute(p, a, e.market.quote)
            self.assertEqual(e.adapter.calls, calls)
            self.assertEqual(self.submits(), [])

    def test_A08_control_unwired_verifier_would_not_block(self):
        with self.invocation() as e:
            e.renew(self.home, self.report, ACCT, self.tmp / "tier", "3000", "3000")
            e.binding_check = lambda: True                                     # remove the bind_execution wiring
            self.account = OTHER
            calls = e.adapter.calls
            e._proposal("BUY")                                                 # control: observation proceeds
            self.assertEqual(e.adapter.calls, calls + 1)

    # ---- registry mutation
    def test_A09_registry_changes_only_as_allowed(self):
        before = json.loads(self.registry())
        with self.invocation() as e:
            first = json.loads(self.registry())
            self.assertEqual(set(first) - {"paper"}, set(before) - {"paper"})
            self.assertEqual(first["d11_receipts"], before["d11_receipts"])
            self.assertEqual(first["paper"]["root"], os.path.realpath(self.root))   # first-use registration
            report = e.renew(self.home, self.report, ACCT, self.tmp / "tier", "3000", "3000")
            after = json.loads(self.registry())
            added = set(after["d11_receipts"]) - set(first["d11_receipts"])
            self.assertEqual(added, {BD.file_sha256(report)})                  # exactly one D11 receipt (FD-2)
            self.assertEqual({k: after["d11_receipts"][k] for k in first["d11_receipts"]},
                             first["d11_receipts"])                            # existing receipts unchanged
            self.assertEqual({k: v for k, v in after.items() if k != "d11_receipts"},
                             {k: v for k, v in first.items() if k != "d11_receipts"})
        snapshot = self.registry()
        with self.invocation():
            pass
        self.assertEqual(self.registry(), snapshot)                            # later invocation: byte-identical

    # ---- synthetic only: real broker unreachable
    def test_A10_non_stub_broker_refused_before_any_lock(self):
        fake_real = mock.MagicMock()
        before = self.registry()
        with self.assertRaises(GovernanceRefusal):
            with OP.f3_invocation(freeze("3000", "3000", raw()), fake_real, self.market, self.root, self.report,
                                  CREDS, home=self.home, monotonic=time.monotonic_ns):
                self.fail("body must not run")
        fake_real.get_account.assert_not_called()
        self.assertEqual(self.locks(), (False, False))
        self.assertEqual(self.registry(), before)

    # ---- credentials: in-memory only, never persisted, no loading path
    def test_A11_credentials_in_memory_only(self):
        with self.invocation() as e:                                           # D11R path; A01 covers a full run
            e.renew(self.home, self.report, ACCT, self.tmp / "tier", "3000", "3000")
            self.assertNotIn(SECRET, repr(e.adapter))
            state = Path(e.journal.path).parent
        self.assertEqual(self._leaks(state), [])
        harness = Path(OP.__file__).parent
        for name in ("f3_operational.py", "f3_transport.py", "f3_fixture.py"):
            src = (harness / name).read_text()
            for needle in ("os.environ", "getenv", "APCA_", "ALPACA_", "keyring", "open("):
                self.assertNotIn(needle, src, f"{name} contains {needle}")

    # ---- CLI isolation and transport identity
    def test_A12_cli_isolation_and_transport_identity(self):
        code = ("import sys, sl_pt_001i.mode_a, sl_pt_001i.preflight; "
                "bad = [m for m in ('sl_pt_001i.f3_operational', 'sl_pt_001i.f3_transport') if m in sys.modules]; "
                "sys.exit(1 if bad else 0)")
        env = {k: v for k, v in os.environ.items() if k in ("PATH", "PYTHONPATH", "SYSTEMROOT", "TEMP", "TMP")}
        self.assertEqual(subprocess.run([sys.executable, "-B", "-c", code], env=env).returncode, 0)
        harness = Path(OP.__file__).parent
        importers = sorted(p.name for p in harness.glob("*.py")
                           if p.name != "f3_operational.py" and ("f3_operational" in p.read_text()
                                                                or ("f3_transport" in p.read_text()
                                                                    and p.name != "f3_transport.py")))
        # OFC-138 (FD-B-1, disclosed change to an accepted test): exactly one further importer is permitted, the
        # release-gated, GET-only d11r_f3. mode_a and preflight still load no F-3 module at import (subprocess above).
        # OFC-164 (FD-C-1, disclosed): the paper composition p21_paper is the one further importer of f3_transport.
        self.assertEqual(importers, ["d11r_f3.py", "p21_paper.py"])
        self.assertEqual(hashlib.sha256((harness / "f3_transport.py").read_bytes()).hexdigest(), TRANSPORT_SHA256)
        from sl_pt_001i import mode_a, preflight
        for main, argv in ((preflight.main, ["check", "--p21", "--live-read-only", "--out", "unused"]),
                           (mode_a.main, ["run", "--p21", "--live", "--paper-orders-authorized", "--preflight-report",
                                          "unused", "--journal-dir", "unused", "--adopt-policy-digest", "unused"])):
            with self.assertRaisesRegex(SystemExit, "offline-only"):
                main(argv)


class B_OfflineBoundary(unittest.TestCase):
    """OFC-133 A-G1. No test patches at all: the default constructor must not reach any network."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.home, self.report = bound_domain(ACCT, str(self.tmp / "private"))
        self.root = str(self.tmp / "state")
        os.makedirs(self.root)
        _, self.broker, _, _, _ = make(resume=False)
        self.broker.get_account = lambda: dict(type(self.broker).get_account(self.broker), id=ACCT)
        self.market = Market(RealClock())
        self.market.bar = (time.time_ns() // (60 * NS)) * 60 * NS

    def test_A13_default_unpatched_invocation_makes_no_dns_or_connect(self):
        attempts = []
        spy_connect, spy_gai = socket.socket.connect, socket.getaddrinfo
        socket.socket.connect = lambda s, addr: (attempts.append(("connect", addr)), spy_connect(s, addr))[1]
        socket.getaddrinfo = lambda h, *a, **k: (attempts.append(("getaddrinfo", h)), spy_gai(h, *a, **k))[1]
        try:
            with OP.f3_invocation(freeze("3000", "3000", raw()), self.broker, self.market, self.root, self.report,
                                  CREDS, home=self.home, monotonic=time.monotonic_ns, d11r=True,
                                  execution_fixture=True) as e:                # no local_endpoint: the default
                with self.assertRaises(Exception):
                    e.renew(self.home, self.report, ACCT, self.tmp / "tier", "3000", "3000")
                with self.assertRaises(Exception):
                    e._proposal("BUY")
                self.assertEqual(e.adapter.calls, 0)
                refused = [r["body"].get("failure", "") for r in e.journal.of_type("P21_METADATA_REFUSED")]
                self.assertIn("offline boundary", refused[0])                   # the D11R read hit the boundary
                self.assertTrue(all("offline boundary" in f or "stage authorization absent" in f
                                    for f in refused), refused)                 # later stages refused even earlier
        finally:
            socket.socket.connect, socket.getaddrinfo = spy_connect, spy_gai
        self.assertEqual(attempts, [])                                         # not even a loopback attempt

    def test_A14_non_loopback_endpoints_refused_before_any_lock(self):
        before = Path(BD._paths(self.home)["registry"]).read_bytes()
        for ep in (("203.0.113.9", 443), ("paper-api.alpaca.markets", 443), ("127.0.0.1", "443"), ("127.0.0.1", 0)):
            with self.assertRaises(ValueError, msg=ep):
                with OP.f3_invocation(freeze("3000", "3000", raw()), self.broker, self.market, self.root,
                                      self.report, CREDS, home=self.home, monotonic=time.monotonic_ns,
                                      d11r=True, local_endpoint=ep):
                    self.fail("body must not run")
        self.assertFalse(Path(BD._paths(self.home)["lock"]).exists())
        self.assertEqual(Path(BD._paths(self.home)["registry"]).read_bytes(), before)


class C_SharedResolverBoundary(unittest.TestCase):
    """OFC-134. Fakes only: the sealed GET is replaced by a fake that reads the module resolver LATE (after a sleep),
    making the shared-resolver interleaving deterministic. It never calls the original resolver: if it would have
    been used, the fake records EXTERNAL. Zero DNS/connect by construction."""

    def fake(self, log, pause=0.15):
        live = []

        def get(headers, stop, tls_floor="TLSv1.2"):
            live.append(1)
            log.append(("enter", len(live)))
            time.sleep(pause)
            r = T.system_resolver
            seen = "EXTERNAL" if r is ORIG_RESOLVER else r("paper-api.alpaca.markets", 443)[0][1]
            live.pop()
            log.append(("seen", headers["id"], seen))
            return seen
        return get

    def race(self):
        log = []
        a = OP.SealedAssetAdapter({"id": "A"}, local_endpoint=("127.0.0.1", 1111))
        b = OP.SealedAssetAdapter({"id": "B"}, local_endpoint=("127.0.0.1", 2222))
        stop = time.monotonic_ns() + 5 * NS
        with mock.patch.object(T, "alpaca_asset_get", self.fake(log)):
            ta = threading.Thread(target=a.get, args=(stop,))
            tb = threading.Thread(target=b.get, args=(stop,))
            ta.start(); time.sleep(0.05); tb.start(); ta.join(); tb.join()
        seen = {x[1]: x[2] for x in log if x[0] == "seen"}
        return seen, max(x[1] for x in log if x[0] == "enter")

    def test_C1_overlapping_adapters_serialized_each_sees_own_endpoint(self):
        seen, concurrency = self.race()
        self.assertEqual((seen, concurrency), ({"A": 1111, "B": 2222}, 1))
        self.assertIs(T.system_resolver, ORIG_RESOLVER)

    def test_C1_control_without_process_lock_escape_is_reproduced(self):
        class NoLock:
            def acquire(self, timeout=None): return True
            def release(self): pass
        try:
            with mock.patch.object(OP, "_BOUNDARY", NoLock()):
                seen, concurrency = self.race()
            corrupted = T.system_resolver is not ORIG_RESOLVER                 # B restored A's substitute
        finally:
            T.system_resolver = ORIG_RESOLVER
        self.assertEqual(concurrency, 2)
        self.assertEqual(seen, {"A": 2222, "B": "EXTERNAL"})                   # OFC-134 mechanism, reproduced
        self.assertTrue(corrupted)

    def test_C2_boundary_wait_bounded_by_deadline_no_io(self):
        calls = []
        a = OP.SealedAssetAdapter({"id": "A"}, local_endpoint=("127.0.0.1", 1111))
        with mock.patch.object(T, "alpaca_asset_get", lambda *x, **k: calls.append(1)):
            self.assertTrue(OP._BOUNDARY.acquire(timeout=1))
            try:
                t0 = time.monotonic()
                with self.assertRaisesRegex(ValueError, "busy or deadline"):
                    a.get(time.monotonic_ns() + int(0.3 * NS))
                self.assertLess(time.monotonic() - t0, 0.3 + 0.12)
                with self.assertRaisesRegex(ValueError, "busy or deadline"):
                    a.get(time.monotonic_ns() - 1)                             # already expired: no wait at all
            finally:
                OP._BOUNDARY.release()
        self.assertEqual((calls, a.calls), ([], 0))

    def test_C3_exception_restores_resolver_and_releases_boundary(self):
        a = OP.SealedAssetAdapter({"id": "A"}, local_endpoint=("127.0.0.1", 1111))

        def boom(*x, **k):
            raise RuntimeError("transport failure inside boundary")
        with mock.patch.object(T, "alpaca_asset_get", boom):
            with self.assertRaises(RuntimeError):
                a.get(time.monotonic_ns() + NS)
        self.assertIs(T.system_resolver, ORIG_RESOLVER)
        self.assertTrue(OP._BOUNDARY.acquire(blocking=False))
        OP._BOUNDARY.release()

    def test_C4_endpoint_snapshot_immutable_and_revalidated(self):
        log = []
        ep = ["127.0.0.1", 1111]
        a = OP.SealedAssetAdapter({"id": "A"}, local_endpoint=ep)
        ep[0], ep[1] = "8.8.8.8", 53                                           # caller mutates after validation
        with mock.patch.object(T, "alpaca_asset_get", self.fake(log, pause=0)):
            a.get(time.monotonic_ns() + NS)
        self.assertEqual([x for x in log if x[0] == "seen"], [("seen", "A", 1111)])
        with self.assertRaises(AttributeError):
            a.local_endpoint = ("8.8.8.8", 53)                                  # read-only
        a._endpoint = ("8.8.8.8", 53)                                          # direct tamper of the snapshot
        with mock.patch.object(T, "alpaca_asset_get", self.fake(log, pause=0)):
            with self.assertRaisesRegex(ValueError, "loopback"):
                a.get(time.monotonic_ns() + NS)                                # refused before any I/O
        self.assertEqual(len([x for x in log if x[0] == "seen"]), 1)
        for bad in ((b"127.0.0.1", 1), ("127.0.0.1", True), ("localhost", 1), ("127.0.0.1",), None.__class__):
            with self.assertRaises(ValueError, msg=bad):
                OP.SealedAssetAdapter({}, local_endpoint=bad)


class Z_NetworkGuard(unittest.TestCase):
    """Runs last (class order): the guard must have recorded zero non-loopback attempts; a deliberate probe shows the
    guard is live (negative control)."""

    def test_Z1_guard_blocks_non_loopback(self):
        n = len(BLOCKED)
        with self.assertRaises(OSError):
            socket.create_connection(("203.0.113.9", 443), timeout=1)        # TEST-NET-3, never leaves the guard
        self.assertEqual(len(BLOCKED), n + 1)
        PROBED.append(BLOCKED.pop())

    def test_Z2_zero_non_loopback_attempts(self):
        self.assertEqual(BLOCKED, [])
        self.assertEqual(len(PROBED), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
