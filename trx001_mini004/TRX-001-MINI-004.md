# TRX-001-MINI-004: adaptive observation under changing hidden sensitivity | Findings

Claude, 2026-12-14. Founder-direct dispatch "SUBUTAI — TRX-001-MINI-004". **Exploratory only. Not verification.** No V1 seeds, acquisition, production change or financial activity. HFX-001 STOP and all holds preserved. Activation NONE.

## Provenance

- **Pre-execution declaration:** `PLAN.md` and `mini004.py`, pushed at 37d9c49c3f7acac17678b323e3016b3067e7efff (04:18:27 UTC) before any world was generated.
- **Executed code** sha256 52e7937c…a7daafe1, identical to the committed file. One run: `run_gd8agft6mhwd2vcsdvwbfdrfm6`, **COMPLETE: all 15 world-seeds in 842.0 s of 1,200 s**. No re-run or fix. The only post-run work was read-only tabulation of the committed outputs.
- **Fits:** 135, all optimal (EFF-C), recomputed-loss gap ≤ 2.9e-15.
- **Environment:** NumPy 2.3.5, SciPy 1.17.0, HiGHS 1.8.0. **Deviation:** CPython 3.13.18 (declared).
- **Observers:** RH and EST are MINI-003's, unchanged. Change times and u reach only the oracle and the diagnostics.

## 1. Predictive improvement by environment

Fold 0, 19,800 test pairs per world-seed. The range is across three seeds; the CIs are per-seed exploratory day-block 95% intervals in `run/seed_*.json`.

| World (mean changes/day) | H given state | RH beyond H | EST beyond H | Oracle beyond H | EST beyond RH | EST/oracle increment ratio |
|---|---|---|---|---|---|---|
| A: none | ≈ 0 | 0.000 | −0.001 to −0.000 | 0 | −0.001 to −0.000 | n/a |
| B: stable daily (0) | 0.067 to 0.084 | 0.393 to 0.441 | **0.381 to 0.453** | 0.646 to 0.746 | −0.012 to +0.027 | 0.59 to 0.61 |
| C: one reversal (1) | 0.079 to 0.142 | 0.169 to 0.190 | **0.059 to 0.067** | 1.112 to 1.153 | **−0.132 to −0.106** | 0.05 to 0.06 |
| D: multiple (7.2–7.4) | 0.094 to 0.127 | 0.003 to 0.032 | **0.006 to 0.025** | 0.989 to 1.069 | −0.015 to +0.003 | 0.01 to 0.02 |
| E: 12-h drift (continuous) | 0.098 to 0.124 | 0.003 to 0.004 | **0.031 to 0.054** | 0.714 to 0.787 | +0.027 to +0.051 | 0.04 to 0.07 |

The increment ratio is a ratio of predictive increments, not a causal share. The oracle beats H with PRACTICAL BENEFIT in every world with hidden sensitivity. EST and RH are PRACTICAL EQUIVALENCE or INCONCLUSIVE everywhere.

## Answer to the primary question

**In these worlds the adaptive observer's advantage depends on how long the hidden sensitivity stays fixed relative to the observer's memory.**

- **Stable for a whole day (B):** the advantage holds, at about 0.4 min, roughly 0.6 of the oracle increment.
- **One reversal per day (C):** the world-level advantage falls to 0.06–0.07 (EST) and 0.17–0.19 (RH). Beneath that average the observer is **counterproductive for 2–4 hours after the change**: it keeps predicting with the pre-change sensitivity.
- **About 7 changes a day, roughly 2-hour dwell (D):** the advantage essentially disappears (0.003–0.032), with small statistically significant harm in the first 2 hours after changes.
- **Continuous drift over a 12-hour cycle (E):** RH gives no advantage (≈ 0.003). EST keeps a small one (0.03–0.05) but is harmful at mid-day.

Meanwhile the **oracle headroom grows** from 0.65–0.75 (B) to 0.99–1.15 (C, D). The more the hidden sensitivity moves, the more predictable variation the present state and H miss, and the less of it these observers recover.

## 2. Detection and adaptation latency

- **Detection** (first hour bin with Spearman(θ̂, u_current) ≥ 0.5):
  - B: 07–09 (seed 1) and 09–12 (seeds 2, 3);
  - C: 07–09 in seeds 1 and 3 and none in seed 2, with hour bins mixing pre- and post-change pairs;
  - D and E: never reached (overall ρ 0.13–0.15 in D, −0.08 to −0.12 in E).
- **Adaptation after a change** (first post-change bin with ρ ≥ 0.5): **240+ minutes in every C and D seed.**
  - C, pre-change: ρ = +0.49 to +0.66.
  - C, after the reversal: ρ = −0.81 to −0.86 at 0–120 min, −0.29 to −0.44 at 120–240 min, and +0.69 to +0.81 beyond 240 min.

## 3. Error immediately after changes (Δ against SBA_H, minutes; negative = worse than ignoring residuals)

