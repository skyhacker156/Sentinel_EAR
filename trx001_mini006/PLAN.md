# TRX-001-MINI-006: pre-execution declaration (feedback-delay ablation)

Claude, 2026-12-15. Founder-direct dispatch "SUBUTAI — TRX-001-MINI-006". This file and `mini006.py` are pushed **before** execution. **Exploratory only. Not verification.** No V1 seeds, historical acquisition or production amendment. HFX-001 STOP and all holds preserved. Activation NONE.

## Base and question

- **Parent:** MINI-005 @ 24900131d5abea77dcbe01e73762849e75dae3fe. All 21 entries of `trx001_mini005/SHA256SUMS` verified OK.
- **Question:** does feedback latency causally contribute to (a) observer inversion persistence after a hidden sensitivity reversal, and (b) failure of the MINI-005 reliability monitor?

## What is preserved (spliced verbatim from `mini005.py`)

- The generator, `u_path`, builder, frozen bases and EFF-C fit.
- Stage-1 cross-fitting and residuals.
- RH (τ = 120), RH30 (τ = 30) and EST (ridge λ = 10).
- The monitor rule: weighted (τ = 60) mean of paired completed loss differences (adaptive minus SBA_H); fall back if n_eff < 5 or D̄ > 0.
- The SBA_H baseline and the RH30 comparator.
- The prediction targets.

A diff shows `child()` identical up to the observer-feature step, and the shared functions differ only in the bootstrap label. The oracle (ORC) is not refitted; MINI-005 reported its headroom.

**Worlds A, B, C only (prioritized). Seeds deliberately reused from MINI-005** (A1–A3, B1–B3, C1–C3; listed in `trx001_mini005/PLAN.md`). This lets the natural arm be checked byte for byte against MINI-005's cached prediction hashes (`natural_arm_reproduces_mini005`). They remain development seeds, isolated from V1 and historical work.

**Run order:** C1 B1 A1 C2 B2 A2 C3 B3 A3, so that the primary world finishes first if the budget runs out.

## Feedback-availability arms (the only manipulated quantity)

For each completed test or training turn j, with prediction time t_j, gate-out g_j and residual r_j unchanged:

| Arm | Availability time a_j | Status |
|---|---|---|
| d00 (immediate) | t_j | **PRIVILEGED**: reveals y_j at prediction time |
| d15 | min(g_j, t_j + 15) | **PRIVILEGED** whenever g_j > t_j + 15 |
| d30 | min(g_j, t_j + 30) | **PRIVILEGED** whenever g_j > t_j + 30 |
| d60 | min(g_j, t_j + 60) | **PRIVILEGED** whenever g_j > t_j + 60 |
| d90 | min(g_j, t_j + 90) | **PRIVILEGED** whenever g_j > t_j + 90 |
| nat | g_j | **NATURAL, causal** (equal to MINI-005) |

Every arm except nat can reveal outcomes before they physically occur. No arm delays feedback beyond natural completion, so the family accelerates feedback monotonically.

**Availability and ordering rules (fixed now):**
- An observation j is usable at prediction time t_i iff a_j ≤ t_i − 1, j ≠ i, and it is on the same service day.
- **Ties:** a_j = t_i − 1 is usable; a_j = t_i is not.
- **Unresolved observations** (a_j ≥ t_i) are excluded. There is no imputation and no partial outcome.
- **Information age for weights** is t_i − a_j. For nat this equals MINI-005's t_i − g_j.

**Two factors:**
- **M (monitor-only acceleration):** observers use natural features and natural-feature models. Only the monitor's paired-difference availability uses arm d. This needs no refit.
- **O (observer and monitor acceleration):** RH and EST features are recomputed with arm-d availability for training and test rows, SBA_H_RH and SBA_H_EST are refitted, and the monitor uses arm-d availability on those models' predictions.
- At nat, M and O coincide.
- RH30, the comparator, stays natural and causal in every arm.
- **Fits per world-seed:** 4 stage-1, 4 natural stage-2 (SBA_H, SBA_H_RH, SBA_H_RH30, SBA_H_EST) and 2 × 5 accelerated arms, 18 in all. Cached residuals and the natural fits are reused across arms.

## Measures (all per arm d, for RH_d, EST_d, MON_EST_M/O@d and MON_RH_M/O@d)

1. **Overall predictive value.**
   - Δ against SBA_H and Δ against RH30 (natural) on fold-0 test pairs.
   - Vectorized stationary day-block bootstrap: mean block 7, 2,000 replicates, PCG64(SHA-256-derived "TRX-001-MINI-006|boot|…").
   - δ = 0.5 descriptive labels.
2. **Detection latency (C).**
   - Per reversal event (day plus change minute, used for diagnostics only): minutes from the change to the first pair under fallback.
   - Pairs within an event are ordered by prediction time, **ties broken by pair_id order**.
   - **Undetected reversals** (no fallback for the rest of the day) are censored.
   - Reported: the median over detected events, a censored median (undetected counted as +∞, or "none" if more than half are undetected), the undetected count, and the share detected within 240 minutes.
3. **Inversion duration (C).**
   - Spearman(θ̂_d, u_current) and Spearman(RH_d, u_current) in since-change bins: pre, 0–30, 30–60, 60–120, 120–240, 240+.
   - **Inversion end** = the first post-change bin with ρ > 0, or "not within day".
4. **Post-change cumulative excess error (C):** per event, Σ over pairs in 0–240 minutes of (|e_model| − |e_SBA_H|); mean and median over events.
5. **Recovery time (C):**
   - the first post-change bin with Δ against SBA_H ≥ 0, or "not within day";
   - the monitor's median switch-back minute after its first fallback, and the count that never switch back.
6. **Stable-world fallback frequency:** fallback rate overall and by hour for every monitor variant, in A and B (and in C before the change, through the bins).
7. **Incremental value against RH30:** the Δ-against-RH30 comparisons in item 1.
8. **Delay–performance relationship:** each metric tabulated against the arm order d00 < d15 < d30 < d60 < d90 < nat. A Spearman rank correlation across the six arms per world-seed is computed in the findings tabulation for:
   - C cumulative excess (EST_d, MON_EST_M, MON_EST_O);
   - C median detected latency (MON_EST_M, MON_EST_O);
   - A/B fallback rates.

   This is descriptive only.

**Causal reading.** Only the arm varies within a world-seed, so differences between arms are attributable to feedback timing, given these observers and this monitor. Privileged arms describe counterfactual information, not attainable designs.

## Budget and partial evidence

- **Maximum 1,200 s.** No child starts after 1,170 s, and any running child is killed then.
- Each child writes complete evidence for its world-seed. On exhaustion the status is HOLD, and completed world-seeds are reported as incomplete results.
- One execution. A code-error failure may be fixed and the run repeated once from scratch, with the first ledger published. No parameter, arm, rule or measure may change.
- **Environment:** NumPy 2.3.5, SciPy 1.17.0, HiGHS 1.8.0, psutil 7.2.2. **Deviation:** CPython 3.13.18 rather than 3.12.16 (as before).
