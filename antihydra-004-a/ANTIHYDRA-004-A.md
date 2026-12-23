# ANTIHYDRA-004-A | Arithmetic relaxation and rigidity

Sentinel Labs / Subutai / ANTIHYDRA-004-A · Claude · 22 December 2026

**Verdict: no tractable intermediate system found.** The relaxations sort into three kinds:

- **The free relaxation R0** is maximally destructive. From 8's own starting remainder it reaches ruin at step 49
  (Proposition 2).
- **Every finite-information arithmetic refinement** reduces to "true parities for K steps, then R0". With 2-adic
  residues, real residues mod 2ᴷ, or ternary residues, the information runs out one bit per step (Proposition 3).
  For every tested K up to 300, the free continuation still reaches ruin.
- **Local word constraints strong enough to exclude ruin are false for 8.** No odd run ≥ 3 fails at step 11. Odd runs
  at most twice the preceding even block fails 114 times in the first 733 blocks. A **true** local constraint
  excludes anything only if 8's parity word avoids some finite pattern (Theorem 5). That is an unproved
  digit-avoidance statement, and heuristically false.

The gap between "finite information", which is too weak, and "global integrality", which is the original problem,
is the remaining obstacle. All verified results are preserved. No originality is claimed.

**Notation.** τₙ = (1/3)Σᵢ wₙ₊ᵢ(2/3)ⁱ ∈ (0, 1), τₙ₊₁ = (3τₙ − wₙ)/2, bₙ₊₁ = bₙ + 2 − 3wₙ
(001-E; 003-D Lemma 1).

## 1. The relaxed system R0 (task 1)

**R0:** the state is (τ, b) ∈ [0, 1] × ℤ.
- If τ < 1/3, the step must be even.
- If τ > 2/3, the step must be odd.
- If 1/3 ≤ τ ≤ 2/3, either step is allowed.
- Ruin is b < 0.

**Proposition 1.** The orbit of 8 is an R0 trajectory. From τ₀, the R0-admissible infinite words are **exactly the
words w with (1/3)Σ wⱼ(2/3)ʲ = τ₀**, that is, every base-3/2 expansion of τ₀.
*Proof:* the forced zones are 003-D §2. Conversely, any word with that value has every tail value in [0, 1], so every
step it takes is allowed. ∎

## 2. Worst-case depletion under R0 (task 2)

**Proposition 2.**
(a) For every k ≥ 2, the periodic word (0 1ᵏ)^∞ is R0-admissible from its fixed point
τ\* = c/(3ᵏ⁺¹ − 2ᵏ⁺¹) ∈ [0, 1]. Its share of odd steps is k/(k + 1) and its reserve changes by 2 − k per block.
Examples: 10/19 for k = 2 (drift 0, the 003-A envelope extremal), 38/65 for k = 3 (drift −1), 130/211 for k = 4,
1330/2059 for k = 6. **So R0 allows linear depletion at any rate below 1.**
(b) From (τ₀(8), 0) there is an R0 trajectory that reaches ruin at step 49. It takes odd steps only when forced.
Its odd runs are 1, 2, 2, 3, 3, 3, 2, 3, 2, 2, 2, 1 and a final 7. Every run satisfies the proved size bound
s ≤ 3 + 0.585·(start) (002-A).
*Proof:* (a) is 001-E, Theorem 3(d), applied to these words. (b) is an exact computation from τ₀(8), known to within
(2/3)⁶⁰⁰. ∎

**Worst-case characterization.** Maximum depletion over N steps is the optimal-control problem of maximizing Σ τₙ
(since Oₙ = Στₙ + O(1)). Over R0 the long-run supremum of the odd share is 1, approached by the periodic words in
(a). The worst case is unbounded depletion.

## 3. Integrality constraints, from weak to strong (task 3)

**Lemma (what integrality is).** xₙ = ξ(3/2)ⁿ + τₙ is an integer for all n exactly when wₙ = xₙ mod 2 for all n,
because xₙ₊₁ − (3/2)xₙ = −wₙ/2. With x₀ = 8, this selects the single word of 8. **Global integrality is the whole
problem.**

**Proposition 3 (finite information runs out).** Each of the following fixes exactly the next K parities and nothing
after:
- aₙ mod 2ᴷ (001-A, Lemma 7);
- ξ(3/2)ⁿ mod 2ᴷ as a real number. Multiplying by 3/2 maps y mod 2ᴷ to (3/2)y mod 2ᴷ⁻¹, so a parity, which needs
  the value mod 2, can be read for K steps.

