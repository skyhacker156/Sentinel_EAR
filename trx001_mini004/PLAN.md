# TRX-001-MINI-004: pre-execution declaration (adaptive observation under changing hidden sensitivity)

Claude, 2026-12-14. Founder-direct dispatch "SUBUTAI — TRX-001-MINI-004". This file and `mini004.py` are pushed **before** any world is generated or scored. **Exploratory only. Not verification.** No V1 seeds, acquisition, production change or financial activity. HFX-001 STOP and all holds preserved. Activation NONE.

## Base

- **MINI-003 @ 99ae313bc8b8ff7eb801483d5c1c4133d03ef9dd.** All 12 entries of `trx001_mini003/SHA256SUMS` verified OK.
- **Primary question:** at what rate of environmental change does the adaptive observer lose its predictive advantage or become counterproductive?

## Preserved (unchanged from MINI-003)

- **Generator mechanism:** the MINI World B impairment, I = min(20, ⌊u · K / 100⌋), with the K window and decay, the 120 cap and all queue and noise parameters.
- **Observers:**
  - RH (same-day, completed g ≤ t − 1, decay 120);
  - EST = θ̂ · H / 100, with θ̂ the ridge slope (λ = 10) over **all** same-day completed turns, unweighted;
  - cross-fitted stage-1 residuals (inner folds for training rows, folds 1–3 for test rows).
- **Fit:** EFF-C solver; frozen bases; BOS; fold 0.

A textual diff against `trx001_mini003/mini003.py` shows changes only in the time path of u and in diagnostic logging. The u_path function was unit-checked on a throwaway stream (no world generated) before this commit.

## Worlds: hidden sensitivity path u(t) (fixed now)

Evaluated at each turn's prediction minute, local time.

| World | Path |
|---|---|
| A | u = 0 (no hidden sensitivity; negative control) |
| B | u constant per day, uniform on {0.5, 1.0, 1.5} (MINI-003 B) |
| C | One unexpected reversal: u₁ uniform on {0.5, 1.5} until τ, uniform integer minute in [10:00, 16:00]; then 2 − u₁ |
| D | Multiple changes: u₀ uniform on {0.5, 1.0, 1.5}. At each 30-minute boundary 06:00–22:00, with probability 1/3, u is redrawn uniformly from {0.5, 1.0, 1.5}; a change is logged only if the value differs |
| E | Gradual drift: u(m) = 1 + 0.5 · sin(2π m / 720 + φ), with φ uniform on [0, 2π) per day (12-hour period, range 0.5–1.5) |

Change times, u and u_prev are logged for diagnostics and the oracle only. **They never enter observer models.**

## Seeds

The first 16 bytes, little-endian, of SHA-256("TRX-001-MINI-004|world|W|k"):

| World | k = 1 | k = 2 | k = 3 |
|---|---|---|---|
| A | 224184602335999055049037313055086083617 | 176922140004054274361652366156532333910 | 34660862949886658109834329148221950152 |
| B | 52867285142406807253383023372562704799 | 125313485929721103117801281876792050328 | 26115601734504139779452789054216880584 |
| C | 196681243151509180515593367189165891934 | 181199282805001918664911652555959709617 | 38501254847213846172810424617313076490 |
| D | 213701308365018971106789430513198443370 | 56540631863914939561571370557418758503 | 318838780938838450091609261870910227945 |
| E | 23070138377012876656837805577295959553 | 23956439613641734017454892375871728504 | 108369682564273678492071716516626379115 |

Run order: A1 B1 C1 D1 E1 A2 B2 … E3, interleaved so that partial evidence stays balanced across worlds.

## Models and comparisons

- **Stage 2** (fit on folds 1–3, scored on fold 0):
  - SBA (state);
  - SBA_H (+H);
  - SBA_H_RH (+H, RH);
  - SBA_H_EST (+H, EST);
  - SBA_H_ORC (+H, u_current · H / 100).
- **Fits:** 4 stage-1 and 5 stage-2 per world-seed.
- **World-level Δ = MAE(first) − MAE(second):**
  - H_given_state;
  - RH_beyond_H;
  - **EST_beyond_H (primary)**;
  - ORC_beyond_H;
  - EST_beyond_RH;
  - EST_to_ORC_gap.

  Each has an exploratory day-block bootstrap 95% CI (mean block 7, 2,000 replicates, PCG64(SHA-256-derived "TRX-001-MINI-004|boot|W|k|label")) and a descriptive δ = 0.5 label.

## Measures (the dispatch's seven)

1. **Predictive improvement by environment:** the world-level Δs above, per world and seed, with world means and ranges.
2. **Detection and adaptation latency.**
   - Pair-level Spearman(θ̂, u_current) in scheduled-hour bins [5,7), [7,9), [9,12), [12,16), [16,24). Detection latency = the first hour bin with ρ ≥ 0.5.
   - In C and D, the same correlation in minutes-since-latest-change bins: pre-change, [0,30), [30,60), [60,120), [120,240), [240,∞). **Adaptation latency** = the first post-change bin with ρ ≥ 0.5.
3. **Error immediately after changes:** per since-change bin (C, D), MAE of every model and Δ for RH, EST and ORC against SBA_H, with bootstrap CI over the bin's days.
4. **Persistence of obsolete estimates:** in post-change bins (C, D), Spearman(θ̂, u_prev) against Spearman(θ̂, u_current). Bins where the previous value correlates more strongly are reported as "obsolete estimate dominates".
5. **Harm:** any world-level RH_beyond_H, EST_beyond_H or EST_beyond_RH CI entirely below 0, and any hour or since-change bin whose RH-vs-H or EST-vs-H CI lies entirely below 0, are flagged as **statistically harmful** (listed in `harm_flags`).
6. **EST versus RH:** EST_beyond_RH, at world level and per bin through the shared baseline.
7. **Remaining oracle headroom:** EST_to_ORC_gap, and Δ(EST_beyond_H) / Δ(ORC_beyond_H). These are ratios of predictive increments, not causal shares.

Also reported: the mean θ̂, its SD, the share of θ̂ > 0.25, and mean changes per day.

## Budget and partial evidence

- **Hard aggregate budget 1,200 s.**
  - The supervisor kills any running child at 1,170 s and starts no child after it, leaving time to aggregate.
  - Each child scores and bootstraps itself, so **every completed world-seed is complete evidence**.
  - On exhaustion the status is HOLD, with the list of completed world-seeds. Partial results are published as is.
- One execution. A code-error failure (not an outcome) may be fixed and the run repeated once from scratch, with the first ledger published. No parameter, seed, model or rule may change.
- **Environment:** NumPy 2.3.5, SciPy 1.17.0, HiGHS 1.8.0, psutil 7.2.2. **Deviation:** CPython 3.13.18 rather than 3.12.16 (as before).
