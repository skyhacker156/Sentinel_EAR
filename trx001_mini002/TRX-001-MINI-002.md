# TRX-001-MINI-002: information decomposition of World B | Findings

Claude, 2026-12-14. Founder-direct dispatch "SUBUTAI — TRX-001-MINI-002". **Exploratory only. Not verification. No formal V1 seeds.** No acquisition, production change or financial activity. HFX-001 STOP and all holds preserved. Activation NONE.

## Provenance

- **Pre-execution declaration:** `PLAN.md` and `mini002.py`, pushed at 9d4726ca5340b8f09e4c13f28d0a8e0e62510d81 (03:51:38 UTC) before any world was generated.
- **Executed code** sha256 7872c17e…6b96fb1, identical to the committed file. One run: `run_fphpb9qtaj8w6sfa1zd21y1j23`, COMPLETE, aggregate **205.9 s**.
- **One post-hoc check, declared after the results** (`posthoc_cap.py`, sha256 b4a1b3fa…021752f; run `run_j4zz7y0aacyqeywtrey9fgg31p`, 17.3 s). It fits nothing. It regenerates the same three worlds and counts outcomes at the 120 cap. Regeneration was verified identical: every seed's mean impairment matched the main run exactly.
- **Total compute:** 223.2 s of the 1,200 s budget.
- **Environment:** NumPy 2.3.5, SciPy 1.17.0, HiGHS 1.8.0. **Deviation:** CPython 3.13.18, not 3.12.16 (declared).
- **Fit:** ratified EFF-C. All 36 fits were optimal, with recomputed-loss versus LP-objective gaps ≤ 2.9e-15.

**Correction carried from PLAN.md.** MINI's sentence "H recovered roughly 0.5–1% of the planted effect's magnitude" is withdrawn. Incremental MAE is predictive, not a share of the causal impairment. Nothing below is a percentage of the planted effect.

## Setting

World B is preserved exactly. Three fresh seeds; BOS, fold 0 (19,800 test pairs, 90 days). In test pairs:
- the planted impairment I had mean 8.96–9.24 min and SD 7.09–7.16, and was positive on 87–88% of turns;
- correlations: H with G 0.998, G with I 0.854–0.865, H with I 0.856–0.868, and **B with I 0.702–0.720**.

Δ = MAE(first) − MAE(second) on identical pairs; positive means the second model predicts better. Ranges are across the three seeds. Every per-seed 95% exploratory day-block CI is in `run/summary.json`.

| Comparison | Δ range (min) | Seeds with CI excluding 0 |
|---|---|---|
| **State:** S → S+BA | 7.039 to 7.121 | 3/3 |
| **State given oracle:** S+I → S+BA+I | 5.450 to 5.784 | 3/3 |
| **Oracle without state:** S → S+I | 2.015 to 2.375 | 3/3 |
| **Oracle given state:** S+BA → S+BA+I | 0.704 to 0.916 | 3/3 |
| **Existing H given state:** S+BA → S+BA+H | 0.064 to 0.093 | 3/3 |
| **Matched G given state:** S+BA → S+BA+G | 0.066 to 0.093 | 3/3 |
| **Decay mismatch:** S+BA+H → S+BA+G | −0.000 to 0.004 | 1/3 |
| **G beyond H:** S+BA+H → S+BA+H+G | 0.000 to 0.011 | 1/3 |
| **Hidden daily factor:** S+BA+G → S+BA+UK | 0.625 to 0.811 | 3/3 |
| **Floor and cap of I:** S+BA+UK → S+BA+I | 0.010 to 0.014 | 3/3 |
| **G beyond oracle:** S+BA+I → S+BA+G+I | −0.001 to 0.002 | 1/3 |
| **Basis misspecification:** S+BA+I → ORACLE_FORM | 0.105 to 0.139 | 3/3 |
| **Existing H without state:** S → S+H | 1.432 to 1.600 | 3/3 |
| **Matched G without state:** S → S+G | 1.307 to 1.428 | 3/3 |

**Remaining error.**
- MAE(ORACLE_FORM) was 3.705, 3.691 and 3.693 min.
- The pre-declared analytic floor of 3.733 (E|ε|, ignoring the cap) **was wrong for this world**. The post-hoc check found the 120 cap binding on 1.3–2.1% of test outcomes, which clips positive noise. The cap-aware floor (predicting the uncapped median) was 3.705, 3.691 and 3.693, **equal to the ORACLE_FORM MAE in every seed**.
- So the true-form oracle reaches irreducible noise. The realized mean |ε| was 3.738–3.745.

## Answer to the primary question

