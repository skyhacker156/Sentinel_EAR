# AR-MINI-FOUNDATIONS-002 — Bounded analytical assessment (Claude)

Sentinel Labs / Subutai · 21 December 2026. Documentary and analytical only. Activation NONE.

**Verdict: STOP.** No precise unresolved question, distinct from prior art, was found. Gemini's STOP is supported, but the actual generators do not support the claim that a crossover *between epochs 10 and 20* is mechanically forced.

## 0. Basis and limits
**Inspected:** AR-MINI-001-A-C1 protocol (`fc996b45`), `armini.py`, AR-MINI-002-B-C1 and B-C2, `ar2.py` at `8522fd3f`, and Codex AR-MINI-002-B-V (`8cb9b2c7`).

**Not available:**
- **AR-MINI-001 E1 numbers.** They were never committed. The "observed crossover" is founder-reported, t = 20 was descriptive only, and Git holds neither an independent verification of the executed code nor an E1 authorization. Nothing below confirms that a crossover was observed, or its size.
- **Gemini FOUNDATIONS-001.** No copy is in Git. Only the two conclusions named in the dispatch are assessed, not its reasoning.

**Conflict of interest:** Claude wrote the AR-MINI protocols and code. The derivations here are author work and unverified. The literature check was six searches, read mostly as abstracts and excerpts, so "not found" is not proof of absence.

**Arithmetic:** closed-form evaluation of the published formulas only. No random draws, no generator execution.

## 1. Is the crossover mechanically induced?
**Partly. A sign change somewhere before epoch 50 is close to forced. Its location between 10 and 20 is not.**

**1a. Endpoint result (forced).** Measure gain in v_50, the quantity used for the final choice.
- At t = 50, B keeps the 20 highest v_50, so B's choice is A's choice. C chooses from a subset, so its gain is ≤ 0 in every group, and < 0 whenever C drops the winner.
- C can drop it. The top-ranked V contributes only 3·2 = 6 to the score, while the other three features can contribute up to 600.
- So if C's mean gain is positive early, it must reach zero or below by the end. The evidence needed is only the early gain.

*Limit:* this concerns validation gain. The protocol reports **test** gain, where A's choice also carries selection noise. For F5 (σ = 0.020) the endpoint sign of the test gain is not forced by this argument.

**1b. Scorer mechanism.** C uses ranks, so every feature keeps nearly the same spread whether or not it still carries information.
- If the three trajectory features were pure noise, untied and independent, their combined standard deviation would be √3/3 ≈ 58% of the 3·R(V) term at every checkpoint.
- B has no such floor. A fixed weight therefore builds in a late penalty. (Ties in P reduce the figure.)

**1c. Why 10 to 20 is not forced.** Two facts from the actual generator work against the simple account.

*First, the ideal trend multiplier barely moves.* For the noiseless base curve, the remaining gain divided by the last five epochs' gain is κ = (1 − e^{−(50−t)/τ}) / (e^{5/τ} − 1):

| τ | t = 10 | t = 20 | t = 30 | t = 45 |
|---|---|---|---|---|
| 5 | 0.582 | 0.581 | 0.571 | 0.368 |
| 10 | 1.513 | 1.465 | 1.333 | 0.607 |
| 20 | 3.044 | 2.735 | 2.226 | 0.779 |

"Less horizon remains, so trend should count less" is a late effect. Between 10 and 20 any decline must come mainly from noise, ranking and competition at the retention boundary.

*Second, families push in different directions:*
- **F2 (plateau):** about 75% of flagged curves are mid-plateau at t = 10, against 28% at t = 20. Trajectory features penalize stalled curves that later resume, so this effect hurts C **early**.
- **F3 (late drop):** no drop has begun by t = 10 (r ≥ 15), so the t = 10 prefix carries no information about the flag. By t = 20, 29% of flagged drops have begun and are visible as falling increments. This effect helps C **late**.
- **F1, F4, F5:** no comparable sign argument was found.

The panel's sign at t = 20 is therefore a numerical fact about these constants, weights and family mix. It is contingent, but it is not a scientific unknown.

**1d. Design finding: F4 rarely tests what it was built to test.** A flagged slow-but-high curve can reach 0.88 by epoch 50 only if τ′ ≤ 23.0, which is at most 12.7% of flagged draws even at the maximum asymptote. In about 96% of groups an unflagged curve already has a latent final value of at least 0.883. "Slow but ultimately best" is mostly absent.

## 2. Does elementary estimation theory suffice?
**Yes for why a crossover exists. No for its epoch or size.**

Predict v_50 by v_t + β·T, with centred trend T and remaining gain h = v_50 − v_t. Then

MSE(β) − MSE(0) = β²·Var(T) − 2β·Cov(h, T).

- The trend helps exactly when 0 < β < 2β*, where β* = Cov(h, T)/Var(T).
- A fixed β crosses from helping to hurting when β* falls to β/2. This is ordinary regression with a misspecified coefficient.
- Arm D, which recalibrates the weight at each checkpoint, is the textbook remedy. Its grid includes B and C, so on development data it cannot do worse than either.

*Limits:* this is squared error, not top-20 retention, and C works on ranks. It explains the mechanism and does not predict the measured values. In addition, two noiseless points identify a and τ exactly in F1, so neither B nor C approaches the best use of the prefix. The study compares two misspecified rules.

**Consequence for AR-MINI-002:** any verdict (crossover, decline, inconclusive) would describe this panel. None would separate known theory from anything new.

## 3. Does the indistinguishable-prefix result reduce to combinatorics?
**The exact version does. The approximate version needs one standard step more.**

