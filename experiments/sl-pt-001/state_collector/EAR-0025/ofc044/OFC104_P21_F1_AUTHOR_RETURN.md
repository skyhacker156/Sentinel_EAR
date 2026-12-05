# OFC-104 P2.1 F-1 correction and author return

Activation NONE. Parent P2.1 499e97b27108e9762e8c36d0f02c734245f8cc57.
GPT index still lists OFC-103 / FD-102B bounded offline authorization.
Inspected Claude's nonauthor review and suite at
f53d288a60fa5a88de661b5d93de4f81a0e1bfaa and relayed Gemini review at
59b36fac1d191c9f675683eaa77c4bd30fb8ddd2.

## F-1 and proof

Before the fix, the fee-in-BTC test independently reproduced a change from
known sub-grid residual to METADATA_UNRESOLVED after 20 seconds. Failed
reconciliation also lacked the distinct INVENTORY_UNRESOLVED outcome.
The fix requires 0 < held BTC < the exact adopted grid increment, no
ambiguity/open reservation/halt, available quantity equal to held, a
current PASS reconciliation with identical quantity, and an attributable
observation matching the fixed adopted increment. That observation is a
historical grid basis only; it grants no authority to place an order.
A newer invalid or missing observation supplies no such proof. A failed
reconciliation, a later position-changing journal event or a grid-sized
balance cannot use the shortcut. Floor to the fixed grid before attempting
EXIT acquisition so a zero grid quantity cannot trigger futile retries.
Record the proof's reconciliation sequence, grid digest and exact
increment. The offline intent audit checks this proof and rejects a
re-chained false increment. Nonzero inventory blocks a new BUY throughout.

## F-2 state mapping

| Detailed taxonomy | Position/exposure mode | Closure implication |
| --- | --- | --- |
| EXACT_ZERO and resolved | FLAT | Existing exact-flat milestone and reconciliation requirements apply. |
| BELOW_QUANTITY_FLOOR, including proven sub-grid | DUST | Nonzero residual. If both legs filled, residual-dust milestone. No economic, operational-flat or accounting closure. |
| BELOW_NOTIONAL_FLOOR | UNRESOLVED | Known inventory with an explicit below-notional reason. Continue conservative incomplete milestone; no newly realized ROUND_CLOSED. |
| ELIGIBLE_RESIDUAL | SELLABLE | Open inventory, existing incomplete closure. |
| INVENTORY_UNRESOLVED / METADATA_UNRESOLVED / QUOTE_UNRESOLVED | UNRESOLVED | Unknown evidence or eligibility, preserve incident. |

F-3: a real provider would need cancellable total I/O. This candidate
remains synthetic only and does not change venue assumptions or FD-102A.

## Reproduction and results

Run in harness, Python 3.12 and credentials absent:

    python -B -m unittest discover -s tests_i -p test_ofc103_p21.py -v
    python -B -m unittest discover -s tests_i
    python -B -m unittest discover -s tests
    python -I -B /path/to/ofc041_run06_closure_verifier_selftest.py /path/to/candidate/harness

Codex author execution: 19/19 targeted, 395/395 intraday including targeted,
214/214 legacy, 11/11 historical P2 standalone closure. Codex executed
Claude's unchanged adversarial A1–A9, 9/9, and engine route PASS using the
published review files with matching SHA-256 pins. Those are executions by
the candidate author. Claude and GPT still need to verify the revised pin.

Changed files: p21.py (classification and evidence), p21_evidence.py
(proof audit), test_ofc103_p21.py (four focused tests), and this return.
No changes to authorization, policy fields, the transport or P2.

**C8 remains open.** These runs do not establish publication-grade Stage D
export or full closure migration for P2.1. The intent auditor now covers the
sub-grid proof, not full persisted terminal-outcome reconstruction. Track A
stays on HOLD and Track B stays offline. No operational release.
