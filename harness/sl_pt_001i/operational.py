"""Mode A: OPERATIONAL_TEST runner. No crossover; one entry and one exit; smallest EXITABLE venue size.

Targets (dispatch I-2 §7): 120 s intended hold, 15 min target round trip, manual approval of the entry and of every
exit attempt. Timeout stops NEW ENTRIES only; exposure is never abandoned: exits keep being offered for approval
until the position is no longer SELLABLE, and AMBIGUOUS orders are queried by COID. No predictive claim.

I-3 (I2-G06): the milestone disposition is derived from filled quantity per side and the final exposure state:
NO_ENTRY / ENTRY_UNRESOLVED / ROUND_TRIP_COMPLETED (exact flat) / ROUND_TRIP_EXECUTED_RESIDUAL_DUST /
ROUND_TRIP_INCOMPLETE (I4-G03).
"""
from fractions import Fraction
from .broker import BrokerReadError
from .lifecycle import FirstContactPolicy, propose_entry, propose_exit, GovernanceRefusal, NS


def _aligned_exit_delay(now_ns, minimum_s):
    """Seconds until the first UTC minute's :05 at or after the minimum wait."""
    earliest_ns = now_ns + minimum_s * NS
    alignment_ns = (5 * NS - earliest_ns) % (60 * NS)
    return minimum_s + alignment_ns / NS


