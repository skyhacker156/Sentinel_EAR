#!/usr/bin/env python3
"""OFC-103 — Claude independent P2.1 arithmetic and predicate oracle.

Derived only from the consolidated spec 9799151 (sections 1-3), FD-102A
(774197c) and the OFC-102 timing clarification. No engine import, no
network, no credentials. Exact rational arithmetic (fractions.Fraction).

Purpose: a reference to test the Codex P2.1 candidate against once it is
published. It is a review instrument, not an implementation, and it is
not self-certified: GPT executes it independently (OFC-103).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction as F

# FD-102A adopted engineering parameters
Q_HI = F("0.000050")          # inclusive BUY metadata ceiling (BTC)
T_META = F(15)                # seconds, complete valid receipt -> wire
READ_TIMEOUT = F(4)           # configured total metadata request timeout
# Preserved P2 parameters
H = F(20, 10000)              # 20 bp proposal headroom
S = F(1, 100)                 # 1% modeled EXIT stress
FEE = F(25, 10000)            # 0.25% fee buffer
F_BUY = F("10.03")
F_EXIT = F("10.03")


def ceil_grid(x: F, g: F) -> F:
    return math.ceil(x / g) * g


def floor_grid(x: F, g: F) -> F:
    return math.floor(x / g) * g


def ceil_cent(x: F) -> F:
    return ceil_grid(x, F(1, 100))


class Refuse(Exception):
    """Fail closed; carries the refused predicate name."""


@dataclass(frozen=True)
class BuyTerms:
    l_buy: F
    l_stress: F
    q_strict: F
    q_exit: F
    q_buy: F
    q_net: F
    reservation: F
    min_send_bid: F


def size_buy(ask: F, bid: F, dq: F, dp: F, q_hi: F = Q_HI) -> BuyTerms:
    """Spec section 2 proposal sizing. Sizing never uses live m."""
    for name, v in (("ask", ask), ("bid", bid), ("dq", dq), ("dp", dp), ("q_hi", q_hi)):
        if not isinstance(v, F) or v <= 0:
            raise Refuse(f"invalid_{name}")
    if bid > ask:
        raise Refuse("crossed_quote")
    l_buy = ceil_grid(ask, dp)
    l_stress = floor_grid(bid * (1 - H) * (1 - S), dp)
    if l_stress <= 0:
        raise Refuse("l_stress_nonpositive")
    q_strict = floor_grid(q_hi, dq) + dq
    q_exit = max(q_strict, ceil_grid(F_EXIT / l_stress, dq))
    q_buy = ceil_grid(max(q_hi, F_BUY / l_buy, q_exit / (1 - FEE)), dq)
    q_net = floor_grid(q_buy * (1 - FEE), dq)
    if q_net < q_exit or q_net * l_stress < F_EXIT:
        raise Refuse("modeled_exit_infeasible")
    if q_buy * l_buy < F_BUY:
        raise Refuse("buy_notional_floor")
    reservation = ceil_cent(q_buy * l_buy * (1 + FEE))
    min_send_bid = bid * (1 - H)  # exact, as P2 lifecycle.py:86-87
    return BuyTerms(l_buy, l_stress, q_strict, q_exit, q_buy, q_net,
                    reservation, min_send_bid)


def buy_send_feasible(t: BuyTerms, fresh_bid: F, dp: F) -> None:
    """At BUY send: fresh bid vs immutable min send bid; 1% stress on the
    fresh bid only (headroom not applied twice); EXIT feasibility from the
    approved quantity."""
    if fresh_bid < t.min_send_bid:
        raise Refuse("headroom_min_send_bid")
    l_stress_send = floor_grid(fresh_bid * (1 - S), dp)
    if l_stress_send <= 0 or t.q_net < t.q_exit or t.q_net * l_stress_send < F_EXIT:
        raise Refuse("send_modeled_exit_infeasible")


def m_valid(m) -> F:
    if not isinstance(m, F) or m <= 0:
        raise Refuse("metadata_invalid_or_nonpositive")
    return m


def buy_metadata_ok(m, q_hi: F = Q_HI) -> None:
    """FD-102A 1-2: positive-only lower predicate, inclusive upper edge."""
    if m_valid(m) > q_hi:
        raise Refuse("buy_m_above_q_hi")


def buy_inventory_ok(inventory: F | None, unresolved: bool) -> None:
    """FD-102A 7: exact reconciled zero and no unresolved state."""
    if unresolved or inventory is None:
        raise Refuse("inventory_unresolved")
    if inventory != 0:
        raise Refuse("inventory_nonzero")


@dataclass(frozen=True)
class ExitDecision:
    q: F
    limit: F
    excursion: bool


def exit_terms(m, available: F | None, bid: F, dq: F, dp: F, *,
               exception_on: bool = True, approved: bool = True,
               prior_exit: bool = False, q_hi: F = Q_HI) -> ExitDecision:
    """FD-102A 6 plus spec section 2 actual EXIT. Q_hi is never an actual
    sellability floor; fresh m and available inventory govern."""
    if prior_exit:
        raise Refuse("second_exit")
    if not approved:
        raise Refuse("exit_not_approved")
    m = m_valid(m)
    if available is None:
        raise Refuse("inventory_unresolved")
    q = floor_grid(available, dq)  # modeled fee not debited again
    excursion = m > q_hi
    if excursion and not exception_on:
        raise Refuse("exit_m_above_q_hi_incident")
    if q < m:
        raise Refuse("exit_below_min_quantity")
    limit = floor_grid(bid, dp)
    if limit <= 0 or q * limit < F_EXIT:
        raise Refuse("exit_below_notional")
    return ExitDecision(q, limit, excursion)


def residual_state(inventory: F | None, m, bid: F | None, dq: F, dp: F) -> str:
    """Residual taxonomy: FLAT, ELIGIBLE, BELOW_QUANTITY, BELOW_NOTIONAL,
    UNRESOLVED. Missing evidence never becomes dust, flat or zero."""
    if inventory is None:
        return "UNRESOLVED"
    if inventory == 0:
        return "FLAT"
    if not isinstance(m, F) or m <= 0 or bid is None or bid <= 0:
        return "UNRESOLVED"
    q = floor_grid(inventory, dq)
    if q < m:
        return "BELOW_QUANTITY"
    if q * floor_grid(bid, dp) < F_EXIT:
        return "BELOW_NOTIONAL"
    return "ELIGIBLE"


def metadata_deadline(request_start_mono: F, approval_deadline_utc: F,
                      utc_now: F, timeout: F = READ_TIMEOUT) -> F:
    """OFC-102 clarification: effective_stop = start + min(4 s, remaining)."""
    remaining = approval_deadline_utc - utc_now
    if remaining <= 0:
        raise Refuse("authorization_budget_exhausted")
    return request_start_mono + min(timeout, remaining)


def metadata_response_ok(complete_mono: F, effective_stop_mono: F,
                         complete_utc: F, approval_deadline_utc: F) -> None:
    if complete_mono >= effective_stop_mono:
        raise Refuse("metadata_late_monotonic")
    if complete_utc >= approval_deadline_utc:
        raise Refuse("metadata_late_utc")


def metadata_age_ok(send_mono: F, received_mono: F, t_meta: F = T_META) -> None:
    age = send_mono - received_mono
    if age < 0:
        raise Refuse("clock_backward")
    if age > t_meta:
        raise Refuse("metadata_stale")


def gate_failure_class(stage: str) -> str:
    """Pre-intent failure kills authorization with zero POST; post-intent
    failure before any request byte is NOT_SENT with authorization spent."""
    return {"pre_intent": "KILLED_ZERO_POST",
            "post_intent_pre_byte": "NOT_SENT_AUTH_SPENT"}[stage]
