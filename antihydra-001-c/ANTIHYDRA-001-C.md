# ANTIHYDRA-001-C | Potential-function certificates

Sentinel Labs / Subutai / ANTIHYDRA-001-C · Claude · 22 December 2026

**Verdict: no certificate found. The conjecture remains open.** This return proves what any certificate must look like and
rules out several natural classes.

1. **Existence alone is the conjecture.** A certificate on a T-invariant domain exists if and only if bₙ ≥ 0 for all n
   (Theorem 5). The whole difficulty is in making F explicit. That is a reformulation, not a reduction.
2. **There is a canonical certificate.** It is the future deficit D, defined on all integers. Every nonnegative
   certificate dominates it, and the conjecture is exactly D(8) = 0 (Theorem 5).
3. **Finite-information potentials are impossible.** No potential that depends only on a mod 2ᴷ, a mod 3ᴶ, v₂(a) and
   v₂(a − 1) can satisfy the inequality on any domain containing a tail [M, ∞) (Theorem 6). This covers residue-only,
   bounded-range, valuation-pair and fixed-depth digit potentials.
4. **Size-only potentials are impossible** (Theorem 7).
5. **A new orbit fact.** The parity sequence of every positive integer is not eventually periodic (Lemma 8). It is
   unconditional, but too weak to give a certificate.

Notation as in ANTIHYDRA-001-A (`claude/antihydra-001-a`, `5862f68d`): T(a) = ⌊3a/2⌋, εₙ = aₙ mod 2,
g = +2 on even and −1 on odd. A **certificate** on a domain Ω ∋ 8 with T(Ω) ⊆ Ω is any F with F(8) = 0,
F(T a) − F(a) ≤ g(a) on Ω, and F ≥ 0 on the orbit of 8. Labels: **elementary** (follows directly and is surely known
in substance), **possibly new as stated** (not found in what I searched; a weak claim).

## 1. Checks of the dispatch's corrections

- **bₙ = 3Eₙ − n.** Correct. Eₙ counts even terms among a₀, …, aₙ₋₁; then bₙ = 2Eₙ − (n − Eₙ). (Lemma 1, elementary)
- **Floor or ceiling.** With the floor recurrence, aₙ = ⌈ξ(3/2)ⁿ⌉ = ⌊ξ(3/2)ⁿ⌋ + 1, where ξ ≈ 7.8641773. The two are
  equal because ξ(3/2)ⁿ is never an integer: ANTIHYDRA-001-A, Lemma 6, shows aₙ − ξ(3/2)ⁿ lies strictly between 0
  and 1. Any form "aₙ = ⌊ξ(3/2)ⁿ⌋" is off by one. The ceiling *map* ⌈3a/2⌉ is a different system, and its odd-block
  identity is the v₂(a + 1) form that 001-A corrected.
- **Next even block.** After an odd block of length s from o = 1 + 2ˢm (m odd), the value is 3ˢm + 1. The even block
  that follows has length v₂(1 + 3ˢm). **Confirmed.** This is the dispatch's v₂(1 + 3ᵒm), with o read as the
  odd-run length.
- **Inverse transition (Lemma 3, kept and sharpened).** T is strictly increasing, so it is injective. Its image is
  exactly the integers not ≡ 2 (mod 3), and T⁻¹(y) = ⌈2y/3⌉ = (2y + δ)/3 with δ = y mod 3. The preimage is even if
  y ≡ 0 and odd if y ≡ 1 (mod 3). (elementary)

**Lemma 2 (ternary reading of the reserve).** For n ≥ 0, aₙ is odd exactly when aₙ₊₁ ≡ 1 (mod 3), and aₙ₊₁ is
never ≡ 2. So

  bₙ = 2·#{1 ≤ j ≤ n : 3 | aⱼ} − #{1 ≤ j ≤ n : aⱼ ≡ 1 (mod 3)},

and **the conjecture is: for every n, at least a third of a₁, …, aₙ are divisible by 3.** (Lemma 3; an equivalent
reformulation)

**Lemma 4 (3-adic dual of the 2-adic bijection). Possibly new as stated.** Let U(y) = (2y + (y mod 3))/3 on y ≢ 2.
For each k, the residues y mod 3ᵏ on which U can be applied k times number exactly 2ᵏ. Reading their backward
parities gives a bijection onto {0,1}ᵏ.

*Proof:* the residue y mod 3ᵏ fixes U(y) mod 3ᵏ⁻¹. Injectivity: if two such residues differ by 3ʲu with 3 ∤ u and
j < k, they share their first j digits δ, and each U step multiplies their difference by 2/3. After j steps the
difference is 2ʲu, which is not divisible by 3, so the next digits differ. Surjectivity: by 001-A Lemma 7, choose a
start with the required forward parities and apply T k times. ∎ The check confirms this for k ≤ 9.

