# TRX-001-MINI-008: environmental persistence × memory × feedback latency (findings)

Claude, 2026-12-15. **Exploratory only. Not verification.** No V1 seeds, historical acquisition or production amendment. HFX-001 STOP and all holds preserved. Activation NONE.

**Run record:**

- Pre-registration (`PLAN.md`, `mini008.py`, predictions P1–P10) was pushed at **d840e92** before execution.
- One execution, **COMPLETE**: 15/15 world-seeds plus aggregation in **768.7 s** of the 1,200 s budget. Nothing was fixed or re-run.
- 210 LAD fits, all optimal (max relative objective gap 1.7e-15). Peak RSS 0.62 GB per child; child wall time 83–126 s.
- All numbers come from `run/*.json` via `tabulate.py`, recorded in `tables.txt`. Ranges are over the 3 paired seeds.

## Design recap

- **Persistence worlds P30–P480:** the same impairment mechanism, with u alternating 0.5 ↔ 1.5 at irregular gamma(4) dwells of mean P (realized 35, 18, 9, 4.6 and 2.4 changes per day).
- **Seeds:** one common-random-number base seed per k is shared across P, so pair keys and test days are identical across P (asserted).
- **Cells:** τ ∈ {15, 60, 240} × {d00, d60 PRIVILEGED; nat CAUSAL}.
- **Controls:** A, B and C (single reversal) are reused byte-identically from MINI-007 and cited by file hash in `run/aggregate.json`.

## Headline answer

**Yes. Persistence moves the boundary, strongly but not monotonically.**

**Fast feedback keeps a benefit at every persistence.** RH15@d00 is significantly beneficial in all 15 world-seeds. Its size falls with shorter persistence:

| | P480 | P240 | P120 | P60 | P30 |
|---|---|---|---|---|---|
| RH15@d00, Δ vs SBA_H | +0.94..+1.08 | +1.02..+1.05 | +0.77..+0.84 | +0.51..+0.57 | +0.20..+0.24 |

**With 60-minute or natural feedback the benefit collapses to near zero** once persistence falls to about the scale of memory plus delay:

- **Natural feedback:**
  - P480: +0.13..+0.21 for τ15 and +0.06..+0.14 for τ60.
  - P240: ≈ 0 for τ15/60.
  - P ≤ 60: about ±0.007.
- **d60:**
  - P480: +0.07..+0.49.
  - P240: τ15 +0.19..+0.23 and τ60 +0.05..+0.09, but τ240 ≈ 0.
  - P ≤ 120: ≈ 0 to +0.06.

**The collapse is to equivalence, not deterioration.**

- Of 135 cell-seeds, the only significant negative is RH60@nat at P30 k1 (−0.003).
- No cell received PRACTICAL DETERIORATION.
- Persistent harm on average across the whole day does not appear. The cost of a non-persistent environment is **lost benefit**.

## Non-monotonicity: anti-phase resonance

Benefit is not monotone in P for delayed feedback. Natural feedback at **P120** is significantly beneficial (RH15@nat +0.027..+0.043, `+++`), while P240 is ≈ 0.

**At those cells the raw observer is systematically anti-phase with the environment:**

| Cells | Spearman(RH, u) |
|---|---|
| nat at P120 | −0.07 to −0.17 |
| d60 at P60 | −0.04 to −0.18 |
| d60 at P120 | −0.03 to −0.16 |

At these cells the fraction directionally inverted exceeds 0.5 (0.51–0.57).

**The mechanism:**

- After about one dwell of delay plus memory, the alternating environment has usually flipped.
- The fitted LAD response, trained in the same regime, **sign-flips and exploits the anti-correlation**.
- So "directionally inverted" in the raw observer is not the same as predictive harm when the downstream fit was trained under the same persistence.

**Caveat:** this benefit relies on the persistence of training and deployment matching. That condition was not tested and would plausibly turn into harm under a shift in persistence.

The **idealized exponential-memory benchmark** (descriptive only) puts its anti-correlations at the same cells:

- nat~90 at P120: −0.20 to −0.28;
- d60 at P60: −0.08 to −0.24.

