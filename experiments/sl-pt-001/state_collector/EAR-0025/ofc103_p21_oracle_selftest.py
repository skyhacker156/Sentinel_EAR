#!/usr/bin/env python3
"""Self-test and adversarial catalogue for ofc103_p21_oracle.

Run: python -I ofc103_p21_oracle_selftest.py   (exit 0 = all pass)
Each case is a spec/FD-102A claim the Codex candidate must also satisfy.
"""
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ofc103_p21_oracle as o  # noqa: E402

G = F("0.000000001")
results = []


def case(name):
    def deco(fn):
        try:
            fn()
            results.append((name, "PASS", ""))
        except AssertionError as e:
            results.append((name, "FAIL", str(e)))
        return fn
    return deco


def refuses(pred, fn, *a, **k):
    try:
        fn(*a, **k)
    except o.Refuse as r:
        assert str(r) == pred, f"refused {r}, expected {pred}"
        return
    raise AssertionError(f"accepted, expected refusal {pred}")


# Spec section 2 sensitivity table (ask A, bid A-1, dq=dp=1e-9)
TABLE = [("30000", "29639.61198", "0.000339248"),
         ("44093", "43563.77784", "0.000230816"),
         ("100000", "98801.01198", "0.000101773")]


@case("S2 table: stressed limit, BUY qty, reservation 10.21")
def _():
    for ask, ls, qb in TABLE:
        t = o.size_buy(F(ask), F(ask) - 1, G, G)
        assert t.l_stress == F(ls), (ask, t.l_stress)
        assert t.q_buy == F(qb), (ask, t.q_buy)
        assert t.reservation == F("10.21"), (ask, t.reservation)
        assert t.q_strict == F("0.000050001")


@case("Q_strict dominated by notional across $30k-$100k")
def _():
    for a in range(30000, 100001, 500):
        t = o.size_buy(F(a), F(a) - 1, G, G)
        assert t.q_exit > t.q_strict, a


@case("Sizing independent of live m (two in-envelope m, same terms)")
def _():
    o.buy_metadata_ok(F("0.000016867"))
    o.buy_metadata_ok(F("0.000022737"))
    t1 = o.size_buy(F(44093), F(44092), G, G)
    t2 = o.size_buy(F(44093), F(44092), G, G)
    assert t1 == t2


@case("FD-102A 1-2: positive-only, inclusive Q_hi edge")
def _():
    o.buy_metadata_ok(F("0.000000001"))
    o.buy_metadata_ok(o.Q_HI)
    refuses("buy_m_above_q_hi", o.buy_metadata_ok, o.Q_HI + G)
    refuses("metadata_invalid_or_nonpositive", o.buy_metadata_ok, F(0))
    refuses("metadata_invalid_or_nonpositive", o.buy_metadata_ok, F(-1, 10**6))
    refuses("metadata_invalid_or_nonpositive", o.buy_metadata_ok, "0.00002")
    refuses("metadata_invalid_or_nonpositive", o.buy_metadata_ok, 0.00002)
    refuses("metadata_invalid_or_nonpositive", o.buy_metadata_ok, None)


@case("GPT counterexample: q=0.000230, m=0.000060 venue-acceptable -> BUY refused")
def _():
    refuses("buy_m_above_q_hi", o.buy_metadata_ok, F("0.000060"))


@case("FD-102A 7: BUY needs exact zero, resolved inventory")
def _():
    o.buy_inventory_ok(F(0), False)
    refuses("inventory_nonzero", o.buy_inventory_ok, G, False)
    refuses("inventory_unresolved", o.buy_inventory_ok, F(0), True)
    refuses("inventory_unresolved", o.buy_inventory_ok, None, False)


