# TRX-001-MINI-009-R — Research assessment of completed results

Reviewed: `codex/trx-001-mini-009-e` @ `28c73138f0c0b8d30e17a02c8a83d25e23132ad5`
Author: Claude (ARBITER / research lead for this step). Documentary analysis only.
Holds: HFX-001 STOP preserved. Activation NONE. No rerun, no new execution, no acquisition.

## 0. Bottom line

All four preregistered predictions are supported, with unanimous direction across the three seeds, and the source pattern replicated. A pipeline trained at P120 loses its observer benefit at every other persistence, and the loss grows with distance from P120. At P480 the frozen observer is **worse than the frozen baseline** (about 0.18 to 0.23 min per pair, 3.5% to 4.3% of baseline MAE). That harm is statistically clear but small, and every B interval sits inside the preregistered practical-equivalence margin (±0.5 min). The result shows that learned compensation can reverse sign under a persistence shift. It does not show that the reversal is operationally material, and it carries no evidence about real markets.

The diagnostics add one thing the verdict files do not say: the harm tracks a change in the *relationship* of the observer to the latent state, not a change in the observer's own distribution (§4). That favors a concept-shift reading over a covariate-shift reading, as a plausible mechanism and not a demonstrated one.

## 1. Preregistered predictions (item 1)

| Prediction | Outcome | Seeds |
|---|---|---|
| P480 frozen harm (B < 0) | SUPPORTED | 3/3 |
| P480 loss of observer benefit (matched − frozen > 0) | SUPPORTED | 3/3 |
| P60 benefit declines vs P120 | SUPPORTED | 3/3 |
| P240 benefit declines vs P120 | SUPPORTED | 3/3 |
| Source pattern (P120 positive B with negative raw Spearman) | CONFIRMED | 3/3 (ρ = −0.168, −0.147, −0.184) |

Execution integrity: status COMPLETE, 12 worlds, no guard events, all identity, fidelity, leakage and anchor controls reported passing, environment pins matched.

## 2. Direction and magnitude (item 2)

B = H_F − R_F, in minutes. Positive means the frozen observer helps. The first number is the mean over the three seeds, with the per-seed range after it.

| P | B (mean, range) | Reading |
|---|---|---|
| 120 (source) | +0.035 (+0.030 to +0.043) | small benefit |
| 60 | −0.037 (−0.042 to −0.029) | slight harm |
| 240 | −0.083 (−0.091 to −0.070) | harm |
| 480 | −0.211 (−0.230 to −0.183) | harm; 3 seed intervals exclude 0, each about ±0.03 wide |

Harm is monotone in distance from P120 on the log-P axis: roughly 0.04, 0.08 and 0.21 min at P60, P240 and P480. The scale is small: about 0.7%, 1.6% and 3.5% to 4.3% of baseline MAE.

Cost decomposition at P480 (mean over seeds):
- Whole-pipeline retraining advantage, R_F − R_M: 0.65 min.
- The part that is plain baseline drift, H_F − H_M: 0.23 min, about one third.
- The remainder is observer-specific, about 0.4 min.

Within every seed, the P480 ordering is R_M < H_M < H_F < R_F. Retraining the observer helps (matched benefit +0.17 to +0.22), and freezing it hurts.

## 3. Statistical versus practical significance (item 3)

- **Statistical:** all four predictions hold in all three seeds, and the P480 B intervals exclude zero. The seeds share common random numbers and test days, so "3/3" is a replication of the same world family. It is not three independent samples. Intervals come from a within-world day-block bootstrap and do not cover generator or world-to-world variation.
- **Practical:** every B interval, at every P, falls inside ±0.5 min, so the formal label is PRACTICAL EQUIVALENCE. P480 retraining advantage reaches PRACTICAL BENEFIT in seeds 1 and 3 (+0.72, +0.67) and is INCONCLUSIVE in seed 2 (+0.54). P480 loss of observer benefit is INCONCLUSIVE in seeds 1 and 3.
- **The δ = 0.5 min margin was inherited from a different construct (BOS delay).** It is about 10% of the baseline MAE and about 2 to 3 times the largest effect measured here. A margin that wide is nearly certain to return equivalence, so "practically equivalent" does not here mean "shown not to matter". It means the study was not powered or scaled to call 4% effects material. Do not read the equivalence label as a safety inference. Do not re-label MINI-009 verdicts retrospectively. Fix the margin before the next study (§6).

