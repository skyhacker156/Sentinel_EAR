# EAR-0024 | Independent verification preparation

**Disposition: HOLD D13. Activation: NONE.** This return freezes the original
counterexamples and adds runnable closure assertions. It is an independent
baseline return. Corrected-candidate verification remains pending publication
of an implementation pin.

- Examined implementation: `9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65`.
- Preserved independent evidence: `8fad951904959d7458b53e9de8e7109d6c54f4bb`.
- Claude's prior state collector: `5d5bea7099a0a7f3c713b3823011c7d8a896876b`.
- No credentials, broker connections, adoption, orders, or production edits.
  The checks use test fixtures with socket connection methods blocked.

## Baseline results and closure criteria

| Finding | Baseline evidence at the exact implementation | Candidate acceptance required |
| --- | --- | --- |
| CX-01 · P0 HOLD | An approval with one second remaining crosses expiry during three seconds of simulated connection setup, and the fake POST is emitted. | Zero request calls at the actual send boundary after expiry. Durable terminal outcome must show `NOT_SENT`, release the reservation, and require new approval. Fresh authorized POST remains possible in the positive control. |
| CX-02 · P0 HOLD | An unbound plausible preflight plus another synthetic paper account acquires active authority. A settled, same-invocation positive recovery creates no anchor and permits GENESIS against another account. Two roots independently acquire authority for one synthetic account. | One current preflight-to-account binding before side effects. Unknown/mismatched and unavailable identity fail closed, including GENESIS and recovery; valid recovery adds an anchor and remains usable for the same account. Competing roots refuse the second authority claim. No raw account identifier, account-derived value or secrets in exported evidence. Evaluate a legitimate same-account GENESIS path as well as the refusal cases. |
| CX-03 · P0 HOLD | Non-list order history yields completed closure. Capped history records a reconciliation failure but still reports a completed milestone. | Absent, malformed, and capped/incomplete history cannot yield successful reconciliation or a completed milestone. Verify valid bounded history still closes the positive control. |
| CX-04 · P1 OPEN | Engine approves a declined proposal; an unused authorization restores ACTIVE on restart. | Declined and prior-invocation unused authorizations cannot send or become active again. Durable consumed state remains one-use and unresolved intents remain recoverable. |
| CX-05 · P1 OPEN | Failed fill reads plus terminal zero release the reservation. A grossed-up quantity based on a non-grid minimum leaves zero sellable BTC at the assumed fee. | Do not release state from failed fill evidence. Confirm fresh complete zero-fill evidence can resolve a terminal zero and missing positive fills cannot release. Confirm min-exitable grossing up targets the first valid sell increment, including a fractional fee and off-grid venue minimum. |
| CX-06 · P1 HOLD D2 | The current policy is 3% of frozen verified equity. The synthetic $500 and $3,000 bases produce $15 and $90. | A proposed $15 ceiling is a founder choice. Keep the existing rule until explicit adoption and distinguish whichever amount governs the exact D2 pin. |
| CX-07 · P2 BACKLOG | The isolated window-filter mutant changes the bar count on an invalid report, while both paths refuse. | Preserve as nonblocking evidence backlog. |

These assertions are a negative test of specific transitions, not a
comprehensive broker or state-machine proof. In strict mode the assertion
runner rejects the baseline. Baseline mode succeeds only when all ten
expected defect signatures and all five controls appear. The candidate
may change private fixture APIs. Adapt only setup or observation to the
corrected interface, keeping the independent invariants, fault conditions,
receipted outcomes and scope. In particular, verify the closure fixture
really enters with an existing valid local binding before claiming the
second state root was refused. First-start rejection alone establishes
no positive continuity.

**Policy boundary.** The earlier private-binding proposal needs explicit
founder reconciliation with the prohibition on persistent account-derived
identifiers. The baseline tests adopt neither a persistent HMAC nor any
other mechanism. The candidate review must see what is actually persisted
and where, plus the amendment if its design needs one.

## Deterministic refusal evidence and Gemini F-04

**Provenance:** the founder's EAR-0024 dispatch relays the methodological
scope from EAR-0023-G. The original Gemini return was not available in the
pins examined, so no independent attribution of its precise text or any
additional concurrence is made.

The harness records zero synthetic POSTs and zero send intents on a
declined entry, and refusal records for wrong and expired input. An
approved synthetic BUY followed by a declined EXIT leaves held sellable
exposure and zero synthetic sell POSTs. The matched positive fixture
allows one approved fake BUY and one approved fake SELL with a reconciled
flat result. The paper-only live-host and cancel guards refuse before
transport, and D15 neither constructs order-capable transport nor sends
a POST even when presented with approval-like text. Those controls passed
for this baseline in the named scope. They are a check of deterministic
refusal and separation, with candidate control evidence and founder-operated
paper evidence still pending. They establish no financial edge, live-market
execution quality, or general correctness of governance.

## Reproduce

From the evidence checkout, use the existing socket-blocked suite runner
and the independent EAR-0024 checks against the exact detached or
archive-exported baseline. Use strict mode for a separately published
corrected implementation. Do not point the scripts at a moving branch tip.

```sh
python3 -B experiments/sl-pt-001/state_collector/EAR-0023/codex_reproduce_baseline.py <baseline> --suites
python3.13 -B experiments/sl-pt-001/state_collector/EAR-0023/codex_reproduce_baseline.py <baseline> --suites
python3 -B experiments/sl-pt-001/state_collector/EAR-0024/codex_closure_checks.py <baseline> --expect-baseline
python3.13 -B experiments/sl-pt-001/state_collector/EAR-0024/codex_closure_checks.py <baseline> --expect-baseline
python3 -B experiments/sl-pt-001/state_collector/EAR-0024/codex_closure_checks.py <corrected-candidate>
```

Python 3.12.14 and 3.13.5 both reproduced **214 legacy and 307 intraday**
passing tests on the baseline, ten defect signatures, and five passing
synthetic controls. Linux checks only. The corrected pin, corrected
independent test results, any necessary privacy amendment, Windows
validation and exact corrected execution commands remain pending.

[Baseline audit and EAR-0023 closure evidence](../EAR-0023/CODEX_RETURN.md)
· [Independent check source](codex_closure_checks.py)
· [Founder offline commands and evidence export rule](CODEX_FOUNDER_COMMANDS.md)
