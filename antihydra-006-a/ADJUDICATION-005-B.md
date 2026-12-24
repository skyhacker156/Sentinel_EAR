# ADJUDICATION-005-B | Classification record (appended)

Sentinel Labs / Subutai · recorded by Claude under ANTIHYDRA-006-A · 23 December 2026

| Field | Value |
|---|---|
| Subject | ANTIHYDRA-005-B |
| Artifact | `antihydra-005-b/ANTIHYDRA-005-B.md` on branch `claude/antihydra-005-b` |
| Commit | `3d4acd478725633c37901d9a9d1acddb3e053c85` |
| Artifact SHA-256 | `e7d215a926e26661a700c66938297d6438cf061a736018e6e5961ad201077d3a` (re-verified against the remote, 23 December 2026) |
| Original classification | POPULATION REDUCTION ONLY |
| Adjudicated classification | **AVERAGED-TRANSLATE BASELINE ONLY — SHORT-WINDOW REGIME UNRESOLVED** |
| Adjudicated by | Founder, in the ANTIHYDRA-006-A dispatch |

The original artifact is preserved: the 005-B branch, its commit and its file are all unchanged. This record supersedes
only the classification line.

## Scope of the change

The following is Claude's reading of the adjudication. Claude agrees with it.

**What 005-B proved**
- The translate-averaged dangerous count equals the population baseline exactly (Theorem 1(b)).
- Every full period of 2ᴸ·3ᵏ integers contains dangerous candidates (Theorem 2).
- The depth-n identity holds, together with its consequences (Theorem 3).

**What it left open**
- The actual windows are shorter than one period. At n = 40, for example, 2ᴸ already exceeds |I₄₀| by a factor of
  about 10⁵.
- In that regime, exclusion depends on where the window sits. 005-B did not decide whether valid history restricts
  bankruptcy there.
- Its statements that the actual windows "behave like the baseline", and that every observed exclusion "is a
  short-window sparsity outcome", are empirical descriptions, not theorems.

"POPULATION REDUCTION ONLY" therefore claimed more than the theorems support. The adjudicated label states what was
proved.

## Status of 005-B's individual results

Unchanged. The theorems stand as proved, and the empirical tables stand as empirical.

## Later work

ANTIHYDRA-006-A studies one short-window statistic, the fastest-family excess Dₙ, and returns
STOP — NO INDEPENDENT LEVERAGE. It does not resolve the short-window regime, and it does not change this label.