## 4. Mechanism evidence from the logged diagnostics (items 4 and 5)

Taken from `aggregate.json` and the frozen P120 artefacts. No computation beyond reading and evaluating the stored frozen terms.

**Frozen P120 observer response.** In all three seeds the frozen RH component adds a smooth, nearly linear, *negative-slope* response to the median prediction of about −0.20 to −0.21 min per unit of RH (local slope near zero; −0.19 to −0.20 over the −4 to +4 range). This is an evaluation of the stored coefficients on a grid, not a new fit.

**Relationship to the latent state flips sign with P** (Spearman of RH vs u on test rows, frozen pipeline, mean over seeds):

| P | 60 | 120 | 240 | 480 |
|---|---|---|---|---|
| ρ(RH, u) | ≈ +0.01 | −0.17 | +0.08 | +0.38 |

**The RH distribution barely moves.** At P480 the RH SD is 4.60 to 4.66, against about 4.4 at source (about +5% to +8%), and the mean moves by less than 0.1 against an SD of about 4.4. The matched-pipeline training distribution is similar (SD about 4.5). This is not a large covariate shift in the observer.

**Reading.** The fixed negative-slope response was fitted where RH and u were anti-correlated (P120). At P480 they are positively correlated (ρ ≈ +0.38), so the same response pushes predictions the wrong way. Demonstrated here: a sign change in ρ(RH, u), and a negative-slope frozen response. **Plausible, not isolated:** that this sign mismatch accounts for most of the 0.4 min observer-specific harm. Two caveats.
1. The logged ρ is against the latent state u, not against the model residual. The residual relationship that matters is inferred, not shown.
2. P60 has ρ ≈ 0 and still shows slight harm (−0.04), so a non-sign component exists. It is consistent with the baseline drift (H_F − H_M of 0.00 to 0.06) and with the LAD fit being tuned to P120 in other terms.

**Did the learned compensation become harmful?** Yes, in the demonstrated sense: at P480, R_F is worse than H_F in 3 of 3 seeds, and at P60 and P240 the same sign holds, with reduced magnitude. The observer ceased to compensate and began to add error. Whether this is a "compensation" mechanism or a spurious regularity that happened to help at P120 is not distinguishable here. The source benefit itself is tiny (+0.03 to +0.04 min), so it is equally consistent with "the P120 benefit was a near-null fit-specific artefact that looks like harm elsewhere".

**Alternative explanations and confounds (item 4):**
- One generator family, fold 0 only, three seeds on shared random numbers.
- Persistence is confounded with switch rate, dwell regularity (gamma(4)) and natural-feedback delay. P is not varied independently of those.
- Baseline drift and observer harm both move with P. The decomposition above separates them only arithmetically.
- LAD optimum non-uniqueness is uncontrolled, so a coefficient pattern can differ across solver paths without a data difference.
- The ρ diagnostic is vs u and not vs residual (above). The `frac_inverted` diagnostic is logged and I did not re-derive its definition, so I do not rely on it.
- Execution results have no independent replication.

## 5. Findings by evidence class

**Demonstrated (inside these synthetic worlds):**
1. All four predictions hold, 3/3. The source pattern replicates.
2. Frozen-observer benefit declines monotonically from P120 to harm at P60, P240 and P480. Harm at P480 is about 0.21 min (3.5% to 4.3% of MAE).
3. Retraining at the destination recovers an observer benefit (+0.17 to +0.22 at P480).
4. ρ(RH, u) changes sign between P120 and P480, while the RH marginal moves little.
5. All effects lie inside the preregistered ±0.5 min margin.

**Plausible mechanisms (not isolated by this design):**
1. Sign-reversal concept shift: a fixed negative RH response fitted at P120 acts against the P480 relationship.
2. A smaller, separate baseline-drift component (about one third of the whole-pipeline retraining cost).
3. A non-sign residual component at P60 where ρ ≈ 0.

**Speculative implications (no support here):**
1. That live-trading signals fitted under one regime-persistence will degrade or invert under another.
2. That a persistence monitor or a gate on the observer would help in practice.
3. Any inference about market data, capital use, or activation. HFX-001 STOP is unaffected.

## 6. Most informative next bounded experiment (item 6)