*Consequence:* for n ≥ k, bₙ − bₙ₋ₖ is an explicit function of aₙ mod 3ᵏ. **The past parities sit in the low ternary
digits of aₙ, as the future parities sit in its low binary digits.** But bₙ itself needs k = n, which is the whole
history. aₙ < 3ⁿ, so "aₙ mod 3ⁿ" is just aₙ.

## 2. What a certificate is, exactly

**Theorem 5 (chain decoupling and the canonical certificate).**
(a) T is injective, so the positive integers split into disjoint forward chains, each starting at a value ≡ 2
(mod 3). **8 is itself such a starting value.** On the chain of 8, any F with ΔF ≤ g and F(8) = 0 satisfies
F(aₙ) ≤ bₙ. So a certificate exists if and only if bₙ ≥ 0 for all n, and the largest one is F = b.
(b) Define D(a) = sup over n ≥ 0 of (−Sₙ(a)), where Sₙ(a) is the reserve gained in n steps from a and S₀ = 0.
D takes values in [0, ∞] and satisfies D(a) = max(0, D(Ta) − g(a)). So D(Ta) ≤ D(a) + g(a) **on every integer**.
(c) Every F ≥ 0 that satisfies the inequality on a T-invariant set obeys F ≥ D there. **The conjecture is exactly
D(8) = 0.**

*Proof:* (a) telescope along the chain. (b) Split the supremum at n = 0. (c) F(a) ≥ F(Tⁿa) − Sₙ(a) ≥ −Sₙ(a). ∎
(elementary)

**What this means:**
- Restricted to the orbit, the certificate problem is equivalent to the conjecture. **No reduction in difficulty
  comes from the potential formulation itself.** Any value must come from F being uniform: one rule, applied to many
  chains, that is checkable without running the orbit.
- **Necessary property.** At each odd block start o on the orbit, F(o) ≥ v₂(o − 1) = s. The odd steps alone force
  this. So a certificate must predict the length of the next odd run at least as well as v₂ does, while staying
  below the reserve.
- **Nonnegative uniform certificates on a tail ask for more.** They need D(a) < ∞ for every a ≥ M, so that no
  orbit's reserve drifts to −∞. That is a statement about all orbits, and it is also open.

## 3. Obstructions for explicit classes

**Theorem 6 (finite-information potentials fail on tails). Possibly new as stated.** Fix K, J ≥ 0. Let
F(a) = φ(v₂(a), v₂(a − 1), a mod 2ᴷ, a mod 3ᴶ) for any function φ. No such F satisfies F(Ta) ≤ F(a) + g(a) on a
T-invariant set containing [M, ∞) for any M. No positivity is needed for this.

*Proof:*
- **The fixed entry state.** Let c = 2·3⁻¹ mod 2ᴷ. For every s ≥ K + 1 there are infinitely many e ≥ M with
  v₂(e) = 1, e ≡ c (mod 2ᴷ), a fixed residue mod 3ᴶ, and v₂(T e − 1) = s exactly. Take e = 2m with
  m ≡ 3⁻¹ (mod 2ˢ), m ≢ 3⁻¹ (mod 2ˢ⁺¹), plus any CRT condition mod 3ᴶ. So **one state σ\* feeds odd runs of every
  length.** Let o = T e. Its residue mod 3ᴶ, 3m mod 3ᴶ, is also fixed.
- **Along the run.** oⱼ − 1 = 3ʲ2ˢ⁻ʲm. For J ≤ j ≤ s − K, the state is (0, s − j, 1, 1), and each step lowers φ by at
  least 1.
- **Contradiction.** The tail of the run (fixed states (0, t, 1, 1), t from K + 1 to s − J) gives
  φ(0, s − J, 1, 1) ≥ φ(0, K + 1, 1, 1) + (s − J − K − 1). Entering it from σ\* gives
  φ(0, s − J, 1, 1) ≤ φ(σ\*) + 2 − J, where the first J run steps take fixed states depending on s only through
  bounded data. Comparing them, s ≤ φ(σ\*) − φ(0, K + 1, 1, 1) + K + 3 for all s, which is impossible. ∎

The witnesses are checked for K = 3, 5, 8 and eleven run lengths each. The smallest case is direct: T(7) = 10 and
T(6) = 9 already force φ(0, 3) ≤ φ(0, 1) + 1 against φ(0, 3) ≥ φ(0, 1) + 2.

**Covered by Theorem 6:**
- residue-only potentials mod 2ᴷ, 3ᴶ or 6ᴸ;
- any bounded-range potential;
- binary or ternary digit functions of fixed depth;
- valuation potentials;
- block-local potentials Φ(current block type, remaining length).

**What it does not cover:** potentials that read **unboundedly many digits**, such as v₂(a − 1) combined with a's
full low binary digits. Those can encode the future (D is one). Those are the only kind that remain.

