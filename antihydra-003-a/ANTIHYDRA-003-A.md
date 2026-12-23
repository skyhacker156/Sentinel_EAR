# ANTIHYDRA-003-A | Structural discovery

Sentinel Labs / Subutai / ANTIHYDRA-003-A · Claude · 22 December 2026

**Result: one candidate survives as a proved theorem, one is a null result, and one is a minor proved fact.** None of
them settles survival. ANTIHYDRA-001 (as verified in `codex/antihydra-001-v`, `770ced0c`) and the 002-A STOP are
preserved. No originality is claimed.

**Computational limits, declared before running:**
- orbit of 8: at most 4,000 steps, with steps 3,000 to 3,900 used as an unseen segment;
- controls: starting values a₀ = 2 to 2,000, 1,500 steps each, exact integers;
- finite-horizon dynamic programming to length 18;
- total run time under 2 seconds. Nothing larger was run.

Notation: λ = 2/3, aₙ = Tⁿ(a₀), wₙ = aₙ mod 2, bₙ the reserve, ξ = lim (2/3)ⁿaₙ.
τₙ = (1/3)Σⱼ wₙ₊ⱼλʲ ∈ (0, 1), so aₙ = ξ(3/2)ⁿ + τₙ and frac(ξ(3/2)ⁿ) = 1 − τₙ (001-E; 001-V item 8).

## Candidate 1: the survivor envelope (proved)

**Observation that led to it.** The tail sums τₙ weight early odd steps most heavily, and a surviving orbit cannot
put odd steps early when its reserve is low. So low reserve should force τₙ to be small, which means the fractional
part of ξ(3/2)ⁿ must be large.

**Theorem 1.** For B ≥ 0, let V(B) be the supremum of S(w) = Σⱼ≥₀ wⱼλʲ over infinite 0/1 words w whose reserve walk
(+2 on 0, −1 on 1), started at B, never goes below 0. Then

  V(B) = 3 − (27/19)·(2/3)ᴮ,

and the supremum is attained exactly by the word 1ᴮ(011)^∞.

*Proof:*
- **Bellman equation.** V satisfies V(0) = λV(2) and, for B ≥ 1, V(B) = max(λV(B + 2), 1 + λV(B − 1)). This is
  first-step analysis.
- **The formula solves it.** For B ≥ 1, (1 + λW(B − 1)) − λW(B + 2) = 1 − λᴮ > 0, so the odd step is strictly
  better. At B = 0, λW(2) = 2 − 8/19 = 30/19 = W(0).
- **Uniqueness.** The Bellman operator contracts the sup norm by λ < 1 on bounded functions. V is bounded by 3, so the
  bounded solution is unique and V = W.
- **Equality case.** The strict preference at every B ≥ 1, and the forced even step at B = 0, give exactly one optimal
  word: 1ᴮ then (011)^∞. ∎

Checked exactly: the Bellman identity for B ≤ 5, and finite-horizon optima bracketing V(B) for B ≤ 4, horizon 18.

**Corollary 2 (necessary condition for survival).** Applying Theorem 1 to the tail from step n, with B = bₙ: if the
orbit of a₀ never halts, then for every n,

  frac(ξ(3/2)ⁿ) ≥ (9/19)·(2/3)^{bₙ}.

**Corollary 3 (time to halting).** If frac(ξ(3/2)ⁿ) = (9/19)(2/3)^{bₙ} − δ with δ > 0, the orbit halts within
⌊log δ / log(2/3)⌋ + 1 further steps.
*Proof:* surviving K more steps gives τₙ ≤ V(bₙ)/3 + λᴷ, so δ ≤ λᴷ. ∎

**Extremal point.** The word (011)^∞ is the 2-adic rational 10/19 (001-E, Theorem 3). Its real value is also 10/19
(= V(0)/3). So the envelope at reserve 0 is attained by a periodic rational survivor, with the same value in both
completions.

