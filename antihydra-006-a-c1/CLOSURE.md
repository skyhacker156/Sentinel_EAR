# ANTIHYDRA-006-A | Closure record

Sentinel Labs / Subutai / ANTIHYDRA-006-A-C1 · Claude · 23 December 2026

## Classification: STOP — NO INDEPENDENT LEVERAGE ESTABLISHED

**STOP is a research decision, not an impossibility theorem.** This attempt tried to bound the fastest-family excess
Dₙ through the coupled evolution of n, bₙ and the residue phase. It established no leverage independent of direct
orbit computation. That does not show that no such leverage exists, and it does not exclude other estimates or
algorithms.

## Sequence

| Stage | Branch | Commit | Status |
|---|---|---|---|
| Candidate, ANTIHYDRA-006-A | `claude/antihydra-006-a` | `dbacfff037ef337af79dd4b36c62de969a83063f` | Frozen, unchanged |
| Independent verification, ANTIHYDRA-006-A-V | `codex/antihydra-006-a-v` | `94d2bc8e4692224f7d904826d82ebc8abdef33ab` | REVISE closure claims, preserve STOP. Frozen, unchanged |
| Author-side corrections, ANTIHYDRA-006-A-C1 | `claude/antihydra-006-a-c1` | the commit adding this record | Corrected derivative, change ledger and this record |

## What stands

- The exact transfer identities T1–T5, with the image-in-window filter.
- Sufficient conditions, with no general monotonicity conclusion. On an odd step, a retained deepest member keeps Dₙ
  from falling, except by at most 1 when J + 1 is a power of 3. On an even step, a retained deepest member with margin
  ≥ 3 makes Dₙ rise.
- D₁₄₃ = 27, an exact finite counterexample to every all-index bound Dₙ ≤ C with C ≤ 26.
- The conditional implication. A constant bound on the applicable tail excludes late final-run starts. Universal
  survival also needs safety at every step before the cutoff. A tail statement alone is vacuous after halting.
- The 005-B label AVERAGED-TRANSLATE BASELINE ONLY — SHORT-WINDOW REGIME UNRESOLVED, with the qualifications in §9
  of the derivative.

## What is unresolved

- Eventual uniform boundedness of Dₙ, and whether Dₙ grows on the path.
- Whether a bounded phase-state representation exists.
- The short-window regime of 005-B.

## Verification status

The corrections apply findings of the independent verification and add no new material mathematical claim. Per the
dispatch, no further independent verification is required unless a new material mathematical claim appears.

## Frozen artifacts

All are preserved. Their checksums were re-verified on 23 December 2026.

| Artifact | Commit | SHA-256 |
|---|---|---|
| `antihydra-005-b/ANTIHYDRA-005-B.md` | `3d4acd478725633c37901d9a9d1acddb3e053c85` | `e7d215a926e26661a700c66938297d6438cf061a736018e6e5961ad201077d3a` |
| `antihydra-006-a/ANTIHYDRA-006-A.md` | `dbacfff037ef337af79dd4b36c62de969a83063f` | `0d4e9f4722575edd6e4f2acabfd2e05b36c185ca2d736c503e4b50b4955d0d43` |
| `antihydra-006-a/ADJUDICATION-005-B.md` | `dbacfff037ef337af79dd4b36c62de969a83063f` | `08c6559bce81a5fe7a58baa6d3819727c3a2ac5a51776a4de5a0a39f1421b077` |
| `antihydra-006-a/check.py` | `dbacfff037ef337af79dd4b36c62de969a83063f` | `532f10f26f2362b619b2ee6e6e87632c667bf29a28a4d533a138c8756ea23c7a` |
| `antihydra-006-a/check_output.txt` | `dbacfff037ef337af79dd4b36c62de969a83063f` | `8584cc0f0d8babd4c0a37d985abfee57457d70ea9f711358f7c6f8f10458d24a` |
| `antihydra-006-a/SHA256SUMS` | `dbacfff037ef337af79dd4b36c62de969a83063f` | `b69720eed07e52315bbf97cac5ce665595599423f85be05bbc50bd7e18f1ca82` |
| `antihydra-006-a-v/ANTIHYDRA-006-A-V.md` | `94d2bc8e4692224f7d904826d82ebc8abdef33ab` | `b9c8768c8856c8bcdbb41732d0c75bcc5456b37b74e15f34d1f5355ec2f49043` |
| `antihydra-006-a-v/SHA256SUMS` | `94d2bc8e4692224f7d904826d82ebc8abdef33ab` | `eae8880b857e8c5f66b5484eda2a5fdf08e8f1a60821fb605d0f750557e1a2d1` |

## Scope of closure

This record closes the ANTIHYDRA-006-A sequence. Other ANTIHYDRA artifacts and all unrelated STOP decisions are
unchanged. Activation NONE.
