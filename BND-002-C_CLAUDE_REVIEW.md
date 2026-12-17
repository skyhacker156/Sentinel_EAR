# BND-002-C — Retain, remove or reverse before the next outcome (Claude)

Sentinel Labs / Subutai / BND-002 · 16 December 2026 · Independent mathematical review; returned in chat and archived here at founder request. No code, experiments or simulations. MINI closed. Activation NONE.

Dispatch: `BND-002_Claude.txt` on `dispatch/bnd-002-c` at abc838dd05f7302ff4714a7a7177cb9bf46d913a. Source read: `trx001_mini008/mini008.py` at the same commit (lines 282–317).

## 1. Can two laws look the same but disagree on the best action?

Yes.

- **Same observed history:** take Y = 120 with certainty in one law and Y = 0 in the other, with identical evidence. Both laws give the history positive probability, yet one makes "high prediction" the unique optimum and the other makes "low prediction" the unique optimum. One history never pins down the law.
- **Same law of observations:** this is stronger but still not enough. Suppose the new Y follows the same joint law (with the evidence) as earlier released outcomes, held stationary across T. Then the conditional law of Y given the evidence is identified, and only ties remain. Drop stationarity — the 120→480 dwell shift does exactly that — and two laws can agree on everything observed before T yet disagree about Y. Incompatible optima are then possible again.

## 2. Sharp condition

- Let ζ = |z|. The high prediction is b+ζ; it belongs to m = +1 when z > 0 and to m = −1 when z < 0.
- Let F be the set of values Y can take. Expected loss is linear in the law, so the extreme cases are single-point laws.
- An action is uniquely optimal under every compatible law iff F lies inside its open cell:
  - high: y > b+ζ/2
  - middle: b−ζ/2 < y < b+ζ/2
  - low: y < b−ζ/2
- It is optimal but possibly tied under every law iff F lies inside the closed cell.
- Under support constraints alone, being robustly best is the same as winning for every realized Y.

**Demo: b = 60, z = 10** (predictions 50, 60, 70; midpoints 55 and 65).

- Old event pending at elapsed duration 80, so Y_old ≥ 80. The worst case allowed is Y_old = 80.
- **Hard link** Y ≥ Y_old − K, so F = [80−K, 120]:
  - The 70 prediction is uniquely robust iff K ≤ 14.
  - At K = 15 it ties with 60 at Y = 65.
  - For K ≥ 16 nothing is certified.
  - For z = −10 the same holds, but the action is reversal (m = −1 predicts 70).
- **Fallible link**: at least 1−δ of the probability sits on [L, 120], with L = 80−K. The rest can go anywhere.
  - The worst-case law puts weight 1−δ on the point L and weight δ at some Y at or below the rival's prediction.
  - **Against 60**, the loss difference |y−70| − |y−60| is +10 for y ≤ 60, −10 for y ≥ 70, and 130 − 2y in between. The 70 prediction must beat 60 under every compatible law, which needs:
    - δ < 1/2 when K ≤ 10
    - δ < (15−K)/(20−K) when 10 < K < 15
    - when K ≥ 15, the best possible is a tie at δ = 0
  - **Against 50**: δ < (2L−120)/(2L−100), which is looser. At K = 14 this rival gives δ < 3/8, while 60 gives δ < 1/6.
- **When are these bounds attained?** They are exact suprema only if:
  - the class of compatible laws contains these two-point laws (no unimodality, smoothness or generator structure added);
  - the link holds with equality;
  - Y_old = 80 is possible;
  - L is an integer.

  Any extra restriction makes them conservative rather than exact.
- **Is a guarantee over one rival enough?** No. The condition must hold against every rival separately, and here the middle prediction (60) is the binding one.

## 3. Gap beyond standard theory and model check

- The general result is standard: it is dominance over a set of compatible laws (in the sense of Manski, Γ-minimax and Walley). No nontrivial gap there.
- **Hard link in MINI-008?** None exists.
  - In the generator, Y − Y_old is driven by:
    - 3(B − B′), where the two counts have no deterministic relationship;
    - a ⌊(46−r)/4⌋ difference of up to 11;
    - ε − ε′, spanning 28;
    - I − I′, which can be anywhere from −20 to 20.
  - Only K ≈ 120 holds for certain, and that constrains nothing.
  - Persistence of u and B gives at most a fallible link. Its δ depends on the dwell P, and the observer cannot see P because the regime label is excluded.
- **Information set A:**
  - `rh_feat` sets RH = 0 and RH_none = 1 when nothing has been released.
  - z is nonzero only if the centered term is applied to these "no release" rows, e.g. −β·median, using the training-fold median from line 317.
  - That definition lives in MINI-009/011, which were not read. Unverified.
- **Information set B:**
  - Earlier releases on the same day under P480 inform δ empirically. That rests on within-day stationarity and carries sampling error.
  - Pending status adds only the lower bound Y_old ≥ a, which matters only through the link.

## Decisive objection

Certifying reversal before the outcome needs a link with δ below the threshold above. In MINI-008, δ depends on the dwell time — the very quantity that shifted — and it cannot be identified at T without regime information. The 11.1–12.1 s gain is a winner under one fitted law, not a robust certificate.

**Classification: SPECIFIC OPEN QUESTION.** The mathematics is COVERED; the open part is whether any link meeting the δ condition is available at T before Y is observed.

## What would change this

- an observable statistic available at T that bounds δ uniformly across P;
- a z definition showing that set A forces z = 0, which makes A trivial;
- a proof that the dwell shift leaves u-persistence bounded away from the training value in a known direction.
