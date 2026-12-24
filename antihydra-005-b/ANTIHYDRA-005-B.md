# ANTIHYDRA-005-B | Does backward history restrict future bankruptcy?

Sentinel Labs / Subutai / ANTIHYDRA-005-B · Claude · 23 December 2026

## Classification: POPULATION REDUCTION ONLY

**Valid backward history acts on future bankruptcy only by thinning the candidate population**, by the exact factor
(2/3)ᵏ per k steps of required history. Five reasons:

1. **No arithmetic incompatibility exists.** Every block of 2ᴸ·3ᵏ consecutive integers contains exactly
   2ᵏ·N_{L,B} integers that have k valid preceding steps and go bankrupt within L steps (Theorem 2).
2. **History contributes no structural factor.** Averaged over all positions of the window, the dangerous count equals
   the population baseline exactly (Theorem 1).
3. **Inheritance from the actual orbit is negligible.** In the relevant range of depths, candidates other than aₙ
   share none of the actual orbit's future (Theorem 4).
4. **A history-based exclusion bound valid for every n would be strictly stronger than the conjecture** (Theorem 3).
5. **The actual windows behave like the baseline.** K(40) = 13, against 14 to 20 in the six neighbouring windows,
   and the counts track (2/3)ᵏ thinning throughout (§5, empirical).

Every exclusion observed so far, including the founder's step-40 example, is a short-window sparsity outcome.

No independence, equidistribution, irrationality or transcendence is assumed. No general proof is claimed. All
unrelated STOP decisions are preserved. No originality is claimed.

## Definitions

- **Window:** Iₙ = [⌊7·3ⁿ/2ⁿ⌋ + 1, ⌊8·3ⁿ/2ⁿ⌋]. It contains aₙ, because (a₀ − 1)(3/2)ⁿ + 1 ≤ aₙ ≤ a₀(3/2)ⁿ.
- **History:** Pₖ = Tᵏ(ℕ), the integers with at least k valid preceding steps. It is a union of 2ᵏ classes mod 3ᵏ
  (005-A, Theorem 1).
- **Danger:** F_{L,B} = integers whose walk (+2 even, −1 odd) from reserve B goes below 0 within L steps. It is a union
  of N_{L,B} classes mod 2ᴸ, where N_{L,B} is exact by dynamic programming.
- **Counts:** Rₖ(n) = |Pₖ ∩ F_{L,bₙ} ∩ Iₙ|, and **K(n) = min{k : Rₖ(n) = 0}**, with bₙ the actual reserve.
- **Fastest bankruptcy:** L = bₙ + 1. Then F is the single class y ≡ 1 (mod 2^{bₙ+1}), and K_fast(n) is the
  corresponding value of K(n).

## 1. Reconciliation with 005-A (task 1), reproduced exactly

One exact pass over all 11,057,332 integers of I₄₀ (`window.c`), with B = b₄₀ = 20 and L = 40.

| k | 2 | 4 | 8 | 12 | 13 | 16 |
|---|---|---|---|---|---|---|
| \|Pₖ ∩ I₄₀\| | 4,914,370 | 2,184,164 | 431,440 | 85,223 | 56,815 | 16,834 |
| Rₖ | 85 | 36 | 4 | 1 | **0** | 0 |

- The 005-A values (2,184,164 / 36, 431,440 / 4, 85,223 / 1, 16,834 / 0) reproduce exactly.
- **The reported bounds 12 < K(40) ≤ 16 sharpen to K(40) = 13 exactly.**
- The single depth-12 candidate is **y = 78,479,361** = T¹²(604,868). It goes below 0 at step 33 of 40.
- The founder's fastest case reproduces: six candidates with depths 3, 0, 1, 2, 0, 4, so **K_fast(40) = 5**.
- Other horizons at n = 40: K = 9 (L = 30), 13 (L = 40), 13 (L = 60), 13 (L = 100).

## 2. Exact counting baselines (task 2), proved

