# ANTIHYDRA-005-A | Backward admissibility and forward depletion

Sentinel Labs / Subutai / ANTIHYDRA-005-A · Claude · 22 December 2026

**Verdict: the success criterion is not met. The step-40 example reproduces exactly and is real.** But partial history
excludes dangerous placements only by **shrinking the candidate pool** to the images of about (3/2)^{n−k}
consecutive integers. That pool is always shorter than one residue period, so no deterministic bound beyond
counting applies (Theorem 4). Exclusion at depth k is an exhaustive finite check of exponentially many orbits, not a
theorem. All prior results are preserved. No originality is claimed.

## 1. Backward admissibility (task 1)

**Theorem 1.** Pₖ = Tᵏ(ℕ) is exactly a union of 2ᵏ residue classes mod 3ᵏ. A residue is in it exactly when the
backward map U(y) = (2y + (y mod 3))/3 can be applied k times without meeting y ≡ 2 (mod 3).
*Proof:* T is injective with image {y ≢ 2 (mod 3)}, and T⁻¹ = U there (001-C, Lemma 3). The residue y mod 3ᵏ fixes
U(y) mod 3ᵏ⁻¹, so admissibility depends only on y mod 3ᵏ. The count 2ᵏ is 001-C, Lemma 4. ∎ Checked against Tᵏ(ℕ)
directly for k = 1, 2, 4, 8.

**Two facts about depth:**
- **The orbit point aₙ has backward depth exactly n.** It lies in Pₙ but not in Pₙ₊₁, because 8 ≡ 2 (mod 3).
  Checked for n ≤ 60.
- **In short intervals, Pₖ is counted with error O(1), not O(3ᵏ).** Tᵏ is increasing and
  (z − 1)(3/2)ᵏ < Tᵏz ≤ z(3/2)ᵏ, so |Pₖ ∩ [X, Y)| = (Y − X)(2/3)ᵏ + O(1). On [10⁶, 2·10⁶) the counts are
  131,688 / 39,019 / 17,342 for k = 5 / 8 / 10, against predictions of 131,687.2 / 39,018.4 / 17,341.5. This is
  stronger than residue counting, but it concerns Pₖ alone.

## 2. Intersection with dangerous futures (tasks 2, 3 and 4)

F_{L,B} is a union of N_{L,B} residue classes mod 2ᴸ (001-A, Lemma 7).

**Theorem 2 (complete periods).** For every M,
|Pₖ ∩ F_{L,B} ∩ [M, M + 2ᴸ3ᵏ)| = 2ᵏ·N_{L,B}, by the Chinese remainder theorem, since gcd(2ᴸ, 3ᵏ) = 1. This is an exact
consequence of coprime moduli, not an independence assumption. **Over complete periods, dangerous futures do not
restrict backward histories at all (task 4).** Checked for (k, L, B) = (2, 5, 0), (3, 7, 1), (4, 8, 2).

**Theorem 3 (structure inside the growth interval).** The elementary bounds give a growth interval I_n = [lo, hi] at
step n, with hi − lo ≈ (3/2)ⁿ. Then Pₖ ∩ I_n = Tᵏ(Zₖ), where Zₖ is the set of about (3/2)^{n−k} **consecutive
integers** z with Tᵏz ∈ I_n. Hence

  Pₖ ∩ F_{L,B} ∩ I_n ≠ ∅  ⇔  some z ∈ Zₖ has a dangerous word at steps k, …, k + L − 1
                           ⇔  some z ∈ Zₖ lies in one of 2ᵏ·N_{L,B} classes mod 2^{k+L}.

*Proof:* Tᵏ is an increasing bijection onto Pₖ (Theorem 1), and the next L parities of Tᵏz are the parities of z at
steps k, …, k + L − 1. ∎

**Theorem 4 (no deterministic exclusion beyond counting in the relevant regime).** Zₖ has about (3/2)^{n−k} elements,
while the relevant modulus is 2^{k+L}. As long as (3/2)^{n−k} ≥ 2^{k+L}, every residue appears and exclusion is
impossible: the count is at least 2ᵏ·N_{L,B}·⌊|Zₖ|/2^{k+L}⌋. When (3/2)^{n−k} < 2^{k+L}, the interval Zₖ covers less
than one period, and the residues met depend on where Zₖ sits, which depends on 8. **Ruin from reserve bₙ needs
L ≥ bₙ + 1, which puts every exclusion beyond the first steps in that short-interval regime.** There, CRT and
counting give only 0 ≤ count ≤ |Zₖ|. Any sharper bound is a statement about which low-order binary residues a
specific short run of consecutive integers meets after a fixed transformation. That is the short-interval
digit-control problem of 004-B, Theorem 2, again.