The closed form for exponentially distributed dwells never goes negative; the anti-phase comes from the regularity of gamma(4) dwells.

## Measures

**1. Whole-period benefit.**

- See above. Full 9 × 5 table in `tables.txt` §[1].
- PERSIST[cell] = Δ(P480) − Δ(P30), paired: positive with CI excluding 0 in **26 of 27** cell-seeds. The exception is RH240@nat k2 (−0.010 [−0.024, +0.003]).
- Spearman(P, Δ) was positive in 26 of 27 cell-seeds; RH240@nat k2 was 0.00. It was below 0.8 in 7 of those, reflecting the non-monotonicity.

**2. Fraction inverted.**

- **d00:** monotone. Rises as persistence shortens:
  - RH15 0.16–0.17 → 0.38–0.39;
  - RH240 0.26–0.27 → 0.47–0.48.
- **d60 and nat:** peaks above 0.5 at intermediate P (anti-phase), and is ≈ 0.50 at P30 (no information).
- At P480, every cell is below 0.5 (max 0.43).

**3. Cumulative harm.**

- Net excess per test day:
  - RH15@d00: −206..−237 min/day at P480, −44..−52 at P30;
  - nat and d60 cells at P ≤ 60: within ±13 min/day (nat within ±1.5).
- Mean segment excess per event is never positive beyond noise (max +0.03 min per event for nat/d60 at P ≤ 60).
- About half of segments are "harmful" at short P (0.48–0.55), as expected under no information.

**4. Recovery before the next change** (censoring-aware; censored is never counted as recovered).

- Fraction recovered falls with persistence in every cell: 0.69–0.96 at P480 → 0.11–0.18 at P30.
- At P30, **81–88% of events are censored by the next change** in every cell. At P60, 43–69%.
- **Kaplan–Meier median recovery where it is identifiable (P ≥ 240)** rises with memory and latency, as in MINI-007:

  | Cell | KM median recovery (min) |
  |---|---|
  | RH15@d00 | 17–18 |
  | RH15@d60 | 73–76 |
  | RH15@nat | 115–122 |
  | RH240@nat | 152–190 |

- At P ≤ 60, apparent "recovery" in delayed cells is dominated by chance alignment (aligned at entry about 0.5) and is not interpretable as tracking.

**5. Accidental realignment.**

- Realignment is mechanical and frequent: P(aligned at entry | previous segment unrecovered) always exceeds P(aligned at entry | previous recovered).
  - Example, RH240@nat at P120: 0.83–0.86 vs 0.24–0.27.
  - It exceeds 0.5 in delayed and long-memory cells, but not for RH15@d00 (0.24–0.47, which usually recovers anyway).
- **Its predictive value is inconsistent in sign.**
  - With d00 it accompanies lower excess at P30.
  - At P120 with natural feedback, realigned-at-entry segments are *worse* (+0.10..+0.17 per pair) because the fit there has sign-flipped.
- Descriptive only.

**6. Memory × latency × persistence.**

- **IC_d00 > 0 in all 15 world-seeds** (CI excluding 0), replicating MINI-007. It is non-monotone in P:

  | P30 | P60 | P120 | P240 | P480 |
  |---|---|---|---|---|
  | +0.19..+0.22 | +0.47..+0.53 | +0.66..+0.71 | +0.76..+0.81 | +0.37..+0.40 |

- **IC_d60 changes sign with persistence:** +0.17..+0.23 at P240/P480, **−0.03..−0.05 at P120** (CI excluding 0, all seeds), and about 0 at P30.
- **MP_nat** = (15−240)@nat at P30 minus the same at P480: −0.14..−0.19, CI excluding 0 in all seeds. The short-memory advantage under natural feedback disappears in the non-persistent world.
- **Three-way MLP_d** = IC(P30) − IC(P480): **negative** in all seeds. d00 −0.18..−0.21, d60 −0.16..−0.21, CI excluding 0.

**7. Seed consistency.**

- 35 of 45 P × cell sign maps agree across all 3 paired seeds.
- All 10 disagreements are near-zero cells (|Δ| ≤ 0.06): P30/P60 × {RH15@d60, RH15@nat, RH60@nat/d60}, P120 × {RH60@d60, RH60@nat, RH240@d60}, and P480 × RH240@nat.

