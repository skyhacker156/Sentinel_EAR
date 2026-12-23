# ANTIHYDRA-003-B | Can the digit-distribution bottleneck be bypassed?

Sentinel Labs / Subutai / ANTIHYDRA-003-B · Claude · 22 December 2026

**Answer: partly.** Survival does **not** logically require a digit-*distribution* theorem. It is equivalent, within a
factor of (2/3)² in a threshold, to a one-sided **Diophantine** statement: ξ(3/2)ⁿ is never exponentially close
below an integer, at a rate set by the current reserve (Theorem 2). That moves the problem from equidistribution into
Diophantine approximation, where real theorems exist (Mahler, Ridout).

The bypass is still blocked, for two reasons:
- those theorems need ξ to be algebraic, and nothing suggests it is;
- the reserve bₙ appears in the threshold, so a frequency-type lemma comes back unless the Diophantine bound is
  strong at low-reserve times.

Routes 1–3 reduce exactly to the conjecture. No positive result. All verified results and STOP dispositions are
preserved. No originality is claimed.

Notation as before: aₙ = Tⁿ(8), wₙ its parity, bₙ the reserve, λ = 2/3, τₙ = (1/3)Σᵢ wₙ₊ᵢλⁱ ∈ (0, 1),
frac(ξ(3/2)ⁿ) = 1 − τₙ (001-E; 001-V item 8).

## 1. New lemma and theorem

**Lemma 1 (odd runs and fractional parts).** For a parity word starting at step j:
(i) if the next s steps are odd, then frac(ξ(3/2)ʲ) ≤ (2/3)ˢ;
(ii) if frac(ξ(3/2)ʲ) ≤ (2/3)ˢ with s ≥ 3, then the next s − 2 steps are odd.

*Proof:*
- (i) τⱼ ≥ (1/3)Σᵢ<ₛ λⁱ = 1 − λˢ.
- (ii) An even step at position i gives τⱼ ≤ 1 − λⁱ/3. So 1 − λˢ ≤ 1 − λⁱ/3, that is (3/2)^{s−i} ≤ 3, so
  s − i ≤ 2. Hence every position i ≤ s − 3 is odd. ∎

Checked exhaustively on all 14-letter prefixes.

**Theorem 2 (survival is a one-sided Diophantine condition).** For the orbit of any integer a₀ ≥ 2:
- if the orbit halts, then frac(ξ(3/2)ʲ) ≤ (2/3)^{bⱼ+1} at the start j of the final odd run;
- if frac(ξ(3/2)ʲ) ≤ (2/3)^{bⱼ+3} at some j with bⱼ ≥ 0, then the orbit halts.

So **survival ⇐ for all n, frac(ξ(3/2)ⁿ) > (2/3)^{bₙ+1}**, and **survival ⇒ for all n,
frac(ξ(3/2)ⁿ) > (2/3)^{bₙ+3}**. 003-A, Corollary 2 also gives ≥ (9/19)(2/3)^{bₙ}.

*Proof:* the halting run has length ≥ bⱼ + 1, so apply Lemma 1(i). Lemma 1(ii) with s = bⱼ + 3 gives bⱼ + 1
consecutive odd steps, which halts the machine. ∎ Checked on starts 2 to 500 over 400 steps: 312 halters, no
violation of either direction.

**Corollary 3 (runs from Diophantine bounds).** Every odd run starting at j has length at most
log(frac(ξ(3/2)ʲ)) / log(2/3). Every even run is bounded in the same way by log(1 − frac(ξ(3/2)ʲ)) / log(2/3). So any
lower bound frac(ξ(3/2)ʲ) ≥ (2/3)^{g(j)} bounds odd runs by g(j). With g(j) = εj, this improves the 0.585j bound of
002-A.

## 2. Routes examined

