# OFC-107 — Shortest compliant P2.1 operational renewal: runbook draft

**Draft plan (Claude, author-generated). Not executable today, and not a release.** No P2.1 operational entry point exists until F-3 is implemented and verified: the engine refuses non-stub brokers and `mode_a` has no P2.1 branch. Exact Windows PowerShell 5.1 commands will be written against the verified F-3 pin, following the self-contained S0–S7 style of `OFC082_TRACK_A_P2_PATHWAY_B_RUNBOOK.md`. Activation NONE.

## What P2.1 shortens

| P2 failure mode | P2.1 effect |
| --- | --- |
| Step F digest mismatch from `min_order_size` drift (R-B1..R-B5 consumed) | m is no longer frozen. Any m in (0, 0.00005] keeps H_policy unchanged, so drift alone no longer forces Stage D re-runs between D11R and START |
| Equity drift | **Unchanged:** R7/R8/R12/R20 are equity-derived. Hold equity steady (no paper activity) between D11R and START |
| Increment change | **Unchanged:** this is a STOP that needs a full Stage D |

## Gate sequence (one pass; each gate is a separate founder release unless stated)

| # | Gate | Inputs | Pass condition | Stop condition |
| --- | --- | --- | --- | --- |
| 0 | **Engineering preconditions** (no founder release) | Verified P2.1 pin with F-3 implemented; Claude and GPT independent reviews; GPT exact-pin execution of the candidate and of Claude's tools | All suites pass; F-3 V1–V4 pass; reviews published | Any open consequential finding |
| 1 | **F-3 implementation authorization** (founder) | §6 of the F-3 design | Recorded decision | — |
| 2 | **V5 read-only metadata check** (founder release) | Operator Windows machine; read-only client | Asset GET within the total deadline; provenance fields present; 0 < m ≤ 0.00005 | m > Q_hi, increment change, timeout |
| 3 | **D11R** (founder) | Live read-only account, asset and quote | P2.1 policy frozen; Tier 2 export `P21_D11_TIER2` plus manifest published | Not flat; open orders; m outside envelope |
| 4 | **Stage D** (no founder release; three independent routes) | Tier 2 export | Codex `p21_stage_d verify`; Claude `ofc103_p21_engine_route` (adapted to the export); GPT independent arithmetic, **all equal** | Any mismatch |
| 5 | **D2R policy adoption** (founder) | Stage D results | H_policy adopted exactly | — |
| 6 | **D15R smoke** (founder) | Adopted digest | Smoke folder closes, verified by the P2.1 closure verifiers (Codex `p21_closure` and Claude `ofc107_p21_closure_verifier`) | Any verifier FAIL |
| 7 | **Step F plus D13 and pre-START** (founder; may be one sitting) | Fresh read-only observation | Fresh policy fields equal the adopted ones (m may differ inside the envelope); equity unchanged; increments unchanged | Equity or increment drift → back to gate 3 |
| 8 | **Run: one governed round trip** (founder approves BUY and EXIT individually) | — | Sole BUY, then sole EXIT. Excursion EXIT is allowed only per FD-102A item 6 | Any refusal is final for that authorization; no re-entry, no second EXIT, no recovery |
| 9 | **S7 closure** (no founder release) | Persisted bundle | Both closure verifiers agree on the disposition; manifest digest committed to the repo (external anchor); private bundle retained | UNRESOLVED → incident procedure, not recovery |

**Minimum founder interactions:** gates 1, 2, 3, 5, 6, 7 and 8 (7 may share a session with 8). Gate 0 is the engineering critical path: F-3 implementation, then three-way review.

## Unchanged invariants (checked at every gate)

- Alpaca Paper only; BTC/USD only; limit IOC only.
- Individual manual BUY and EXIT approvals.
- No automatic orders, top-ups or re-entry.
- No silent waivers.
- No live money.
- FD-102A parameters exact: Q_hi 0.000050, T_meta 15 s, timeout 4 s clipped, strict one-grid margin, EXIT excursion ON, positive-only predicate, exact-zero BUY inventory.
- 20 bp headroom, 1% stress, $10.03 floors, R4/R21/delta_send unchanged.
