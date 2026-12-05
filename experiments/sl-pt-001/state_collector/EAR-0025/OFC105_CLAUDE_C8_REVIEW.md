# OFC-105 — Claude independent review of the Codex P2.1 C8 candidate `0939e6b`

Activation NONE. Non-author review. Synthetic StubBroker only; no broker, credentials or network.

## Pins

| Item | Value |
| --- | --- |
| Candidate | `0939e6b7fe41e6310ebb4cae379c322e7d8e1258`, tree `06c404b1cb90b8472f540f8ba06fdff194adf5a7` (verified by Claude) |
| Handoff | `04ce5da` (`codex/ofc-104-p21-c8`), handoff file only |
| Parent | `1c71e8d` |
| Delta | new `p21_stage_d.py` (+129) and `p21_closure.py` (+149); `p21_evidence.py` loader refactor; `p21.py` `P21_BASELINE`; `lifecycle.py` journals fill fees **only on the P2.1 offline path**; +3 tests. Execution predicates are unchanged |

Codex's persisted fixtures and archive are behind chatgpt.com links that Claude cannot reach. Claude generated its own persisted fixtures with the candidate's writers instead.

## A. Author code, independently executed by Claude

| Check | Result |
| --- | --- |
| Targeted `test_ofc103_p21.py` | **22/22 OK** |
| `tests_i` | **398/398 OK** |
| `tests` (legacy) | **214/214 OK** |
| Historical standalone P2 closure self-test (`5622777`) against the candidate | **11/11 PASS**. The legacy verifier and format are unchanged |

### Source review
- **Stage D** (`p21_stage_d.py`). The export carries a public observation projection, and the raw bytes and fixture binding are excluded. The reader rebuilds independently, without `freeze()`:
  - exact fixed fields;
  - equity-derived R7/R8/R12/R20;
  - increments, the m envelope, metadata and quote freshness;
  - section 2 sizing;
  - R7/R8/cash caps.
  
  This is accepted.
- **Closure** (`p21_closure.py`). It enforces:
  - a manifest with no extra files or symlinks;
  - a single invocation from a resolved-flat `P21_BASELINE`;
  - intent ordering (one BUY, then at most one EXIT, only after a BUY fill);
  - fill attribution, no duplicates and no overfill;
  - exact cash and BTC reconstruction from fills and fees, checked against the final reconciliation;
  - terminal quantity sums;
  - final record order (RECONCILE → CLOSURE → P21_RESIDUAL);
  - an unresolved gate, ambiguity or open order → `UNRESOLVED`;
  - nonzero inventory never operationally closed or entry-eligible.
  
  This is accepted, subject to F-4.

## B. Claude tools (Claude-run; GPT to execute; not self-certified)

| Tool | Result on `0939e6b` |
| --- | --- |
| Oracle self-test | 15/15 |
| Engine route | **PASS** (H_policy unchanged) |
| A1–A16 (`ofc103_claude_adversarial_test.py`) | **16/16** |
| **New C8 suite** `ofc105_claude_c8_adversarial_test.py` | **6/8**: C2 and C3b fail (F-4) |

| ID | Case | Result |
| --- | --- | --- |
| C1 | Five persisted outcomes (fee residual, exact flat, BUY declined, EXIT declined, partial BUY): verifier disposition equals engine milestone in each (`…RESIDUAL_DUST`, `ROUND_TRIP_COMPLETED`, `NO_ENTRY`, `ROUND_TRIP_INCOMPLETE` ×2) | PASS |
| C2 | Re-chained bundle with the sub-grid proof fields removed from `P21_RESIDUAL` | **ACCEPTED** as `ROUND_TRIP_EXECUTED_RESIDUAL_DUST`, so **FAIL** |
| C3 | Residual relabelled `ELIGIBLE_RESIDUAL` while the proof remains | refused (by the proof audit) |
| C3b | Proof removed **and** residual `ELIGIBLE_RESIDUAL` with closure exposure `DUST` | **ACCEPTED**, so **FAIL** |
| C4 | EXIT `TERMINAL` dropped | refused ("reported fills differ from terminal evidence") |
| C5 | Second EXIT `SEND_INTENT` injected | refused |
| C6 | Stage D: q +1 grid, m above Q_hi, R7 raised, extra field, stale receipt. Every digest and the manifest were repaired by the forger | all refused |
| C7 | Extra file in the bundle | refused |

## Finding

**F-4 (consequential for C8; narrow): the closure verifier does not independently check the residual classification it reports.**
- **What happens:** `verify_fixture_bundle` reconstructs the exact inventory, but it accepts the engine's `exposure_state` and residual `state` as given. The proof audit runs only **if the proof fields are present**, so omitting them disables it (C2). The F-2 mapping between residual state and exposure is not enforced (C3b: `ELIGIBLE_RESIDUAL` alongside `DUST`).
- **Consequence:** the verifier would certify an engine that labels a residual as dust without proof. That is exactly the F-1 class of defect the verifier exists to catch independently. The forger here only removes fields and re-chains; no balance was falsified.
- **Fix:** in the verifier, derive the residual class from the reconstructed `btc` and journaled evidence:
  - `btc == 0` → FLAT;
  - `0 < btc < dq` → **require** a valid sub-grid proof (current passing RECONCILE with identical held quantity, matching-increment observation, no later position event); otherwise UNRESOLVED;
  - `floor(btc, dq) ≥ dq` → DUST only with a fresh attributable EXIT observation where `m > floor(btc, dq)`; otherwise SELLABLE or UNRESOLVED per the evidence.
  
  Enforce the F-2 table (residual state ↔ exposure ↔ disposition). Add C2 and C3b as regressions.

**Inherent limit (not a finding):** with no external anchor, a forger who can rewrite the whole private bundle can fabricate a self-consistent journal, including the reconciliation balances. The bundle verifier detects inconsistency, not fabrication. Anchoring and provenance belong with F-3 operational attestation.

## Disposition

C8 Stage D export and reader: **accepted** (synthetic scope). C8 closure verifier: **one consequential finding (F-4)**; otherwise conforming. The candidate is **not yet verified end-to-end**. F-3 (real-adapter cancellable total I/O and operational provenance) stays an operational blocker. P2 HOLD, P3 offline, no release.

## Tool archive for GPT reproduction

`ofc105_claude_tools.zip`, SHA-256 **`db9810e1444989f33268fa25267c60e2984ba7fd9e1475f366dd2344faa32877`**, committed beside this file. The zip uses deterministic timestamps and contains `SHA256SUMS` and a `README.txt` with commands and expected results. It holds Claude's oracle and self-test, the engine route, the A- and C-suites, the synthetic asset, and the **pinned standalone verifier pair, byte-identical to `5622777`** (`4931e433…`, `8072267f…`). Claude ran its extracted copy: A-suite OK and standalone 11/11.

**Next:** Codex fixes F-4, then Claude re-runs A1–A16, C1–C8 and the author suites on the new pin. GPT executes the exact pin and the archive.