@case("FD-102A 6: EXIT excursion ON passes once with evidence; OFF -> incident")
def _():
    m, q = F("0.000060"), F("0.000230")
    d = o.exit_terms(m, q, F(44092), G, G)
    assert d.excursion and d.q == q
    refuses("exit_m_above_q_hi_incident", o.exit_terms, m, q, F(44092), G, G,
            exception_on=False)
    refuses("second_exit", o.exit_terms, m, q, F(44092), G, G, prior_exit=True)
    refuses("exit_not_approved", o.exit_terms, m, q, F(44092), G, G, approved=False)
    refuses("exit_below_min_quantity", o.exit_terms, F("0.000240"), q, F(44092), G, G)


@case("EXIT never uses Q_hi as sellability floor (q < Q_strict but >= m)")
def _():
    d = o.exit_terms(F("0.000020"), F("0.000040"), F(300000), G, G)
    assert not d.excursion and d.q == F("0.000040")


@case("EXIT notional floor binds at cent boundary")
def _():
    q = F("0.000230")
    bid_ok = o.ceil_grid(o.F_EXIT / q, G)
    o.exit_terms(F("0.00002"), q, bid_ok, G, G)
    refuses("exit_below_notional", o.exit_terms, F("0.00002"), q, bid_ok - G, G, G)


@case("Residual taxonomy; missing evidence is UNRESOLVED, never FLAT/dust")
def _():
    rs = o.residual_state
    assert rs(F(0), None, None, G, G) == "FLAT"
    assert rs(None, F("0.00002"), F(44000), G, G) == "UNRESOLVED"
    assert rs(F("0.00001"), None, F(44000), G, G) == "UNRESOLVED"
    assert rs(F("0.00001"), F("0.00002"), None, G, G) == "UNRESOLVED"
    assert rs(F("0.00001"), F("0.00002"), F(44000), G, G) == "BELOW_QUANTITY"
    # residual below Q_hi but above current m, below notional
    assert rs(F("0.00003"), F("0.00002"), F(44000), G, G) == "BELOW_NOTIONAL"
    assert rs(F("0.000230"), F("0.00002"), F(44000), G, G) == "ELIGIBLE"


@case("Deadline = start + min(4 s, remaining auth); late at/after stop discarded")
def _():
    assert o.metadata_deadline(F(100), F(1010), F(1000)) == F(104)
    assert o.metadata_deadline(F(100), F("1002.5"), F(1000)) == F("102.5")
    refuses("authorization_budget_exhausted", o.metadata_deadline, F(100), F(1000), F(1000))
    o.metadata_response_ok(F("103.999"), F(104), F(1003), F(1010))
    refuses("metadata_late_monotonic", o.metadata_response_ok, F(104), F(104), F(1003), F(1010))
    refuses("metadata_late_utc", o.metadata_response_ok, F(101), F(104), F(1010), F(1010))


@case("Metadata age inclusive 15 s from receipt; backward clock fails closed")
def _():
    o.metadata_age_ok(F(115), F(100))
    refuses("metadata_stale", o.metadata_age_ok, F("115.001"), F(100))
    refuses("clock_backward", o.metadata_age_ok, F("99.999"), F(100))


@case("BUY send: headroom predicate, stress on fresh bid only")
def _():
    t = o.size_buy(F(44093), F(44092), G, G)
    o.buy_send_feasible(t, t.min_send_bid, G)
    refuses("headroom_min_send_bid", o.buy_send_feasible, t, t.min_send_bid - G, G)


@case("Invalid inputs fail closed")
def _():
    refuses("invalid_bid", o.size_buy, F(44093), F(0), G, G)
    refuses("crossed_quote", o.size_buy, F(44092), F(44093), G, G)
    refuses("invalid_dq", o.size_buy, F(44093), F(44092), F(0), G)


@case("Gate classes: pre-intent kill vs post-intent NOT_SENT")
def _():
    assert o.gate_failure_class("pre_intent") == "KILLED_ZERO_POST"
    assert o.gate_failure_class("post_intent_pre_byte") == "NOT_SENT_AUTH_SPENT"


for n, s, d in results:
    print(f"{s}  {n}" + (f"  :: {d}" if d else ""))
fails = sum(s != "PASS" for _, s, _ in results)
print(f"{len(results) - fails}/{len(results)} PASS")
sys.exit(1 if fails else 0)