| Bin since change | C: RH | C: EST | C: oracle | D: RH | D: EST | D: oracle |
|---|---|---|---|---|---|---|
| Pre-change | +0.19 to +0.27 | +0.13 to +0.23 | +0.61 to +0.64 | +0.01 to +0.04 | +0.03 | +0.19 to +0.21 |
| 0–30 | **−1.02 to −1.24** | **−0.46 to −0.78** | +2.16 to +2.69 | −0.025 to −0.040 | −0.006 to −0.027 | +1.06 to +1.23 |
| 30–60 | **−1.13 to −1.21** | **−0.49 to −0.81** | +2.67 to +3.12 | −0.012 to −0.029 | −0.006 to −0.011 | +1.11 to +1.22 |
| 60–120 | **−1.12 to −1.24** | **−0.44 to −0.82** | +2.80 to +2.88 | −0.020 to −0.067 | −0.010 to −0.037 | +1.18 to +1.41 |
| 120–240 | −0.01 to −0.12 | **−0.24 to −0.39** | +1.42 to +1.57 | +0.06 to +0.11 | +0.03 to +0.06 | +1.16 to +1.44 |
| 240+ | +0.65 to +0.78 | +0.25 to +0.36 | +1.12 to +1.23 | +0.20 to +0.31 | +0.12 to +0.19 | +1.05 to +1.37 |

After a reversal, the oracle's advantage is largest exactly where the observers do worst.

## 4. Persistence of obsolete estimates

- **C:** θ̂ correlates more with the **previous** sensitivity than with the current one in every post-change bin up to 240 minutes, in all three seeds: ρ_prev of +0.81 to +0.86 against ρ_cur of −0.81 to −0.86 for 0–120 min.
- **D:** the same pattern holds through 120 minutes in all three seeds, at weaker magnitudes (ρ_prev 0.16–0.37).
- **RH and EST age differently:**
  - RH decays (τ = 120). It is worse in the first 2 hours (about −1.1 to −1.2 min in C), recovers by 120–240 min, and recovers more strongly afterwards.
  - EST weights the whole day equally. It is less harmful at first (about −0.4 to −0.8 min in C) but stays harmful into 120–240 min (−0.24 to −0.39).

## 5. When adaptation becomes harmful (pre-declared harm flags: any CI entirely below 0)

- **C, all seeds:** world-level EST beyond RH is harmful (−0.11 to −0.13). Post-change bins are harmful through 120–240 min for EST and through 60–120 min for RH (120–240 min in seed 1).
- **D:**
  - 0–30 min: harmful for RH and EST in seeds 1 and 2.
  - 30–60 min: harmful for RH in seed 1.
  - 60–120 min: harmful for RH and EST in seeds 1 and 3.
  - World level: EST beyond RH is harmful in seed 2 (−0.015).
- **E:**
  - EST is harmful at mid-day: 12–16 in seed 1 (−0.08); 07–09 and 09–12 in seed 2 (−0.03, −0.08); 09–12 in seed 3 (−0.13).
  - EST helps at 16–24 (+0.16 to +0.19), even though θ̂ is then **anti**-correlated with current u (ρ −0.39 to −0.43). The stage-2 spline learns the sign of a stale but systematically related estimate. That is structure specific to the 12-hour sinusoid, not a general property.
- **B (stable sensitivity), unshrunk early estimates:**
  - RH is harmful at 05–07 in all seeds (−0.27 to −0.29 min), when only about 4 residuals exist.
  - EST, which is ridge-shrunk, is neutral there (−0.008 to +0.010).
- **A (negative control):** flags fire only at magnitudes ≤ 0.005 min:
  - A2 RH at 07–09: −0.002;
  - A3 world-level EST beyond RH: −0.001;
  - A3 EST at 09–12: −0.005.

  One tiny statistically positive bin (A2 RH at 05–07, +0.005) is the only false gain. All A world-level gains and losses are |Δ| ≤ 0.002 min. **No material false detection.**

## 6. EST versus RH

- **Stable (B):** no consistent difference (−0.012 to +0.027).
- **One reversal (C):** EST is worse (−0.11 to −0.13). Its whole-day memory carries the obsolete estimate longer.
- **Frequent changes (D):** no material difference.
- **Drift (E):** EST is better (+0.03 to +0.05), but via the sign-learning effect in §5.
- **Early in stable days (B, 05–07):** shrinkage protects EST where RH is harmful.

## 7. Remaining oracle headroom

EST to oracle gap:
- B: 0.265–0.294;
- C: 1.05–1.09;
- D: 0.98–1.04;
- E: 0.67–0.73.

The observers recover most where they are needed least.

## Cost

- Per world-seed: build 8.4–13.8 s, residual features 10.6–15.2 s, nine fits 22.2–37.2 s, scoring and bootstraps 2.3–4.5 s; children 46.4–65.6 s.
- Peak RSS 0.64–0.65 GB.
- Aggregate 842.0 s.

## Limits and status

- **Limits:**
  - one fold, three seeds per world, one generator family;
  - the change processes were chosen a priori, not calibrated to any real system;
  - the bootstrap excludes fitting variance;
  - bins are descriptive, with many comparisons and no multiplicity control;
  - the observer design (same-day window, θ̂ · H form) still mirrors the generator, as noted in MINI-003.
- **Status:** RH and EST remain outside the frozen TRX-001-B-FC / EFF-C protocol. Nothing here changes V1 or historical scoring.
- **Implication flagged for any future residual-history amendment:** it would need a change-robust design (shrinkage plus memory matched to plausible dwell times, or explicit change detection). It would also need pre-registered post-change harm checks like §3 to §5 before any use, because the naive observers here can cost up to about 1.2 min per prediction for hours after an unannounced change.

## Files

- `PLAN.md`, `mini004.py`: pre-declared.
- `run/summary.json`, `run/ledger.json`, `run/seed_*.json`: complete per-seed scoring, bins and harm flags.
- `run/err_npz_not_committed.sha256`: hashes of the 15 per-pair arrays (about 21 MB, regenerable).
- `SHA256SUMS`.

**Reproduce:** run `python mini004.py` in a clean directory with the declared versions.
