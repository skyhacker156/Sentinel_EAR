## 1. Evidence Exposure Record

* **Supplied Empirical Evidence:** One governed BTC/USD paper round trip (RT04 / RT04-X, December 6, 2026) with opening cash `$3,000.00`, BUY `0.000220568` BTC at `$46,169.75` (gross cost `$10.183569418`), post-BUY broker cash `$2,989.82` and broker BTC `0.000220016`, SELL `0.000220016` BTC at `$46,581.72` (gross proceeds `$10.24872370752`), final broker cash `$3,000.04` (`+$0.04` net), and post-SELL unattributed cash shortfall `$0.02872370752`. No positive attributable venue fee evidence is supplied (`certified = no`).
* **Author-Reported Code Findings:** Claude's source inspection of the existing repository (findings 1–11), including entry sizing `floor(q * (1 - 0.0025))` to BTC increment, unrounded `0.0025 * q` reconciliation bound, zero-tolerance post-BUY cash check, three reconciliation implementations, permissive startup resync, balance conflation, partial-entry stranding risk, and four preserved one-trip locks.
* **Independently Computed Results:** Exact arithmetic verification of the supplied RT04 / RT04-X numbers, PD-2 bound evaluations, and counterexample bounds from first principles.
* **Methodological Inference:** Assessment of whether PD-2, the no-ratchet rules, and the extracted Financial Reality Kernel generalize safely without over-claiming beyond supplied evidence.
* **Source Boundary:** Gemini has not inspected underlying source files, executed code, or replayed private journals; GPT arithmetic/closure checks and Codex documentary checks do not substitute for independent private journal replay.

---

## 2. PD-1 Disposition

