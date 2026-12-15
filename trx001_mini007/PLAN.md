# TRX-001-MINI-007: pre-execution declaration (memory × feedback-latency factorial)

Claude, 2026-12-15. Founder-direct dispatch "SUBUTAI — TRX-001-MINI-007". This file and `mini007.py` are pushed **before** execution. **Exploratory only. Not verification.** No V1 seeds, historical acquisition or production amendment. HFX-001 STOP and all holds preserved. Activation NONE.

## Base and question

- **Parent:** MINI-006 @ 8a0d9f9d3123787d5d12df174454900d2b9cc7e3. All 16 entries of `trx001_mini006/SHA256SUMS` verified OK.
- **Question:** does observer memory duration interact systematically with feedback latency in determining inversion duration, recovery and post-change predictive harm?

## Preserved

- **Spliced verbatim from `mini006.py`:** the generator, `u_path`, builder, frozen bases, EFF-C fit, stage-1 cross-fitting and residuals. A diff shows `child()` identical up to the observer step; only the bootstrap label differs.
- **Targets, baseline and information rules:**
  - targets as before; baseline SBA_H;
  - availability a_j(d) = min(g_j, t_j + d) or g_j (natural);
  - usable iff a_j ≤ t_i − 1, j ≠ i, same service day;
  - ties: a_j = t_i − 1 usable;
  - unresolved observations (a_j ≥ t_i) excluded, never imputed;
  - weight age t_i − a_j.
- **RH construction** is identical to MINI-006 except for the decay τ.
- **Worlds A, B, C on the same three exploratory seeds as MINI-005/006** (paired across all studies). They remain isolated from V1 and historical work.
- **Exact reuse checks** (`reuse_check_vs_mini006`): RH120 at d00, d30, d60 and nat must equal MINI-006's SBA_H_RH at d00, d30, d60 and nat; RH30 at nat must equal MINI-006's SBA_H_RH30; and SBA_H must match. The test is the prediction-byte SHA-256.

## Factorial (20 cells per world-seed, each one SBA_H_RH fit)

**Memory τ ∈ {15, 30, 60, 120, 240} min × feedback availability d:**

| Arm | Availability | Status |
|---|---|---|
| d00 (immediate) | t_j | **PRIVILEGED** |
| d30 | min(g_j, t_j + 30) | **PRIVILEGED** |
| d60 | min(g_j, t_j + 60) | **PRIVILEGED** |
| nat | g_j | **NATURAL (causal)** |

No monitor is used or redesigned. There is no parameter optimization, winner selection or law fitting.

## Pre-declared comparisons (fold-0 test pairs)

Each comes with a vectorized stationary day-block bootstrap 95% CI (mean block 7, 2,000 replicates, PCG64 from SHA-256 of "TRX-001-MINI-007|boot|…") and a descriptive δ = 0.5 label.

- **(a)** Each cell against SBA_H (20).
- **(b)** Each cell against the MINI-006 reference memory τ = 120 at the same latency (16).
- **(c) Memory × latency interaction contrasts** on world-level MAE, for d ∈ {d00, d30, d60}:

  IC_d = [Δ(15, d) − Δ(240, d)] − [Δ(15, nat) − Δ(240, nat)], where Δ is the improvement over SBA_H.

  A positive value means short memory is relatively more useful at latency d than under natural feedback.
- **(d)** The latency effect at fixed memory, d00 against nat, for each τ (5).

## Measures

1. **Pre-change predictive benefit (C):** Δ against SBA_H in the pre-change bin. In stable World B, (a) is the overall benefit.
2. **Post-change inversion (C):**
   - Spearman(RH, u_current) per since-change bin (pre, 0–30, 30–60, 60–120, 120–240, 240+);
   - **magnitude** = the minimum post-change ρ;
   - **duration** = the first post-change bin with ρ > 0, or "not within day".
3. **First-240-minute cumulative excess error (C):**
   - per reversal event (ordered by prediction time, ties by pair_id): Σ (|e_cell| − |e_SBA_H|) over pairs with since < 240; mean and median over events;
   - plus the event-level interaction contrast IC_cum,d = [cum(15, d) − cum(240, d)] − [cum(15, nat) − cum(240, nat)], as a mean and median over events.
4. **Recovery time (C):** the first post-change bin with Δ against SBA_H ≥ 0, or "not within day".
5. **Stable-world predictive cost:**
   - World B: (a) and (b), the cost or benefit of each memory against τ = 120 at the same latency;
   - World A: (a) as the negative control (false benefit or harm).
6. **Memory × latency interaction:** the full 5 × 4 tables of measures 1–4 (A, B, C), with the contrasts in (c) and in measure 3.
7. **Consistency of beneficial and harmful boundaries across seeds:** for each cell and world,
   - the sign of world-level Δ against SBA_H (and whether its CI excludes 0);
   - in C, the sign of the cumulative excess.

   A boundary is reported as **consistent** if all completed seeds agree on the sign map.
8. **Pre-change alignment against later inversion and recovery (C, descriptive only):** across the 20 cells within each seed, Spearman of the pre-change ρ against:
   - inversion magnitude;
   - inversion end bin (ordinal);
   - first-240 cumulative excess;
   - recovery bin (ordinal).

   **This is not causally isolated.** Memory and latency jointly set both sides, and it is reported as an association only.

## Execution, budget and incomplete-run handling

- **Order:** C1 B1 A1 C2 B2 A2 C3 B3 A3. At most **2 children run concurrently**. Each fit is single-threaded (threads pinned to 1), so results do not depend on scheduling (EFF-A: parallel execution is freeze-compatible).
- **Memory:** per-child address-space cap min(3.2 GB, available − 0.5 GB).
- **Maximum 1,200 s.**
  - No child starts after 1,170 s, and running children are killed then.
  - Each child writes complete evidence for its world-seed.
  - On exhaustion or any child failure, the status is HOLD, listing completed and not-started world-seeds. All completed results, including negative or null ones, are published.
  - Cross-seed consistency (measure 7) is computed over completed seeds only, and the count is stated.
- One execution. A code-error failure may be fixed and the run repeated once from scratch, with the first ledger published. No parameter, cell or measure may change.
- **Environment:** NumPy 2.3.5, SciPy 1.17.0, HiGHS 1.8.0, psutil 7.2.2. **Deviation:** CPython 3.13.18 rather than 3.12.16 (as before).
