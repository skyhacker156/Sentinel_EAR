#!/usr/bin/env python3
"""OFC-117 F05 self-test (Claude-authored; author execution only). Emulates the Windows delayed refusal on any OS.
  1. The ORIGINAL v2 F05 assertion, run against the emulation, must fail exactly as on the founder's Windows run:
     DeadlineExceeded('connect') instead of TransportFailure(ConnectionRefusedError), within the budget.
  2. f05_diagnostic must report DELAYED_REFUSAL under the emulation, and UNEXPECTED when a connect succeeds.
  4. The full v2.1 matrix passes under the emulation, F05c recording outcome=deadline (about 25 s, needs openssl).
  5. Host independence (OFC-119): checks 1-2 repeated with the UNDERLYING stack itself made Windows-like; results
     must be identical, and the emulation must make zero real connects to a closed port.
OFC-119 correction: the d293de6 emulation probed closed ports with a real 50 ms connect, which on a Windows host
times out before the host's own delayed refusal (founder check 2: raw TIMEOUT ~0.05 s). The emulation now decides
"closed" with a bind probe and never connects to a closed port, so it is independent of the host's refusal timing.
Usage (from this directory): python -I -B f05_selftest.py      -> last line: F05 SELFTEST PASS 5/5
"""
import io
import os
import socket
import sys
import time
from contextlib import redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deadline_get as D  # noqa: E402
import f05_diagnostic as G  # noqa: E402

_real = socket.create_connection


REAL_CLOSED_CONNECTS = []


def _closed(addr):
    """True when nothing is bound to addr (the port can be bound here). Never sends a SYN."""
    probe = socket.socket()
    try:
        probe.bind(addr[:2])
        return True
    except OSError:
        return False
    finally:
        probe.close()


def windows_like(addr, timeout=None, *a, **k):
    """Closed loopback port on Windows: refusal reported only after ~2 s of SYN retransmission.
    Listening ports pass through to the real connect; closed ports never reach the host stack."""
    if not _closed(addr):
        return _real(addr, timeout=timeout, *a, **k)
    time.sleep(min(timeout if timeout is not None else 2.0, 2.0))
    if timeout is not None and timeout < 2.0:
        raise socket.timeout()
    raise ConnectionRefusedError(10061, "emulated delayed refusal")


def windows_host(addr, timeout=None, *a, **k):
    """Stand-in for a Windows HOST stack (used only by check 5): any real connect to a closed port is recorded."""
    if _closed(addr):
        REAL_CLOSED_CONNECTS.append(addr)
        time.sleep(min(timeout if timeout is not None else 2.0, 2.0))
        if timeout is not None and timeout < 2.0:
            raise socket.timeout()
        raise ConnectionRefusedError(10061, "host delayed refusal")
    return _orig(addr, timeout=timeout, *a, **k)


_orig = _real


def checks_1_2():
    """Returns (check1_ok, check1_text, check2_ok, check2_text)."""
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    with mock.patch.object(D.socket, "create_connection", windows_like):
        t0 = time.monotonic()
        try:
            D.deadline_get("paper-api.alpaca.markets", "/v2/assets/BTC%2FUSD", {}, time.monotonic_ns() + int(0.6e9),
                           port=port, resolver=lambda h, p: [("127.0.0.1", port)])
            got = "SUCCESS"
        except D.TransportFailure as e:
            got = f"TransportFailure:{e.kind}"
        except D.DeadlineExceeded as e:
            got = f"DeadlineExceeded:{e.stage}"
        el = time.monotonic() - t0
    c1 = got == "DeadlineExceeded:connect" and el < 0.72
    buf = io.StringIO()
    with mock.patch.object(socket, "create_connection", windows_like), redirect_stdout(buf):
        code = G.main()
    verdict = buf.getvalue().strip().splitlines()[-1]
    c2 = code == 0 and "DELAYED_REFUSAL" in verdict
    return c1, f"{got} elapsed={el:.3f}s", c2, f"exit={code} {verdict[:90]}"


def main():
    global _real
    ok = 0
    # 1. original v2 F05 semantics under emulation
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    with mock.patch.object(D.socket, "create_connection", windows_like):
        t0 = time.monotonic()
        try:
            D.deadline_get("paper-api.alpaca.markets", "/v2/assets/BTC%2FUSD", {}, time.monotonic_ns() + int(0.6e9),
                           port=port, resolver=lambda h, p: [("127.0.0.1", port)])
            got = "SUCCESS"
        except D.TransportFailure as e:
            got = f"TransportFailure:{e.kind}"
        except D.DeadlineExceeded as e:
            got = f"DeadlineExceeded:{e.stage}"
        el = time.monotonic() - t0
    reproduced = got == "DeadlineExceeded:connect" and el < 0.72
    print(f"1 original-F05 under emulation: {got} elapsed={el:.3f}s -> {'REPRODUCES founder failure' if reproduced else 'NOT reproduced'}")
    ok += reproduced
    # 2. diagnostic verdicts
    for label, patcher, want in (
            ("2 diagnostic under emulation", mock.patch.object(socket, "create_connection", windows_like), "DELAYED_REFUSAL"),
            ("3 diagnostic when connect succeeds", mock.patch.object(socket, "create_connection",
                                                                    side_effect=lambda *a, **k: mock.MagicMock()), "UNEXPECTED")):
        buf = io.StringIO()
        with patcher, redirect_stdout(buf):
            code = G.main()
        verdict = buf.getvalue().strip().splitlines()[-1]
        good = want in verdict and (code == 0) == (want != "UNEXPECTED")
        print(f"{label}: exit={code} {verdict[:90]} -> {'ok' if good else 'WRONG'}")
        ok += good
    # 4. full v2.1 matrix under the emulation (child process; patch applied before the tests import)
    import subprocess
    here = os.path.dirname(os.path.abspath(__file__))
    child = ("import sys, unittest; sys.path.insert(0, %r); import f05_selftest as S, socket; "
             "socket.create_connection = S.windows_like; import test_f3; "
             "r = unittest.main(module=test_f3, argv=['x'], exit=False, verbosity=1).result; "
             "sys.exit(0 if r.wasSuccessful() else 1)") % here
    res = subprocess.run([sys.executable, "-I", "-B", "-c", child], cwd=here, capture_output=True, text=True)
    out = res.stdout + res.stderr
    good = res.returncode == 0 and "Ran 39 tests" in out and "F05c platform outcome=deadline" in out
    line = next((l for l in out.splitlines() if l.startswith("Ran ")), "no run line")
    print(f"4 v2.1 matrix under emulation: exit={res.returncode} {line} "
          f"F05c={'deadline' if 'outcome=deadline' in out else 'other'} -> {'ok' if good else 'WRONG'}")
    ok += good
    # 5. host independence: make the underlying "real" stack Windows-like, repeat checks 1-2
    saved = _real
    _real = windows_host
    REAL_CLOSED_CONNECTS.clear()
    try:
        c1, t1, c2, t2 = checks_1_2()
    finally:
        _real = saved
    good = c1 and c2 and not REAL_CLOSED_CONNECTS
    print(f"5 host-independent (Windows-like host stack): [1] {t1} [2] {t2} real-closed-connects={len(REAL_CLOSED_CONNECTS)}"
          f" -> {'ok' if good else 'WRONG'}")
    ok += good
    print(f"F05 SELFTEST {'PASS' if ok == 5 else 'FAIL'} {ok}/5")
    return 0 if ok == 5 else 1


if __name__ == "__main__":
    sys.exit(main())