* **Disposition:** **TENTATIVE / HYPOTHESIS ONLY (Not Established Venue Rules).**
* **Assessment:** Two observations of cash (`$2,989.82` and `$3,000.04`) and one post-BUY BTC observation (`0.000220016`) are consistent with `$0.01` USD and `0.000000001` BTC reporting increments, but one round trip cannot prove general venue rounding rules (round-half-up, floor, ceiling, banker's rounding, or fee-deduction timing). Acceptable as a bounded offline hypothesis for BD-002 only when explicitly tagged unverified.

---

## 3. PD-2 Disposition

* **Disposition:** **AMEND BEFORE ADOPTION.**
* **Assessment (Addresses A, B, G):**
* **Cumulative allowance across fills/checkpoints (A):** PD-2 grants an additive increment (`sBTC` and `sUSD`) per window/checkpoint rather than once per economic order. Even with a single checkpoint, multiple fills or multiple checkpoints allow repeated additive increment consumption (`sBTC` / `sUSD`) on top of proportional `r * B` or `r * G`.
* **Order-splitting non-invariance (B):** While `r * B` and `r * G` are linear in quantity/gross proceeds across fills, adding `sBTC` or `sUSD` per checkpoint/window breaks invariance when an order is split across checkpoints or windows, and `floor` rounding on individual child fills can diverge from `floor` on a single parent order. Minimum correction: bind the increment (`sBTC`, `sUSD`) to an **order/window budget** or **one-time checkpoint allowance** rather than accumulating `sBTC` / `sUSD` across multiple child fills, and test split-fill equivalence explicitly.
* **Empirical justification (G):** One paper round trip justifies PD-2 only as a provisional offline tolerance hypothesis to prevent false halts on small rounding/increment residuals—not as a proven fee model or general venue rule.



---

## 4. PD-3 Disposition

* **Disposition:** **ACCEPT WITH CLARIFICATIONS.**
* **Assessment (Addresses F, H):**
* **Manual exit under BOUNDED vs. BREACH (F):** A `BOUNDED` verdict does not prove fee attribution (`certified` remains false). Allowing a manually approved exit on `BOUNDED` using observed available BTC capped by journal-proven ownership is defensible only if the discrepancy is strictly within the bounded tolerance, no open/ambiguous orders exist, and founder approval is explicit. However, any unexplained shortfall still carries unattributed economic loss; treat `BOUNDED` as an operational tolerance for safe unwinding, never as proof of zero fee/slippage leakage.
* **BREACH isolation (H):** Blocking native exit on `BREACH` and requiring a separate founder release prevents automated compounding of corrupted or missing state. Delayed fee postings, non-atomic dual reads, or restart resyncs can still produce `BREACH` or `UNKNOWN` if state is not strictly gated before verdict evaluation.



---

## 5. Material Counterexamples

1. **Order-Split / Multi-Checkpoint Increment Accumulation (Addresses A, B):**
Suppose `r = 0.0025`, `sUSD = $0.01`, and a single `$10.00` gross sale (`G = $10.00`) is split into two equal `$5.00` fills (`G1 = $5.00`, `G2 = $5.00`) evaluated across two bounded checkpoints.
* Single-window bound on `$10.00`: `0.0025 * 10.00 + 0.01 = $0.0350` upper cash shortfall bound (`−$0.01` to `+$0.0350`).
* Two-checkpoint sum of bounds: `(0.0025 * 5.00 + 0.01) + (0.0025 * 5.00 + 0.01) = $0.0225 + $0.0225 = $0.0450`—a `$0.0100` (`+28.6%`) expansion in permitted shortfall from splitting one economic order.
* For BTC, if `B = 0.000220568` is split across two checkpoints with `sBTC = 0.000000001` each, `sBTC` doubles from `1e-9` to `2e-9` BTC.


2. **UNKNOWN Precedence Failure Against EXACT (Addresses D):**
Suppose expected BTC equals observed BTC (`db = 0`) and expected USD equals observed USD (`du = 0`) on a cached or partial snapshot where an order is unsettled/ambiguous, a second read disagrees, or the observation is stale. If the verdict logic checks `EXACT` before `UNKNOWN` (or treats missing/stale fields as zero/default), a stale or unsettled state can misclassify as `EXACT` instead of `UNKNOWN`.
3. **Delayed Fee or Non-Atomic Read Under No-Ratchet / Restart (Addresses C, H):**
* **Delayed fee:** Suppose a `$0.02` venue fee posts after a round trip is already marked flat/closed. Under the no-ratchet rule (`B = 0`, `G = 0`, no new fills), any nonzero `du` or `db` becomes `BREACH` (or `UNKNOWN` if order/settlement state is ambiguous)—which is safe for blocking automation, provided the post-close state is not silently overwritten by a startup resync.
* **Non-atomic reads:** Reading account and positions twice and requiring agreement reduces transient torn-read noise, but two non-atomic reads can still both capture an in-flight/unsettled transition or miss an intervening fill between read 1 and read 2 if settlement/order status is not checked first.
* **Restart behavior:** If startup resync accepts unrestricted cash differences (Finding 8) without enforcing the kernel's `UNKNOWN` / `BREACH` gate, a restart can launder a prior discrepancy or reset a checkpoint without preserving unattributed history.



---

## 6. Minimum Necessary Amendments

* **Order/Window Increment Cap (B):** Prevent `sBTC` and `sUSD` from multiplying arbitrarily across split child fills within one economic order/window; document and test how `sBTC` and `sUSD` apply per checkpoint vs. per order.
* **Strict Evaluation Precedence (D):** Evaluate `UNKNOWN` **first** (stale/missing/incomplete observations, open/ambiguous/unsettled orders, dual-read mismatch, unavailable BTC, other positions), then `EXACT`, then `BOUNDED`, defaulting all remaining cases to `BREACH`.
* **Durable Identity & Replay Guard (C):** Require immutable IDs for every `Checkpoint`, `Fill`, and `FeeEvidence` record, monotonic journal sequence numbers, explicit consumption markers on allowance/checkpoint records, and idempotent rejection of duplicate fill/checkpoint IDs or replayed journal sequences.
* **Restart & Non-Atomicity Guard (H):** Gate startup resynchronization through the same `UNKNOWN` / `BREACH` checks rather than unrestricted cash acceptance; treat dual-read agreement as a stability check only, never proof of atomicity.
* **Kernel Scope Boundary (J):** Keep the kernel pure and limited to deterministic classification, balance/bound math, and exit-plan bounds; keep I/O, clock, journal persistence, approval gates, and one-trip locks outside the kernel.

---

## 7. Additional Discriminating Fixtures (Addresses I)

1. **Split-Order Equivalence vs. Multi-Checkpoint Increment Inflation:** One economic order split into two child fills under a single checkpoint vs. across two checkpoints, verifying whether `sBTC` / `sUSD` inflates or stays bounded as intended.
2. **Duplicate Fill / Replayed Sequence Idempotency:** Replaying an already-journaled `Fill` or `Checkpoint` ID does not double-count `B`, `G`, or discrepancy allowance.
3. **UNKNOWN Before EXACT on Stale or Unsettled State:** `du = 0` and `db = 0` paired with a stale timestamp, unsettled/ambiguous order, or disagreed second read returns `UNKNOWN`, not `EXACT`.
4. **Startup Resync With Prior Unattributed Shortfall:** Restarting after a `BOUNDED` or `BREACH` state preserves unattributed history and blocks unauthorized re-entry rather than silently absorbing a cash gap.
5. **Dual-Read Mismatch & Partial-Read Torn State:** Two reads disagreeing on cash, BTC, or open orders always yields `UNKNOWN` (never `EXACT` or `BOUNDED`).

---

## 8. Residual Uncertainties (Addresses E, J)

* **Sufficiency of Four-State Verdict Model (E):** `EXACT`, `BOUNDED`, `BREACH`, and `UNKNOWN` cleanly separate zero-diff, bounded tolerance, out-of-bounds discrepancy, and invalid/indeterminate state—provided `UNKNOWN` always takes precedence and `BOUNDED` never masquerades as fee attribution. Whether live multi-fill execution needs a finer sub-state for partial settlement/in-flight fills remains an open operational question for later slices.
* **Shared Kernel vs. Narrow Tolerance Patch (J):** Given three existing reconciliation implementations, balance conflation, and permissive startup resync (Findings 7–9), extracting a small, pure kernel (within the `160` new / `40` modified line budget and zero new dependencies) is **justified over a narrow tolerance patch**, because patching one tolerance condition leaves duplicated rules and conflated balance types intact. However, scope must stay strictly bounded to BD-002's slice without pulling in deferred items (PD-4 through PD-7) or multi-attempt exposure management.
* **Unverified Code & Journal State:** Actual source code behavior, journal schemas, startup resync paths, and historical closure bytes remain unverified directly by Gemini pending private journal replay and BD-002 offline testing.

---

## 9. Final Disposition

**AMEND**

PD-2 and the BD-002 kernel design should be **amended** before adoption to: (1) prevent `sBTC` / `sUSD` increment inflation across split fills/checkpoints, (2) enforce `UNKNOWN` precedence ahead of `EXACT` and `BOUNDED`, (3) mandate durable fill/checkpoint IDs and replay protection, and (4) block unrestricted startup resync from bypassing `UNKNOWN` / `BREACH` checks.