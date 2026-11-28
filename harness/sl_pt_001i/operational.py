"""Mode A: OPERATIONAL_TEST runner. No crossover required; one entry and one exit; minimum venue size.

Timing targets (dispatch §5): hold 1-5 min, full lifecycle within 15 min. The timeout stops NEW ENTRIES only;
it never abandons an unresolved order or exposure: exits keep being proposed (each needing approval) until flat,
and AMBIGUOUS orders are resolved by COID query. No predictive claim is made by this mode.
"""
from .lifecycle import propose_entry, propose_exit, GovernanceRefusal, NS


def run_mode_a(engine, market, approve, hold_s=120, timeout_s=900, max_exit_attempts=5):
    """market: object with quote() -> Quote, bar_t() -> int, sleep(seconds) advancing the (simulated) clock.
    approve: callable(proposal) -> typed approval text (the Founder's console input in real use)."""
    pol, led, clk = engine.policy, engine.ledger, engine.clock
    start = clk(); log = []

    def attempt(p):
        engine.record_proposal(p)
        try:
            a = engine.approve(p, approve(p))
        except GovernanceRefusal as e:
            log.append(("APPROVAL_REFUSED", e.failures)); return None
        try:
            coid = engine.execute(p, a, market.quote())
        except GovernanceRefusal as e:
            log.append(("KILLED", e.failures)); return None
        for c in list(engine.ambiguous):
            log.append(("AMBIGUOUS_RESOLUTION", engine.resolve_ambiguous(c)))
        st = engine.orders[coid]
        log.append((p.side, st.get("state"), st.get("outcome")))
        return st

    entered = False
    if clk() - start < timeout_s * NS:
        q = market.quote()
        st = attempt(propose_entry("OPERATIONAL_TEST", q, market.bar_t(), clk(), led.cash_available, pol))
        entered = bool(st and st.get("filled"))
    if entered:
        market.sleep(hold_s)
    tries = 0
    while led.held_btc >= pol.min_order_size and tries < max_exit_attempts:     # never abandon exposure
        tries += 1
        q = market.quote()
        attempt(propose_exit("OPERATIONAL_TEST", q, market.bar_t(), clk(), led.btc_available, pol, "OPERATIONAL_EXIT"))
        if led.held_btc >= pol.min_order_size:
            market.sleep(30)
    status = engine.closure()
    elapsed = (clk() - start) / NS
    return {"mode": "OPERATIONAL_TEST", "entered": entered, "log": log, "closure": status,
            "elapsed_s": elapsed, "within_15_min": elapsed <= timeout_s,
            "unresolved_exposure": "yes" if led.held_btc >= pol.min_order_size else "no",
            "claim": "operational verification only; no predictive or economic claim"}
