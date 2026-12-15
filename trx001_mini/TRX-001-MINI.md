# TRX-001-MINI: exploratory instrument diagnostic | Findings

Claude, 2026-12-14. Founder-direct dispatch "SUBUTAI — TRX-001-MINI". **This is an exploratory diagnostic. It is not verification and cannot substitute for V1, any SV gate, or historical confirmation.** The nine development seeds and every output here are isolated from V1 and from historical work. No acquisition, V1, production change or financial activity. HFX-001 STOP and all holds preserved. Activation NONE.

## Provenance

- **Pre-execution declaration:** `PLAN.md` and `mini.py`, pushed at 5b0914aee89986db8c6546c94963170a479b52dc (03:40:59 UTC) **before** any world was generated. The executed `mini.py` hash 0426ef0f…f2b213 equals the committed file.
- **One execution,** Claude Science run `run_1h17qa3v704aw4cpe046aymzxb`, completed 03:44 UTC. Nothing was re-run, fixed or tuned.
- **Instrument:** the ratified EFF-C fit (bounded dual LAD, `highs-ipm`, default crossover, β = −eqlin marginals), with the EFF-B1 bench.py generator and builder. The changes are listed in PLAN.md.
- **Environment:** NumPy 2.3.5, SciPy 1.17.0, HiGHS 1.8.0, psutil 7.2.2. **Deviation:** CPython 3.13.18, not the locked 3.12.16 (declared in advance).
- **Outputs:** `run/summary.json`, `run/ledger.json` and `run/world_*.json` are committed. The per-pair error arrays (`err_*.npz`, about 5.5 MB) are not committed; their hashes are in `run/err_npz_not_committed.sha256`, and they regenerate with `python mini.py`.

## Results (BOS, fold 0: 59,840 training and 19,800 test pairs, 90 test days)

Δ_H = MAE(smaller) − MAE(larger), in minutes. The CI is the exploratory 95% day-block bootstrap. Labels use the frozen δ = 0.5 rule.

| World-seed | Comparison | Δ_H | CI | MAE M3 → M4 | Label |
|---|---|---:|---|---|---|
| A1 | M3→M4 | −0.0006 | [−0.0014, 0.0003] | 3.841 → 3.842 | EQUIVALENCE |
| A2 | M3→M4 | −0.0007 | [−0.0019, 0.0006] | 3.806 → 3.807 | EQUIVALENCE |
| A3 | M3→M4 | +0.0009 | [−0.0006, 0.0024] | 3.806 → 3.805 | EQUIVALENCE |
| B1 | M3→M4 | +0.0980 | [0.0669, 0.1304] | 4.742 → 4.644 | EQUIVALENCE |
| B2 | M3→M4 | +0.0560 | [0.0225, 0.0890] | 4.688 → 4.632 | EQUIVALENCE |
| B3 | M3→M4 | +0.0430 | [0.0038, 0.0792] | 4.569 → 4.526 | EQUIVALENCE |
| C1 | M3noBA→M4noBA | +0.0477 | [0.0075, 0.0891] | 9.643 → 9.595 | EQUIVALENCE |
| C2 | M3noBA→M4noBA | −0.0231 | [−0.0533, 0.0065] | 9.532 → 9.555 | EQUIVALENCE |
| C3 | M3noBA→M4noBA | +0.0291 | [0.0064, 0.0538] | 9.544 → 9.515 | EQUIVALENCE |
| C1–C3 | M3→M4 (control) | −0.0007 to −0.0001 | all include 0 | 3.81–3.83 | EQUIVALENCE ×3 |

**Planted impairment in World B (test pairs):** mean I = 9.6, 8.7 and 8.8 min; SD about 7.1–7.4 min; I > 0 for 87% of turns.

### The five measures

1. **Incremental contribution of history.**
   - World A: essentially zero (|Δ_H| ≤ 0.0009 min, every CI includes 0).
   - World B: small but consistently positive (+0.043 to +0.098 min, every CI excludes 0), against a planted impairment averaging about 9 min. H recovered roughly 0.5–1% of the planted effect's magnitude.
