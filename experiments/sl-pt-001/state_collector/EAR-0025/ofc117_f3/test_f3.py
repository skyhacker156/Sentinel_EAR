#!/usr/bin/env python3
"""OFC-117 F-3 fault-injection test matrix v2.1 (F05 split into F05a/F05b/F05c; otherwise identical to v2 at c1cab91) (Claude; AUTHOR-GENERATED; GPT/Codex to execute independently).

    python3 -I -B test_f3.py            (needs the system openssl binary; loopback only; ~15 s)
Budget B is scaled down from FD-102A's 4 s to 0.6 s for speed; every assertion is relative to B, and the
4 s value itself is asserted by the provenance schema tests.
"""
import os
import random
import sys
import threading
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deadline_get as D  # noqa: E402
import fixtures as X  # noqa: E402
import provenance as P  # noqa: E402

B = 0.6
SLACK = 0.12            # scheduling slack on loopback; elapsed must stay below B + SLACK
PKI = X.make_pki()
CTX = X.client_context(PKI)


def wait_resolver_idle(timeout=5):
    t0 = time.monotonic()
    while D.resolver_in_flight() and time.monotonic() - t0 < timeout:
        time.sleep(0.02)


class F3(unittest.TestCase):
    def setUp(self):
        wait_resolver_idle()
        self.servers = []

    def tearDown(self):
        for s in self.servers:
            s.close()

    def srv(self, behaviour, cert="good"):
        s = X.Server(PKI, behaviour, cert)
        self.servers.append(s)
        return s

    def get(self, s, budget=B, resolver=None, **kw):
        stop = time.monotonic_ns() + int(budget * 1e9)
        t0 = time.monotonic()
        try:
            return D.deadline_get(X.HOST, P.ENDPOINT, {"Accept": "application/json"}, stop, port=s.port if s else 1,
                                  ssl_context=CTX, resolver=resolver or s.resolver(), **kw), time.monotonic() - t0
        finally:
            self.elapsed = time.monotonic() - t0

    def assertFails(self, exc, stage_or_kind, fn):
        with self.assertRaises(exc) as cm:
            fn()
        got = getattr(cm.exception, "stage", None) if exc is D.DeadlineExceeded else getattr(cm.exception, "kind", None)
        if stage_or_kind is not None:
            self.assertEqual(got, stage_or_kind, f"{exc.__name__} {cm.exception}")
        self.assertLess(self.elapsed, B + SLACK, f"elapsed {self.elapsed:.3f}s exceeds budget")
        return cm.exception

    # ---- success paths
    def test_F01_success_content_length(self):
        s = self.srv(X.ok())
        r, el = self.get(s)
        self.assertEqual((r.status, r.body), (200, X.ASSET))
        self.assertEqual(len(r.tls_leaf_sha256), 64)
        self.assertTrue(r.timings["received_mono_ns"] < r.timings["stop_mono_ns"])

    def test_F02_success_chunked(self):
        r, _ = self.get(self.srv(X.ok(X.response(framing="chunked"))))
        self.assertEqual(r.body, X.ASSET)

    # ---- DNS
    def test_F03_dns_stall_abandoned_then_busy_then_recovers(self):
        s = self.srv(X.ok())
        release = threading.Event()

        def stalled(host, port):
            release.wait(5)
            return [("127.0.0.1", s.port)]
        self.assertFails(D.DeadlineExceeded, "dns", lambda: self.get(s, resolver=stalled))
        self.assertTrue(D.resolver_in_flight())
        before = threading.active_count()
        for _ in range(5):                                  # stalls must not accumulate workers
            self.assertFails(D.TransportFailure, "resolver_busy", lambda: self.get(s))
        self.assertEqual(threading.active_count(), before)
        release.set(); wait_resolver_idle()
        r, _ = self.get(s)
        self.assertEqual(r.status, 200)

    def test_F04_dns_failure(self):
        def nx(host, port):
            raise OSError("NXDOMAIN")
        self.assertFails(D.TransportFailure, "OSError", lambda: self.get(self.srv(X.ok()), resolver=nx))

    # ---- connect
    # ---- F05 (OFC-117): v2 asserted an immediate refusal for a real closed loopback port. Windows delays a refused
    # connect (SYN retransmission after RST, ~2 s on loopback), so the 0.6 s budget correctly expires first. The
    # normative properties are the failure CLASS for an OS refusal and the TOTAL DEADLINE; they are now tested
    # separately and deterministically. Production code and budgets are unchanged.
    def test_F05a_os_refusal_classified_deterministically(self):
        with mock.patch.object(D.socket, "create_connection", side_effect=ConnectionRefusedError()):
            self.assertFails(D.TransportFailure, "ConnectionRefusedError",
                             lambda: self.get(None, resolver=lambda h, p: [("127.0.0.1", 9)]))
        self.assertLess(self.elapsed, B / 2)

    def test_F05b_delayed_refusal_bounded_by_deadline(self):
        def windows_like(addr, timeout=None):            # refusal only after a 2 s SYN-retry period
            time.sleep(min(timeout, 2.0))
            if timeout < 2.0:
                raise D.socket.timeout()
            raise ConnectionRefusedError()
        with mock.patch.object(D.socket, "create_connection", side_effect=windows_like):
            self.assertFails(D.DeadlineExceeded, "connect",
                             lambda: self.get(None, resolver=lambda h, p: [("127.0.0.1", 9)]))
        self.assertGreater(self.elapsed, B - SLACK)       # the full budget was available, then refused in time

    def test_F05c_real_closed_loopback_port_platform_observed(self):
        import socket
        tmp = socket.socket(); tmp.bind(("127.0.0.1", 0)); port = tmp.getsockname()[1]; tmp.close()
        with self.assertRaises((D.TransportFailure, D.DeadlineExceeded)) as cm:
            self.get(None, resolver=lambda h, p: [("127.0.0.1", port)])
        e = cm.exception
        outcome = ("refused" if isinstance(e, D.TransportFailure) and e.kind == "ConnectionRefusedError" else
                   "deadline" if isinstance(e, D.DeadlineExceeded) and e.stage == "connect" else None)
        self.assertIsNotNone(outcome, f"unexpected connect outcome {type(e).__name__} {e}")
        self.assertLess(self.elapsed, B + SLACK, f"elapsed {self.elapsed:.3f}s exceeds budget")
        sys.stderr.write(f"\nF05c platform outcome={outcome} elapsed={self.elapsed:.3f}s ")

    def test_F06_connect_stall_simulated(self):
        s = self.srv(X.ok())
        self.assertFails(D.DeadlineExceeded, "connect",
                         lambda: self.get(s, connect_hook=lambda addr, left: (time.sleep(left + 0.05), (_ for _ in ()).throw(D.socket.timeout()))))

    # ---- TLS
    def test_F07_tls_handshake_delay_past_deadline(self):
        s = self.srv(X.tls_delay(B + 0.5))
        self.assertFails(D.DeadlineExceeded, "tls", lambda: self.get(s))

    def test_F08_tls_handshake_never_starts(self):
        self.assertFails(D.DeadlineExceeded, "tls", lambda: self.get(self.srv(X.no_tls_handshake())))

    def test_F09_wrong_host_certificate(self):
        self.assertFails(D.TransportFailure, "certificate_verification", lambda: self.get(self.srv(X.ok(), cert="wrong")))

    def test_F10_tls_delay_within_budget_succeeds(self):
        r, _ = self.get(self.srv(X.tls_delay(B / 4)))
        self.assertEqual(r.status, 200)

    # ---- slow / incomplete responses
    def test_F11_silent_after_request(self):
        self.assertFails(D.DeadlineExceeded, "headers", lambda: self.get(self.srv(X.silent_after_request())))

    def test_F12_header_slow_drip_crosses_deadline(self):
        self.assertFails(D.DeadlineExceeded, "headers", lambda: self.get(self.srv(X.header_drip(0.02))))

    def test_F13_body_slow_drip_crosses_deadline(self):
        # each byte arrives well inside any per-read timeout; only a TOTAL deadline stops this
        self.assertFails(D.DeadlineExceeded, "body", lambda: self.get(self.srv(X.body_drip(0.01))))

    def test_F14_truncated_content_length(self):
        self.assertFails(D.TransportFailure, "incomplete", lambda: self.get(self.srv(X.truncated())))

    def test_F15_truncated_chunked(self):
        self.assertFails(D.TransportFailure, "incomplete", lambda: self.get(self.srv(X.truncated("chunked"))))

    def test_F16_no_framing(self):
        self.assertFails(D.TransportFailure, "need exactly one of content-length or chunked",
                         lambda: self.get(self.srv(X.ok(X.response(framing="none")))))

    def test_F17_oversize(self):
        big = b"{" + b" " * (70 * 1024) + b"}"
        self.assertFails(D.TransportFailure, "content-length", lambda: self.get(self.srv(X.ok(X.response(big)))))

    def test_F18_non_200(self):
        self.assertFails(D.TransportFailure, "401", lambda: self.get(self.srv(X.ok(X.response(status="401 Unauthorized")))))

    def test_F19_duplicate_framing_header_rejected_other_repeats_kept(self):
        p = X.response(extra=b"Content-Length: 5\r\n")
        self.assertFails(D.TransportFailure, "malformed", lambda: self.get(self.srv(X.ok(p))))
        r, _ = self.get(self.srv(X.ok(X.response(extra=b"Vary: Origin\r\nVary: Accept\r\n"))))
        self.assertEqual((r.status, r.headers["vary"]), (200, "Origin"))

    def test_F25_tls_handshake_byte_drip_bounded(self):
        # every handshake byte arrives inside any per-read timeout; only a total deadline bounds the handshake
        s = self.srv(X.ok())
        relay = X.DripRelay(s.port, 0.005)
        t0 = time.monotonic()
        try:
            with self.assertRaises(D.DeadlineExceeded) as cm:
                D.deadline_get(X.HOST, P.ENDPOINT, {}, time.monotonic_ns() + int(B * 1e9), port=relay.port,
                               ssl_context=CTX, resolver=relay.resolver())
        finally:
            relay.close()
        self.assertEqual(cm.exception.stage, "tls")
        self.assertLess(time.monotonic() - t0, B + SLACK)

    def test_F26_content_encoding_refused(self):
        p = X.response(extra=b"Content-Encoding: gzip\r\n")
        self.assertFails(D.TransportFailure, "content-encoding", lambda: self.get(self.srv(X.ok(p))))

    # ---- authorization expiration (deadline = start + min(4 s, remaining_auth))
    def test_F20_authorization_budget_exhausted_zero_connect(self):
        s = self.srv(X.ok())
        with self.assertRaises(D.Refused):
            D.deadline_get(X.HOST, P.ENDPOINT, {}, time.monotonic_ns() - 1, port=s.port, ssl_context=CTX,
                           resolver=s.resolver())
        time.sleep(0.1)
        self.assertEqual(s.accepts, 0)

    def test_F21_short_remaining_authorization_clips_deadline(self):
        s = self.srv(X.ok(delay=0.3))                       # server answers in ~0.3 s
        self.assertFails(D.DeadlineExceeded, None, lambda: self.get(s, budget=0.15))   # remaining auth 0.15 s
        r, _ = self.get(self.srv(X.ok(delay=0.05)), budget=0.6)
        self.assertEqual(r.status, 200)

    def test_F22_malformed_request_refused_before_io(self):
        s = self.srv(X.ok())
        with self.assertRaises(D.Refused):
            D.deadline_get(X.HOST, "/v2/assets/BTC%2FUSD\r\nX: y", {}, time.monotonic_ns() + 10**9, port=s.port,
                           ssl_context=CTX, resolver=s.resolver())
        time.sleep(0.1)
        self.assertEqual(s.accepts, 0)

    # ---- property and resource tests
    def test_F23_property_total_deadline_random_delays(self):
        rnd = random.Random(109)
        for i in range(12):
            tls, first, drip = rnd.uniform(0, 0.5), rnd.uniform(0, 0.5), rnd.choice([0, 0.002, 0.01])

            def beh(c, wrap, tls=tls, first=first, drip=drip):
                time.sleep(tls); t = wrap(); X.drain_request(t); time.sleep(first)
                r = X.response()
                if drip:
                    for byte in r:
                        t.sendall(bytes([byte])); time.sleep(drip)
                else:
                    t.sendall(r)
            s = self.srv(beh)
            try:
                r, el = self.get(s)
                self.assertLess(r.timings["received_mono_ns"], r.timings["stop_mono_ns"])
            except (D.DeadlineExceeded, D.TransportFailure):
                pass
            self.assertLess(self.elapsed, B + SLACK, f"case {i}: {self.elapsed:.3f}s")

    def test_F24_no_resource_accumulation(self):
        fds = lambda: len(os.listdir("/proc/self/fd")) if os.path.isdir("/proc/self/fd") else 0  # noqa: E731
        base_fd, base_th = fds(), threading.active_count()
        for beh in [X.silent_after_request(), X.body_drip(0.01), X.truncated(), X.tls_delay(B + 0.3)] * 3:
            s = X.Server(PKI, beh)
            try:
                self.get(s)
            except (D.DeadlineExceeded, D.TransportFailure):
                pass
            s.close()
        time.sleep(0.5)
        self.assertLessEqual(fds() - base_fd, 2, "client sockets leaked")
        self.assertFalse(D.resolver_in_flight())

    # ---- OFC-110 v2 transport corrections (S-7, S-8)
    def test_F27_resolver_lock_wait_is_bounded(self):
        s = self.srv(X.ok())
        D._resolver_lock.acquire()                       # simulate a lock holder that never yields in time
        try:
            self.assertFails(D.DeadlineExceeded, "dns", lambda: self.get(s))
        finally:
            D._resolver_lock.release()
        self.assertEqual(s.accepts, 0)

    def test_F28_join_uses_time_remaining_after_lock_wait(self):
        s = self.srv(X.ok())
        release = threading.Event()

        def stalled(host, port):
            release.wait(5)
            return [("127.0.0.1", s.port)]
        D._resolver_lock.acquire()
        threading.Timer(0.6 * B, D._resolver_lock.release).start()   # lock held for 60% of the budget
        try:
            self.assertFails(D.DeadlineExceeded, "dns", lambda: self.get(s, resolver=stalled))
        finally:
            release.set(); wait_resolver_idle()
        self.assertEqual(s.accepts, 0)

    def test_F29_late_resolver_result_discarded(self):
        decoy = self.srv(X.ok())
        release = threading.Event()

        def late(host, port):
            release.wait(5)
            return [("127.0.0.1", decoy.port)]
        self.assertFails(D.DeadlineExceeded, "dns", lambda: self.get(decoy, resolver=late))
        release.set(); wait_resolver_idle(); time.sleep(0.1)
        self.assertEqual(decoy.accepts, 0)                # the late address is never used

    def test_F30_credentials_refused_on_generic_transport_before_io(self):
        s = self.srv(X.ok())
        for h in ("APCA-API-KEY-ID", "apca-api-secret-key", " Authorization"):
            with self.assertRaises(D.Refused, msg=h):
                D.deadline_get(X.HOST, P.ENDPOINT, {h: "x"}, time.monotonic_ns() + 10**9, port=s.port,
                               ssl_context=CTX, resolver=s.resolver())
        self.assertEqual(s.accepts, 0)

    def test_F31_sealed_entry_has_no_injection_points_and_strict_tls(self):
        import inspect
        import ssl
        params = set(inspect.signature(D.alpaca_asset_get).parameters)
        self.assertEqual(params, {"credential_headers", "stop_mono_ns", "tls_floor"})
        for floor, minimum in (("TLSv1.2", ssl.TLSVersion.TLSv1_2), ("TLSv1.3", ssl.TLSVersion.TLSv1_3)):
            ctx = D.strict_tls_context(floor)
            self.assertEqual((ctx.verify_mode, ctx.check_hostname, ctx.minimum_version),
                             (ssl.CERT_REQUIRED, True, minimum))
        with self.assertRaises(D.Refused):
            D.strict_tls_context("TLSv1.1")
        with self.assertRaises(D.Refused):            # sealed marker cannot be pointed at another origin
            D.deadline_get("127.0.0.1", P.ENDPOINT, {}, time.monotonic_ns() + 10**9, ssl_context=CTX,
                           _seal=D._SEALED)
        with self.assertRaises(D.Refused):            # nor without TLS
            D.deadline_get(D.ORIGIN_HOST, D.ORIGIN_TARGET, {}, time.monotonic_ns() + 10**9, _seal=D._SEALED)

    def test_F32_tls_version_allowlist_enforced_after_handshake(self):
        r, _ = self.get(self.srv(X.ok()))
        negotiated = r.tls_version
        others = tuple(v for v in ("TLSv1.2", "TLSv1.3") if v != negotiated)
        self.assertFails(D.TransportFailure, "version", lambda: self.get(self.srv(X.ok()), tls_versions=others))

    # ---- provenance schema v2
    def _prov(self, budget=3.5, **over):
        stop_offset = int(budget * 1e9)
        call = time.monotonic_ns()
        approval_stop = call + stop_offset              # clips the 4 s timeout
        s = self.srv(X.ok())
        r = D.deadline_get(X.HOST, P.ENDPOINT, {"Accept": "application/json"}, P.engine_stop(call, approval_stop),
                           port=s.port, ssl_context=CTX, resolver=s.resolver())
        rec = dict(stage="send", side="BUY", proposal_id="p" * 64, engine_call_mono_ns=call,
                   approval_stop_mono_ns=approval_stop, approval_deadline_utc_ns=time.time_ns() + 60 * 10**9,
                   engine_received_mono_ns=time.monotonic_ns(), engine_received_utc_ns=time.time_ns(),
                   binding_verified=True, policy_digest="b" * 64)
        rec.update(over)
        return r, rec

    @staticmethod
    def _normalize(raw):
        import json
        return {"min_order_size": json.loads(raw)["min_order_size"]}

    EXPECT = {"stage": "send", "side": "BUY", "proposal_id": "p" * 64, "policy_digest": "b" * 64}

    def test_P01_provenance_and_public_observation_bind(self):
        r, rec = self._prov()
        prov = P.provenance_record(r, **rec)
        obs, digest = P.public_observation(prov, self._normalize(r.body), 11)
        self.assertTrue(P.verify_pair(obs, prov, r.body, normalize=self._normalize, journal_seq=11, expect=self.EXPECT))
        self.assertNotIn("peer_ip", obs)
        for k, v in (("http_status", "201"), ("configured_timeout_ns", "5000000000"), ("tls_leaf_sha256", "x"),
                     ("received_mono_ns", prov["stop_mono_ns"])):
            with self.assertRaises(ValueError, msg=k):
                P.validate_provenance(dict(prov, **{k: v}))
        with self.assertRaises(ValueError):
            P.verify_pair(obs, prov, r.body + b" ", normalize=self._normalize, journal_seq=11, expect=self.EXPECT)
        with self.assertRaises(ValueError):
            P.provenance_record(r, **dict(rec, approval_deadline_utc_ns=0))     # send needs approval binding
        blob = P.canon(prov) + P.canon(obs)
        self.assertNotIn(b"apca", blob.lower())                                 # no credential header names

    def test_P02_tls_version_allowlist(self):
        r, rec = self._prov()
        prov = P.provenance_record(r, **rec)
        for v in ("TLSv1", "TLSv1.0", "TLSv1.1", "TLSv1.4", "SSLv3"):
            with self.assertRaises(ValueError, msg=v):
                P.validate_provenance(dict(prov, tls_version=v))
        with self.assertRaises(ValueError):                                      # 1.3-only floor
            P.validate_provenance(dict(prov, tls_version="TLSv1.2"), tls_floor="TLSv1.3")

    def test_P03_clipped_budget_and_engine_transport_order_reconstructed(self):
        r, rec = self._prov()
        prov = P.provenance_record(r, **rec)
        call, astop = int(prov["engine_call_mono_ns"]), int(prov["approval_stop_mono_ns"])
        bad = {"unclipped stop": dict(stop_mono_ns=str(call + 4 * 10**9)),
               "engine call after transport start": dict(engine_call_mono_ns=str(int(prov["start_mono_ns"]) + 1)),
               "engine receipt before transport receipt": dict(engine_received_mono_ns=str(int(prov["received_mono_ns"]) - 1)),
               "engine receipt at stop": dict(engine_received_mono_ns=prov["stop_mono_ns"]),
               "utc receipt before transport": dict(engine_received_utc_ns=str(int(prov["received_utc_ns"]) - 1)),
               "send without approval stop": dict(approval_stop_mono_ns="0")}
        for name, over in bad.items():
            with self.assertRaises(ValueError, msg=name):
                P.validate_provenance(dict(prov, **over))
        self.assertEqual(P.engine_stop(call, 0), call + 4 * 10**9)            # unclipped when no approval stop
        self.assertEqual(P.engine_stop(call, astop), min(call + 4 * 10**9, astop))

    def test_P04_reader_boundary_cross_checks(self):
        r, rec = self._prov()
        prov = P.provenance_record(r, **rec)
        obs, _ = P.public_observation(prov, self._normalize(r.body), 11)
        cases = {"fields not from body": (dict(obs, fields={"min_order_size": "0.00002"}), 11, self.EXPECT),
                 "endpoint": (dict(obs, endpoint="/v2/assets/ETH%2FUSD"), 11, self.EXPECT),
                 "journal_seq": (obs, 12, self.EXPECT),
                 "stage": (obs, 11, dict(self.EXPECT, stage="proposal")),
                 "side": (obs, 11, dict(self.EXPECT, side="EXIT")),
                 "proposal": (obs, 11, dict(self.EXPECT, proposal_id="q" * 64)),
                 "policy": (obs, 11, dict(self.EXPECT, policy_digest="c" * 64))}
        for name, (o, seq, exp) in cases.items():
            with self.assertRaises(ValueError, msg=name):
                P.verify_pair(o, prov, r.body, normalize=self._normalize, journal_seq=seq, expect=exp)

    def test_P05_no_account_commitment_persisted(self):
        r, rec = self._prov()
        prov = P.provenance_record(r, **rec)
        obs, _ = P.public_observation(prov, self._normalize(r.body), 11)
        self.assertNotIn("account_binding", prov)
        self.assertNotIn("account_binding", obs)
        self.assertEqual(prov["binding_verified"], "yes")
        with self.assertRaises(ValueError):
            P.provenance_record(r, **dict(rec, binding_verified=False))
        with self.assertRaises(ValueError):                                      # v1 field rejected
            P.validate_provenance(dict(prov, account_binding="a" * 64))


if __name__ == "__main__":
    unittest.main(verbosity=2)