def run_mode_a(engine, market, approve, hold_s=120, timeout_s=900, max_exit_attempts=10, query_wait_s=30,
               fill_wait_s=5, max_entry_attempts=3, *, proposal_factory=None, manual_exit=None):
    """approve(proposal) -> typed text ('APPROVE <id12>' approves; anything else declines)."""
    if engine.authority != "ACTIVE":
        raise GovernanceRefusal(["order authority SUSPENDED: run resume_authority() (authoritative reconciliation)"])
    pol, led, clk = engine.policy, engine.ledger, engine.clock
    start = clk(); log = []; filled = {"BUY": Fraction(0), "EXIT": Fraction(0)}
    first_contact = isinstance(pol, FirstContactPolicy)
    if first_contact and not engine.recovery and engine.exposure_state() != "FLAT":
        raise GovernanceRefusal(["ordinary run requires flat, resolved starting state"])

    def resolve_all():
        """AMBIGUOUS orders are queried by COID; absence evidence is reported, never acted on (reservation held until
        the Founder records release_absent). SETTLING orders are re-read until fills equal the venue's filled_qty."""
        for c in list(engine.ambiguous):
            for _ in range(pol.not_found_queries + 2):
                r = engine.resolve_ambiguous(c); log.append(("AMBIGUOUS_QUERY", c[-8:], r))
                if r != "PENDING":
                    break
                market.sleep(query_wait_s)
        for c, st in list(engine.orders.items()):
            if first_contact:
                for _ in range(pol.fill_verify_attempts):
                    if st.get("state") not in ("OPEN", "SETTLING"):
                        break
                    market.sleep(fill_wait_s)
                    try:
                        result = engine.settle(c)
                    except BrokerReadError:
                        log.append(("ORDER_READ_PENDING", c[-8:]))
                    else:
                        log.append(("ACK_RECHECK", c[-8:], result))
                if st.get("state") in ("OPEN", "SETTLING"):
                    log.append(("ACK_RECHECK_EXHAUSTED", c[-8:], st["state"]))
                continue
            while st.get("state") == "SETTLING":
                market.sleep(fill_wait_s)
                r = engine.settle(c); log.append(("FILL_VERIFY", c[-8:], r))

    def attempt(p):
        engine.record_proposal(p)
        typed = approve(p)
        if typed is None or typed.strip() != p.approval_token:
            engine.decline(p); log.append((p.side, "DECLINED")); return None
        try:
            a = engine.approve(p, typed)
            coid = engine.execute(p, a, market.quote)
        except GovernanceRefusal as e:
            log.append((p.side, "REFUSED", e.failures)); return None
        resolve_all()
        st = engine.orders[coid]; log.append((p.side, st.get("state"), st.get("outcome")))
        filled[p.side] += Fraction(st.get("filled") or 0)
        return st

    entered, entry_tries = False, 0
    while not engine.recovery and not entered and entry_tries < max_entry_attempts and clk() - start < timeout_s * NS \
            and engine.exposure_state() == "FLAT":
        entry_tries += 1
        try:
            p = (proposal_factory("BUY") if proposal_factory is not None else
                 propose_entry("OPERATIONAL_TEST", market.quote(), market.bar_t(), clk(), led.cash_available, pol))
        except Exception as e:                                        # market data invalid: no proposal, no order
            log.append(("BUY", "NO_PROPOSAL", f"{type(e).__name__}: {e}")); market.sleep(10); continue
        st = attempt(p)
        entered = filled["BUY"] > 0
        if first_contact or (st is None and log and log[-1][1] == "DECLINED"):
            break                                                     # a Founder decline ends the entry phase
    align_exit = (first_contact and entered and not engine.recovery
                  and engine.exit_candidate() and not engine.ambiguous)
    if entered and manual_exit is None:
        market.sleep(_aligned_exit_delay(clk(), hold_s) if align_exit else hold_s)
    tries = 0
    while engine.exit_candidate() and tries < max_exit_attempts and not engine.ambiguous:
        if manual_exit is not None and not manual_exit():
            break
        tries += 1
        try:
            px = (proposal_factory("EXIT") if proposal_factory is not None else
                  propose_exit("OPERATIONAL_TEST", market.quote(), market.bar_t(), clk(), led.btc_available, pol,
                               "OPERATIONAL_EXIT"))
        except Exception as e:                                        # data invalid: retry, exposure not abandoned
            log.append(("EXIT", "NO_PROPOSAL", f"{type(e).__name__}: {e}"))
            if manual_exit is not None:
                print("No exit proposal. Returning to monitor. No order submitted.", type(e).__name__)
                continue
            if not align_exit:
                market.sleep(30)
            elif tries < max_exit_attempts:
                market.sleep(_aligned_exit_delay(clk(), 30))
            continue
        if first_contact and px.q * px.L < pol.exit_cost_floor:
            log.append(("EXIT", "RESIDUAL_BELOW_COST_FLOOR"))
            break
        status = attempt(px)
        if manual_exit is not None and status is None and log[-1][1] == "DECLINED":
            continue  # fresh S and fresh proposal required, never retry a submitted SELL
        if first_contact:
            break
        if engine.exit_candidate():
            market.sleep(30)
    status = engine.closure()
    elapsed = (clk() - start) / NS
    end = status["exposure_state"]
    if first_contact and filled["BUY"] == 0 and filled["EXIT"] > 0:
        disp = "RECOVERY_EXIT_RECONCILED" if end == "FLAT" and not status["reconciliation_failures"] else "RECOVERY_EXIT_INCOMPLETE"
    elif first_contact and filled["BUY"] == 0 and end in ("DUST", "SELLABLE"):
        disp = "ROUND_TRIP_INCOMPLETE"
    elif filled["BUY"] == 0 and end != "UNRESOLVED":
        disp = "NO_ENTRY"
    elif filled["BUY"] == 0:
        disp = "ENTRY_UNRESOLVED"
    elif filled["EXIT"] > 0 and end in ("FLAT", "DUST") and not engine.ambiguous and status["reconciliation_failures"]:
        disp = "ROUND_TRIP_EXECUTED_UNRECONCILED"                     # EAR-0024 (CX-03): never "completed" unreconciled
    elif filled["EXIT"] > 0 and end == "FLAT" and not engine.ambiguous:
        disp = "ROUND_TRIP_COMPLETED"                                 # exact flatness (I4-G03), reconciliation passed
    elif filled["EXIT"] > 0 and end == "DUST" and not engine.ambiguous:
        disp = "ROUND_TRIP_EXECUTED_RESIDUAL_DUST"                    # executed, NOT economically closed
    else:
        disp = "ROUND_TRIP_INCOMPLETE"
    return {"mode": "OPERATIONAL_TEST", "milestone": disp, "entered": entered,
            "filled_buy_btc": str(filled["BUY"]), "filled_exit_btc": str(filled["EXIT"]), "log": log, "closure": status, "elapsed_s": elapsed,
            "within_target_15_min": elapsed <= timeout_s, "exit_attempts": tries, "entry_attempts": entry_tries,
            "claim": "operational verification only; no predictive or economic claim"}
