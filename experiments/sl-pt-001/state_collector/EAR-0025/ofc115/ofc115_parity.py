"""OFC-115 copy of Codex ofc112_parity.py (Claude): identical except the F-3 Stage D export receives the
engine's private provenance store (N-1).
Run the unchanged Claude A/C test methods against the F-3 fixture port.
From harness, put tests_i and the pinned OFC-107 oracle directory on PYTHONPATH.
"""
from functools import partial
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
import deadline_get as transport

import ofc103_claude_adversarial_test as a
import ofc105_claude_c8_adversarial_test as c
from helpers import bound_domain
from sl_pt_001i import binding as private_binding
from sl_pt_001i.f3_fixture import AssetReplay, F3FixtureEngine


def build_engine(*args, fetch, monotonic, binding: str, renew_on_d11=False, **kwargs):
    account = "ofc112-parity-fixture"
    home, previous = bound_domain(account)

    def check():
        private_binding.check_renewal_binding(home, previous, account)
        return True

    adapter = AssetReplay(lambda _: a.raw(), monotonic, monotonic)
    engine = F3FixtureEngine(*args, monotonic=monotonic, adapter=adapter, binding_check=check,
                             d11r=True, execution_fixture=True, **kwargs)
    # A and C fixtures construct their own journal. Prime the D11R gate on that
    # journal before attaching the scenario's fault sequence.
    tier = Path(tempfile.mkdtemp()) / "tier"
    if renew_on_d11:
        original = engine.check_feasibility
        def renew(stage, cash, equity):
            if stage != "D11R":
                return original(stage, cash, equity)
            engine.check_feasibility = original
            return engine.renew(home, previous, account, tier, cash, equity)
        engine.check_feasibility = renew
    else:
        engine.renew(home, previous, account, tier, "3000", "3000")

    def fake_socket_get(stop):
        wire = Mock()
        wire.getpeername.return_value = ("127.0.0.1", 443)
        wire.version.return_value = "TLSv1.2"
        wire.getpeercert.return_value = b"synthetic certificate"
        context = Mock()
        context.wrap_socket.return_value = wire
        def send(request):
            if not request.startswith(b"GET /v2/assets/BTC%2FUSD HTTP/1.1"):
                raise AssertionError("unexpected fixture request")
            body = fetch(stop)
            head = f"HTTP/1.1 200 OK\r\nContent-Length: {len(body)}\r\n\r\n".encode()
            wire.recv.side_effect = [head + body, b""]
        wire.sendall.side_effect = send
        with patch.object(transport.socket, "create_connection", return_value=wire):
            try:
                return transport.deadline_get("fixture.invalid", "/v2/assets/BTC%2FUSD", {}, stop,
                        resolver=lambda host, port: [("127.0.0.1", port)], ssl_context=context,
                        clock=monotonic, wall=monotonic)
            except (transport.DeadlineExceeded, transport.TransportFailure, transport.Refused) as exc:
                raise ValueError("fixture GET refused") from exc
    adapter.get = fake_socket_get
    adapter.sample = fetch
    ENGINES[id(engine.journal)] = engine
    return engine


ENGINES = {}


if __name__ == "__main__":
    a.OfflineEnvelopeEngine = build_engine
    for name in ("write_fixture_bundle", "verify_fixture_bundle", "verify_stage_d"):
        setattr(c, name, partial(getattr(c, name), f3=True))
    _export = c.export_stage_d
    c.export_stage_d = lambda journal, raw, out, **k: _export(
        journal, raw, out, f3=True, provenance=ENGINES[id(journal)].private_provenance)
    runner = unittest.TextTestRunner(verbosity=2)
    ar = runner.run(unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(cls)
                                       for cls in (a.Adv, a.AdvResidual)))
    a.OfflineEnvelopeEngine = partial(build_engine, renew_on_d11=True)
    cr = runner.run(unittest.defaultTestLoader.loadTestsFromTestCase(c.C8))
    raise SystemExit(not (ar.wasSuccessful() and cr.wasSuccessful()))