Ternary residues aₙ mod 3ᴶ fix the past J parities, not the future (001-C, Lemma 4). Any relaxation that adds such a
finite-depth state to R0 is therefore "8's true parities for K steps, then R0". The fixed-residue obstruction (001-A,
Corollary 9) is the 2-adic case of this.

**Test:** for K = 0, 5, …, 300, the odd-only-when-forced continuation of R0 from (τ_K(8), b_K(8)) reaches ruin each
time, within at most 460 further steps. This is a finite spot check, not a proof for all K.

## 4. Local constraints on the word (tasks 4 and 7)

**Theorem 4 (block non-depletion; elementary).** Suppose every odd run has length at most twice the length of the
even block before it, and the first block is even. Then the reserve is nondecreasing at block starts, and the orbit
never halts. In particular, odd runs of length ≤ 2 suffice.
*Proof:* each even–odd block pair changes the reserve by 2r − s ≥ 0. Within an odd block the reserve falls to at
least B − s ≥ B − 2r ≥ 0. ∎

**These constraints are genuine and exclude all ruin, but they are false for 8.** Three consecutive odd steps first
appear at step 11. The 2r rule fails at 114 of the first 733 even blocks (001-C). Weakening the rule enough to admit
8's word, for example allowing odd runs of 3, re-admits (0111)^∞ with drift −1. That is destructive.

**Theorem 5 (local relaxation dichotomy).** Let X be a subshift defined by forbidding a finite set F of words, and
suppose X contains 8's parity word. If every word of F actually occurs in 8's word, then X does not contain 8's word,
which is a contradiction. So F must consist of words that 8's word avoids. Hence:
- a local relaxation that excludes any behaviour at all exists **only if 8's word avoids some finite word**;
- if 8's word contains every finite word (it is *disjunctive*), every true local relaxation is the full shift, and
  R0 ∩ (full shift) contains ruin (Proposition 2).
*Proof:* by definition of the shift defined by F. ∎

Disjunctiveness of 8's word is unknown. It is a digit statement weaker than normality, and heuristically true. So the
local route depends on an avoidance theorem that is unproved and probably false.

## 5. Duality, invariants, symbolic dynamics, rigidity (task 5)

- **Duality.** Worst-case depletion is a control problem. A survival certificate is a dual-feasible potential on the
  relaxation's state space, as in 001-C, Theorem 5. In R0, and in each finite-depth refinement tested, a ruin
  trajectory exists, so no dual certificate exists there.
- **Invariant inequalities.** Λ = b − 6τ (003-D, Proposition 3) is monotone only on τ ≤ 2/3. R0 trajectories go
  below zero. No R0 invariant certifies survival (003-D, Theorem 5).
- **Symbolic dynamics.** Theorem 5 covers subshifts of finite type. Sofic or other subshifts behave the same way:
  they help only if they are proved to contain 8's word while avoiding destructive patterns. That needs avoidance
  information about the specific word.
- **Arithmetic rigidity.** The only rigid constraint is global integrality (Lemma, §3). Between it and the
  finite-depth refinements, the candidates found earlier are the Diophantine form (003-B) and the averaged form
  (003-D). Both are equivalent to the conjecture up to constants, and both are unproved.

## 6. Genuine restriction or reconstruction (task 7)

| Constraint | Excludes ruin? | True for 8? | Status |
|---|---|---|---|
| R0 (free choice) | No | Yes | Relaxation, too weak |
| R0 + K true steps (any finite-depth residue) | No (spot checks K ≤ 300) | Yes | Too weak |
| R0 + size bound | No (the step-49 trajectory obeys it) | Yes, proved | Too weak |
| Odd runs ≤ 2, or the 2r rule | Yes (Theorem 4) | **No** (step 11; 114 violations) | Refuted |
| Pattern avoidance | Possibly | Unknown (Theorem 5) | Open digit statement |
| Diophantine / Cesàro conditions | Yes, up to constants | Unknown | Equivalent to the conjecture |
| Global integrality | Yes | Yes | The original orbit |

## 7. Remaining obstacle

A useful intermediate system needs a constraint that is **proved true for 8** yet **excludes high-density odd
patterns**. Finite-information constraints are true but run out. Local constraints that exclude ruin are false.
Averaged and Diophantine constraints are equivalent to the problem. **The missing ingredient is any proved statement
that restricts 8's parity word beyond finite depth, for example one forbidden pattern.** No such statement is known.

## Fixture

`fixture.py`, exact rationals, at most 1,100 orbit steps and short R0 continuations. It reproduces Proposition 2(b),
the K spot checks, the step-11 counterexample and the periodic points. Not evidence about survival.

Author work, not independently checked. Activation NONE.