**Theorem 1.**
(a) For any window I = [X, Y] with X ≥ 2, |Pₖ ∩ I| lies in [|I|(2/3)ᵏ − 1, |I|(2/3)ᵏ + 2).
*Proof:* Tᵏ is increasing, with (z − 1)(3/2)ᵏ + 1 ≤ Tᵏz ≤ z(3/2)ᵏ. So {z : Tᵏz ∈ I} is an interval whose ends
are pinned to within one unit. ∎ Observed: deviations below 1 for every k ≤ 16 at n = 40.
(b) Pₖ ∩ F_{L,B} is periodic with period M = 2ᴸ3ᵏ and contains exactly 2ᵏN_{L,B} elements in every period (CRT,
gcd(2ᴸ, 3ᵏ) = 1). Hence the **average over all M translates** I + t of |Pₖ ∩ F ∩ (I + t)| is exactly
β = |I|·(2/3)ᵏ·N_{L,B}/2ᴸ.
(c) **Fastest family, exact block identity.** The J candidates in Iₙ form an arithmetic progression with difference
2^{B+1}, which is coprime to 3. So any 3ᵏ consecutive terms meet every class mod 3ᵏ once, and
Rₖ = 2ᵏ⌊J/3ᵏ⌋ + ε with 0 ≤ ε ≤ min(J mod 3ᵏ, 2ᵏ). Consequently **K_fast(n) ≥ ⌊log₃ J⌋ + 1.** Verified for
n = 20 to 200, k ≤ 7: no violation.

## 3. Arithmetic incompatibility versus statistical sparsity (task 3), proved

**Theorem 2.** If N_{L,B} > 0, then Pₖ ∩ F_{L,B} ≠ ∅, and every window of at least 2ᴸ3ᵏ consecutive integers meets it
(Theorem 1(b)).
**Corollary.** An exclusion Rₖ = 0 in Iₙ can occur only when |Iₙ| < 2ᴸ3ᵏ, that is, inside less than one period, and
then it depends on where the window sits. **No exclusion is arithmetic: every one is a property of a particular short
window.**
- At n = 40 with L = 40, 2ᴸ exceeds |I₄₀| by a factor of 10⁵. Even k = 0 is short.
- In the fastest case at n = 40, J = 6 < 3² already at k = 2.

**Inheritance (Theorem 4, proved).** Write Zₖ = {z : Tᵏz ∈ Iₙ} for the pool. For z ∈ Zₖ with
v = v₂(z − aₙ₋ₖ) ≥ k, the candidate Tᵏz shares exactly v − k of aₙ's next parities. This follows from the exact shift
law Tᵏ(x + 2ᵛq) = Tᵏ(x) + 3ᵏ2^{v−k}q.
- Since |z − aₙ₋ₖ| < |Zₖ| ≈ (3/2)^{n−k}, the shared part is at most log₂|Zₖ| − k, and it is zero once
  k ≳ 0.369n (from k = 15 at n = 40).
- At k = 12, at most 21 of the 85,223 candidates share even one forced parity with the actual future.
- The depth-12 witness shares none.

**So the safety of the actual orbit does not propagate to the candidates that history leaves.**

## 4. Uniform depth bounds (task 4), proved

**Theorem 3 (monotonicity and strength).**
(a) Rₖ₊₁ ≤ Rₖ, because Pₖ₊₁ ⊆ Pₖ.
(b) Pₙ ∩ Iₙ = {aₙ}. Proof: T^n z ≤ 7(3/2)ⁿ < min Iₙ for z ≤ 7, and Tⁿz ≥ 8(3/2)ⁿ + 1 > max Iₙ for z ≥ 9. The actual
point has depth exactly n.
(c) Hence Rₙ = [aₙ ∈ F], and **K(n) ≤ n ⇔ aₙ is safe** for horizon L.
(d) **Fastest reduction.** If the orbit ever halts, it does so by an all-odd run from the start j of its final run,
which is exactly F_{bⱼ+1, bⱼ}. So **the conjecture ⇔ K_fast(n) ≤ n for all n** (equivalent to 001-A, Lemma 4).
(e) **Any bound K(n) ≤ g(n) with g(n) < n, valid for all n, implies survival.** It is strictly stronger, because it
also asserts that about (3/2)^{n−g(n)} other integers are safe against bₙ. The n = 40, k = 12 witness shows this can
fail while aₙ is safe.