- **Exact.** If the winner is uniform over n configurations given the prefix, any rule keeping k has success probability k/n, by counting. With n = 100 and k = 20, false exclusion is 0.80, which is the N2 control already in the protocol.
- **Partial.** If the winner lies with probability q in a group of m that the prefix cannot separate, false exclusion is at least q·(1 − k/m) for k < m.
- **Approximate.** Let P_i be the prefix law when i wins and P_0 any reference law. Since P_i(i ∈ S) ≤ P_0(i ∈ S) + TV(P_i, P_0), averaging over i gives

  average success ≤ k/n + average TV(P_i, P_0).

  This is a routine change-of-measure bound of the Le Cam/Fano type with a list of size k. It is elementary information theory rather than pure combinatorics, and it is not new.
- **Precision needed:** 1 − k/n is an average or randomized-minimax statement. A deterministic tie rule such as "keep ids 0–19" fails with certainty when the winner is elsewhere.

## 4. Does a nontrivial certification question remain?
**None was found.** Each natural version maps to existing work.

| Certification question | Status |
|---|---|
| Guarantee with a known bound on future change | Non-stochastic best-arm identification and successive halving use such an envelope [1] |
| Cheapest certification with biased low-fidelity observations | Multi-fidelity best-arm identification has a tight instance-dependent lower bound and an asymptotically matching algorithm [2, 3] |
| Increasing, concave learning curves | Rising bandits: an error-probability lower bound matched up to constants [4]; the interval bound on final reward is explicit in [5] |
| False-exclusion rate on new, exchangeable groups with no curve model | Conformal risk control [6]. False exclusion falls as the retained set grows, which is the monotonicity it needs |
| Whether simple current-performance discarding is good enough | Studied empirically on neural-network tuning; a one-epoch top-k baseline is competitive [7] |
| Learning curves that cross | A long-recognized phenomenon, with surveys [8, 9] |

Without a bias envelope, a shape constraint or exchangeable past groups, §3 rules out a useful certificate. With any of them, the question falls in the table.

## 5. Can an unresolved boundary be stated precisely?
**The best candidate was tried, and it collapses.**

**Candidate:** for increasing concave curves, all observed to epoch t, which k should be kept to minimize worst-case final regret?

**Noiseless solution.** Let L_i = v_i(t), let Δ_i be the last increment, and let U_i = min(1, L_i + (50 − t)·Δ_i). Each final value can be anything in [L_i, U_i] independently, so

worst-case regret(S) = max(0, max_{i∉S} U_i − max_{j∈S} L_j).

An optimal S is either the top k by U, or the top k − 1 by U plus the configuration with the largest L. Only one retained L matters, so at most one slot is worth spending on it. This is a two-line result built on the interval bound in [5].

**It is also uninformative here.** With a = 0.9 and τ = 10, U reaches the cap of 1 at both t = 10 and t = 20, so such a curve can never be safely excluded.

**With noise,** what remains is sharp constants for a fixed-prefix, top-k variant of [4]. That is a technical refinement: no consequence for a decision was identified, there is no bounded route to a result, and its novelty was not established. It does not meet the ADMIT standard.

## 6. Where Gemini is challenged
| Conclusion attributed to Gemini | Assessment |
|---|---|
| STOP on the crossover-confirmation premise | **Agree**, on grounds checked against the code |
| Crossover is generator-induced | **Too strong as stated.** The scorer and the endpoint force an eventual loss of advantage. The generators do not force it by epoch 20, and F2 and F3 push the other way |
| The impossibility result is worth developing | **Disagree, if that was proposed.** Exact case: counting. Approximate case: a standard bound |

## 7. Why not REFRAME
A reframe needs a surviving question. The two nearest are: apply conformal risk control to early discarding on real curves, which is an application needing licensed data (AR-001 is on licence HOLD); or sharpen constants for concave curves (§5). Neither is a distinct scientific question for this programme.

**What would reopen the line:** a named decision, licensed real learning curves, and a stated reason that methods [1]–[7] fail on them.

## 8. Recommended disposition (founder decision)
1. Close AR-MINI-002 as **STOP, foundational**, before CAL. No calibration or experimental seed was used.
2. Do not spend Codex effort verifying C5. Its last independent status remains the C4 HOLD; C5 stays author-tested only.
3. Preserve all candidates, holds, protocols and checksums. This branch changes none of them.
4. Record "trajectory ranking helps early, hurts late" as **expected from known theory, not demonstrated here**.
5. Process lesson: AR-MINI-002 carried no Foundation Challenge. Item F3 of SL-GOV-FOUNDATION-001 (non-triviality) would have raised §1a and §2 before five implementation rounds.

## Sources
1. Jamieson and Talwalkar, Non-stochastic Best Arm Identification and Hyperparameter Optimization — https://arxiv.org/abs/1502.07943
2. Poiani, Degenne, Kaufmann, Metelli and Restelli, Optimal Multi-Fidelity Best-Arm Identification — https://arxiv.org/abs/2406.03033
3. Poiani, Metelli and Restelli, Multi-Fidelity Best-Arm Identification (NeurIPS 2022) — https://neurips.cc/virtual/2022/poster/54031
4. Mussi et al., Best Arm Identification for Stochastic Rising Bandits (ICML 2024) — https://proceedings.mlr.press/v235/mussi24b.html
5. Li et al., Efficient Automatic CASH via Rising Bandits, eq. 9 — https://arxiv.org/abs/2012.04371
6. Angelopoulos et al., Conformal Risk Control — https://arxiv.org/abs/2208.02814
7. Egele et al., early discarding after one epoch — https://arxiv.org/abs/2307.15422 and https://doi.org/10.1016/j.neucom.2024.127964
8. Mohr and van Rijn, Learning Curves for Decision Making: A Survey — https://arxiv.org/abs/2201.12150
9. Viering and Loog, The Shape of Learning Curves: a Review — https://arxiv.org/abs/2103.10948
