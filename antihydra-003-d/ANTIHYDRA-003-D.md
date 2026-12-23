# ANTIHYDRA-003-D | Bounded remainder dynamics and cumulative energy

Sentinel Labs / Subutai / ANTIHYDRA-003-D · Claude · 22 December 2026

**Verdict: the identities are correct, and they turn survival into a one-sided average condition on fractional
parts, with no parity variable:**

  Σ_{n<N} frac(ξ(3/2)ⁿ) ≥ N/3 + O(1) for all N.

That is far weaker than equidistribution, and Koksma's metric theorem gives it asymptotically for almost every real ξ.

**But the remainder dynamics alone cannot certify survival.** The remainder τ₀ of 8 is also the starting value of an
admissible remainder trajectory that halts at step 49 (Theorem 5). So any certificate must use integrality, meaning
the arithmetic of 8, not only the bounded real dynamics.

**Missing lemma:** the Cesàro lower bound above for the specific ξ = ξ(8) ≈ 7.8641773. No positive result. All prior
results and STOP dispositions are preserved. No originality is claimed.

**Notation.** δₙ in the dispatch is τₙ = aₙ − ξ(3/2)ⁿ = (1/3)Σᵢ wₙ₊ᵢ(2/3)ⁱ ∈ (0, 1), and frac(ξ(3/2)ⁿ) = 1 − τₙ
(001-E; 001-V item 8). All sums run over n = 0, …, N − 1.

## 1. The identities (task 1)

**Lemma 1.**
(a) wₙ = 3τₙ − 2τₙ₊₁.
(b) O_N = Στₙ + 2(τ₀ − τ_N).
(c) b_N = 2N − 3Στₙ + 6(τ_N − τ₀).
(d) E_N = Σ frac(ξ(3/2)ⁿ) − 2(τ₀ − τ_N).

*Proof:*
- (a) τₙ = wₙ/3 + (2/3)τₙ₊₁.
- (b) Sum (a): 3Σ₀^{N−1}τ − 2Σ₁^{N}τ = Στ + 2τ₀ − 2τ_N.
- (c) b = 2N − 3O.
- (d) E = N − O and 1 − τ = frac. ∎

All four are confirmed. Checked for the orbit of 8 up to N = 300, with tails truncated at error below (2/3)¹⁰⁰.
For 8, τ₀ = 8 − ξ ≈ 0.1358227.

**Corollary 2 (bounded window).** Since 0 < τ_N < 1:
- **sufficient:** Σ frac(ξ(3/2)ⁿ) ≥ N/3 + 2τ₀ for all N ⇒ survival;
- **necessary:** survival ⇒ Σ frac(ξ(3/2)ⁿ) > N/3 + 2τ₀ − 2 for all N.

**The window has width 2. The parity word disappears completely.** This is a Cesàro-type condition on the
fractional parts of one real sequence.

## 2. Correction to the fractional-part and run-length equivalence (task 2)

The correct statements are 003-B, Lemma 1:
- s odd steps ahead ⇒ frac ≤ (2/3)ˢ;
- frac ≤ (2/3)ˢ with s ≥ 3 ⇒ s − 2 odd steps ahead;
- at a single step: frac < 1/3 forces the next step odd, and frac > 2/3 forces it even. Between 1/3 and 2/3
  **either parity is possible.**

**The offset 2 is sharp.** For every s ≥ 3, the word 1^{s−2} 0 1^∞ has frac = λ^{s−2}/3 ≤ λˢ, because (3/2)² ≤ 3, but
its odd run is only s − 2. An integer realizes this: x = 349,076,561 has prefix 1111 0 1²⁴, an odd run of 4, and
frac ≈ 0.0659 ≤ (2/3)⁶ ≈ 0.0878. **So frac ≤ (2/3)ˢ does not imply a run of length s.** Any equivalence stated
without the offset is invalid.

## 3. Cumulative energy and a Lyapunov form (task 3)

**Proposition 3 (exact conservation).** Let Λₙ = bₙ − 6τₙ. Then Λₙ₊₁ − Λₙ = 2 − 3τₙ, which lies in (−1, 2).
*Proof:* Lemma 1(c) at N and N + 1. ∎ Checked for n < 300.

**What it gives:**
- Λ is a reserve walk whose step depends only on the current real remainder. It is smoother than b, which jumps by
  +2 and −1.
- **Λ can decrease only when τₙ > 2/3**, that is when frac(ξ(3/2)ⁿ) < 1/3, and that forces an odd step. It falls
  by at most 1 per step.
