#!/usr/bin/env python3
"""OFC-115 N-2 (Claude-authored; author execution only): sealed adapter -> harness provenance contract conformance.

Drives the reference sealed entry point alpaca_asset_get (ofc110_f3, c1cab91) against a LOOPBACK TLS server.
Only module-level dependencies are patched inside the test (resolver -> loopback; default TLS context -> test CA);
alpaca_asset_get gains no injection parameter (S-7 / F31 preserved). Its Result feeds the harness F-3 provenance
contract (sl_pt_001i.f3_provenance) and normalizer exactly as F3FixtureEngine would.
    PYTHONPATH=<candidate>/harness:<ofc110_f3> python3 -B test_n2_adapter_conformance.py
Needs the system openssl binary. No broker host is contacted: the resolver is replaced before any I/O and the test
asserts the connection went to 127.0.0.1.
"""
import inspect
import os
import ssl
import sys
import threading
import time
import unittest
from unittest import mock

import deadline_get as D
import fixtures as X
from sl_pt_001i import f3_provenance as P
from sl_pt_001i.p21 import normalize_asset

PKI = X.make_pki()
CA = os.path.join(PKI, "ca.pem")
CREDS = {"APCA-API-KEY-ID": "N2-TEST-KEY-ID", "APCA-API-SECRET-KEY": "N2-TEST-SECRET"}
_real_ctx = ssl.create_default_context


class N2(unittest.TestCase):
    def setUp(self):
        self.seen = []
        self.servers = []

    def tearDown(self):
        for s in self.servers:
            s.close()

    def serve(self, cert="good", delay=0.0):
        def beh(c, wrap):
            t = wrap()
            self.seen.append(X.drain_request(t))
            time.sleep(delay)
            t.sendall(X.response())
            time.sleep(0.05)
        s = X.Server(PKI, beh, cert)
        self.servers.append(s)
        return s

    def call(self, server, approval_budget_s=None, floor="TLSv1.2"):
        resolved = []

        def loopback(host, port):
            resolved.append((host, port))
            return [("127.0.0.1", server.port)]
        with mock.patch.object(D, "system_resolver", loopback), \
                mock.patch.object(D.ssl, "create_default_context", lambda *a, **k: _real_ctx(cafile=CA)):
            call = time.monotonic_ns()
            self.approval_stop = call + int(approval_budget_s * 1e9) if approval_budget_s else 0
            stop = P.engine_stop(call, self.approval_stop)          # the ONLY way the stop is derived
            r = D.alpaca_asset_get(CREDS, stop, tls_floor=floor)
            return r, resolved, call, stop

    def test_N2a_fixed_request_on_wire_and_result_contract(self):
        r, resolved, call, stop = self.call(self.serve())
        self.assertEqual(resolved, [(D.ORIGIN_HOST, 443)])
        self.assertEqual(r.peer[0], "127.0.0.1")
        req = self.seen[0].decode("ascii")
        lines = req.split("\r\n")
        self.assertEqual(lines[0], "GET /v2/assets/BTC%2FUSD HTTP/1.1")
        self.assertIn("Host: paper-api.alpaca.markets", lines)
        self.assertIn("Connection: close", lines)
        self.assertIn("Accept-Encoding: identity", lines)
        self.assertIn(r.tls_version, ("TLSv1.2", "TLSv1.3"))
        self.assertIsInstance(r.body, bytes)
        t = r.timings
        self.assertTrue(call <= t["start_mono_ns"] <= t["received_mono_ns"] < stop)
        self.assertEqual(t["stop_mono_ns"], stop)
        # Result -> harness provenance contract, exactly as the engine would bind it
        engine_received_mono, engine_received_utc = time.monotonic_ns(), time.time_ns()
        rec = P.provenance_record(r, stage="D11R", side="BUY", proposal_id="", engine_call_mono_ns=call,
                                  approval_stop_mono_ns=0, approval_deadline_utc_ns=0,
                                  engine_received_mono_ns=engine_received_mono,
                                  engine_received_utc_ns=engine_received_utc, binding_verified=True,
                                  policy_digest="b" * 64)
        fields = normalize_asset(r.body)
        obs, _ = P.public_observation(rec, fields, 7)
        self.assertTrue(P.verify_pair(obs, rec, r.body, normalize=normalize_asset, journal_seq=7,
                                      expect={"stage": "D11R", "side": "BUY", "proposal_id": "",
                                              "policy_digest": "b" * 64}))
        blob = P.canon(rec) + P.canon(obs)
        for secret in CREDS.values():
            self.assertNotIn(secret.encode(), blob)                   # credentials on the wire only
        self.assertIn(b"N2-TEST-SECRET", self.seen[0])

    def test_N2b_late_engine_receipt_maps_to_refusal(self):
        r, _, call, stop = self.call(self.serve())
        with self.assertRaisesRegex(ValueError, "deadline order"):
            P.provenance_record(r, stage="D11R", side="BUY", proposal_id="", engine_call_mono_ns=call,
                                approval_stop_mono_ns=0, approval_deadline_utc_ns=0,
                                engine_received_mono_ns=stop, engine_received_utc_ns=time.time_ns(),
                                binding_verified=True, policy_digest="b" * 64)

    def test_N2c_strictness_survives_patching(self):
        with self.assertRaises(D.TransportFailure) as cm:              # wrong-host certificate still refused
            self.call(self.serve(cert="wrong"))
        self.assertEqual(cm.exception.kind, "certificate_verification")
        self.assertEqual(set(inspect.signature(D.alpaca_asset_get).parameters),
                         {"credential_headers", "stop_mono_ns", "tls_floor"})
        with self.assertRaises(D.DeadlineExceeded):                    # total deadline holds on the sealed path
            self.call(self.serve(delay=0.6), approval_budget_s=0.3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
