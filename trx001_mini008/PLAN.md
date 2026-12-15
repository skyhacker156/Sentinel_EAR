# TRX-001-MINI-008: pre-execution declaration (environmental persistence × memory × feedback latency)

Claude, 2026-12-15. Founder-direct dispatch "SUBUTAI — TRX-001-MINI-008". This file and `mini008.py` are pushed **before** execution. **Exploratory only. Not verification.** No V1 seeds, historical acquisition or production amendment. HFX-001 STOP and all holds preserved. Activation NONE.

## Base and question

- **Parent:** MINI-007 @ bc9aef45e76902174474abf20c138cfb6c85c523.
- **Question:** does environmental persistence move the observed boundary between beneficial and harmful adaptive learning?

## Preserved

- **Spliced verbatim from `mini007.py`:** generator, builder, frozen bases, EFF-C bounded dual LAD (`highs-ipm`, β = −eqlin.marginals), stage-1 cross-fitting and residuals, bootstrap and δ = 0.5 labels.
  - `diff` against `mini007.py` lines 115–289 changes only the diagnostic tuple (segment start and next change instead of u_prev). Outcomes and features are untouched.
- **Baseline:** SBA_H.
- **RH observer:** construction identical to MINI-006/007.
  - Availability a_j(d) = min(g_j, t_j + d) (PRIVILEGED) or g_j (natural).
  - A turn is usable iff a_j ≤ t_i − 1, j ≠ i and it is on the same service day. Ties a_j = t_i − 1 are usable.
  - Unresolved observations are excluded, never imputed.
  - Weight = exp(−(t_i − a_j)/τ).
- **Information:** no access to u, change times or future outcomes.
- **No new observer architecture.** No monitor. No parameter optimization, threshold optimization, winner selection or law fitting.

## Environments (new): persistence worlds P30, P60, P120, P240, P480

**u(t) mechanism:** World-B/C impairment I = min(20, ⌊u(t)·K/100⌋), u evaluated at the prediction minute. Each day:

- u starts at 0.5 or 1.5 with equal probability.
- It alternates 0.5 ↔ 1.5 at each change, so every change is a reversal of the same size as World C.
- **Dwell times are irregular:** gamma with shape 4 and mean P (CV 0.5), rounded to minutes, at least 1. The first change falls at 05:00 + U·dwell₀.
- Changes occur up to 22:25. There is no periodic grid.
- RNG consumption is fixed per day (1 choice, 1 uniform, 80 standard-gamma draws).
- Path check before execution, generator paths only, no outcomes:

| P (min) | Changes/day (mean) | Range | Realized within-day dwell |
|---|---|---|---|
| 30 | 34.9 | 27–46 | mean 29.9, CV 0.50 |
| 60 | 17.6 | 13–25 | mean 58.8, CV 0.50 |
| 120 | 8.9 | 6–14 | mean 115.5, CV 0.49 |
| 240 | 4.6 | 2–7 | mean 216.9, CV 0.49 |
| 480 | 2.4 | 0–5 | mean 374.4, CV 0.48 |

The long dwells are truncated by day end.

**Paired seeds (common random numbers):** fresh exploratory base seed k ∈ {1, 2, 3} = SHA-256("TRX-001-MINI-008|world|P|k"), **shared by all five P levels**.

- Turn schedule, background, noise and the standard dwell draws are therefore identical across P for a given k. Only the time scale of the u path differs.
- Pair keys and test days are identical across P, asserted by a SHA-256 of the key list.
- These seeds are isolated from V1 and from historical work.

**Controls (reused, not recomputed):** World A (null), World B (stable) and World C (single reversal, the "P = ∞ with one change" anchor) on the MINI-005/006/007 seeds.

- MINI-007 already computed exactly these 9 cells with this code path.
- Their per-cell comparisons are read from `trx001_mini007/run/seed_{A,B,C}{k}.json` and cited with file hashes.
- Measures 2–5 are not defined for A/B; this is stated, not imputed.

## Cells (9 per world-seed, as dispatched)

**Memory τ ∈ {15, 60, 240} min × feedback:**