- Survival follows if Λ_N ≥ −6τ₀ + 6τ_N for all N, so in particular if Λ_N ≥ 0. Survival implies Λ_N > −6.
- **Λ is a Lyapunov function exactly where τ < 2/3.** Survival needs the times with τ > 2/3, the low-fractional-part
  times, to be outweighed on average. A pointwise version (frac ≥ 1/3 always) would forbid three odd steps in a row,
  but the orbit has runs up to 11 (003-A). So only an averaged version can hold.

## 4. Does coupling the real remainder with the arithmetic state add information? (tasks 4 and 5)

**Proposition 4 (the two states determine each other).** τₙ = Ψ(aₙ), where Ψ(x) = Φ_∞(Q(x)) is a continuous
function on ℤ₂: aₙ mod 2ᴷ fixes τₙ to within (2/3)ᴷ. Conversely, given ξ, aₙ = ξ(3/2)ⁿ + τₙ. **For the true orbit,
neither representation contains information the other lacks.** Their content is the consistency condition:
ξ(3/2)ⁿ + τₙ is an integer for every n.

**Theorem 5 (remainder dynamics alone cannot certify survival).** Call a sequence (τₙ, bₙ) admissible if
τₙ₊₁ = (3τₙ − wₙ)/2 ∈ [0, 1], with wₙ ∈ {0, 1} allowed whenever this holds, and bₙ updated by wₙ. Starting from
(τ₀(8), 0), there is an admissible trajectory that first reaches reserve −1 at step 49.

It is constructed by choosing odd only when forced (τ > 2/3). That keeps τ high and the share of odd steps near 0.8.
It agrees with 8's actual word for three steps and then departs. Checked exactly from τ₀(8) computed to within
(2/3)⁷⁰⁰.

*Consequence:* a set of states (τ, b) that contains (τ₀(8), 0), avoids b < 0, and is closed under every admissible
transition cannot exist. **Any certificate built on the bounded real dynamics alone, with no integrality, fails for
8.** This is a statement about that certificate class, not about arbitrary proofs.

*Background (cited from memory, not rechecked):* for bases below the golden ratio, almost every point has a
continuum of expansions (Erdős–Joó–Komornik). This is why τ₀ alone underdetermines the future.

**What singles out 8's trajectory (task 5)** is integrality at every step. Equivalently, τₙ = 1 − frac(ξ(3/2)ⁿ) for
the one real ξ fixed by a₀ = 8. Every other admissible trajectory with the same τ₀ fails integrality at some step.

## 5. Sufficient certificate without full parity prediction (task 6)

Corollary 2 is one. **Survival follows from**

  Σ_{n<N} frac(ξ(3/2)ⁿ) ≥ N/3 + 2τ₀  (≈ N/3 + 0.272)  for every N ≥ 1.

It needs no parity prediction and no equidistribution: equidistribution would give a mean of 1/2, and this needs only
"at least 1/3, up to an additive 0.272". It is checkable for any finite N, and it holds on the computed range (b₃₀₀ =
159). It does not hold pointwise (§3).

**Known theorems:**
- **Koksma's metric theorem (1935, from memory):** for almost every real ξ, ξθⁿ is equidistributed mod 1 for θ > 1.
  So the Cesàro mean tends to 1/2 for almost all ξ, and the condition holds for large N.
- It says nothing about a single explicit ξ.
- No unconditional lower bound on Cesàro means of frac(ξ(3/2)ⁿ) for an explicit ξ is known to me.
- Flatto–Lagarias–Pollington (spread ≥ 1/3, from memory) controls the range, not the average.

## 6. Exact missing lemma (task 7)

**Lemma (missing).** For ξ = ξ(8) ≈ 7.8641773 and every N ≥ 1,

  Σ_{n<N} frac(ξ(3/2)ⁿ) ≥ N/3 + 2(8 − ξ).

- It is strictly weaker than equidistribution and than any asymptotic frequency statement. It needs a one-sided
  average only.
- It is **equivalent to the conjecture within an additive window of 2** (Corollary 2). So it is a reformulation, not a
  reduction in strength.
- **What is new** is that it is free of parity and lies in the classical setting of averages of fractional parts of
  ξθⁿ.
- **The obstruction** is that results there are metric (almost every ξ) or concern the spread, never the average, for
  a specific ξ. Theorem 5 shows why integrality cannot be dropped.

## Fixture

`fixture.py`, exact rationals, orbit of 8 to 700 steps for the tail sums and N = 300 for the identities. It checks:
Lemma 1, Proposition 3, the forced zones, the sharp counterexample x = 349,076,561, and the step-49 halting
admissible trajectory.

Author work, not independently checked. Activation NONE.