Why did about 9 minutes of planted impairment yield only about 0.04–0.1 min of incremental MAE? The diagnostic separates the causes as follows. These are nested, order-dependent differences: they do not add to a total and are not shares of anything.

1. **The mean level of the impairment is not predictive information.** MAE improves only through the part of I that varies across pairs and is not already predicted. A constant 9-minute shift would be absorbed by the intercept, with zero incremental value. (This is an analytical point, not a measured component.)
2. **Most of what I could tell the model is already carried by the present state.**
   - Knowing I exactly improves MAE by 2.0–2.4 min without backlog, but only by **0.70–0.92 min given backlog and age**.
   - Backlog still adds 5.5–5.8 min even when I is known.
   - B and I correlate at about 0.71. Impairment lengthens turns, which lengthens the observed queue.
3. **Of the 0.70–0.92 min oracle headroom given state, observable history reaches 0.06–0.09 min.**
   - **The history measurement's decay mismatch is not the explanation.** G (decay 180, generator-matched) and H (decay 120) correlate at 0.998. Replacing H with G changes MAE by −0.000 to +0.004 min, and adding G to H gains at most 0.011 min.
4. **The hidden daily factor accounts for nearly all of the remaining headroom.**
   - Giving the model u_day · K instead of K improves MAE by **0.62–0.81 min**.
   - The floor and cap step from u_day · K to I adds only 0.010–0.014 min.
   - G adds nothing beyond the oracle (−0.001 to 0.002).
   - In this world, the impairment's day-to-day scale cannot be seen in disturbance history. H measures exposure to past disturbances, not how strongly a given day's operation is impaired by them.
5. **Basis misspecification is about 0.1 min, comparable to H's entire increment.**
   - Even with the oracle I, the instrument's spline and fixed-effect basis is 0.105–0.139 min worse than the true structural form, which reaches the noise floor.
   - This cost is present in every model, so it affects levels more than differences. But it shows that effects of H's size (0.06–0.09) are of the same order as specification error.
6. **Without backlog, history looks strongly useful** (H: 1.43–1.60 min; every CI lower bound is above 1.0). In World B the omitted-state artefact is therefore large, even though it was absent in MINI's Markov World C. It arises because history and impairment and queue share a common driver (disturbances), not because history proxies the queue directly.

**Replication.** Existing H given state, 0.064–0.093 on fresh seeds, matches MINI's 0.043–0.098.

## Stability and uncertainty

- Every component sign agreed across seeds except the three near-zero ones: decay mismatch, G beyond H, and G beyond oracle.
- The between-seed ranges are small relative to the effects. For example, the daily factor's range is 0.625–0.811, and every per-seed CI lies well above 0.
- **Uncertainty limits:**
  - one fold;
  - three seeds;
  - one generator family;
  - the bootstrap excludes fitting variance;
  - LAD non-uniqueness (EFF-A) adds small, unquantified variation of order 1e-3 min.

## Cost

- Per seed: build 12.1–12.2 s, child 54.6–83.8 s.
- Fits: 0.38–10.8 s each, 7–23 interior-point iterations.
- Peak RSS 0.74 GB.
- Aggregate: 205.9 s main run plus 17.3 s post-hoc.

## Implications (flagged; nothing changed or tuned; no new hypothesis adopted)

- **Under the frozen estimand,** a real history mechanism whose strength varies by an unobserved day-level factor, and whose consequences flow into the queue, can be almost invisible to H given state. A HISTORY-EQUIVALENT result must be reported as "H adds < δ beyond state", never as "no history mechanism".
- **SV6 calibration.** Reaching a population Δ_H of about 1.5 min given state requires history-observable variation in the impairment that the state does not carry. A hidden multiplier of the kind used here defeats that. The disjoint calibration design should check this decomposition before evaluation seeds are fixed.
- **Model-design observation (not a proposal).** u_day is in principle partly learnable from history: completed impaired turns reveal its scale through delay residuals beyond what the state predicts. H, which summarizes raw excess delays, does not isolate that. Any such "residual-history" measure would be a new model family, outside the frozen protocol and this dispatch.

## Files

- `PLAN.md`, `mini002.py`: pre-declared.
- `run/summary.json`, `run/ledger.json`, `run/seed_B*.json`: outputs.
- `run/err_npz_not_committed.sha256`: hashes of the per-pair error arrays (about 6.3 MB, regenerable).
- `posthoc_cap.py`, `posthoc/posthoc_cap.json`: the post-hoc cap check.
- `SHA256SUMS`.

**Reproduce:** `python mini002.py`, then `python posthoc_cap.py` (with `mini002.py` alongside), in clean directories with the declared versions.
