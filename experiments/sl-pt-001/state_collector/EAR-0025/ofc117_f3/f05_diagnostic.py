#!/usr/bin/env python3
"""OFC-117 F05 diagnostic (Claude-authored; author execution only). Loopback only; no DNS, TLS, broker or credentials.

Establishes on the executing machine:
  R  raw socket connect to a closed 127.0.0.1 port, 10 s timeout, 3 trials: outcome class and time-to-refusal
  S  deadline_get with the test budget (0.6 s): outcome and elapsed (must stay < 0.72 s)
  L  deadline_get with a 5 s budget: outcome and elapsed (must stay < 5.12 s)
Verdict:
  F05 DIAGNOSIS: DELAYED_REFUSAL   refusal arrives after the 0.6 s budget; S = deadline, L = refused; deadline held
  F05 DIAGNOSIS: IMMEDIATE_REFUSAL refusal arrives within the budget; S = L = refused; deadline held
  F05 DIAGNOSIS: UNEXPECTED ...     anything else (exit code 2): stop and report
Usage (from this directory):  python -I -B f05_diagnostic.py
"""
import os
import platform
import socket
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deadline_get as D  # noqa: E402

B, SLACK = 0.6, 0.12


def closed_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def raw_trial():
    port = closed_port()
    t0 = time.monotonic()
    try:
        socket.create_connection(("127.0.0.1", port), timeout=10).close()
        return "CONNECTED", time.monotonic() - t0
    except ConnectionRefusedError:
        return "REFUSED", time.monotonic() - t0
    except socket.timeout:
        return "TIMEOUT", time.monotonic() - t0
    except OSError as e:
        return type(e).__name__, time.monotonic() - t0


def bounded(budget):
    port = closed_port()
    t0 = time.monotonic()
    try:
        D.deadline_get("paper-api.alpaca.markets", "/v2/assets/BTC%2FUSD", {}, time.monotonic_ns() + int(budget * 1e9),
                       port=port, resolver=lambda h, p: [("127.0.0.1", port)])
        return "SUCCESS", time.monotonic() - t0
    except D.TransportFailure as e:
        return f"refused:{e.kind}" if e.kind == "ConnectionRefusedError" else f"failure:{e}", time.monotonic() - t0
    except D.DeadlineExceeded as e:
        return f"deadline:{e.stage}", time.monotonic() - t0
    except Exception as e:  # noqa: BLE001
        return f"other:{type(e).__name__}", time.monotonic() - t0


def main():
    print(f"platform={platform.platform()} python={platform.python_version()} impl={platform.python_implementation()}")
    raws = [raw_trial() for _ in range(3)]
    for i, (o, t) in enumerate(raws, 1):
        print(f"R{i} raw outcome={o} elapsed={t:.3f}s")
    s_out, s_t = bounded(B)
    print(f"S  budget={B}s outcome={s_out} elapsed={s_t:.3f}s")
    l_out, l_t = bounded(5.0)
    print(f"L  budget=5.0s outcome={l_out} elapsed={l_t:.3f}s")
    refusal = [t for o, t in raws if o == "REFUSED"]
    held = s_t < B + SLACK and l_t < 5.0 + SLACK
    if len(refusal) == 3 and held:
        if min(refusal) > B and s_out == "deadline:connect" and l_out == "refused:ConnectionRefusedError":
            print(f"F05 DIAGNOSIS: DELAYED_REFUSAL (raw refusal {min(refusal):.3f}-{max(refusal):.3f}s > budget {B}s; deadline held)")
            return 0
        if max(refusal) < B and s_out == l_out == "refused:ConnectionRefusedError":
            print(f"F05 DIAGNOSIS: IMMEDIATE_REFUSAL (raw refusal <= {max(refusal):.3f}s; deadline held)")
            return 0
    print(f"F05 DIAGNOSIS: UNEXPECTED (raw={raws}, S={s_out}/{s_t:.3f}s, L={l_out}/{l_t:.3f}s, deadline_held={held})")
    return 2


if __name__ == "__main__":
    sys.exit(main())