**Conditional growth.** By Theorem 1(c), K_fast(n) ≥ ⌊log₃ Jₙ⌋ + 1 with Jₙ ≈ (3/2)ⁿ/2^{bₙ+1}.
- If bₙ ≤ (log₂(3/2) − δ)n infinitely often, K_fast is unbounded, growing at least like δn/log₂3 on those n.
- If bₙ ≥ log₂(3/2)·n + 4 eventually, Jₙ = 0 and the family is empty.

Neither hypothesis is proved.

## 5. Counterexamples to proposed inequalities (task 5), empirical, exact integers

| Proposed inequality | Refuted by |
|---|---|
| K_fast(n) ≤ 5 (generalizing the step-40 example) | n = 31: K_fast = 11. The maximum over n ≤ 200 is 32 at n = 123 (J = 126,641) |
| K(n) ≤ heuristic expected-one depth + 3, where h = ln(\|Iₙ\|ρ)/ln 1.5 | n = 34: K = 14, h = 1.92. n = 30: K = 10, h = 1.36 |
| K(n) ≤ 0.41n | n = 34: K = 14 > 13.94 |
| K(n) nondecreasing in n | n = 34 → 35: K goes 14 → 0 |
| K depends only on \|I\|, B and L | Same length, B, L, shifted windows: K = 15, 16, 19, 14, 17, 20 against 13 for I₄₀ |
| K_fast(n) ≤ log_{1.5}J + 1 | n = 100: 11 > 8.7 |
| K(n) ≤ inheritance threshold | n = 34: K = 14 > 13 |

**Surviving within the range checked:** K(n) ≤ 0.42n for n ≤ 40 at L = 40, and K_fast(n) ≤ 0.375n for n ≤ 200.
Both are finite observations, not bounds.

**Baseline tracking at n = 40, L = 40** (Rₖ against β): 186/175.1, 85/77.8, 36/34.6, 12/15.4, 4/6.8, 1/1.35,
0/0.90. The actual window's total of 186 lies close to its neighbours' 168 to 180. **No sign of an orbit-specific
deficit.**

## 6. Does the actual history satisfy the derived bounds? (task 6)

- **Necessarily:** depth(aₙ) = n (Theorem 3(b)), the lower bound K_fast(n) ≥ ⌊log₃ Jₙ⌋ + 1 (Theorem 1(c)), and the
  baseline identities.
- **Only through survival:** K(n) ≤ n holds exactly when aₙ is safe (Theorem 3(c)). Verified finitely: n ≤ 200 for
  the fastest family, n ≤ 40 for L = 40 and 80. **The available history therefore certifies nothing that the orbit
  does not already show.** Requiring history never excludes the actual point, which has full depth n. It excludes
  other integers only at an exponentially larger cost than computing aₙ directly.

## Findings by status

- **Proven:** Theorems 1–4, the fastest reduction, the shift law, the identity K(40) = 13 for L = 40 (exact
  computation), and the explicit witness y = 78,479,361.
- **Conditional:** unbounded K_fast if the reserve stays below 0.585n infinitely often. Empty fastest family if it
  stays above.
- **Empirical:** baseline tracking, the neighbour-window comparison, the K(n) and K_fast(n) tables, and the
  inequalities that survive in the checked ranges.

## Reproduction

```
gcc -O3 -march=native -o window window.c
python3 -I census.py     # about 50 s on 2 cores; writes census_output.txt
python3 -I details.py    # witnesses; writes details_output.txt
```

Bounded computation: windows up to 1.1 × 10⁷ integers, horizons up to 100, fastest family to n = 200.

Author work, not independently checked. Activation NONE.
