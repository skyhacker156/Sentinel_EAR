# ANTIHYDRA-001-A | First proof attempt

Sentinel Labs / Subutai / ANTIHYDRA-001-A · Claude · 22 December 2026

**Verdict: not proved, not disproved.** The conjecture remains open. This return gives ten lemmas with proofs, a correction
to the dispatch, and two results that rule out whole classes of proof.

1. **The dispatch's odd-block identity is wrong.** The correct form uses v₂(a − 1), not v₂(a + 1) (Lemma 3). Example:
   a = 3 gives ⌊9/2⌋ = 4, not 8.
2. **No congruence argument can work.** Every residue class modulo every power of 2 contains starting values that halt,
   from any reserve (Corollary 9). A proof must use the actual size of the numbers, not only their residues.
3. **The obvious size bound fails.** The cheap certificate "reserve ≥ number of bits of a" breaks down because a gains
   log₂(3/2) ≈ 0.585 bits a step, while the reserve gains about 0.5 (Lemma 10).

Throughout: a₀ = 8, b₀ = 0, aₙ₊₁ = ⌊3aₙ/2⌋, bₙ₊₁ = bₙ + 2 if aₙ is even, else bₙ − 1. The machine halts when b
first reaches −1, as the bbchallenge page states. Write εₙ = aₙ mod 2. "Elementary" marks results that follow
directly and are surely known in substance. "Possibly new as stated" marks results I did not find stated in what I
searched this session. That is a weak claim.

---

## 1. Basic lemmas

**Lemma 1 (growth).** aₙ₊₁ = (3aₙ − εₙ)/2. For a ≥ 2, ⌊3a/2⌋ > a. So aₙ is strictly increasing and aₙ ≥ 8 for all n.
*Proof:* (3a − 1)/2 > a ⇔ a > 1. ∎ (elementary)

**Lemma 2 (even block; the dispatch's identity, confirmed).** Let a be even, a = 2ʳm with m odd, r = v₂(a) ≥ 1. Then
the next r steps are all even, and after them a' = 3ʳm = 3ʳa/2ʳ, which is odd. The reserve rises by 2r.
*Proof:* by induction, aₖ = 3ᵏ2ʳ⁻ᵏm for 0 ≤ k ≤ r, since each such aₖ with k < r is even and halves exactly. aₖ is
even exactly when k < r. ∎ (elementary)

**Lemma 3 (odd block; corrects the dispatch).** Let a ≥ 3 be odd, a − 1 = 2ˢm with m odd, s = v₂(a − 1) ≥ 1. Then the
next s steps are all odd, and after them a' = 3ˢm + 1 = 3ˢ(a − 1)/2ˢ + 1, which is even. The reserve falls by 1 at
each step.
*Proof:* for odd x, ⌊3x/2⌋ − 1 = (3x − 3)/2 = (3/2)(x − 1). So u = a − 1 is multiplied by exactly 3/2 at each odd step,
and the argument of Lemma 2 applies to u: uₖ = 3ᵏ2ˢ⁻ᵏm, aₖ = uₖ + 1 is odd exactly when k < s. ∎ (elementary)
The fixed point of x ↦ (3x − 1)/2 is x = 1, not −1, which is why the shift is a − 1.
*The dispatch's form* (v₂(a + 1), a' = 3ʳ(a + 1)/2ʳ − 1) describes the ceiling map ⌈3a/2⌉. That is Mahler's
convention, not Antihydra's. The check script confirms Lemma 3 for every odd a < 20,001, and the dispatch form fails on
all of them.

**Lemma 4 (exact halting criterion).** Halting can occur only inside an odd block. Let an odd block start at value o
with reserve B ≥ 0 just before it. The machine halts in that block if and only if v₂(o − 1) ≥ B + 1, at step B + 1 of
the block. *Proof:* within the block b falls by exactly 1 a step for v₂(o − 1) steps (Lemma 3). Even steps only raise
b. ∎ (elementary)

So the conjecture is exactly: **at the start of every odd block, v₂(o − 1) ≤ B.**

