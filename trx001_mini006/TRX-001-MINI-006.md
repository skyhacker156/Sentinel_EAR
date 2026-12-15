# TRX-001-MINI-006: feedback-delay ablation | Findings

Claude, 2026-12-15. Founder-direct dispatch "SUBUTAI — TRX-001-MINI-006". **Exploratory only. Not verification.** No V1 seeds, historical acquisition or production amendment. HFX-001 STOP and all holds preserved. Activation NONE.

## Provenance

- **Pre-execution declaration:** `PLAN.md` and `mini006.py`, pushed at 8ec910e4207673d6ee6e00850e02f0859393a3e7 (05:11:34 UTC) before execution.
- **Executed code** sha256 5d43f347…705b98ba, identical to the committed file. One run: `run_5mb4dxbg2b5xz43hvkntp9t3xx`, **COMPLETE: 9/9 world-seeds (A, B, C × 3), 975.7 s of 1,200 s.** No re-run or fix.
- **Tables:** produced by the read-only `tabulate.py` (no fitting) in `tables.txt`.
- **Fits:** 162, all optimal (EFF-C).
- **Environment:** NumPy 2.3.5, SciPy 1.17.0, HiGHS 1.8.0. **Deviation:** CPython 3.13.18 (declared).
- **Reuse check:** in **all 9 world-seeds**, the natural arm reproduced MINI-005's cached prediction hashes byte for byte for SBA_H, SBA_H_RH30, SBA_H_RH, SBA_H_EST, MON_EST and MON_RH. The splice and the seed reuse are therefore exact.

**Arms.** In arms d00, d15, d30, d60 and d90 an outcome becomes visible at min(g_j, t_j + d). **These five arms are PRIVILEGED:** they reveal outcomes before departure, which no real observer could do. **nat** (a_j = g_j) is the only causal arm.
- **M:** only the monitor gets the accelerated feedback.
- **O:** the observer and the monitor both get it.
- RH30 stays natural throughout.

## Answer

**Yes. Feedback latency causally contributes to both failures, but it does not explain them fully.** Within each world-seed, only the timing of feedback differs between arms, and every latency-sensitive measure moves monotonically with it:
- **Monitor detection latency in C** (median minutes to the first fallback after the reversal, MON_EST_M):

  | Arm | d00 | d15 | d30 | d60 | d90 | nat |
  |---|---|---|---|---|---|---|
  | Minutes | 26–33 | 40–46 | 54–63 | 80–93 | 97–112 | 98–123 |

  The rank correlation with arm order is 1.0 in every seed (MON_EST_O, MON_RH_M and MON_RH_O behave the same). **Natural completion feedback behaves like an approximately 90-minute delay.**