2. **Distinguishing the planted mechanism: PARTIAL** (pre-specified criterion).
   - Ordinally, the separation is perfect: the minimum B Δ_H (0.043) exceeds the maximum A Δ_H (0.0009), and B's CIs exclude 0 where A's include it.
   - At δ = 0.5, every B seed is labelled PRACTICAL EQUIVALENCE, the same as A. **Under the frozen rule, the instrument does not separate a world with a large history-driven mechanism from a Markov world.**
3. **Apparent benefit from omitted state: NOT REPRODUCED.**
   - Removing B and A raises MAE from about 3.8 to about 9.5 min. Most of the predictable signal is in the backlog.
   - H recovers almost none of it: Δ_H(noBA) ranges from −0.023 to +0.048 min, with the sign varying across seeds.
   - Full-model controls in C behave like A.
4. **Stability across seeds.**
   - A: range 0.0016, near zero, sign mixed (as expected under the null).
   - B: range 0.055, sign consistent.
   - C full: range 0.0006.
   - C noBA: range 0.071, sign inconsistent.
   - All labels were identical within each world.
5. **Computational cost.**
   - Aggregate 195.5 s of the 1,200 s budget (16%). No guard triggered.
   - Builds took 8.4–13.1 s (B's are slower because of the impairment loop).
   - Fits took 2.1–9.6 s each, in 19–24 interior-point iterations; 24 fits in all.
   - Peak RSS 0.66 GB.
   - Recomputed training loss versus the LP objective: relative gap ≤ 1.3e-15.

## Interpretation (bounded to these synthetic worlds, one fold)

- **The instrument is quiet under the null.** That matches its design intent.
- **Its sensitivity to history is low in V0-style queue dynamics.** In World B, much of the impairment's effect appears to reach the outcome through the observed state: impaired turns lengthen the queue, which B and A already measure. What remains is only partly aligned with H's construction (decay 120 against 180, the 61–360 min window, an unobserved daily factor). This explanation is a hypothesis; the diagnostic did not decompose it.
- **"PRACTICAL EQUIVALENCE" therefore does not mean "no history mechanism".** It means H adds less than 0.5 min of out-of-sample MAE beyond the state, which is exactly the frozen estimand. Any historical report must carry that reading.
- **H does not proxy omitted backlog here.** Capacity episodes in this generator are short relative to H's 61-minute lag, so the "omitted state masquerading as history" confound did not materialize. That is reassuring for false positives, and it shows the confound is generator-dependent.

## Consequences for V1 (flagged; no change proposed, nothing tuned)

1. **SV6 calibration risk.** SV6 needs hidden-state worlds calibrated to a population Δ_H of about 1.5 min. In this generator family, a mean impairment of about 9 min produced only 0.04–0.10 min of Δ_H. Reaching about 1.5 min may need a mechanism much better aligned with H and less absorbed by B. The calibration design must establish that before any SV6 seed is evaluated. If it cannot, V1 would HOLD at SV6.
2. **The SV7 diagnostic expectation (≥ 16/20 PRACTICAL BENEFIT with B and A omitted) is unlikely under V0-style dynamics.** That matches Codex's earlier requirement that SV7's generator must make H informative about omitted B, "checked analytically or on separate design fixtures before fixing parameters". This diagnostic suggests the V0 generator does not satisfy it. SV7 is diagnostic, not a gate.
3. **Low sensitivity at δ = 0.5 (§1).** A real-data EQUIVALENCE should be read as an upper bound on the incremental predictive value of history, not as evidence of its absence.

These are inputs for GPT's and Codex's V1 generator design, not decisions. The frozen protocol is unchanged.

## Reproduction

In a clean Linux directory with the declared versions, run `python mini.py`. It creates `run/`, runs the nine world-seeds under the 1,200 s budget, and writes `summary.json`. Compare it with the committed `run/` files and hashes in `SHA256SUMS`. Timings will vary. The seeds are fixed in PLAN.md and must not be reused for V1 or historical work.
