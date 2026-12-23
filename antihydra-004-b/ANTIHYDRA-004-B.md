# ANTIHYDRA-004-B | Global organization and multiscale depletion

Sentinel Labs / Subutai / ANTIHYDRA-004-B · Claude · 22 December 2026

**Verdict: no survival certificate. Four precise results.**

1. **Interval depletion is a prefix difference.** Depletion over any window equals 3Σ(τⱼ − 2/3) plus a boundary term
   of at most 6 (Theorem 1). So multiscale and variable-length decompositions carry no logical content beyond the
   prefix condition, unless something positive is put in.
2. **Growth alone cannot constrain placement.** Below the *rigidity horizon* log₂ aₙ ≈ 0.585n, every pattern can sit
   at step n for some integer within a factor 2 of aₙ (Theorem 2). Above it, a pattern fixes aₙ outright, which is
   reconstruction. Growth constrains only **repeats** and **periodic stretches**, and only very weakly (Theorem 3).
3. **An eventual-safety theorem holds:** an explicit sublinear one-sided bound on Σ(frac(ξ(3/2)ⁿ) − 1/2), plus a
   finite check up to an explicit m₀, implies survival (Theorem 4). The bound is neither implied by nor implies
   survival. It concerns one test function on one side, so it is weaker than equidistribution. It is known only
   metrically, for almost every ξ, not for ξ(8).
4. **Missing lemma:** that bound for ξ(8).

No forbidden pattern, independence or drift is assumed. All prior results are preserved. No originality is claimed.

**Notation.** τₙ ∈ (0, 1) is the remainder. frac(ξ(3/2)ⁿ) = 1 − τₙ. bₙ is the reserve. The depletion over [n, m) is
D(n, m) = bₙ − bₘ (003-D, Lemma 1).

## 1. Occurrence versus placement (task 1)

For a word u of length L, let Occ(u) = {n : wₙ … wₙ₊ₗ₋₁ = u}, and let d\*(u) = max over prefixes of
(odd − 2·even). That is the largest drop u causes.
- **Occurrence:** Occ(u) ≠ ∅.
- **Harmful placement:** some n ∈ Occ(u) has d\*(u) > bₙ.

Survival is **no harmful placement**, which is D(n, m) ≤ bₙ for all n < m. This is the same as the future-deficit
condition of 001-C, Theorem 5. Arbitrarily long unfavourable patterns are compatible with survival exactly when
each one appears only where the reserve already exceeds its depth.

## 2. Interval depletion (tasks 2 and 4)

**Theorem 1 (exact).** For n < m, D(n, m) = 3Σ_{j=n}^{m−1}(τⱼ − 2/3) + 6(τₙ − τₘ), and |6(τₙ − τₘ)| < 6.
*Proof:* subtract two instances of 003-D, Lemma 1(c). ∎ Checked on 4 windows.

**Consequences:**
- D(n, m) = D(0, m) − D(0, n). Any bound written only in terms of window length, D(n, n + L) ≤ f(L), implies
  survival from b₀ = 0 only if f ≤ 0 for prefixes, and that is the original condition. **Windows not starting at 0
  add nothing logically.**
- **Dyadic chaining:** every prefix is a union of at most log₂N dyadic blocks, so bₘ ≥ −Σₖ Mₖ, where Mₖ is the worst
  depletion of a dyadic block of length 2ᵏ. This yields survival only if large blocks have **positive** increments.
  A positive mean has to come from an arithmetic input. No amortization creates it.
- The relaxation R0 (004-A) satisfies every multiscale constraint expressible in (τ, b) and still reaches ruin. So
  **a multiscale certificate must use integrality.**

## 3. What arithmetic growth constrains (task 3)

**Theorem 2 (placement freedom below the rigidity horizon).** For every n and every word u with
|u| ≤ log₂ aₙ − 1, there is an integer y with aₙ ≤ y < 2aₙ whose next |u| parities are u. If instead
|u| ≥ log₂ aₙ + 1, an occurrence of u at step n fixes aₙ.
*Proof:* the residue class of u mod 2^{|u|} (001-A, Lemma 7) has a member in [aₙ, aₙ + 2^{|u|}) ⊂ [aₙ, 2aₙ). For the
second claim, aₙ < 2^{|u|}, so aₙ is the class's least member. ∎ Checked on 200 random pairs (n, u).

**Meaning:** knowing the size of aₙ, even to a factor of 2, excludes **no** pattern shorter than about 0.585n + 2 at
step n. To ruin from step n, a pattern needs length ≥ bₙ + 1, and depth at most its length. On the computed range
bₙ is below log₂ aₙ (for example b₁₂₀₀ = 600 and log₂ a₁₂₀₀ = 704.9), so the ruin windows that matter fall entirely
in the free regime.

