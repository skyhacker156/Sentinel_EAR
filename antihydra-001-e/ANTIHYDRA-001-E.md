# ANTIHYDRA-001-E | Rational-base numeration and the halting set

Sentinel Labs / Subutai / ANTIHYDRA-001-E · Claude · 22 December 2026

**Verdict: the conjecture remains open. The joint real and 2-adic representation gives no orbit-specific restriction
beyond one congruence. That is itself a theorem here (Theorem 4).** New unconditional results:

- a closed-form inverse of the parity coding, valid in both completions (Theorem 2);
- an exact description of the halting set as Fuss–Catalan cylinders (Theorem 5), giving the conjecture as one
  congruence condition per length 3m + 1;
- a complete characterization of eventually periodic orbits among rationals (Theorem 3). The analogue of this for the
  3x + 1 map is open (Lagarias's periodicity conjecture).

None of these decides the orbit of 8.

Notation from 001-A and 001-C: T(a) = ⌊3a/2⌋, wⱼ = aⱼ mod 2, Eₙ even and Oₙ odd counts among a₀ … aₙ₋₁,
bₙ = 2Eₙ − Oₙ = 3Eₙ − n. **Depletion** Mₙ = Oₙ − 2Eₙ = −bₙ (the dispatch's correction, confirmed). The machine
halts at the first n with Mₙ = 1. On ℤ₂ (the 2-adic integers), T(x) = (3x − w(x))/2 with w(x) = x mod 2. It agrees
with ⌊3x/2⌋ on ordinary integers. Labels: **elementary**, or **possibly new as stated** (not found in this session's
searching; a weak claim).

## 1. The finite identity and the two infinite expansions

**Lemma 1 (exact finite identity).** For any x and its first n parities u = (w₀, …, wₙ₋₁),

  3ⁿx = 2ⁿTⁿ(x) + c(u),  where c(u) = Σⱼ<ₙ wⱼ2ʲ3ⁿ⁻¹⁻ʲ.

Equivalently x = (2/3)ⁿTⁿx + (1/3)Σⱼ<ₙ wⱼ(2/3)ʲ, the dispatch's starting identity with "+".
*Proof:* x = (2T(x) + w₀)/3, then induct. ∎ (elementary) Checked for x = 8, n ≤ 300.

**Theorem 2 (the 2-adic expansion: task 1).** For every x ∈ ℤ₂ with parity word w = Q(x),

  x = (1/3) Σⱼ≥₀ wⱼ(2/3)ʲ  in ℤ₂.

The map Φ₂(w) = (1/3)Σ wⱼ(2/3)ʲ is the inverse of the parity coding Q from 001-A, Lemma 7. Q is a homeomorphism
ℤ₂ → {0,1}^ℕ conjugating T to the shift.
*Proof:* in Lemma 1, Tⁿx ∈ ℤ₂ and |(2/3)ⁿ|₂ = 2⁻ⁿ → 0. The series converges 2-adically because |(2/3)ʲ|₂ = 2⁻ʲ.
Bijectivity is Lemma 7 of 001-A passed to the limit. ∎ This is the analogue of the Lagarias/Bernstein inverse formula
for the 3x + 1 conjugacy map, in the cited form. For a₀ = 8: **8 = (1/3)Σ wⱼ(2/3)ʲ 2-adically.** Checked modulo
2²⁰⁰.

**The real expansion.** The same word sums in ℝ to Φ_∞(w) = (1/3)Σ wⱼ(2/3)ʲ ∈ [0, 1], and Lemma 1 gives
x − Φ_∞(w) = limₙ (2/3)ⁿTⁿx =: ξ(x). For x = 8: Φ_∞ ≈ 0.135823 and ξ ≈ 7.864177, as in 001-A.
**One digit sequence, two completions, two values: exactly 8 in ℚ₂ and 8 − ξ in ℝ.**

**Relation to established numeration (task 2).** Akiyama, Frougny and Sakarovitch (Israel J. Math. 168 (2008), 53–91,
DOI 10.1007/s11856-008-1056-4) introduced base p/q numeration and applied it to Mahler's problem. In base 3/2 they
represent N by the remainder algorithm Nᵢ₊₁ = (2Nᵢ − aᵢ)/3, with aᵢ ∈ {0, 1, 2}. Our backward map
U(y) = (2y + δ)/3, δ = y mod 3 ∈ {0, 1} (001-C, Lemma 3), is the same algorithm with digits −δ ∈ {0, −1}. The residue
y ≡ 2 is not allowed and marks a chain start. Theorem 2 is the infinite, 2-adic, base-2/3 counterpart, read forwards.
I did not establish an exact translation between the two digit sets. Both are statements about one tree of integers
under x ↦ ⌊3x/2⌋-type maps. AFS is cited from its published record; I did not reread its theorems this session.

## 2. Joint representation: what it does and does not constrain

**Theorem 3 (periodic orbits among rationals: the joint picture). Possibly new as stated; elementary.** Let
x ∈ ℚ ∩ ℤ₂ (odd denominator) and ξ(x) = x − Φ_∞(Q(x)). Then:
(a) Tⁿx = (3/2)ⁿξ(x) + τₙ with τₙ = Φ_∞(shifted word) ∈ [0, 1], **in ℝ**;
(b) the following are equivalent: Q(x) is eventually periodic; the real orbit is bounded; ξ(x) = 0; Tⁿx ∈ [0, 1]
for all large n;
(c) for an eventually periodic word, Φ₂(w) = Φ_∞(w) as rationals (one geometric series, convergent in both
completions);
(d) the periodic points are exactly x\* = c(v)/(3ᵖ − 2ᵖ) ∈ [0, 1], one for each word v of length p.

*Proof:*
- (a) Lemma 1 holds as an identity in ℚ. Multiply by (3/2)ⁿ and substitute x = ξ + Φ_∞.
- (b) If ξ = 0, then Tⁿx lies in [0, 1] with a fixed odd denominator d: finitely many values, so the orbit is
  eventually periodic. If ξ ≠ 0, then |Tⁿx| → ∞, but a periodic orbit is bounded.
- (c) Sum the periodic tail.
- (d) Solve 3ᵖx − c(v) = 2ᵖx. ∎

Checked for four words (4/19, 2/5, 60/211, 40/211), and for every p/d with d < 60 odd and |p| ≤ 4d.

**Consequence.** For a positive integer a₀ ≥ 2, ξ(a₀) ∈ (a₀ − 1, a₀) is nonzero, so its parity word is never
eventually periodic. This is 001-C, Lemma 8, recovered as a corollary. **What the real side contributes is exactly
ξ ≠ 0, the reason for non-periodicity.** The contrast with 3x + 1: there one branch, x ↦ x/2, contracts in ℝ, so a
real orbit can stay bounded without being periodic in any obvious way, and Lagarias's periodicity conjecture is open.
Here both branches expand by 3/2 in ℝ, and that settles it.

**Theorem 4 (the real side imposes no other restriction on halting words).** For a₀ ≥ 1 and any word u of length n,
the real condition Tⁿa₀ ≥ 1 is automatic. The only condition for u to be a₀'s prefix is the single congruence
3ⁿa₀ ≡ c(u) (mod 2ⁿ).
*Proof:* by Lemma 1, u is the prefix if and only if (3ⁿa₀ − c(u))/2ⁿ is an integer. Positivity of that integer needs
c(u) < 3ⁿa₀ − 2ⁿ + 1, and c(u) ≤ Σ 2ʲ3ⁿ⁻¹⁻ʲ = 3ⁿ − 2ⁿ < 3ⁿ − 2ⁿ + 1. **The real integrality and the 2-adic
congruence are the same rational identity read in two places.** ∎ (elementary)

**So (task 4):** the simultaneous representation reduces to one 2-adic condition per prefix length. **No restriction
on halting words comes from the real side for any positive start.** This is a negative result, proved, and it closes
the route the dispatch named.

## 3. The halting set and first-passage words (task 3)

**Theorem 5 (structure of first passage). Possibly new as stated; elementary.**
(a) Halting can occur only at n = 3m + 1 steps, with m even and 2m + 1 odd steps. *Proof:* M = O − 2E = 1 with
E + O = n.
(b) The first-passage words of length 3m + 1 number exactly (1/(3m + 1))·C(3m + 1, m), the Fuss–Catalan numbers
1, 1, 3, 12, 55, 273, … (cycle lemma). Checked for m ≤ 5. Their 2-adic masses sum to (√5 − 1)/2, matching 001-A,
Corollary 8.
(c) The halting set H ⊂ ℤ₂ is the disjoint union of the cylinders
{x : 3ⁿx ≡ c(u) (mod 2ⁿ)}, n = 3m + 1, over first-passage words u. H is open and dense (001-A, Corollary 9). Its
complement S, the survivors from reserve 0, is closed and nowhere dense, with Haar measure (3 − √5)/2. S contains the
rational periodic points whose period word has nonnegative reserve, for example 4/19 (word 001) and 0.
(d) **The conjecture is exactly:** for every m ≥ 0, 8·3³ᵐ⁺¹ mod 2³ᵐ⁺¹ is not one of the Fuss–Catalan residues
c(u) mod 2³ᵐ⁺¹ of first-passage words of length 3m + 1. Checked for m ≤ 5 (n ≤ 16).

**How (d) differs from a restatement.** It moves all dependence on 8 into the explicit sequence 8·3ⁿ mod 2ⁿ, and all
combinatorics into an explicit, start-independent family of residue sets Cₘ. Cₘ has size Fuss–Catalan(m). The two are
coupled by nothing but a congruence. Its weakness: by 001-A, Lemma 7, exactly one word of each length matches 8, so
deciding (d) for a given m costs the same as running the orbit. **It is an equivalent reformulation that isolates the
obstacle, not a reduction in difficulty.**

## 4. Repetition theorem (carried forward, with proof)

**Theorem 6.** Let v be a word of length p and Δ(x) = (3ᵖ − 2ᵖ)x − c(v). Then vᵏ is the next pk parities of x if and
only if 2ᵏᵖ divides Δ(x).
*Proof:* "v is next" ⇔ 2ᵖ | 3ᵖx − c(v) ⇔ 2ᵖ | Δ(x), since Δ(x) = 3ᵖx − c(v) − 2ᵖx. When it holds,
Δ(Tᵖx) = (3/2)ᵖΔ(x). Induct. ∎ (elementary; it generalizes 001-A, Lemma 3: v = "1" gives Δ = x − 1). Checked for
four words and x < 3000.

**Corollary.** Along the orbit, a repeated block vᵏ starting at aₙ needs k ≤ log₂|Δ(aₙ)|/p ≈ (0.585n + O(1))/p.
This is the archimedean bound again. It is too weak for the reasons in 001-A, Lemma 10.

## 5. Exclusion certificate for 8 (task 5): none, and why

By Theorem 5(d), an exclusion certificate is a proof that 8·3ⁿ mod 2ⁿ avoids Cₘ for n = 3m + 1. What blocks every
explicit route:

- **Congruence certificates:** impossible (001-A, Corollary 9; 001-C, Theorem 6).
- **Real or size certificates:** add nothing (Theorem 4).
- **Repetition and valuation bounds** (Theorem 6): limited to about 0.585n/p, while halting needs only one odd run
  longer than the reserve.

The sequence 8·3ⁿ mod 2ⁿ is governed by the 2-adic logarithm of 3, which has no known digit-level structure.

## 6. Established theorems tried directly (task 6)

| Result | Applied here | Outcome |
|---|---|---|
| Mahler (J. Austral. Math. Soc. 8 (1968) 313–321): at most one Z-number in each [n, n + 1) | ξ(a₀) is unique for each a₀ by Theorem 2, without Mahler | Nothing new. Uniqueness holds here trivially |
| Flatto–Lagarias–Pollington (1995, from memory): the fractional parts of ξ(3/2)ⁿ have limsup − liminf ≥ 1/3 | 1 − τₙ = frac(ξ(3/2)ⁿ), with τₙ ≥ 1/3 when wₙ = 1 and ≤ 2/3 when wₙ = 0 | Gives only that both parities recur. Already known (Lemma 8) |
| Akiyama–Frougny–Sakarovitch (2008) | Same tree structure (§1) | No bound on the proportion of digits for a single orbit was found in what I read |
| Senge–Straus / Stewart: 3ⁿ has many nonzero binary digits | Would need digit control of c(uₙ) = 8·3ⁿ − 2ⁿaₙ | Gives a lower bound on the digits of 3ⁿ, not their pattern against Cₘ. Does not apply as stated |
| Ballot / cycle lemma | Theorem 5(b) | Applied: exact counts |

## 7. Strongest unconditional result (task 7)

**Theorem 3**, the complete characterization of eventually periodic parity among rationals with odd denominator
(periodic ⇔ ξ = 0 ⇔ bounded real orbit), with the explicit periodic points c(v)/(3ᵖ − 2ᵖ). **With Theorem 4**, it shows
that the real–2-adic interplay is exhausted by the single number ξ(a₀) ≠ 0. For the orbit of 8, the strongest
statement remains non-periodicity. **I could not prove any density or frequency bound on its parities, which is what
the conjecture needs.**

## Checks

`check.py`, exact rational and integer arithmetic, standard library, a few seconds. Nothing beyond 300 orbit steps
(Lemma 1), words of length ≤ 16 (Theorem 5) and x < 3000 (Theorem 6). Not evidence about survival.

## References

- S. Akiyama, C. Frougny, J. Sakarovitch, Powers of rationals modulo 1 and rational base number systems, Israel J.
  Math. 168 (2008) 53–91, doi:10.1007/s11856-008-1056-4 (record seen this session; content not reread).
- K. Mahler, An unsolved problem on the powers of 3/2, J. Austral. Math. Soc. 8 (1968) 313–321 (as cited in AFS).
- L. Flatto, J. Lagarias, A. Pollington, Acta Arith. 70 (1995) (from memory, not checked).
- ANTIHYDRA-001-A (`5862f68d`) and 001-C (`61f68af6`).

Author work, not independently checked. Activation NONE.
