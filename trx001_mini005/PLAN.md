# TRX-001-MINI-005: pre-execution declaration (observer reliability monitoring with baseline fallback)

Claude, 2026-12-14. Founder-direct dispatch "SUBUTAI — TRX-001-MINI-005". This file and `mini005.py` are pushed **before** any world is generated or scored. **Exploratory only. Not verification.** No V1 seeds, acquisition, production change or financial activity. HFX-001 STOP and all holds preserved. Activation NONE.

## Base

- **MINI-004 @ 2e6a8c3bcb5a3f680cbaa520e69a5ed11912d441.** All 21 entries of `trx001_mini004/SHA256SUMS` verified OK.
- **Primary question:** can an adaptive observer detect deterioration in its own predictive reliability and reduce the harm caused by obsolete information?

## Preserved verbatim from MINI-004 (the code is spliced from `mini004.py`)

- **Worlds A–E** and the `u_path` function. Textual diff: identical.
- **Generator** (diff: identical), builder, frozen bases, EFF-C fit and stage-1 cross-fitting.
- **Observer features:** RH (τ = 120), EST (θ̂ ridge λ = 10, whole same day) and the oracle ORC = u_current · H / 100.

**Only differences in the child code:** the seed label, the added RH30 feature, and everything after stage-2 fitting (monitor, scoring).

## Fresh seeds

The first 16 bytes, little-endian, of SHA-256("TRX-001-MINI-005|world|W|k"):

| World | k = 1 | k = 2 | k = 3 |
|---|---|---|---|
| A | 283989445783014996361668206480658694575 | 194328502216363169795406132199719940477 | 105683090901293285884256189926201719858 |
| B | 149439806435118198894682781595960101381 | 121443416908553193969002738655212757717 | 55214401146072813680931361779449237319 |
| C | 262004835190705145039754296085935104405 | 224535808225378920469996608988222654084 | 185052690256855942135432898002318561675 |
| D | 105260269192958945386544899252519901168 | 312663218918482236865015226413041425118 | 319950924986809622118431544096157836187 |
| E | 324204274261196839015900577036244052849 | 160308292563028248354541975650240538541 | 95102518406949209937318698754430549106 |

Run order: A1 B1 C1 D1 E1 A2 … E3.

## Compared predictors (fold 0, test pairs)

| # | Predictor | Kind |
|---|---|---|
| 1 | SBA_H | static baseline |
| 2 | SBA_H_RH | RH observer |
| 3 | SBA_H_EST | EST observer |
| 4 | **MON_EST** (primary) and MON_RH (secondary) | Adaptive observer with the reliability monitor below and fallback to SBA_H |
| 5 | SBA_H_RH30 | Shorter-memory comparator: RH with τ = 30 min, otherwise identical to RH |
| 6 | SBA_H_ORC | Privileged oracle |

Stage-2 fits: SBA, SBA_H, SBA_H_RH, SBA_H_RH30, SBA_H_EST and SBA_H_ORC, on folds 1–3. MON_* requires **no fit**: it reuses the cached stage-2 test predictions.

## The single pre-declared reliability-monitoring rule

For the adaptive model M ∈ {SBA_H_EST, SBA_H_RH} and test pair i at time t:

1. **Evidence.** Use the same-day test turns j with completed gate-out g_j ≤ t − 1, excluding i. The paired completed loss difference is d_j = |y_j − ŷ_M,j| − |y_j − ŷ_SBA_H,j|. Both predictions come from models fitted on folds 1–3, before and independently of fold-0 outcomes, and both are y_j-free at t_j.
2. **Weights:** w_j = exp(−(t − g_j)/60).
   - Weighted mean D̄ = Σ w_j d_j / Σ w_j.
   - Effective sample size n_eff = (Σ w_j)² / Σ w_j².
3. **Decision:** use SBA_H (fallback) if n_eff < 5 or D̄ > 0; otherwise use M.

**Constants fixed now:** τ_mon = 60 min, n_eff threshold 5, threshold 0. There is no hysteresis and no optimization.

**Chronological availability:** every d_j used at t is a completed outcome (g_j ≤ t − 1) from the same day. Neither u, change times nor future observations are used.

## Measures

1. **Overall predictive improvement.** Δ = MAE(first) − MAE(second) on fold-0 test pairs, each with an exploratory stationary day-block bootstrap 95% CI and a δ = 0.5 label. The bootstrap is vectorized: mean block 7, 2,000 replicates, PCG64(SHA-256-derived "TRX-001-MINI-005|boot|…"). The comparisons are:
   - each of RH, EST, RH30, MON_EST, MON_RH and the oracle against SBA_H;
   - MON_EST against EST;
   - MON_RH against RH;
   - MON_EST against RH30;
   - MON_RH against RH30.
2. **Post-change cumulative excess error (C, D).**
   - Per change event on test days (event = day plus change minute, used for diagnostics only): Σ over the event's pairs within 0–240 min of (|e_model| − |e_SBA_H|), as a mean and median across events.
   - Plus since-change bins (pre, 0–30, 30–60, 60–120, 120–240, 240+), with Δ against SBA_H and bootstrap CIs for RH, EST, RH30, MON_EST and MON_RH.
3. **Detection latency (C, D):** per event, minutes from the change to the first pair under fallback. Reported as the median, and as the share of events with fallback within 240 min.
4. **False alarms:** fallback rate overall and by hour in A, B and E, and in C and D before the first change. Fallback rate by since-change bin.
5. **Recovery time:**
   - per event, the minutes since the change at which the monitor first switches back to M after a fallback (median, and the count of events that never switch back);
   - per model, the first post-change bin with Δ against SBA_H ≥ 0.
6. **Foregone benefit from unnecessary fallback:** the mean over all test pairs of max(0, |e_SBA_H| − |e_M|) on fallback pairs. The net effect of fallback (unclipped) is reported beside it.
7. **Incremental value over simple forgetting:** MON_EST against RH30 and MON_RH against RH30.

**Harm flags:** any world-level or since-bin CI entirely below 0 for a non-oracle predictor against its stated reference.

**Negative control:** World A is retained unchanged.

## Budget and partial evidence

- **Hard aggregate budget 1,200 s.** No child starts after 1,170 s, and any child running then is killed.
- Each child scores itself, so completed world-seeds are complete evidence. On exhaustion the status is HOLD, with partial results published as is.
- One execution. A code-error failure (not an outcome) may be fixed and the whole run repeated once from scratch, with the first ledger published. No parameter, seed, rule or measure may change.
- **Environment:** NumPy 2.3.5, SciPy 1.17.0, HiGHS 1.8.0, psutil 7.2.2. **Deviation:** CPython 3.13.18 rather than 3.12.16 (as before).