**On the orbit alone** (domain = orbit of 8), Theorem 6 does not apply, because the orbit might avoid the witness
states. One thing still holds: **a bounded-range certificate would force every odd run on the orbit to have length at
most the range of F** (§2, necessary property). That is strictly stronger than the conjecture. The heuristic of
001-A, Corollary 8, says it is false.

**Theorem 7 (size-only and log-linear potentials fail).**
(a) If F is monotone in a, F(8) = 0 and F ≥ 0 on the orbit, then F ≡ 0 on the orbit. Increasing: F ≥ 0 is forced and
an odd step needs a strict decrease, which is impossible. Decreasing: F ≤ F(8) = 0 on the orbit, so F ≡ 0 there, and
odd steps fail again.
(b) F = α log₂ a + β. An odd step changes F by α·log₂((3a − 1)/(2a)), which must be ≤ −1, so α ≤ −1/log₂ 1.5 + o(1)
< 0. Then F → −∞ along the orbit.
(c) Allowing a bounded accumulated error Σ ηₙ < ∞ changes nothing: it shifts every bound by a constant. The O(1/a)
error between (3a − 1)/2 and 3a/2 sums to a finite amount, so size potentials cannot even see parity, only accumulate
it. ∎ (elementary)

**A proposed invariant and its counterexample.** The one-block-lookahead potential is
- F₁(o) = v₂(o − 1) at odd starts;
- F₁(e) = max(0, v₂(o' − 1) − 2v₂(e)) at even values, where o' is the next odd start.

It is valid if and only if every odd run is at most twice the even block before it. **That fails on the orbit:** 114
of the first 733 even blocks violate it, the first at (r, s) = (1, 3). Adding L blocks of lookahead gives the
truncated deficit; L = ∞ gives D (Theorem 5). There is no finite L for which validity is easier than the conjecture.

## 4. The strongest unconditional orbit statement I can prove

**Lemma 8 (no eventual periodicity). Possibly new as stated; elementary.** For every positive integer a₀, the parity
sequence of its T-orbit is not eventually periodic. In particular the orbit of 8 does not settle into any repeating
even–odd pattern. Its reserve walk is not eventually periodic, and neither is its block-length sequence.

*Proof:* suppose the parities repeat with period p from step n₀ on, with k odd steps per period. Then
T^p(x) = (3ᵖx − c)/2ᵖ on that pattern, for a fixed integer c, with fixed point x\* = c/(3ᵖ − 2ᵖ). Let
d = (aₙ₀ − x\*)(3ᵖ − 2ᵖ), an integer. Then (aₙ₀₊ⱼₚ − x\*)(3ᵖ − 2ᵖ) = (3/2)^{jp}·d must be an integer for every j. So
2^{jp} divides d for every j, and d = 0. That would make aₙ₀ = x\* a fixed point, which contradicts strict increase. ∎

This is far from what is needed. It does not even give infinitely many odd runs of length 2, or b → ∞.

## 5. Failed approaches

| Approach | Outcome |
|---|---|
| Residue, digit or valuation potentials (dispatch items 1, 2, 5) | Impossible on any tail (Theorem 6). On the orbit alone they need odd runs to be bounded |
| Size potentials, including bounded error (item 6) | Impossible (Theorem 7) |
| Multistep and alternating-block potentials (item 3) | Finite lookahead fails on the orbit (114 violations). Infinite lookahead is D (Theorem 5) |
| Inverse structure (item 4) | Gives exact ternary identities (Lemmas 2–4). They recover the past, not a bound on the future |
| Mixed size and congruence (item 5) | Size cannot see parity (Theorem 7c). Bounded congruence data is ruled out by Theorem 6. Unbounded data is equivalent to D |

## 6. Precise remaining obstacle

The canonical certificate D needs the whole future parity sequence of aₙ. By 001-A, Lemma 7, that sequence is the
2-adic expansion of aₙ read through a homeomorphism. Theorem 6 says no certificate can read only a bounded depth of
it. So **any proof must control, uniformly along this orbit, digits of aₙ at depth growing with n.** Equivalently, by
Lemma 2, it must show that the ternary last digit of aₙ is 0 at least a third of the time, in every prefix.

That is a statement of the Mahler-type kind about ξ(3/2)ⁿ. No known method gives it for any explicit ξ. I have no
argument that bridges it.

**Smallest open sub-question I can state precisely:** prove that the orbit of 8 has infinitely many odd runs of
length 1, or of any fixed length. Even this is not implied by Lemma 8.

## 7. Checks

`check.py`, standard library, under a second. It checks Lemmas 1–4 (Lemma 2 for all a ≤ 20,000, Lemma 4 for k ≤ 9),
the Theorem 6 witnesses, and the lookahead counterexample on 3,000 orbit steps. None of this is evidence about
survival beyond those steps.

## Limits

Author work, not independently checked. "Possibly new" means only that I did not find the statement in this
session's searching. I did not check the bbchallenge wiki for Lemma 4, Theorem 6 or Lemma 8. Activation NONE.
