"""Mode A: OPERATIONAL_TEST runner. No crossover; one entry and one exit; smallest EXITABLE venue size.

Targets (dispatch I-2 §7): 120 s intended hold, 15 min target round trip, manual approval of the entry and of every
exit attempt. Timeout stops NEW ENTRIES only; exposure is never abandoned: exits keep being offered for approval
until the position is no longer EXPOSED, and AMBIGUOUS orders are queried by COID. No predictive claim.
"""
from .lifecycle import propose_entry, propose_exit, GovernanceRefusal, NS


def run_mode_a(engine, market, approve, hold_s=120, timeout_s=900, max_exit_attempts=10, query_wait_s=30):
    """approve(proposal) -> typed text ('APPROVE <id12>' approves; anything else declines)."""
    if engine.authority != "ACTIVE":
        raise GovernanceRefusal(["order authority SUSPENDED: run resume_authority() (authoritative reconciliation)"])
    pol, led, clk = engine.policy, engine.ledger, engine.clock
    start = clk(); log = []

    def resolve_all():
        for c in list(engine.ambiguous):
            for _ in range(pol.not_found_queries + 2):
                r = engine.resolve_ambiguous(c); log.append(("AMBIGUOUS_QUERY", c[-8:], r))
                if r != "PENDING":
                    break
                market.sleep(query_wait_s)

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
        return st

    entered = False
    if clk() - start < timeout_s * NS:
        st = attempt(propose_entry("OPERATIONAL_TEST", market.quote(), market.bar_t(), clk(), led.cash_available, pol))
        entered = bool(st and st.get("filled"))
    if entered:
        market.sleep(hold_s)
    tries = 0
    while led.position_state(pol.min_order_size) == "EXPOSED" and tries < max_exit_attempts and not engine.ambiguous:
        tries += 1
        attempt(propose_exit("OPERATIONAL_TEST", market.quote(), market.bar_t(), clk(), led.btc_available, pol,
                             "OPERATIONAL_EXIT"))
        if led.position_state(pol.min_order_size) == "EXPOSED":
            market.sleep(30)
    status = engine.closure()
    elapsed = (clk() - start) / NS
    return {"mode": "OPERATIONAL_TEST", "entered": entered, "log": log, "closure": status, "elapsed_s": elapsed,
            "within_target_15_min": elapsed <= timeout_s, "exit_attempts": tries,
            "claim": "operational verification only; no predictive or economic claim"}
