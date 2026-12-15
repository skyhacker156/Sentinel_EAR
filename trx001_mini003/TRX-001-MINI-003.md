# TRX-001-MINI-003: hidden-sensitivity estimation from causal residual history | Findings

Claude, 2026-12-14. Founder-direct dispatch "SUBUTAI — TRX-001-MINI-003". **Exploratory only. Not verification.** Formal V1 and historical isolation preserved. No acquisition or financial activity. HFX-001 STOP and all holds preserved. Activation NONE.

## Provenance

- **Pre-execution declaration:** `PLAN.md` and `mini003.py`, pushed at 6252ff72fa668f3c2f657b09656f5a9445f38cb6 (04:03:56 UTC) before any world was generated.
- **Executed code** sha256 4ea756db…3590e95a0, identical to the committed file. One run: `run_7anqfpha3vmkqw16c02dn7w552`, COMPLETE, aggregate **350.0 s of 1,200 s**. No re-run, fix or post-hoc analysis.
- **Fits:** 60, all optimal (EFF-C solver), recomputed-loss versus LP-objective gap ≤ 2.6e-15.
- **Environment:** NumPy 2.3.5, SciPy 1.17.0, HiGHS 1.8.0. **Deviation:** CPython 3.13.18, not 3.12.16 (declared).

## Answer to the primary question

**In this synthetic world, yes, substantially, but not completely.** An observer who sees only cross-fitted residuals of turns completed earlier the same day can track the concealed daily sensitivity:
- the pair-level rank correlation between its estimate θ̂ and the true u_day is 0.66–0.69;
- the correlation at day end is 0.83–0.91.

Adding that estimate improves out-of-sample MAE **far more than H does**, and produced no false gains in the Markov control. It still falls short of the oracle and of the δ = 0.5 practical-benefit threshold.

**Out-of-sample MAE**, fold 0, 19,800 test pairs. Δ = MAE(first) − MAE(second), with the per-seed exploratory 95% CI and the δ = 0.5 label.

| Comparison | World B (seeds 1, 2, 3) | World A (seeds 1, 2, 3) |
|---|---|---|
| H given state (SBA → SBA_H) | 0.081 [0.042, 0.117]; 0.029 [−0.006, 0.068]; 0.075 [0.044, 0.105] | 0.001; −0.001; −0.001 (all ≈ 0) |
| RH given state (SBA → SBA_RH) | 0.290; 0.414; 0.331 (CIs 0.21–0.52) | −0.001; −0.000; −0.001 |
| RH beyond H (SBA_H → SBA_H_RH) | 0.353; 0.496; 0.400 (CIs 0.27–0.59) | −0.001; 0.001; −0.000 |
| **EST beyond H, primary (SBA_H → SBA_H_EST)** | **0.370 [0.267, 0.481]; 0.524 [0.406, 0.636]; 0.426 [0.305, 0.556]** | **−0.000; 0.001; −0.002** |
| Oracle beyond H (SBA_H → SBA_H_ORC) | 0.650 [0.543, 0.763]; 0.796 [0.671, 0.919]; 0.661 [0.556, 0.781] | 0 by construction (u = 0) |
| Remaining gap (SBA_H_EST → SBA_H_ORC) | 0.280; 0.272; 0.234 (all CIs > 0) | ≈ 0 |

**Labels:**
- World B, EST beyond H: EQUIVALENCE (seed 1) and INCONCLUSIVE (seeds 2, 3; the CIs straddle 0.5).
- World B, oracle beyond H: PRACTICAL BENEFIT in all three seeds.
- World A: PRACTICAL EQUIVALENCE for every comparison.

## The requested measures

1. **Out-of-sample MAE improvement:** see the table.
   - The residual-based features beat H given state by roughly 5–18× (0.37–0.52 against 0.03–0.08 min).
   - EST is slightly ahead of plain RH in every seed (0.370 vs 0.353, 0.524 vs 0.496, 0.426 vs 0.400).
2. **Estimated versus actual sensitivity (World B):**
   - mean θ̂ is −0.52 to −0.59 at u = 0.5, −0.02 to −0.06 at u = 1.0, and +0.53 to +0.58 at u = 1.5;
   - the share of θ̂ > 0.25 is 2.6–8.2%, 20–24% and 70–73% respectively.
   - θ̂ estimates sensitivity **relative to the average day**, because the residuals are taken against a state model that already absorbs average sensitivity. It is not an estimate of absolute u.