**Lemma 5 (alternating composition).** Index the odd blocks k = 0, 1, 2, …, starting values oₖ, reserves Bₖ before
them. Write oₖ − 1 = 2^{sₖ}mₖ with mₖ odd. Then
- eₖ = 3^{sₖ}mₖ + 1 (even), rₖ = v₂(eₖ) = v₂(3^{sₖ}mₖ + 1) ≥ 1,
- oₖ₊₁ = 3^{rₖ}eₖ / 2^{rₖ},
- Bₖ₊₁ = Bₖ − sₖ + 2rₖ.

*Proof:* Lemmas 3 and 2 in turn. ∎ (elementary) From a₀ = 8: r = 3, o₀ = 27, B₀ = 6.

The pair (sₖ, rₖ) is a pair of 2-adic valuations of numbers of the form 3ˢm ± 1. Neither constrains the other
modulo powers of 2, as Lemma 7 makes exact.

## 2. Exact real representation

**Lemma 6 (closed form).** There is a real ξ with aₙ = ⌈ξ(3/2)ⁿ⌉ for every n ≥ 0, namely

  ξ = 8 − (1/3) Σₖ≥₀ εₖ (2/3)ᵏ ≈ 7.864177262056619.

*Proof:* from aₙ₊₁ = (3/2)aₙ − εₙ/2, multiplying by (2/3)ⁿ⁺¹ and summing gives
aₙ = ξ(3/2)ⁿ + Tₙ with Tₙ = (1/3) Σⱼ≥₀ εₙ₊ⱼ (2/3)ʲ ∈ [0, 1]. Tₙ = 0 would need all later terms even, and Tₙ = 1 all
later terms odd. Both are impossible, because every block is finite (Lemmas 1–3: v₂ of a positive integer is
finite). So 0 < Tₙ < 1, and aₙ is the ceiling. ∎ The check confirms 0 < Tₙ < 1 for n < 200.

So **the conjecture is a statement about one real number:** among the integers ⌈ξ(3/2)ⁿ⌉, n < N, the odd ones never
exceed twice the even ones. This places Antihydra next to Mahler's problem on the fractional parts of ξ(3/2)ⁿ
(Mahler 1968; Flatto, Lagarias and Pollington 1995). I cite both from memory; I did not reopen them this session.
Their known results limit how *confined* the fractional parts can be. They do not control the *proportion* of a
parity class, which is what is needed here. Nothing is known about this ξ, not even whether it is irrational.

## 3. The 2-adic picture

**Lemma 7 (parity vectors are a bijection).** For each N ≥ 1, the map from a₀ mod 2ᴺ to the parity vector
(ε₀, …, ε_{N−1}) is well defined and a bijection onto {0,1}ᴺ.
*Proof:* well defined: aₙ₊₁ = (3aₙ − εₙ)/2, so aₙ mod 2^{N−n} fixes aₙ₊₁ mod 2^{N−n−1}. Injective: if
a₀ − a₀' = 2ᵏu with u odd and k < N, then the two trajectories share parity at steps 0, …, k − 1. At each such step
the difference is multiplied by 3/2, so at step k it is 3ᵏu, which is odd, and the parities differ there. Injective on
a finite set of equal size gives bijective. ∎ This is the analogue of Terras's theorem for the Collatz map. It is
standard. The check confirms it for N ≤ 16.

**Corollary 8 (exact halting density). Possibly new as stated.** The number of residues a₀ mod 2ᴺ whose first N steps
keep b ≥ 0 (with b₀ = 0) *equals exactly* the number of +2/−1 paths of length N that stay at or above 0. In the
2-adic density sense, the proportion of starting values that eventually halt is h = (√5 − 1)/2 ≈ 0.618. From a reserve
B it is h^{B+1}.
*Proof:* Lemma 7 maps residues one to one onto parity vectors, and the reserve depends only on the vector. Then h is
the ruin probability of the walk with steps +2 and −1 at equal odds: h = ½ + ½h³, whose root in (0, 1) is
(√5 − 1)/2. ∎ The exact counts match for N ≤ 16 (1, 2, 4, 7, 14, 28, 53, …, 25,655).

This is a proof about almost every starting value, not about a₀ = 8. It shows that the probability heuristic is
*exact on average*, and that a generic start halts more often than not.