**Tests:**

| Test | Result |
|---|---|
| Orbit of 8, n < 3,000 | Never violated. Tightest at n = 0: frac(ξ) ≈ 0.864 against a bound of 9/19 ≈ 0.474 (log-ratio 0.601) |
| Unseen segment, 3,000 ≤ n < 3,900 | Never violated, and vacuous there: log-ratio ≥ 637, because (2/3)^{bₙ} is tiny |
| Survivors among a₀ ≤ 2,000 (758 of 1,999) | No violation, as the theorem requires |
| Halters among a₀ ≤ 2,000 (1,241) | 125 violate it before their final odd run starts (early warning, at most 7 steps ahead, median 1); 871 only inside the final run; 245 never |

**Is it trivial?** It is not one of the established identities. It combines the τₙ representation with a discounted
optimization over ballot paths. It is elementary.

**What it does and does not do:**
- It links Antihydra's reserve directly to Mahler's fractional parts: **low reserve at time n forces frac(ξ(3/2)ⁿ)
  away from 0 by an explicit amount.** I did not see this relation in the earlier returns.
- It is only a necessary condition, and it becomes vacuous once bₙ exceeds a few dozen. It says something only at
  low-reserve times. For the orbit of 8 those are confined to the start, as far as computed.
- **Precise open question it raises:** do the low-reserve times of the orbit of 8 recur? Equivalently, are there
  infinitely many n with bₙ ≤ B for some fixed B? If they do, Corollary 2 becomes a recurring constraint on
  frac(ξ(3/2)ⁿ) at those times. That is the only place a Mahler-type argument could engage. No such argument is known
  to me.

## Candidate 2: carry propagation (null result)

aₙ₊₁ = aₙ + ⌊aₙ/2⌋, so binary addition gives s₂(aₙ₊₁) = 2s₂(aₙ) − wₙ − cₙ, where cₙ counts carries and s₂ is the
number of 1-bits. Checked for n < 1,500. This follows directly from s₂(x + y) = s₂(x) + s₂(y) − carries. It is
trivial.

Against random integers of the same bit lengths:
- carries per bit: 0.4990 (orbit) against 0.5000 (random);
- 1-bits per bit: 0.5006;
- correlation of the carry excess with the current parity: −0.007; with the next parity: −0.055 (about 2 standard
  errors from 1,300 samples, one of several looks, so not meaningful).

**No structure found that distinguishes the orbit from random integers. No conjecture.**

## Candidate 3: neighbouring starting values (minor, proved)

**Observation.** (2/3)ⁿ(Tⁿy − Tⁿ8) settles to six digits within 300 steps, giving ξ(y) − ξ(8):
- y = 9: 0.348567;
- y = 10: 1.644138;
- y = 16: 7.953017;
- y = 24: 15.861613.

This is expected from aₙ − ξ(3/2)ⁿ ∈ (0, 1).

**Proposition 4.** ξ is strictly increasing on the integers ≥ 2.
*Proof:* for y > x, let dₙ = Tⁿy − Tⁿx ≥ 1 (T is strictly increasing). Write fₙ = dₙ − 1.
- If fₙ ≥ 1, then fₙ₊₁ ≥ 1.5fₙ.
- If fₙ = 0, it stays 0 while Tⁿx is even and becomes 1 at the first odd Tⁿx.
- The orbit of x > 1 is not eventually even (001-V item 6), so fₙ eventually grows geometrically, and
  ξ(y) − ξ(x) = lim (2/3)ⁿdₙ > 0. ∎

This follows easily from established facts. It is not a substantive discovery and gives no constraint on halting.

## Summary

- **Proved:** Theorem 1 and Corollaries 2–3, and Proposition 4.
- **Empirical only:** the test table, the carry statistics, the neighbour gaps.
- **Not inferred:** anything about survival beyond the steps computed.

Author work, not independently checked. Activation NONE.
