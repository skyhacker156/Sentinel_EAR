# OBS-003-C — Earliest decision identifiability (Claude)

Sentinel Labs / Subutai / OBS-003 · 16 December 2026 · Theoretical assessment only; returned in chat and archived here at founder request. No code, experiments or execution. Activation NONE.

**Prospective verdict (B).** Using only the stated information, the ages of unresolved cases cannot rule out any action at the first nonzero correction. Only the outcome range can: action m (prediction p_m = b + mz) can never be uniquely optimal when no y in [0, 120] is strictly closer to p_m than to both other predictions. Every remaining action is uniquely optimal in some world with an identical visible history. So without an added link between old and new outcomes, ages can neither discard an action nor guarantee a winner. In the fixed past group (A) they can do both, but that is retrospective certainty about cases already forecast, not a prospective decision rule.

## General proof

**1. Fixed group (A).** For one case i and two actions m and m′, the loss difference is f_i(y) = |y − p_m| − |y − p_m′|. It is a monotone clipped ramp with range ±|m − m′||z_i|, so over a pending interval I_i = [ℓ_i, 120], where ℓ_i = max(0, T − t_i − r_i), its extremes sit at the endpoints. The exact bound on the total difference Δ is:

sup Δ(m, m′) = Σ_resolved f_i(Y_i) + Σ_pending max(f_i(ℓ_i), f_i(120)), and inf Δ is the same with min.

- **Why summing individual extremes is sharp:** the stated information puts no joint restriction on the pending outcomes. The feasible set is a product of intervals, and Δ is separable across cases, so its sup over a product is the sum of the individual sups.
- **Effect of dependence:** a dependence model, such as a shared hidden state, shrinks the feasible set. The summed extremes then become an outer bound. That bound is conservative, so it may miss a guarantee that actually holds, but it never asserts a false one.

**Guarantee conditions.** Action m is a guaranteed winner, with ties possible, iff sup Δ(m, m′) ≤ 0 against both other actions. It is the unique winner under every completion iff both sups are < 0.

**Earliest guaranteed win.** Evidence is nested: as T rises, ℓ_i rises, and a release collapses I_i to a point inside it. Feasible sets only shrink, so once a guarantee holds it persists. The earliest guaranteed win T\* is the first T at which the condition holds. Once T > max t_i + 165 every case has resolved, so a uniquely realized winner is certain by then; otherwise only a tie is.

**Check** (b = 60, z = 10, r = 15, so predictions are 70 / 60 / 50 and ℓ = age − 15):

| Age | ℓ | sup Δ(+1, 0) | sup Δ(+1, −1) | sup Δ(0, −1) |
|---|---|---|---|---|
| 79 | 64 | +2 | −8 | −10 |
| 80 | 65 | 0 | −10 | −10 |
| 81 | 66 | −2 | −12 | −10 |

- **Age 79:** reverse is ruled out (removal strictly beats it from age 71 on). A winner isn't guaranteed: Y = 64 gives remove 4 against retain 6. This is the "discard one, no winner" case.
- **Age 80:** retain is guaranteed, but only weakly. It ties remove at Y = 65, and that completion is still feasible because g = T is not earlier than T.
- **Age 81:** retain wins uniquely under every completion.

**2. Next forecast (B).** At the first nonzero correction, every earlier case had z = 0. All three arms tied on those cases, so past scores say nothing about the actions. With no law linking the new outcome Y_new to history, any conditional law on [0, 120] is admissible.

Hold the laws of all earlier cases fixed and identical across worlds, and make Y_new independent of them. Define action m's open cell C_m as the outcomes strictly closer to p_m than to both other predictions. In world W_m, put Y_new as a point mass in C_m ∩ [0, 120]. Then m is uniquely optimal there, and every world has the same visible history.

The cells are the interval (b − |z|/2, b + |z|/2) for remove and the two half-lines beyond it for retain and reverse. If C_m misses [0, 120], m is weakly dominated at every outcome and cannot be uniquely optimal under any law.

**Predictions outside the range:**
- b = 115, z = 10 gives p₊ = 125. Retain's cell starts at 120, so retain is out; at best it ties at Y = 120.
- b = 112, z = 10 gives p₊ = 122. Retain is still possible for Y in (117, 120].

So this is three separate worlds, one per action, not just two opposing winners.

## Additional assumption: an explicit link

**Link K:** for some pending case j and a known K ≥ 0, Y_new ≥ Y_j − K. Case j's age gives Y_j ≥ a_j − r_j, so Y_new ≥ λ = a_j − r_j − K.

**Implication** (z > 0):
- If λ > b − z/2, reverse has strictly higher expected loss than remove under every law satisfying K.
- If λ > b + z/2, retain is the unique winner.

**Proof.** On outcomes above the midpoint between two predictions, the higher prediction is strictly closer. Strict pointwise dominance on the support integrates to a strict expected-loss inequality.

**Limit.** Ages supply only lower bounds, so they can only favour the higher prediction: retain when z > 0, reverse when z < 0. They can never guarantee remove.

**Failure case.** Suppose the hidden state alternates between case j's forecast and the new one. With b = 60, z = 10 and λ = 70, the rule picks retain. Y_new = 50 then makes reverse optimal, and retain loses 20 against 0.

**Can later releases challenge it?** Yes, but only for later decisions. Once both cases resolve, any pair with Y_new < Y_j − K falsifies the link, while agreement never proves it. Early checks that use only released pairs over-represent short Y_j, so they make the link look easier to satisfy than it is. A complete check has to wait 165 minutes.

## Timing information versus a weaker observation set

The ages themselves are computable from timestamps. What timing adds is the pending indicator, a censored observation of the outcome: {Y_i ≥ T − t_i − r_i}.

- **Without pending status** (forecasts and timestamps only), Y_i is only known to lie in [0, 120]. The check case could not then rule out reverse at any age.
- **The range and the 165-minute bound are known constraints, not new information.** The elimination of actions in B uses nothing else.
- **In A, pending status is new information:** it bounds the very outcomes being scored.
- **In B, it is new information too,** but about other cases' outcomes. Without a link like K it is irrelevant to the decision.

## Unresolved generator questions

1. Does the alternating hidden state imply any lower-bound link like K, with what value of K, and how often does a state switch between t_j and T break it?
2. Is the first nonzero correction always issued while some earlier case is still pending, or can the history be fully resolved by then?
