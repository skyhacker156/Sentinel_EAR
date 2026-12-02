# EAR-0025 independent closure return

Current disposition and verified candidate pins are in [the OFC-001 return](CODEX_OFC_001_RETURN.md). This document preserves the earlier predecessor review.

**HOLD. Activation NONE.** The predecessor's four outstanding findings reproduced. The corrected implementation and Claude evidence pins are pending remote publication. This return publishes the independently executed predecessor evidence and the assertions for the corrected-candidate review. It does not establish EAR-0025 closure.

## Verified inputs

| Artifact | Exact pin |
| --- | --- |
| Previous implementation | `5b36b845f95f4130dc9e0bcea7f4fa007982326d` |
| Previous implementation tree | `adaf53992bbe8339be6e1b3056a007c983f3bd59` |
| Claude EAR-0024 evidence | `e0e11b25c7645d75365ba88c89ba571736173780` |
| Codex EAR-0024 closure | `d0b722d70cb2ef0bd79ff3b30c3d19dabd37f8c3` |
| Original independent acceptance | `152cc0130301daeb89fd04e238bcfac265a91db1` |
| Reviewed R20 Option B patch SHA-256 | `9c96fdadc1cb00390ae1561e44f2784b84a4bf17604ff90eef18fb9e9ae722f7` |
| EAR-0025 candidate commit, tree and author evidence commit | **PENDING** |

Exposure includes the founder's EAR-0025 dispatch, the pinned predecessor source and evidence, and independent synthetic runs. The EAR-0025 production source, author test evidence, Windows OS protection and actual broker behavior have yet to be examined. Gemini's original methodological return remains unavailable to this review. No author test count was used as independent evidence.

## Executed predecessor checks

Cloud Linux Python 3.12.14 and 3.13.5 each passed **214 legacy and 328 intraday tests**, the 15 original closure/control cases, and the targeted deterministic refusal, prior-intent replay and D15 isolation cases. The existing FR and EAR-0024 final suites again reproduced the expired transmission, equal-balance account substitution, concurrent roots, partial first-round history and duplicate half-fill recovery. Tests were socket-disabled and used synthetic broker responses. [Transcripts](transcripts)

The new `ear0025_order_falsifiers.py` ran 22 assertions on each Python. The predecessor-mode run matched all 22 expected observations. Strict mode flagged 10 predecessor differences and passed 12 controls. Strict mode checks the first-round path and calls out fixture setup failures explicitly. The published EAR-0024 assertions and their implementations are preserved. [New assertions](ear0025_order_falsifiers.py) · [Prior closure](https://github.com/skyhacker156/Sentinel_EAR/blob/d0b722d70cb2ef0bd79ff3b30c3d19dabd37f8c3/experiments/sl-pt-001/state_collector/EAR-0024/CODEX_CLOSURE_RETURN.md)

| Finding | Predecessor reproduction and corrected-candidate requirement |
| --- | --- |
| **CX-01 P0** | The first simulated POST write occurs after expiry when the HTTP serialization path is delayed after connect. The eligible control attempted one write, then a synthetic reset retained uncertainty, reservation and consumed authorization. Require expired zero-byte `NOT_SENT`, released reservation and fresh approval. Repeat slow connect, late serialization, freshness, clock-regression and budget cases. |
| **CX-02 P0** | A fresh, successfully attested D11 from account A opened GENESIS for account B with the same balances. Explicit re-registration and separate registry paths each allowed two ACTIVE roots. Require correct account and root continuity, positive restart and recovery controls, original refusals and the private-binding assertions in the gate matrix. |
| **CX-03 P0** | A fully executed two-leg fixture completed with a missing anchor, a substituted venue order ID, and a conflicting venue order ID for an existing COID. Positive complete history reached the same first-round reconciliation and completed. Require L3 failure, unreconciled outcome and entries disabled for all three defective histories, plus the original unavailable, invalid and capped-list checks. |
| **CX-05 P1** | Normal settlement accepted a missing fill activity ID and an ID collision with changed price. Recovery accepted missing-ID evidence, two copies of one half fill and conflicting halves with one ID. On the positive side, recovery refused an identical replay of a complete fill, which should deduplicate. Require unique valid quantities, refusal of conflicts or missing identity, and unresolved exposure or retained reservations on deficient evidence. Preserve verified zero, unique full, identical duplicate full and two distinct half-fill controls across both paths. |

The new CX-03 and CX-05 cases exercise the same dispatched invariants before first-round classification or recovery. They do not add a strategy or execution stage. The minimal corrections are validated anchor identity and coverage in L3 and common fill activity validation across normal settlement and recovery.

## Founder decisions and next review

FD-1 adopts Option B, `min($15, 3% of verified equity)`. The predecessor still uses Option A. The previously isolated Option B patch and its hash are verified as inputs. The EAR-0025 integrated formula and fresh D11 digest require independent verification on the new pin. D2 adoption is a distinct founder action.

FD-2 adopts the exact private HMAC exception in the founder dispatch. The review will check both mechanism and custody. A synthetic privacy-positive control must reach usable private binding acceptance, and wrong-account, corrupted-state, root and restart cases must exercise the same interface. Mocking a platform primitive can verify failure handling and call shape. Native Windows protection requires Windows evidence. The earlier equivalent sizing-loop mutant remains accepted P2 and the full mutation campaign is outside this release gate.

The expected remote branch is `claude/ear-0025-bounded-closure`. As soon as both pins are available, fetch and verify the exact implementation/tree and author evidence, review the actual authority and platform interfaces, adapt fixture plumbing where necessary and independently run the original and new assertions and full suites. Baseline-only Windows reproduction is available below. Connected stages await the corrected candidate and independent closure. [Founder commands](FOUNDER_COMMANDS_VERIFIED.md) · [Gate matrix](FIRST_TRADE_GATE_MATRIX.md)