**Theorem 3 (repeats and periodic stretches).**
(a) If a word of length L occurs at n < n′, then 2ᴸ divides aₙ′ − aₙ, so L ≤ log₂(aₙ′ − aₙ) < 3 + 0.585n′.
(b) If vᵐ starts at n with |v| = p, then mp ≤ 3 + p·log₂3 + 0.585n (001-E, Theorem 6, with
|(3ᵖ − 2ᵖ)aₙ − c(v)| < 3ᵖ·8·(3/2)ⁿ). A periodic destructive stretch therefore depletes at most about 0.146n + 2.3
for v = 0111, or at most dep(v)/p·(0.585n + O(p)) in general.
*Proof:* by the parity-residue bijection and the bound aₙ ≤ 8(3/2)ⁿ. ∎

**Checked:**
- The longest repeated window in 1,200 steps has length 19 (steps 640 and 1,111), against a bound of 652.9.
- The longest (0111)ᵐ stretch is m = 3, against a bound of 118.3.

**The bounds are true but far from tight.** They constrain only exact repetition. Aperiodic high-density windows are
not constrained at all (Theorem 2).

## 4. Established mathematics and eventual safety (tasks 5 and 6)

**Theorem 4 (eventual safety, conditional).** Suppose there are explicit K ≥ 0, α < 1 and C ≥ 0 with

  Σ_{j<m} (frac(ξ(3/2)ʲ) − 1/2) ≥ −K·m^α − C  for all m ≥ 1.

Then bₘ ≥ m/2 − 3K·m^α − 3C − 6τ₀ for all m. That is positive for m ≥ m₀(K, α, C), which is explicit. So survival
follows from that inequality together with a finite check of bₘ ≥ 0 for m < m₀.
*Proof:* by 003-D, Lemma 1(c)–(d), bₘ = 3Σ frac − m − 6(τ₀ − τₘ) > 3Σ frac − m − 6τ₀. ∎

A weaker hypothesis also works: Σ frac ≥ (1/3 + δ)m − C, with m₀ = (C + 2τ₀)/δ.

**How this lemma relates to survival:**
- It is **not equivalent to survival.** It asks for mean 1/2 asymptotically, or 1/3 + δ, but it allows finitely many
  early failures. Survival needs mean 1/3 at every m, with no slack.
- It is **strictly weaker than equidistribution.** It uses one test function, f(x) = x, on one side only.
  Equidistribution needs every continuous f, on both sides.
- **Known results:** for almost every real ξ, ξ(3/2)ⁿ is equidistributed (Koksma), with discrepancy about
  √(N log log N) (Philipp's law of the iterated logarithm for lacunary sequences). So the hypothesis holds with
  α = 1/2 + ε for almost all ξ. Both are cited from memory.
- For any **specific** ξ, no lower bound on this average is known to me. Flatto–Lagarias–Pollington controls the
  spread, not the mean.

## 5. Intermediate lemmas, classified (task 7)

| Lemma | Relation to survival | Status for ξ(8) |
|---|---|---|
| D(0, m) ≤ 0 for all m | Equivalent (restatement) | Open |
| Σ frac ≥ m/3 + 2τ₀ for all m (003-D) | Equivalent within an additive window of 2 | Open |
| frac(ξ(3/2)ⁿ) > (2/3)^{bₙ+1} for all n (003-B) | Equivalent up to the factor (2/3)² | Open |
| **Theorem 4's hypothesis plus a finite check** | **Sufficient, not equivalent, not necessary** | Open. Holds for almost every ξ |
| Lower density of even steps > 1/3 + δ, plus a finite check | Sufficient, not equivalent | Open |
| Pattern avoidance | Sufficient in some forms, not equivalent | Not assumed (dispatch) |
| Theorems 2 and 3 | Proved, too weak | Proved |

## 6. Remaining obstacle

Every sufficient condition that is not merely a restatement needs a **lower bound on the average fractional part of
ξ(3/2)ⁿ for the specific ξ(8)**, at any rate better than linear failure. Growth information is provably blind to
placement below the rigidity horizon (Theorem 2). Multiscale bookkeeping cannot create the positive mean
(Theorem 1). The only known sources of such averages are metric theorems, which do not apply to a single number.

## Fixture

`fixture.py`, exact arithmetic, 1,200 to 1,600 orbit steps. Theorems 1–3 checks. Not evidence about survival.

Author work, not independently checked. Activation NONE.