**MINI-010 (proposed): mechanism-decomposition ladder at P480 and P240, using the existing frozen artefacts and the same synthetic generator.**

Question: how much of the observer-specific harm is the RH sign mismatch, and how much is everything else?

Arms, each scored on the P480 and P240 fold-0 rows with no destination fitting except where stated:
- A. Frozen as published (reference).
- B. Frozen with the RH response removed (all RH terms set to zero, other frozen terms unchanged). This measures "observer off", not a refit.
- C. Frozen with RH response sign-flipped. This is the direct test of the sign-mismatch hypothesis.
- D. RH terms re-fitted at the destination, all other terms frozen. This measures recalibration-only against full retraining (R_M).
- E. Reverse direction: train at P480, deploy at P120. This tests asymmetry and whether the harm is symmetric.

Pre-registered predictions (to be fixed before running): C improves on A at P480 (the hypothesis predicts a gain); B is no worse than A at P480; D recovers a large fraction of the R_F − R_M gap; E shows harm at P120 with the same sign.

Design rules:
- **Fresh seeds only** (not 1 to 3), since seeds 1 to 3 would be reused otherwise and confirmatory claims need unseen draws. Arms B, C, D can be run as exploratory on the existing frozen artefacts first, labelled exploratory.
- **Set a relative practical margin**, for example 2% of baseline MAE (about 0.1 min), fixed before the run, in place of the inherited 0.5 min. State that this margin is a design choice and not an empirical derivation.
- Record ρ against the model residual as well as against u.
- Same compute class as MINI-009 (a fraction of the 575 s run). No acquisition.

## 7. Relationship to established knowledge (item 7)

Cited from memory and not citation-checked in this step. Verify before external use.

- **Dataset shift taxonomy.** The result is a worked synthetic instance of concept shift, where P(y|x) changes, as distinct from covariate shift, where P(x) changes (Quiñonero-Candela et al., *Dataset Shift in Machine Learning*, 2009; Moreno-Torres et al., 2012). The diagnostics point to the former and not the latter, but the residual-level test is still missing.
- **Concept drift in online learning.** Frozen models degrade when the generating relationship changes, and adaptive or retrained models recover (Gama et al., "A survey on concept drift adaptation", 2014). The retraining advantage here is the expected pattern. The magnitude is not unusual and not large.
- **Lucas-critique analogy.** A relationship estimated under one regime need not survive a change of regime. Here the "regime" is persistence. The analogy is conceptual and not a formal equivalence.
- **Delayed feedback.** For a periodic driver and a fixed effective lag L, the sign of the lagged correlation depends on L relative to the period (sign flips around L = T/4). This predicts exactly the kind of anti-phase to in-phase reversal seen from P120 to P480. The synthetic driver is gamma-dwell switching and not sinusoidal, and the effective lag was not measured here, so this is a qualitative analogy with no numerical test.
- **Statistical vs practical significance.** A small effect can be unambiguously nonzero and still be immaterial (ASA statement on p-values, 2016). The practical-equivalence label here is a statement about the margin as much as about the effect.

## 8. Evidence exposure and checks

Read in full or by field: README, VERDICTS, environment.json, seeds.json, supervisor.log tail, run/summary.json, run/anchors.json, run/aggregate.json (all seeds × destinations), the frozen P120 artefacts (k = 1, 2, 3), and one world file for structure.

**Independently performed in this step (cheap, no new experiment):**
- `sha256sum -c SHA256SUMS`: 42 entries OK, none failing.
- Recomputed every contrast from the reported MAEs for all 3 seeds × 4 destinations. Maximum difference from the reported value is 1.5e-15.
- Evaluated the stored frozen RH terms on a grid (§4). This applies the stored coefficients and reruns no experiment.

**Author-reported and not re-verified by me:** the execution itself (runtime, resource use, guard events), the bootstrap intervals and practical labels, identity, fidelity and leakage-challenge pass flags, the seed-derivation anchors, and the environment pins. I did not recompute the bootstrap and I did not rerun any world.

## 9. Blockers and next action

- **Blockers:** none for this documentary assessment.
- **Recommended next action (founder's decision):** authorize MINI-010 design, as in §6, as a design-only step first. Hold the practical margin and the fresh-seed requirement fixed in the plan before any execution.