| Arm | Availability | Status |
|---|---|---|
| d00 | t_j | **PRIVILEGED** |
| d60 | min(g_j, t_j + 60) | **PRIVILEGED** |
| nat | g_j | **NATURAL (causal)** |

**Reduced coverage (pre-declared):**

- Memory τ = 30, 120 and latency d30 are omitted.
- 15 new world-seeds (5 P × 3 k). Each runs 4 stage-1 fits, SBA_H and 9 cell fits.

## Pre-declared comparisons

Each is on fold-0 pairs, with a vectorized stationary day-block bootstrap 95% CI (mean block 7, 2,000 replicates, PCG64 seeded from SHA-256 of "TRX-001-MINI-008|boot|…") and a descriptive δ = 0.5 label.

**Within each world-seed:**

- **(a)** Each cell vs SBA_H (9).
- **(b)** τ15 and τ240 vs τ60 at the same latency (6).
- **(c)** IC_d = [Δ(15, d) − Δ(240, d)] − [Δ(15, nat) − Δ(240, nat)] for d ∈ {d00, d60} (2).
- **(d)** Latency effect d00 vs nat at each τ (3).

**Across persistence (paired by k):**

- **(e)** Descriptive Spearman of world-level Δ against P for each cell and seed. Not a fitted law.
- **(f)** Day-block bootstrap on paired per-pair differences:
  - PERSIST[cell] = Δ(cell, P480) − Δ(cell, P30), for 9 cells;
  - MP_nat = [Δ(15, nat) − Δ(240, nat)] at P30 minus the same at P480;
  - **three-way** MLP_d = IC_d(P30) − IC_d(P480), for d ∈ {d00, d60}.

## Measures

1. **Whole-period predictive benefit:** (a), across P worlds and the reused controls.
2. **Fraction of time directionally inverted.** A pair is inverted iff (RH_i − m)·(u_i − 1) < 0, where m is the median RH over training-fold pairs (no test information).
   - The denominator is pairs with RH available. The unavailable fraction is reported.
   - Pairs are near-uniform in time, so the pair fraction ≈ the time fraction.
   - Also reported: overall Spearman(RH, u) and the fraction by since-change bin.
3. **Cumulative predictive harm:**
   - net excess Σ(|e_cell| − |e_H|) per test day, total and before the day's first change;
   - per-event segment excess (mean, median, fraction of segments harmful), with first-30-min excess per event.
4. **Recovery before the next change (censoring-aware):**
   - **Non-overlapping attribution:** each pair belongs only to the most recent change (segment [c_e, c_{e+1}) or to day end).
   - **Recovered at s** = the first available pair at since-change s such that every available pair in [s, s + 30) is aligned, and s + 30 ≤ the segment's observable length L.
   - **Otherwise censored**, either `censored_next_change` or `censored_day_end`. Censored is never counted as recovered.
   - Reported: fractions in each status; median recovery among recovered (selection noted); and Kaplan–Meier median, S(60) and S(120), with censoring at max(0, L − 30).
   - "Aligned at entry" is reported separately.
5. **Accidental realignment:** for events whose previous same-day segment ended unrecovered,
   - the fraction aligned at entry, against events after a recovered segment;
   - the segment excess per pair for (previous unrecovered, entry aligned), (previous unrecovered, entry inverted) and (previous recovered).

   This is descriptive. Binary alternation mechanically realigns a stale state.
6. **Memory × latency × persistence:** (c) across P, MP_nat and the three-way MLP_d in (f), plus the full tables.
7. **Consistency across paired seeds:** for each P × cell, the sign of Δ and whether its CI excludes 0. A cell is **consistent** iff all completed seeds agree. The boundary location is reported per P.

**Idealized exponential-memory benchmark (descriptive reference only):**

- a perfect-signal exponential filter (τ) of a delayed (d = 0, 60, nominal 90 for "nat", from the MINI-006 natural-delay equivalence) ±1 alternating path with gamma(4) dwells of mean P (3·10⁶ minutes, fixed seed);
- correlation and sign-mismatch fraction, with the exponential-dwell closed form e^(−2d/P)/(1 + 2τ/P).

