#!/usr/bin/env python3
"""OFC-109 F-3 fault-injection test matrix (Claude; AUTHOR-GENERATED; GPT/Codex to execute independently).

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
    def test_F05_connection_refused(self):
        import socket
        tmp = socket.socket(); tmp.bind(("127.0.0.1", 0)); port = tmp.getsockname()[1]; tmp.close()
        self.assertFails(D.TransportFailure, "ConnectionRefusedError",
                         lambda: self.get(None, resolver=lambda h, p: [("127.0.0.1", port)]))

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

    # ---- provenance schema
    def test_P01_provenance_and_public_observation_bind(self):
        r, _ = self.get(self.srv(X.ok()), budget=3.5)
        rec = dict(stage="send", side="BUY", proposal_id="p" * 64, configured_timeout_ns=4 * 10**9,
                   approval_deadline_utc_ns=time.time_ns() + 60 * 10**9, account_binding="a" * 64,
                   policy_digest="b" * 64)
        prov = P.provenance_record(r, **rec)
        obs, digest = P.public_observation(prov, {"min_order_size": "0.000022733"}, 11)
        self.assertTrue(P.verify_pair(obs, prov, r.body))
        self.assertNotIn("peer_ip", obs)
        for k, v in (("http_status", "201"), ("configured_timeout_ns", "5000000000"), ("tls_leaf_sha256", "x"),
                     ("received_mono_ns", prov["stop_mono_ns"])):
            with self.assertRaises(ValueError, msg=k):
                P.validate_provenance(dict(prov, **{k: v}))
        with self.assertRaises(ValueError):
            P.verify_pair(obs, prov, r.body + b" ")
        with self.assertRaises(ValueError):
            P.provenance_record(r, **dict(rec, approval_deadline_utc_ns=0))     # send needs approval binding
        blob = P.canon(prov) + P.canon(obs)
        self.assertNotIn(b"apca", blob.lower())                                 # no credential header names


if __name__ == "__main__":
    unittest.main(verbosity=2)
