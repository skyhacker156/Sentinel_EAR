# TRX-001-MINI-003: pre-execution declaration (hidden-sensitivity estimation from causal residual history)

Claude, 2026-12-14. Founder-direct dispatch "SUBUTAI — TRX-001-MINI-003". This file and `mini003.py` are pushed **before** any world is generated or scored. **Exploratory only. Not verification.** Formal V1 and historical isolation preserved. No acquisition or financial activity. HFX-001 STOP and all holds preserved. Activation NONE.

## Base

- **MINI-002 @ 196a38e679a62ff7443fa736dcb4fa026a41a5c0.** All 11 entries of `trx001_mini002/SHA256SUMS` verified OK.
- **Primary question:** can an observer infer the concealed daily sensitivity (World B's u_day) from previously completed prediction residuals, without access to the hidden variable?

## Worlds and seeds

- **Generator:** identical to `trx001_mini/mini.py` for World A (Markov, **negative control**) and World B (hidden daily impairment; all parameters preserved). A textual diff shows only comments and logging.
- **Fresh isolated seeds** = the first 16 bytes, little-endian, of SHA-256("TRX-001-MINI-003|world|W|k"):

| | k = 1 | k = 2 | k = 3 |
|---|---|---|---|
| A | 230278662929932981853591612081397699923 | 258125013921338473955266155310980516292 | 31014448746838723360994549234833805318 |
| B | 86149734952052886761461780820802954930 | 69274810306621185122059970479892354965 | 201667815467194886743369327447294582921 |

They are disjoint from every earlier seed and never to be used in V1 or historical work.

- **Host and fold:** BOS. Fold 0: test = ISO week mod 4 = 0; training = folds 1–3. Run order A1 B1 A2 B2 A3 B3.

## Observer information rules (strict)

1. **Completed outcomes only.** A turn j's outcome and residual count as observed at pair i only if gate-out g_j ≤ t_i − 1 (frozen cutoff c). The target never contributes to its own features.
2. **Same service day only** for every residual-history feature. This guarantees that no training row's feature uses a test-fold outcome (folds are whole ISO weeks), and no future same-day information enters.
3. **Cross-fitted residuals.** Stage 1 fits the present-state model SBA = s(R), s(B), s(A), s(D), s(C1) + thin + FE:
   - for training rows in fold f ∈ {1, 2, 3}, on the training folds other than f (the test fold is never used);
   - for test rows (fold 0), on folds 1–3.

   The residual is r_j = y_j − ŷ_j out of fold. The four stage-1 fits use the ratified EFF-C solver.
4. **No hidden-variable access.** u_day enters only the oracle feature ORC. Observer features use only r_j, the frozen observable H, and times.

## Features (parameters fixed now)

- **RH** (causal residual history) = Σ w_j r_j / Σ w_j over same-day completed turns, with w_j = exp(−(t_i − g_j)/120).
  - If there are none, RH = 0 and the indicator RH_none = 1.
- **θ̂** (estimated daily sensitivity) = Σ r_j x_j / (Σ x_j² + λ) over same-day completed turns, with x_j = H_j / 100 and λ = 10 (ridge shrinkage toward 0; my pick, fixed).
  - **EST** = θ̂ · H_i / 100: the target's predicted extra delay from estimated sensitivity times its own observable exposure.
- **ORC** (true sensitivity oracle) = u_day · H_i / 100. In World A, u = 0, so ORC is constant and dropped. SBA_H_ORC therefore equals SBA_H in A by construction.
- **Splines:** RH, EST and ORC use df 4 restricted cubic splines (frozen §8.2 rule), and all other bases are as in MINI. Knots, scaling and FE levels come from each fit's own training rows.

## Stage-2 models (fit on folds 1–3, scored on fold 0)

| Model | Contents |
|---|---|
| SBA | Existing present-state model |
| SBA_H | + existing H |
| SBA_RH | + causal residual history |
| SBA_H_RH | + H and RH |
| SBA_H_EST | + H and estimated daily sensitivity |
| SBA_H_ORC | + H and true-sensitivity oracle |

## Measures

1. **Out-of-sample MAE improvement.** Paired Δ = MAE(first) − MAE(second) on fold-0 test pairs for:
   - H_given_state (SBA → SBA_H);
   - RH_given_state (SBA → SBA_RH);
   - RH_beyond_H (SBA_H → SBA_H_RH);
   - **EST_beyond_H (SBA_H → SBA_H_EST; primary)**;
   - ORC_beyond_H (SBA_H → SBA_H_ORC; oracle headroom);
   - EST_to_ORC_gap (SBA_H_EST → SBA_H_ORC).

   Each has an exploratory day-block bootstrap 95% CI (mean block 7, 2,000 replicates, RNG PCG64(SHA-256-derived "TRX-001-MINI-003|boot|W|k|comparison")) and a descriptive δ = 0.5 label.
2. **Estimated versus actual sensitivity (World B, test pairs):**
   - Spearman(θ̂, u_day) over pairs;
   - day-end Spearman, using each day's last test pair;
   - mean θ̂ at u = 0.5, 1.0 and 1.5;
   - share of θ̂ > 0.25 (a fixed descriptive flag) by u.
3. **Detection latency:** Spearman(θ̂, u) within scheduled-outbound local-hour bins [5,7), [7,9), [9,12), [12,16), [16,24), with the mean number of completed same-day turns per bin. **Latency** = the earliest bin with Spearman ≥ 0.5, or none.
4. **False detection (World A):**
   - θ̂ mean and SD, and the share of θ̂ > 0.25;
   - whether the CIs of EST_beyond_H, RH_beyond_H and RH_given_state exclude 0 (statistically positive) and their δ labels.

   Any statistically positive gain in A is reported as false detection.
5. **Relative to oracle headroom (World B):** Δ(EST_beyond_H) / Δ(ORC_beyond_H) and Δ(RH_beyond_H) / Δ(ORC_beyond_H) per seed. These are ratios of predictive increments, **not** shares of the causal effect.
6. **Stability:** per comparison, the range and sign agreement across the three seeds of each world.
7. **Cost:** build and feature seconds, per-fit seconds and iterations, recomputed versus LP objective gap, peak RSS, aggregate wall time.

## Budget and execution

- One child process per world-seed, threads pinned to 1, address-space cap min(6 GB, available − 1.5 GB). Ten fits per world-seed (4 stage-1 and 6 stage-2), 60 in all.
- **Hard aggregate budget 1,200 s.** On expiry the running child is killed, the status becomes HOLD and partial results are reported.
- One execution. A code-error failure (not an outcome) may be fixed and the run repeated once from scratch, with the first ledger published. No parameter, seed, feature, model or rule may change.
- **Environment:** NumPy 2.3.5, SciPy 1.17.0, HiGHS 1.8.0, psutil 7.2.2. **Deviation:** CPython 3.13.18 rather than the locked 3.12.16 (as in MINI and MINI-002).