**Placement freedom survives partial depth.** For k + L ≤ log₂ aₙ₋ₖ − 1, every pair (k-step past word, dangerous
future word) is realized by some z ∈ [aₙ₋ₖ, 2aₙ₋ₖ) (004-B, Theorem 2, applied at step n − k). Checked on 55 random
cases. **Partial history at depth k is the forward problem at step n − k over a longer horizon.** It is
shift-equivalent, not new information.

## 3. The step-40 example (task 5), reproduced

- The reserve at step 40 is b₄₀ = 20.
- The bounds (a₀ − 1)(3/2)ⁿ + 1 ≤ aₙ ≤ a₀(3/2)ⁿ give [77,401,327, 88,458,658]. The true value is
  a₄₀ = 86,956,822.
- The integers in that interval with 21 consecutive odd steps (y ≡ 1 mod 2²¹) are exactly six. Their backward depths
  are:

| Candidate | Depth |
|---|---|
| 77,594,625 | 3 |
| 79,691,777 | 0 |
| 81,788,929 | 1 |
| 83,886,081 | 2 |
| 85,983,233 | 0 |
| 88,080,385 | 4 |

**All six are excluded by depth 5. This matches the founder's table exactly.**

**Interpretation.** The six candidates are an arithmetic progression with difference 2²¹, which is coprime to 3.
Over 3⁵ = 243 consecutive terms such a progression meets P₅ exactly 32 times (Theorem 2). For six terms, CRT gives
nothing, and on average one would expect 6·(2/3)⁵ ≈ 0.79 members. **Zero members is not an arithmetic surprise. It
is a short-interval outcome, the case Theorem 4 says cannot be bounded deterministically.**

**All ruin modes at step 40** (any first passage within 40 steps from reserve 20):

| Depth k required | Candidates in I₄₀ (= |Zₖ|) | Of which ruin within 40 steps |
|---|---|---|
| 4 | 2,184,164 | 36 |
| 8 | 431,440 | 4 |
| 12 | 85,223 | 1 |
| 16 | 16,834 | **0** |
| 40 | 1 (z = 8 only) | 0 (it is a₄₀) |

**History depth 16 excludes every ruin within 40 steps at step 40, without the full history.** But it does so by
checking 16,834 orbits, which is a finite exhaustive exclusion. Not a theorem.

## 4. Can partial depth scale? (task 6)

**The mechanism:** depth k shrinks the pool to |Zₖ| ≈ (3/2)^{n−k}. The ruin classes have a fixed density. Exclusion
occurs once |Zₖ| times that density drops below about 1.

**Rough scaling, using heuristic densities only, not a proof:** the ruin density from reserve bₙ ≈ n/2 is about
0.618^{n/2}. The pool falls below one expected ruin at k ≈ 0.41n. The pool at that depth still has about
(3/2)^{0.59n} integers.

**So:**
1. The depth needed grows linearly in n, but stays below n. This is not reconstruction of 8's orbit.
2. Certifying it requires checking an exponentially large pool, or controlling short-interval residues. The first is
   finite computation. The second is unproved digit control.
3. Neither yields an unconditional theorem for all n.

**Missing lemma (precise):** for some explicit depth k(n) < n and all n, the about (3/2)^{n−k(n)} consecutive integers
Z_{k(n)} contain no z with a dangerous word at steps k(n), …, k(n) + L. This is a short-interval residue-avoidance
statement mod 2^{k+L}, with interval length below the period. It is the 004-B objection in backward form.

## 5. Against the success criterion

| Requirement | Result |
|---|---|
| Unconditional restriction on dangerous placements | Theorems 1–3: exact structure, no exclusion |
| Survives 004-B objections | No. Theorem 4 and the partial-depth reduction restate them |
| Not a finite numerical exclusion | The step-40 exclusions (depth 5 for the fastest ruin, depth 16 for all ruin within 40 steps) are finite |

**Not met.** The two-prime structure is real and exactly characterized. It gives exact counts over complete periods
and exact O(1) counts of Pₖ in short intervals. **It gives no deterministic control of the intersection inside one
period, which is where every dangerous placement lives.**

## Fixture

`fixture.py`, exact integers, a few seconds. It checks Theorems 1–3, the step-40 table, the depth counts and the
partial-depth realizations. The largest loop covers about 2.2 million candidates over 40 steps.

Author work, not independently checked. Activation NONE.