- **Observer inversion** (first post-change bin where the observer's signal correlates positively with the true current sensitivity):
  - RH: 60–120 min at d00 and d15 → 120–240 min from d60 to nat. In the 60–120 bin, ρ(RH, u) is +0.49 to +0.62 at d00 against −0.86 to −0.82 at nat.
  - EST: 120–240 min at d00–d30 → 240+ at d90 and nat.
- **Post-change cumulative excess error** (C, per reversal, first 240 minutes, minutes summed over the event's pairs against SBA_H):

  | Observer | d00 | d15 | d30 | d60 | d90 | nat |
  |---|---|---|---|---|---|---|
  | RH | −45 to −36 | −30 to −21 | −15 to −9 | +9 to +14 | +23 to +29 | +28 to +35 |
  | MON_EST (M) | −1 to +1 | +2 to +4 | +4 to +7 | +9 to +12 | +13 to +16 | +15 to +19 |

  RH's sign flips between 30 and 60 minutes of delay. Below that it gains on the baseline after a change; above it, it is harmed.

**What latency does not explain:**
1. **Even immediate (privileged) feedback leaves residual inertia.**
   - Monitor detection still takes 20–33 minutes.
   - In the first 30 minutes after the change, RH and θ̂ remain inverted (ρ −0.84 to −0.79 at d00). Their **memory** (τ = 120 for RH, the whole day for EST) still holds the pre-change residuals.
   - EST's whole-day memory keeps its inversion to 120–240 minutes even at d00.
2. **Chatter under the null does not depend on delay.** In World A, fallback stays at 0.51–0.59 in every arm. That is a property of the zero-threshold sign rule, not of latency.
3. **EST's post-change excess is non-monotone in delay.** It is +11 to +17 at d00, +28 to +37 at d60 and +21 to +27 at nat (rank correlation 0.6 in each seed). One possible contributor: faster feedback also sharpens the pre-change estimate (pre-change ρ 0.65 at d00 against 0.57–0.60 at nat), which is then wrong for longer. This was not decomposed.

## Separating monitor-only from observer acceleration (C, world-level Δ against SBA_H, minutes)

| Arm | EST observer only | MON_EST_M (monitor accelerated) | MON_EST_O (both accelerated) | RH observer only | MON_RH_O |
|---|---|---|---|---|---|
| d00 | 0.370–0.396 | 0.181–0.218 | 0.480–0.528 | 0.658–0.740 | 0.681–0.763 |
| d30 | 0.237–0.266 | 0.134–0.175 | 0.307–0.355 | 0.467–0.559 | 0.449–0.531 |
| d60 | 0.141–0.164 | 0.092–0.132 | 0.174–0.215 | 0.323–0.395 | 0.276–0.337 |
| nat | 0.053–0.065 | 0.037–0.070 | 0.037–0.070 | 0.162–0.192 | 0.073–0.123 |

- **Monitor-only acceleration** almost eliminates the monitor's post-change excess. MON_EST_M's per-event excess falls from +15 to +19 to about 0 at d00. But it adds at most about 0.15 minutes overall, and **it never beats natural RH30** (−0.067 to −0.103 at d00).
- **Most of the attainable improvement comes from accelerating the observer's own feedback.** The monitor adds little on top: MON_RH_O and RH alone are within about 0.03 from d00 to d30. At nat the monitor costs RH 0.07–0.09.

## Against the RH30 comparator (natural; C, world-level)

| Arm | MON_EST_O − RH30 | MON_RH_O − RH30 |
|---|---|---|
| d00 | +0.216 to +0.232 | +0.433 to +0.454 |
| d15 | +0.114 to +0.135 | +0.307 to +0.327 |
| d30 | +0.032 to +0.059 | +0.201 to +0.219 |
| d60 | −0.115 to −0.069 | +0.007 to +0.028 |
| d90 | −0.216 to −0.157 | −0.140 to −0.094 |
| nat | −0.252 to −0.195 | −0.215 to −0.155 |

**Break-even delay** is about 30–60 minutes for the monitored EST and about 60 minutes for the monitored RH. Real completion feedback (nat) is beyond it.

In World B (stable), every accelerated arm beats RH30. The advantage shrinks to about 0 at nat (MON_EST_O −0.000 to +0.028).

## Other measures

- **Stable-world fallback.**
  - B: it rises monotonically with delay in every seed (rank correlation 1.0). MON_EST_O goes from 0.32–0.37 (d00) to 0.39–0.44 (nat).
  - A: 0.51–0.59 in every arm, with no consistent trend.
- **Recovery** (first post-change bin with Δ ≥ 0, C):
  - RH: 30–60 or 60–120 at d00 → 240+ at nat.
  - MON_EST_O: 30–60 or 60–120 at d00 → 240+ at nat.
  - EST: 120–240 at d00–d30 → 240+ at d60–nat.
  - RH30 (natural): 120–240.
- **Monitor switch-back median** (C): MON_EST_O 128–150 minutes at d00 against 129–271 at nat; MON_RH_O 85–98 against 141–299.
- **Undetected reversals:** at most 11 of 90 per seed in any arm (MON_RH_O at d00), 0–1 at nat.
- **Negative control (A):** every world-level |Δ| ≤ 0.003 minutes in every arm and variant. A few isolated CIs exclude 0 at that magnitude.

## Cost

- Per world-seed: 93.9–134.1 s (build 8.4–14.0 s, features and stage-1 12.4–15.5 s, 18 fits 71.0–105.5 s, monitors 0.9–1.0 s).
- Peak RSS ≤ 0.70 GB.
- Aggregate 975.7 s.

## Interpretation and limits

- **In these worlds:**
  - outcome-feedback latency is a **causal and dominant** contributor to monitor detection delay, and a substantial contributor to observer inversion and post-change harm;
  - the remaining inertia comes from observer memory and from the monitor's evidence accumulation and threshold.
- **Practical reading (no design adopted):**
  - Real feedback cannot be accelerated below completion time. The privileged arms show what would be gained, not what is attainable.
  - Under natural feedback, shortening memory (RH30) remains the better causal option.
  - Any useful causal monitor would need earlier proxies of reliability than completed outcomes. That would be a new hypothesis, outside this dispatch.
- **Limits:**
  - one monitor rule;
  - one fold, three seeds per world, one generator family;
  - change processes chosen a priori;
  - descriptive bins without multiplicity control;
  - the bootstrap excludes fitting variance;
  - observer forms mirror the generator.

  RH, RH30, EST and the monitors remain outside the frozen TRX-001-B-FC / EFF-C protocol. Nothing here changes V1 or historical scoring.

## Files

- `PLAN.md`, `mini006.py`: pre-declared.
- `tabulate.py`, `tables.txt`: read-only tabulation.
- `run/summary.json`, `run/ledger.json`, `run/seed_*.json`: complete per-seed outputs, including reproduction flags.
- `SHA256SUMS`.

**Reproduce:** `MINI005_RUN=<repo>/trx001_mini005/run python mini006.py`, then `python tabulate.py run`.
