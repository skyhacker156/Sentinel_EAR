# RT04 post-fill reconciliation: status for Codex delta review

2026-12-06. Activation NONE. Supplements `RT04_CLAUDE_RECONCILIATION.md` (commit `f975765`); changes none of its findings.
**The numerical reconciliation is NOT complete. There is no correction pin.**

| Item | Answer |
|---|---|
| Ledger cash/BTC at checkpoint | Held privately: last RECONCILE record of the RT04 range in the founder's `journal.jsonl`. Not seen by Claude. |
| Broker cash/BTC at the same checkpoint | **Not recorded by the candidate** (p21_paper.py:347-369 returns text only; lifecycle.py `reconcile` journals ledger values only). A later GET cannot recreate that checkpoint. |
| Signed delta, cash (ledger - broker) | UNKNOWN. Nonzero, per transcript. |
| Signed delta, BTC (ledger - broker) | UNKNOWN. Nonzero, per transcript. |
| Fee evidence | None held. Fee UNKNOWN, not inferred. |
| RT04 predecessor closure (RT03) | `82c23a83c7da76e25e65f10da839c6c802de063991ae7e645199c48a97d53ce1` |
| RT04 closure, predecessor for any exit | `8453cfd96b132ea11dcaa47ccc7f8fdc917cf51d6359537ba02b83a446a77b39` (founder-reported; file not seen by Claude) |
| Baseline pin | `760790b9cba94fe1cabaadd8e2d19ef3a5975724`, tree `fa3a97c8caa7089c27167c769a1354a1d90ce638` |
| **Correction pin** | **NONE.** RT04-X is proposed only; no build authority. |

## Exit arithmetic

Grid and minimum from the D11R projection in OFC-156 (2026-12-05; must be re-read before any exit): quantity and price
increments 0.000000001, minimum quantity 0.000022737 BTC. Adopted notional floor $10.03.

| Broker BTC (scenario, not observed) | On grid | Above minimum quantity | Lowest bid that meets $10.03 |
|---|---|---|---|
| 0.000220568 (gross bought) | yes, remainder 0 | yes, 9.70x | $45,473.505 |
| 0.000220016 (illustrative 25 bp less, floored) | yes, remainder 0 | yes, 9.67x | $45,587.594 |

Quantity does not block an exit in either scenario; the bid might. The current bid is not known here.

## What Codex can verify now

1. Cash tolerance after a BUY is exactly zero (p21_paper.py:337-369), and broker values are not journaled on refusal.
2. `derive_closure` returns NO_ENTRY for an exit-only attempt.
3. No command at `760790b` admits held BTC: `resume_authority`, P2.1 recovery refusal, FLAT admission.
4. The arithmetic above.

Not verifiable yet: deltas, fee, cause of the RT04 refusal, any correction.

## Evidence held privately by the founder

Paper state-root `journal.jsonl` and provenance folder; `start-rt04` closure and latency files; terminal transcript. Needed next: output
of `rt04_recon/rt04_extract.py` (offline), then one GET-only read under a founder release (FD-RECON-1, not issued).
