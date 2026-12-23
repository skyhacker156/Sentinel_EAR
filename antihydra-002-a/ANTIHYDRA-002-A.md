# ANTIHYDRA-002-A | Orbit-specific arithmetic obstruction

Sentinel Labs / Subutai / ANTIHYDRA-002-A · Claude · 22 December 2026

**Verdict: STOP.** Candidate 1 meets the dispatch's success criterion only formally. It is an elementary size bound that
holds for every starting value. It excludes only halting histories that would first build a reserve larger than about
0.585n, and it says nothing in the low-reserve regime where the computed orbit actually lives. Candidate 2, p-adic
linear forms in logarithms, fails: as soon as the coefficients are allowed to grow with n, it reduces back to the
size bound. No unconditional theorem with real content for the conjecture was found.

- Foundation: `codex/antihydra-001-v` at `770ced0c`, file SHA-256 `9e5cbc12…1121`, recomputed and matching. I use
  its corrections: the non-periodicity lemma needs a₀ > 1, and potential certificates are restricted to the chain of 8.
- No originality is claimed for anything here. Small fixtures only: 3,000 steps in exact integers.

Notation: T(a) = ⌊3a/2⌋, aₙ = Tⁿ(8), wₙ = aₙ mod 2, bₙ the reserve, log₂(3/2) = λ ≈ 0.58496.

## Candidate 1: archimedean bound on block lengths

**Lemma 1.** aₙ ≤ 8·(3/2)ⁿ for all n ≥ 0.
*Proof:* a₀ = 8, and aₙ₊₁ = ⌊3aₙ/2⌋ ≤ (3/2)aₙ. ∎

**Theorem 2 (size exclusion).** For all n ≥ 0, v₂(aₙ − 1) ≤ 3 + nλ and v₂(aₙ) ≤ 3 + nλ. Consequently, no finite word
of the form

  p · 0ᵗ · 1ˢ,  |p| = j,  2ˢ·2^{j+t} > 8·3^{j+t}  (that is, s > 3 + (j + t)λ)

is a prefix of the parity word of 8. This holds for any p and t ≥ 0. The same applies to blocks 1ᵗ0ˢ.

*Proof:* aₙ ≥ 8, so aₙ − 1 ≥ 7 > 0. A run of s odd steps from aₙ needs 2ˢ | aₙ − 1 (001-A, Lemma 3; 001-V item 1),
so 2ˢ ≤ aₙ − 1 < 8(3/2)ⁿ. Even runs are the same with v₂(aₙ). ∎ Checked in exact integers for n ≤ 3,000.

**The excluded family is infinite and lies beyond any finite prefix computation.** Let L be any length at which the
orbit has not yet halted. For each t ≥ 0, let u(L, t) be the first L parities of 8, then 0ᵗ, then 1ˢ with
s = b_L + 2t + 1.
- **First passage.** The reserve is b_L + 2t before the run of ones, so u(L, t) first passes to −1 exactly at its last
  letter.
- **Excluded.** Theorem 2 excludes u(L, t) as soon as b_L + 2t + 1 > 3 + (L + t)λ. That holds for every
  t > (2 + Lλ − b_L)/(2 − λ), so for infinitely many t.
- **Beyond any prefix.** Each u(L, t) agrees with 8's word on its first L letters. No computation of a fixed prefix
  shorter than L excludes it.
- **Example.** L = 100 gives 8's first 100 parities, then 0⁶, then 1⁶⁶. It first passes at letter 172 and is excluded,
  since 2⁶⁶ > 8(3/2)¹⁰⁶.

**This meets the success criterion literally.** It is independently checkable, unconditional, explicit and infinite.

**Why it carries no weight (tasks 4 and 5):**
- **Not orbit-specific.** For any a₀ ≥ 2 the same proof gives s ≤ log₂ a₀ + nλ. The start value enters only through
  the constant 3 = log₂ 8.
- **Information beyond the parity-residue bijection: yes, but only the archimedean bound** v₂(x) ≤ log₂ x for x ≥ 1.
  This is 001-A, Lemma 10, and the corollary of 001-E, Theorem 6. Nothing new.
- **It never touches the dangerous regime.** It excludes halting from step k only where b_k ≥ 3 + kλ. On the first
  3,000 steps that holds at 44 steps, the last at k = 397. By k = 3,000 the bound exceeds the reserve by 185.9.
  Heuristically the reserve grows like n/2, which is below λn, so the theorem eventually stops applying to anything
  the orbit actually does. **Every halting history in which a modest odd run meets a modest reserve is untouched.**

## Candidate 2: p-adic linear forms in logarithms

**Target theorem.** v₂(aₙ − 1) = o(n), better still O(log n), along the orbit of 8. With
b_n ≥ c·n for some c > 0 this would exclude all late halting, but that second input is itself unproved.

**Attempt.** At an odd block start after an even block e = 2ʳm′ (m′ odd), o − 1 = 3ʳm′ − 1. A p-adic Baker bound
(Yu's theorem, cited from general knowledge, not re-verified) gives roughly
v₂(3ʳm′ − 1) ≪ log m′ · log r · (constants) for this two-term linear form.

**Failure:** m′ is not fixed. It has about nλ − r binary digits, so the bound is of order n·log r, which is worse
than the trivial nλ of Theorem 2. The same happens with the global form from 001-E, Lemma 1:
v₂(aₙ − 1) = v₂(3ⁿ·8 − c(uₙ) − 2ⁿ) − n, where c(uₙ) has height about n log 3 and depends on the whole history. Baker
methods give strong valuation bounds only for bounded coefficients. **With unbounded coefficients the method falls
back to the size bound,** so this is candidate 1 again.

**Task 6 (known theorems):** I know of no result that bounds 2-adic valuations of 3ʳm − 1, with m of size about
2^{cr} and arbitrary, below the trivial log₂ m. Stewart-type digit theorems for 3ⁿ bound the number of nonzero digits,
not where they sit against c(uₙ) (001-E, §6). Neither supplies the missing argument.

## Stop condition (task 7)

Both candidates end at the same place. **Any exclusion that is not trivial needs v₂(aₙ − 1) to grow sublinearly
along this orbit, or bₙ to stay above λn.** The first is a digit-distribution statement about the specific orbit. The
second is stronger than the conjecture and heuristically false. Both are excluded by the dispatch. STOP.

## Fixture

`fixture.py`, exact integers, n ≤ 3,000: Lemma 1, Theorem 2, the count of steps where the theorem bites, and the
L = 100 family member. Not evidence about survival.

Author work, not independently checked. Activation NONE.
