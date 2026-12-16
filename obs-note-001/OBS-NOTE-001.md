# When can an observer decide?

Sentinel Labs • OBS-NOTE-001 • 16 December 2026 • Internal research memo

**Preserve OBS-001 as a theoretical milestone.** Two environments can give an observer exactly the same evidence and require opposite decisions. This puts a limit on what more computation can achieve with that evidence. The result is a known kind of identification problem. We claim no new mathematical law.

## A decision with two possible worlds

The base forecast is 100. A learned correction adds 8. The observer can retain it, remove it or reverse it. Assume the entire visible history, including feedback timing, has the same distribution in both worlds. The table gives absolute errors.

| World | Outcome | Retain 108 | Remove 100 | Reverse 92 |
|---|---|---|---|---|
| A | 108 | 0 | 8 | 16 |
| B | 92 | 16 | 8 | 0 |

Any rule based on that history uses the same action probabilities in both worlds. Each column sums to 16, so even a randomized rule has expected error of at least 8 in one world. Removal attains that bound. A fair coin between retain and reverse does too.

## Which decision is justified?

Minimizing worst-case error favors removal among fixed actions here. If world A instead has known probability p, expected losses are 16(1 − p), 8 and 16p. Retain wins above one half. Reverse wins below it. At one half, all three tie. The answer depends on the decision criterion.

## The milestone for Sentinel

For a fixed decision, list the actions that minimize expected loss in each world compatible with the evidence and assumptions. A common optimal action exists exactly when those lists overlap across all worlds. The observer can sometimes settle the choice while the world itself remains uncertain. This test alone supplies no clock for when that will happen.

## What to measure next

For a fixed group, record the earliest time when every feasible completion gives the same winner. If later evidence only removes possibilities, the winner stays settled. A changing forecast target has no such guarantee.

# What can pending outcomes tell us?

**The question being settled matters.** Deciding which direction won across a fixed set of observations differs from deciding what will work on the next prediction.

## How selective release hides a difference

Take 100 cases in which each outcome either agrees with the full correction or equals its exact opposite. The correction has the same magnitude throughout. At the cutoff, 20 agreements and 20 disagreements have arrived. The remaining 60 could all go either way.

| Possible completion | Agree now | Added agreements | Final share |
|---|---|---|---|
| All pending disagree | 20 | 0 | 20% |
| All pending agree | 20 | 60 | 80% |

Both completions can match the visible record if the release mechanism is unrestricted. The observed 50% agreement alone cannot decide the winner. If release timing follows a known rule, it can exclude some completions and narrow the range.

## A conclusion that can survive every remaining outcome

In a different snapshot, 65 of 100 cases have arrived and 52 agree. Even if all 35 pending cases disagree, the final agreement share lies between 52% and 87%. Retaining must win for this fixed group under the equal-magnitude two-outcome assumptions. No prediction about future cases follows.

## A test for unequal errors

For each case, subtract the absolute error of retaining from the absolute error of reversing. Add the observed differences and the lowest possible difference for each pending case. If that lower bound is positive, retaining beats reversal for the full group. Compare against removal too before declaring a winner among all three.

This sufficient test is conservative when pending outcomes constrain each other. It does not require random release. A statistical forecast for a new case requires additional assumptions. No early stopping benefit has been measured in MINI.

# What the MINI generator permits

**OBS-002-C reported partial identifiability.** The code supports useful bounds on pending outcomes. The best action for the next prediction remains unresolved.

## The clock supplies a lower bound

Under natural feedback, a prediction at time t with known offset r and duration y completes at t + r + y. The observer sees completions strictly before the current time T. A pending trip therefore satisfies y ≥ T − t − r. For example, 70 minutes after prediction with a 15-minute offset, a pending duration is at least 55 minutes. The caps r ≤ 45 and y ≤ 120 guarantee full release once age exceeds 165 minutes.

## Where the review needs qualification

The observer uses earlier same-day releases. Until any are available, the frozen comparison keeps predictions identical in all three arms. There is a tie on these rows. Different average winners across entire environments cannot establish opposite optimal actions at that instant. Even the absence of a release can carry information once completion is possible.

Once feedback arrives, older completed cases allow comparison of fixed actions. Generalizing to the next case requires a stable relationship and enough representative evidence. The 165-minute bound guarantees release only. It gives no sample size or confidence guarantee.

## What survives from MINI-011

Across three seeds, reversal beat midpoint removal by 11.1–12.1 seconds of mean absolute error per prediction. The refit used target training weeks that could follow test weeks. Its recovery measures offline performance. Neither result demonstrates that the observer could select the repair in real time.

## Open question

At the first decision with a nonzero correction, can pending ages narrow the possible loss differences enough to rule out an action? Evidence about previous trips must still be linked to the current forecast. That link remains unproved.

## Evidence record

[OBS-001-C · Claude](https://github.com/skyhacker156/Sentinel_EAR/commit/d05e9e9f51ac73dd7d90484568e4518dceb2b696) | [OBS-001-G · Gemini](https://github.com/skyhacker156/Sentinel_EAR/commit/c80b518830e7affcd45ecc76265ca0f244cdd0bb) | [OBS-002-C · Claude](https://github.com/skyhacker156/Sentinel_EAR/commit/7a543acfcbc9b3bb93cbafad596297827a753217)

[Generator](https://github.com/skyhacker156/Sentinel_EAR/blob/cc2ceeb3dbd8e5145161b75a7fdafcb8e2e6213b/trx001_mini008/mini008.py#L150-L170) | [Frozen comparison](https://github.com/skyhacker156/Sentinel_EAR/blob/cc2ceeb3dbd8e5145161b75a7fdafcb8e2e6213b/trx001_mini010/PLAN.md) | [MINI-011](https://github.com/skyhacker156/Sentinel_EAR/commit/45cb8f82449c4b17fb0ac99e790789fb10e7f39b) | [Reproduction](https://github.com/skyhacker156/Sentinel_EAR/commit/e12af8f9a21f450d10c3090d0b7dc18cc95c5fda)

[Related theory · Ben David, Lu, Luu & Pal (2010), Impossibility Theorems for Domain Adaptation](https://proceedings.mlr.press/v9/david10a.html)

Internal assessment only. No new experiments. MINI closed. HFX-001 STOP. Activation NONE.
