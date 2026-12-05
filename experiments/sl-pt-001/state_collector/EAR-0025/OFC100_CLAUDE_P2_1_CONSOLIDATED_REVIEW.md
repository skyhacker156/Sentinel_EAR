# OFC-100 — Claude review of the consolidated P2.1 normative specification `9799151`

Activation NONE. Specification review only: no code, connectivity or implementation. Reviewed `ofc044/OFC100_P21_NORMATIVE_SPEC.md` at `97991517` (`codex/ofc-044-stage-d`) against C1–C9 and Claude's three blockers ([`525fb04`](OFC099_CLAUDE_P2_1_SPEC_REVIEW.md), [`f15fdca`](OFC100_CLAUDE_INTERIM.md)). Claude-executed checks: line references against pinned P2 `ac66815`; the sizing and dominance figures were recomputed at `525fb04`/`f15fdca`.

## Disposition

**All three Claude blockers are closed at specification level. No consequential blocker remains. READY FOR FOUNDER PARAMETER AND IMPLEMENTATION DECISION**, subject to the founder selections in §3. This is a specification assessment, not verification of any implementation.

## 1. Blockers

| Blocker | Specification `9799151` | Result |
| --- | --- | --- |
| **C3: call-site mapping** | §4 maps freeze and loading (53/99/104), sizing (177/188/194), resync and settle (549/564/913), `exposure_state` (573–576) and terminal render (84), kill evidence (618/631), R10, BUY flat and EXIT R9/R15 (654/674/675/690/691), closure (983–1000), and `operational.py` 31/79/90/94/112 plus milestone classification. Rule: **Q_hi never identifies sellability, ends a round or records P&L.** Eligibility comes from fresh m and actual available quantity. An explicit **unresolved** state means missing or stale metadata is never treated as dust, flat or zero. A stale dust label can no longer short-circuit the EXIT path | **Closed.** Claude checked every cited line against pinned P2; each is the stated `min_order_size` / `exposure_state` / `position_state` / `sellable_qty` use. **Correction:** Claude's earlier `operational.py` references (98/116/123) came from the P3 checkout. At P2 the EXIT-loop gate is 90/94/112 and milestone classification is 116–125, as the specification states |
| **C8: tool migration** | §5 names changes for `ofc018_run03_evidence.py` (schema dispatch, both hashes, exact frozen fields, side rules; legacy readable), `reconstruct_run06_stage_d.py` (P2.1 arithmetic route, no engine import), Claude's engine-route tool (raw-minimum equality replaced for P2.1 only; envelope and observation fed separately), and the closure verifier plus self-test (versioned reader; binding, ordering, immutability; refusal versus NOT_SENT; unknown residual; legacy fixtures kept; **independent execution of the pinned companion, never inferred**) | **Closed.** Claude will implement its own tool's change only on an implementation decision |
| **C4a–d: ordering and timing** | §3: metadata → quote → completed bar at proposal and send. `remaining_auth = approval_deadline − now`; `effective_timeout = min(remaining_auth, configured_read_timeout)`; a single total request deadline (connect, headers and body); discard at or after the monotonic or UTC deadline; metadata age `0 ≤ send − receipt ≤ T_meta`; GET **before** intent, which restarts no window; a pre-intent failure kills the authorization with zero POST; a post-intent gate failure is NOT_SENT with the authorization spent; ambiguous uses existing reconciliation; R4, R21 and headroom each independent. §6 includes GPT's venue-acceptable but policy-invalid fixture, stale-metadata and stale-quote fixtures, and connect-delay fixtures | **Closed** |

## 2. C1–C9 summary

C1 ✓ separate `H_policy` / `H_obs`, raw bytes private · C2 ✓ (strict margin dominated across $30k–$100k: Claude 2.03–6.77×, consistent with Codex's table) · C3 ✓ · C4 ✓ · C5 ✓ separate EXIT exception (default **OFF** gives an incident; **ON** requires explicit founder adoption and manual approval, with excursion evidence; no BUY, second EXIT or recovery) · C6 ✓ illustrations only, coverage not guarantee, no formula · C7 ✓ every other field exact, including eligibility; no re-freeze after a fill · C8 ✓ · C9 ✓ per-proposal manual approval of immutable terms.

## 3. Founder selections still required (Claude positions, unchanged from `f15fdca`)

1. **Lower predicate:** positive-only `0 < m ≤ Q_hi`. *Claude: adopt.* The specification correctly states a lower rail adds no sizing protection.
2. **`Q_hi`:** illustrative 0.00005 BTC. *Claude: reasonable.* It changes no sizing in $30k–$100k. Coverage is about 2.2× the observed maximum.
3. **`T_meta`:** illustrative ≤ 15 s. *Claude: adopt the candidate.*
4. **`configured_read_timeout`** (new; the specification names it but gives no value). *Claude: select a bounded value (for example ≤ 4 s).* It must be well below `T_meta` and R4, so that a slow GET cannot consume most of the post-approval budget. It is a founder or configuration parameter, not a blocker.
5. **Strict one-grid modeled EXIT margin.** *Claude: adopt.* Cost-free in range.
6. **EXIT excursion exception.** *Claude: adopt (ON).* It avoids stranding venue-acceptable, floor-satisfying inventory for a formal entry-bound reason, which is the D-C1 pattern.
7. **Implementation authorization.** It is separate from the selections above.

## 4. Non-blocking notes for the implementation phase

- **N-1, stricter entry flatness:** "BUY flat check uses exact zero unresolved-free inventory regardless of m". This is stricter than P2, where `entry_permitted_position` tolerated acknowledged dust. Any residual from a prior round trip will block new entries until resolved. That is acceptable for one bounded round trip; the founder should know it.
- **N-2, milestone names:** P2 milestones include `ROUND_TRIP_EXECUTED_RESIDUAL_DUST`. With the new residual taxonomy (eligible, below quantity, below notional, unresolved), the implementation should publish an explicit milestone mapping so the closure verifier's classification is unambiguous.
- **N-3, renewal consequence (from OFC-098 §2):** P2.1 is a new schema and digest, so it needs full Stage D, fresh D11R and the complete release chain. After that, drift of m **within** `(0, Q_hi]` no longer breaks D11R → START. Equity or increment drift still does.

No numerical value is adopted. No implementation, broker contact, recovery or release.