It is reported side by side with the observed values. No fitting, no comparison statistic.

## Directional predictions (declared before execution, derived from MINI-004/006/007)

| # | Prediction |
|---|---|
| **P1** | Whole-period Δ vs SBA_H **decreases as persistence shortens** for every cell: Spearman(P, Δ) > 0 in each seed, and PERSIST[cell] > 0 with CI excluding 0 for all 9 cells. |
| **P2** | **The beneficial/harmful boundary moves toward shorter memory and faster feedback as persistence shortens** (the MINI-007 anti-diagonal shifts). At P480 all 9 cells are significantly beneficial (as World C). Non-benefit enters first at natural feedback × long memory, then spreads to natural × short memory and d60 × long memory. At P30 no natural-feedback cell is significantly beneficial, and RH240@d00 is not significantly beneficial. **RH15@d00 stays significantly beneficial at every P.** |
| **P3** | Because the fitted LAD response can down-weight or sign-flip a stale RH, whole-period harm stays small: **no cell receives PRACTICAL DETERIORATION** (consistent with MINI-004, where the advantage vanished rather than reversing strongly). |
| **P4** | **Fraction inverted increases as P shortens**, and with longer memory and longer latency. At P480 it is below 0.5 for all cells. At P30 natural cells are near or above 0.5. *(Lower confidence:)* at P60, natural cells exceed 0.5 (systematic anti-phase, since the ~90-min effective natural delay is about 1.5 dwells). |
| **P5** | Cumulative excess per test day rises (benefit shrinks) as P shortens, with signs following P2. Mean segment excess is harmful (> 0) for natural-feedback cells at P ≤ 60. |
| **P6** | **Recovery before the next change falls as P shortens**, and with longer memory and latency. Censoring by the next change dominates for natural cells at P ≤ 60. Where observable, KM recovery time increases with memory and latency (as MINI-007). |
| **P7** | **Accidental realignment:** given an unrecovered previous segment, the fraction aligned at entry is > 0.5, and those segments show lower excess per pair than segments following a recovered segment. The effect is most frequent at short P with natural feedback. |
| **P8** | **Interaction:** IC_d00 and IC_d60 > 0 at every P (replicating MINI-007). **MP_nat < 0** (the short-memory advantage under natural feedback shrinks at P30). **Three-way MLP_d00, MLP_d60 > 0** (the memory × latency interaction is larger in the less persistent environment). |
| **P9** | Sign maps agree across the 3 paired seeds for most cells. Disagreements, if any, sit at boundary cells (P60/P120 × nat; d60 × τ240). |
| **P10** | Controls (reused) remain as in MINI-007: A within ±0.012; B all significantly positive; C all significantly positive. They are not new evidence. |

Each prediction will be scored **SUPPORTED / NOT SUPPORTED / MIXED** from the declared statistics only.

## Execution, budget and incomplete-run handling

- **Order (k-major, extremes first):** P30 P480 P120 P60 P240, for k = 1, then 2, then 3.
  - At most **2 children run concurrently**. Each fit is single-threaded (EFF-A: freeze-compatible).
  - Per-child address-space cap: min(3.2 GB, available − 0.5 GB).
- **Maximum 1,200 s including aggregation.**
  - No child starts after 1,080 s. Running children are killed at 1,170 s.
  - The aggregator gets the remaining time.
  - On exhaustion or failure, the status is **HOLD**, listing completed and not-started world-seeds. All completed results, including negative and null ones, are published.
  - Cross-persistence contrasts are computed only for seeds where both P30 and P480 completed. The count is stated.
- **One execution.** A code-error failure may be fixed and the run repeated once from scratch, with the first ledger published. No parameter, cell, world or measure may change.
- **Per-pair error arrays** (`errs_*.npz`, about 1.5 MB each) are recorded by SHA-256 in each seed JSON and kept out of Git (size). They are regenerable byte-for-byte from the code and seeds.
- **Environment:** NumPy 2.3.5, SciPy 1.17.0, HiGHS 1.8.0, psutil 7.2.2. **Deviation:** CPython 3.13.18 rather than 3.12.16 (as before).
