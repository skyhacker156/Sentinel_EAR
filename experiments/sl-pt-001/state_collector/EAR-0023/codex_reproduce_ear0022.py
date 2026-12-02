"""Additional EAR-0022 account/history checks. Synthetic only."""
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace
import socket
import sys
import tempfile

def deny(*args, **kwargs):
    raise AssertionError("network disabled")

def main():
    socket.create_connection = socket.socket.connect = socket.socket.connect_ex = deny
    harness = Path(sys.argv[1]).resolve() / "harness"
    sys.path[:0] = [str(harness), str(harness / "tests_i")]
    from helpers import make
    from test_i4_execution import go
    from sl_pt_001i.lifecycle import Engine, GovernanceRefusal
    from sl_pt_001i.mode_a import build_engine, release_lock
    from sl_pt_001i.journal import Journal
    from sl_pt_001i.ledger import Ledger
    from sl_pt_001i import preflight

    first, venue_a, clock, market, _ = make()
    _, venue_b, _, _, _ = make()
    coid, *_ = go(first, market)
    assert coid in first.continuity_anchors()
    replacement = Engine(Ledger(Fraction(0)), Journal(first.journal.path), venue_b,
                         first.policy, clock, market.bar_t)
    try:
        replacement.resume_authority()
    except GovernanceRefusal as exc:
        assert "account continuity not established" in str(exc.failures)
    else:
        raise AssertionError("normal acknowledged order did not bind history")
    print("N1: normal ACK anchor refuses substituted account on restart")

    first, venue_a, clock, market, _ = make(default="timeout_accepted")
    coid, *_ = go(first, market)
    assert coid in first.ambiguous and first.resolve_ambiguous(coid) == "FOUND"
    assert first.journal.of_type("TERMINAL") and not first.continuity_anchors()
    replacement = Engine(Ledger(Fraction(0)), Journal(first.journal.path), venue_b,
                         first.policy, clock, market.bar_t)
    replacement.resume_authority()
    assert replacement.journal.of_type("CONTINUITY")[-1]["body"]["status"] == "GENESIS"
    print("N2: positive same-invocation recovery creates no anchor; another account resumes as GENESIS")

    _, unused, _, market, _ = make()
    with tempfile.TemporaryDirectory() as tmp:
        first = build_engine(first.policy, unused, market, str(Path(tmp) / "one"), lock=True)
        second = build_engine(first.policy, unused, market, str(Path(tmp) / "two"), lock=True)
        try:
            assert first.authority == second.authority == "ACTIVE"
        finally:
            release_lock(first.lock_path)
            release_lock(second.lock_path)
    print("N3: two different state roots on the same account both acquire GENESIS locks")

    # An out-of-window bar passes acquisition but invalidates completeness.
    # Isolate the author's one-line mutant and compare its invalid-state evidence.
    start = "2026-11-29T00:00:00Z"
    end = "2026-11-29T00:01:00Z"
    t = preflight.parse_rfc3339_ns(start)
    symbol = "BTC/USD"
    bar = {"o": 100, "h": 110, "l": 90, "c": 100, "v": 1}
    captured = {"bars": {symbol: [dict(bar, t_ns=t), dict(bar, t_ns=t-60_000_000_000)]},
                "conflicts": [], "invalid": []}
    scan = {"interval": [start, end], "timing": {"information_cutoff_ns": str(t)},
            "scan": {"population": [{"symbol": symbol, "metrics": {"rv30_bps": 1}}]}}
    preflight._fetch_bars = lambda *args: (captured, "COMPLETE")
    original = preflight.retro_volatility(SimpleNamespace(responses=[]), scan, symbol, t)
    path = Path(preflight.__file__)
    source = path.read_text(encoding="utf-8")
    expression = 'if start <= b["t_ns"] < end}'
    assert source.count(expression) == 1
    namespace = dict(vars(preflight))
    exec(compile(source.replace(expression, 'if True}'), str(path), "exec"), namespace)
    namespace["_fetch_bars"] = preflight._fetch_bars
    mutant = namespace["retro_volatility"](SimpleNamespace(responses=[]), scan, symbol, t)
    assert original["result"] == mutant["result"] == "RETRIEVAL_INVALID"
    assert (original["bars_retrieved"], mutant["bars_retrieved"]) == (1, 2)
    print("N4: window-filter mutant changes invalid evidence count from 1 to 2; still refuses")

if __name__ == "__main__":
    main()