3. **Detection latency.** Pair-level Spearman(θ̂, u) by scheduled hour:
   - 05–07: 0.33–0.35, with about 4.5 completed turns available;
   - 07–09: 0.43–0.54 (about 24 turns);
   - 09–12: 0.53–0.60 (about 52 turns);
   - 12–16: 0.72–0.81;
   - 16–24: 0.83–0.90.

   **Pre-declared latency** (first bin with ρ ≥ 0.5): 07–09 in seed 1 and 09–12 in seeds 2 and 3. Sensitivity becomes reliably detectable only after roughly 25–50 same-day completed turns.
4. **False detection (World A).**
   - None of the nine pre-declared checks (EST beyond H, RH beyond H, RH given state × 3 seeds) is statistically positive, and all are PRACTICAL EQUIVALENCE.
   - Two CIs lie slightly below 0: A1 RH beyond H, −0.0014 [−0.0024, −0.0004], and A3 EST beyond H, −0.0015 [−0.0031, −0.0000]. That is a negligible overfitting cost, not detection.
   - θ̂ in A has mean −0.08 to −0.02, SD 0.30–0.32, and exceeds the 0.25 flag on 6.6–10.1% of pairs. Read pair by pair, the flag would mis-fire at about that rate. The models do not translate that noise into MAE gains.
5. **Relative to oracle headroom (World B).**
   - Δ(EST beyond H) / Δ(oracle beyond H) = 0.57, 0.66 and 0.65.
   - The same ratio for RH = 0.54, 0.62 and 0.61.
   - These are ratios of predictive increments, not shares of the causal impairment.
6. **Stability.**
   - Signs agree across seeds for every World B comparison.
   - EST beyond H ranges 0.37–0.52, and the oracle-headroom ratio 0.57–0.66.
   - World A stays within ±0.002 throughout.
7. **Cost.**
   - Per world-seed: build 8.5–13.2 s, residual-feature construction 11.3–15.5 s, child 46.7–64.5 s.
   - Fits 1.9–8.7 s each; peak RSS about 0.64 GB.
   - Aggregate 350.0 s.

## What this does and does not show

- **It explains MINI and MINI-002.** H summarizes exposure to past disturbances. The concealed variable is how strongly today's operation responds to them. Residuals of completed predictions measure the response directly. Given the same state, that information is largely invisible to H but recoverable from residuals.
- **Strong caveat: the observer design was informed by the known generator.**
  - The same-day window was chosen for leakage control, but it also matches the generator's day-level factor.
  - EST's multiplicative form θ̂ · H matches the generator's u · K structure.
  - On real data the structure is unknown. These numbers are a best case for a correctly specified observer, not an estimate of what would happen with BTS data.
- **Leakage safeguards:**
  - completed outcomes only (g ≤ t − 1);
  - same day only;
  - cross-fitted stage-1 residuals, with the test fold never used for training-row residuals;
  - u_day used only in ORC.

  Training-row residuals come from inner models fitted on two of the three training folds, while test-row residuals come from the full-training model. That small asymmetry favours neither direction systematically, but is noted.
- **Even the best observer stays below the practical threshold.** EST beyond H stays below δ = 0.5 or straddles it. Only the oracle clears it. Under the frozen rule, this world would still be labelled EQUIVALENCE or INCONCLUSIVE even with a residual-based measure.
- **Limits:** one fold, three seeds per world, one generator family; the bootstrap excludes fitting variance; the small LAD non-uniqueness effect is unquantified here.

## Relationship to the frozen protocol (flagged; nothing changed)

- RH and EST are **new model families**, outside the frozen TRX-001-B-FC / EFF-C protocol, whose history measure is H only. This diagnostic is no basis for adding them to V1 or to historical scoring. That would need a separately dispatched, pre-registered amendment, with its own leakage verification, on worlds whose structure the observer was not designed from.
- **For V1 interpretation:**
  - H-based EQUIVALENCE remains compatible with a real but hidden, day-varying sensitivity of meaningful size.
  - In this world, the frozen instrument misses predictive information that a residual-history observer recovers with roughly 25–50 same-day completed turns.

## Files

- `PLAN.md`, `mini003.py`: pre-declared.
- `run/summary.json`, `run/ledger.json`, `run/seed_*.json`: outputs.
- `run/err_npz_not_committed.sha256`: hashes of the six per-pair error arrays (about 6.6 MB, regenerable).
- `SHA256SUMS`.

**Reproduce:** run `python mini003.py` in a clean directory with the declared versions.
