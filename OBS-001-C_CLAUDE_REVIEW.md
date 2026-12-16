# OBS-001-C — Mathematical review (Claude)

Sentinel Labs / Subutai / OBS-001 · Independent review · 16 December 2026
Scope: theoretical only. No implementation, simulations, new experiments, publication or trading. Activation NONE.

## Verdict

Before any target outcome is released, the information available at t cannot determine whether to retain, remove or reverse the correction. In two worlds that look identical, retain is the only best action in one and reverse is the only best action in the other. Removal gives the lowest worst-case regret, but it is not a neutral default: its expected loss is lowest only when retain and reverse are judged exactly equally likely, or when the correction has lost most of its size. Released outcomes help only if the release mechanism is assumed independent of the outcomes, or is modelled.

## 1. Minimal pair

Let R = Y − b, so the loss is |R − mz|. Fix an observed z ≠ 0. World A: R = z. World B: R = −z. Inputs, b, z, source training and the frozen model have the same law in both worlds, and no target outcome has been released.

| Loss (units of \|z\|) | m = +1 | m = 0 | m = −1 |
|---|---|---|---|
| World A | 0 | 1 | 2 |
| World B | 2 | 1 | 0 |

Best actions {+1} and {−1} are disjoint. At z = 0 all three actions tie, so the counterexample needs P(z ≠ 0) > 0.

- Randomization. A mix (π₊, π₀, π₋) has regret π₀ + 2π₋ in A and π₀ + 2π₊ in B. The larger is at least their average, which is 1. Removal achieves exactly 1, as does a 50/50 mix of ±1. Randomization cannot beat removal.
- Removal as fallback. Removal is minimax-regret (and minimax-loss). Under a prior π on A, expected losses are 2(1−π), 1, 2π; removal is best only at π = ½, where all three tie. Strict preference for removal needs a third world, e.g. R ≈ 0.

## 2. Alternating two-state process

The pair is a general counterexample about the decision problem, not a fact about any one generator. It embeds in an alternating process whenever the target mean duration D, or the map from D to the effect of z, is not identified from observables. Blocking assumptions:

- the inputs reveal the hidden state, so D is estimable from input run lengths, **and** the generator's map from D to the effect of z is known; or
- stationarity, feedback delay independent of outcomes, and some released outcomes with z ≠ 0.

The 11.1–12.1 s result is a different kind of claim: a retrospective average over all t, one generator, three seeds, compared only with m = 0. It shows neither that reversal is best at each t nor that it beats retaining. Also, z was centered on the source distribution; in the target E[z] may not be 0, so m = 0 is not "no correction."

## 3. Sufficient cue

Assume R = βz + ε, ε symmetric about 0 and independent of z and of release, β constant over the target period. Then E|R − mz| increases in |z|·|β − m|. Rule: retain if β > ½; remove if |β| < ½; reverse if β < −½; at |β| = ½ the two nearest actions tie. β is estimable by median regression on released outcomes.

Failure when delay depends on the outcome. Let p = P(R = z); expected losses are 2(1−p), 1, 2p.

- World A: p = 0.8; agreeing outcomes released w.p. ¼, disagreeing w.p. 1.
- World B: p = 0.2; rates swapped.

Both release 40% of outcomes, half agreeing. Plug-in p̂ = ½ gives a tie/removal, costing 1 against the best achievable 0.4 (2.5×).

Timing helps only through a known outcome→delay link: then the pending count is informative and inverse-probability weighting identifies p. Here 60% are pending in both worlds, so timing carries nothing. This cue is sufficient, not minimal; weaker conditions (location of the conditional median of R on the grid {−z, 0, z} plus an integral condition) also suffice. No minimum is proved.

## 4. Few releases, outcome-dependent delay

Released outcomes identify only the released distribution. Without a selection model, p is bounded: p ∈ [ρa, ρa + 1 − ρ], ρ = released fraction, a = agreement rate among released. The example gives [0.2, 0.8], straddling ½. Retain is identified only when ρa > ½; reverse only when ρ(1 − a) > ½. Either requires more than half of all outcomes released, so a few releases cannot settle the action.

## Strongest objection

"Expected loss conditional on information at t" presumes a single probability law. Without a prior this is partial identification and "optimal action" is undefined; choosing minimax regret (→ removal) is a criterion choice, not a derivation. The framing also forces one m for all t, though the best action may depend on the hidden state.

## Unresolved question

In the study's generator, is the effective coefficient β a known monotone function of D, estimable from observed inputs alone, and at what D does it cross ±½?