| Route | Missing lemma | Weaker than the conjecture? |
|---|---|---|
| **1. Contradiction from a first halting time N** | A property P(n) of the orbit, proved for all n, that is inconsistent with the first-passage constraints at N | **No.** For a single deterministic sequence, assuming a first failure adds only "bₙ ≥ 0 for n < N", which is ordinary induction. Exactly one word of each length is 8's (001-A, Lemma 7), so the constraints at N are consistent exactly when 8's word halts there. P must imply the conjecture |
| **2. Minimal counterexample** | A family F ∋ 8 of starting values, all conjectured to survive, with a descent map from halting members to smaller halting members | **No family exists that is not equivalent.** Families defined by residues are false (001-A, Corollary 9). The only natural descent, a ↦ a − 2ᴷ, preserves halting within K steps but never reaches 8's own orbit. The family reduces to the chain of 8, which is the conjecture |
| **3. Induction over variable-length blocks** | An invariant Iₖ with Iₖ ⇒ (block k + 1 safe and Iₖ₊₁) | **No.** The strongest invariant is the future deficit D (001-C, Theorem 5). Finite-information invariants are impossible (001-C, Theorem 6). The size invariant bₖ ≥ log₂ aₖ fails (001-A, Lemma 10). A "ratchet" (from each n, a new reserve record before ruin) taken over all n is the conjecture |
| **4a. Solenoid / Furstenberg ×2,×3** | The point (ξ, 8) is generic for the ×3/2 automorphism of (ℝ × ℚ₂ × ℚ₃)/ℤ[1/6] | Same bottleneck. Furstenberg-type rigidity needs two independent multipliers, and here there is one. Genericity of one specific point is the open Mahler-type statement |
| **4b. Diophantine approximation (Theorem 2)** | frac(ξ(3/2)ⁿ) > (2/3)^{bₙ+1} for all n | **Equivalent** up to the threshold factor (2/3)², but in a different theory. See §3 |
| **4c. Bounded-coefficient p-adic Baker bounds** | As in 002-A | Reduces to the size bound (002-A) |
| **5. Weaker sufficient conditions** | See §3 | The conjecture is the weakest sufficient condition. The question is which **stronger** conditions might be **easier** |

## 3. What the Diophantine route needs, exactly

**Option A, uniform:** frac(ξ(3/2)ⁿ) ≥ c₀ > 0 for all n, an explicit constant lower bound. Then odd runs are bounded by
log c₀ / log(2/3) (Corollary 3). But survival still needs the reserve to stay above that bound. So A plus a finite
check is enough only if the reserve never returns near zero, which is again a reserve-growth statement.

**Option B, Ridout-type:** for every ε > 0, frac(ξ(3/2)ⁿ) ≥ e^{−εn} for large n, plus linear reserve growth
bₙ ≥ δn − C with δ·log(3/2) > ε. Then Theorem 2 gives survival beyond an explicit n₀, and a finite check covers the
rest.
- Mahler (1957), using Ridout's p-adic Roth theorem, proved bounds of this form for **algebraic** ξ, ineffectively.
  Cited from memory, not rechecked.
- Applied to 8(3/2)ⁿ, which is algebraic, it controls the wrong number: ξ(3/2)ⁿ = 8(3/2)ⁿ − Φ_∞(3/2)ⁿ, and the
  correction term is huge.
- **Missing lemmas:** (B1) a Ridout-type bound for this ξ, which is not known to be algebraic; (B2) linear reserve
  growth, which is a one-sided frequency statement.

**Assessment of genuine weakening:**
- (B1) is weaker than equidistribution and of a different kind (approximation, not distribution). No method is known
  for an explicit, non-algebraic ξ.
- (B2) is weaker than an asymptotic frequency (it needs only lower density of even steps above 1/3), but it is still
  digit control of the same type.
- **Theorem 2 itself is an exact bridge, not a reduction.**

## 4. Answer to the primary question

- **Not necessary as stated.** No theorem forces a proof through digit distribution. Survival is a one-sided
  inequality, consistent with non-equidistributed digits. Earlier impossibility results (001-A Corollary 9, 001-C
  Theorems 6–7, 002-A) exclude classes of argument, not all techniques.
- **What every route needs.** Each examined route needs orbit-specific control of ξ(3/2)ⁿ that 2-adic and size
  information cannot supply. That control can be phrased as distribution (frequency) or as Diophantine avoidance
  (Theorem 2). The second is the only reformulation found that lands inside a field with relevant theorems. Those
  theorems need hypotheses (algebraic ξ) that this ξ is not known to satisfy.
- **The reserve cannot be removed.** It appears in the Diophantine threshold, so the bypass works fully only if a
  uniform Diophantine bound (Option A) were provable together with a reserve that stays away from zero.

## Fixture

`fixture.py`: exact rationals, words of length ≤ 14, starts 2 to 500 for 400 steps. Not an orbit search and not
evidence about survival.

Author work, not independently checked. Activation NONE.