**Controls (reused from MINI-007, not new evidence):**

| World | Δ vs SBA_H |
|---|---|
| A | within ±0.012 |
| B | all 9 cells significantly positive, +0.27..+0.66 |
| C | all 9 significantly positive, +0.09..+0.91 |

## Prediction scorecard (declared in PLAN.md before execution)

| # | Verdict | Basis |
|---|---|---|
| P1 Δ falls as P shortens | **MIXED** | PERSIST > 0 (CI excluding 0) in 26/27 cell-seeds; Spearman > 0 in 26/27, but not monotone (P240 > P480 for RH15@d00 in 2 of 3 seeds; anti-phase bump at P120 nat); RH240@nat k2 fails. |
| P2 boundary shifts toward short memory/fast feedback | **MIXED** | Direction holds (d00 column survives, d60/nat collapse), and RH15@d00 is beneficial at every P. But RH240@nat is not beneficial at P480 (`+00`), RH240@d00 is still beneficial at P30 (`+++`, tiny), and some P30 natural cells are significantly positive in individual seeds. |
| P3 no PRACTICAL DETERIORATION | **SUPPORTED** | No such label; one significant negative of 135 (−0.003). |
| P4 fraction inverted | **MIXED** | Monotone for d00; P480 < 0.5 everywhere; P30 nat ≈ 0.5. The lower-confidence "P60 nat > 0.5" is NOT supported (0.48–0.50): anti-phase appeared at P120 (nat) and P60/P120 (d60), i.e. at about one dwell, not 1.5. |
| P5 cumulative harm | **MIXED** | Benefit shrinks with P as in P1. "Segment excess > 0 for nat at P ≤ 60" is NOT supported (≈ 0, not harmful). |
| P6 recovery | **MIXED** | Recovery falls with P in all cells; censoring by the next change dominates nat at P ≤ 60; KM rises with memory/latency at P ≥ 240. At P ≤ 60 the ordering by memory/latency breaks (chance alignment). |
| P7 accidental realignment | **MIXED** | Realignment frequency is higher after unrecovered segments in every cell, and > 0.5 for delayed/long-memory cells but not RH15@d00. "Lower excess in realigned segments" is inconsistent in sign. |
| P8 interaction | **MIXED** | IC_d00 > 0 at every P and MP_nat < 0: SUPPORTED. IC_d60 > 0 at every P: NOT supported (negative at P120). **Three-way MLP > 0: NOT supported, opposite sign.** |
| P9 seed consistency | **MIXED** | Most cells consistent (35/45), and all disagreements are near-zero cells, but the predicted locations were only partly right (P30 cells were not named). |
| P10 controls | **SUPPORTED** | Reused, unchanged. |

## What this does and does not show

**Shows** (one synthetic generator family, one fold, 3 paired seeds):

- Persistence relative to memory plus feedback delay governs whether adaptive residual learning helps.
- When persistence falls below that scale, the benefit is lost to equivalence rather than turning into sustained harm, *provided the downstream fit is trained under the same persistence*.
- Regular dwell structure can create anti-phase information that a fitted model exploits.

**Does not show:**

- harm under a shift in persistence between training and deployment (not tested);
- behaviour with other generators or real data;
- any law, threshold or optimal memory (none fitted or selected).

The idealized benchmark is a descriptive reference only. Its correlation scale does not map linearly to MAE gains (it would have implied a positive three-way interaction, which was not observed).

## Limitations

- Reduced coverage was pre-declared: τ ∈ {15, 60, 240} and d ∈ {d00, d60, nat} only.
- Recovery and inversion are defined on the raw observer orientation, centred at the training median. At cells where the fit sign-flips, "inverted" is beneficial.
- Event-level statistics are descriptive (no multiplicity correction).
- The A/B/C controls are on different (MINI-005) seeds from the P family.
- `errs_*.npz` files are recorded by SHA-256 in the seed JSONs and not committed (size). They are regenerable.
- Python 3.13.18 rather than the locked 3.12.16 (declared).