**Corollary 9 (no congruence certificate exists).** For every k ≥ 1, every residue class c mod 2ᵏ, and every reserve
B ≥ 0, the class contains starting values that halt. *Proof:* by Lemma 7 with N = k + B + 2k + 1, choose the parity
vector whose first k entries are forced by c, followed by B + 2k + 1 odd entries. After k steps the reserve is at most
B + 2k, so the odd run halts the machine. ∎ (elementary consequence)

**What this rules out:** any invariant of the form "aₙ mod 2ᵏ together with bₙ lies in a set S, and S is closed under
the dynamics without halting". Such a set would have to avoid every class, by Corollary 9. **A proof must use
archimedean information,** meaning the size of aₙ, equivalently the specific value of ξ.

## 4. The size route and why it is short

**Lemma 10 (size certificate and its failure).** By Lemma 4, a sufficient condition for never halting is
Bₖ ≥ log₂(oₖ − 1) at every odd-block start, since v₂(x) ≤ log₂ x. But log₂ aₙ = n·log₂(3/2) + log₂ξ + o(1) ≈ 0.585n
(Lemma 6). So the certificate needs the reserve to grow at least 0.585 a step, more than the 0.5 a step that
heuristics expect. On the computed prefix the reserve leads at n = 10 (11 against 9 bits), and already trails by
n = 100 (53 against 62) and n = 3000 (1,572 against 1,758). ∎ The rate gap is elementary. Its relevance as an obstacle
is my observation.

**Sharper form of the obstacle.** What is needed is v₂(3ˢm − 1) small compared with the reserve, where m is a huge
odd integer that depends on the trajectory. Known p-adic bounds on 2-adic valuations of such linear forms (Baker-type
estimates) are strong only when the coefficients are of bounded size. Here m has about 0.585n bits, so those bounds
say nothing. I know of no tool that bounds v₂(oₖ − 1) by o(log oₖ) along a single orbit.

## 5. Failed approaches

| Approach | Why it fails |
|---|---|
| Modular or valuation invariant | Impossible in principle (Corollary 9) |
| Size certificate, reserve ≥ log₂ a | Growth-rate gap, 0.585 against about 0.5 (Lemma 10) |
| Induction on block pairs with a fixed lower bound on 2r − s | sₖ can be any value given the past, 2-adically (Lemma 7). Only archimedean information could forbid a long odd run |
| Relation between reserve and the next odd length | No algebraic relation: the same reserve history is compatible with every next block length mod 2ᴺ |
| Equidistribution of ξ(3/2)ⁿ mod 2 | Would suffice with an effective rate, but it is a Mahler-type open problem, and the dispatch forbids assuming it |

## 6. The precise remaining obstacle

Prove, for the specific ξ of Lemma 6, that for every N:

  #{n < N : ⌈ξ(3/2)ⁿ⌉ odd} ≤ 2·#{n < N : ⌈ξ(3/2)ⁿ⌉ even}.

Equivalently, by Lemma 4: **v₂(oₖ − 1) ≤ Bₖ for every odd block k.** No weaker statement implies this through
congruences (Corollary 9), and the trivial size bound is too weak by a constant factor in the growth rate (Lemma 10).
Even the much weaker "the reserve tends to infinity" is unproved. I have no proof of any statement of that kind for
this orbit.

**One possibly tractable sub-question:** is there an unconditional upper bound on the length of odd runs along this
orbit that is better than log₂ aₙ? Such a bound would not prove the conjecture, but it is the first thing a proof
would need. It is equivalent to keeping ξ(3/2)ⁿ out of a 2-adically small neighbourhood of 1 at a rate.

## 7. Small checks (not a search)

`check.py`, standard library, under a second of work:
- Lemmas 2 and 3 for every a < 20,001, and failure of the dispatch's odd form on every odd a in that range;
- Lemma 7 and Corollary 8 for N ≤ 16;
- 3,000 steps of the actual orbit: minimum b = 2 (first reached early), b = 1,572 at n = 3,000, and over 733 odd
  blocks the smallest slack Bₖ − sₖ was 5;
- the closed form of Lemma 6 for n < 200.

None of this is evidence for the conjecture beyond 3,000 steps.

## Limits

Author work, not independently checked. The status of Corollary 8 as new is uncertain: I did not search the bbchallenge
wiki or the literature for it. The Mahler and Flatto–Lagarias–Pollington citations are from memory.
