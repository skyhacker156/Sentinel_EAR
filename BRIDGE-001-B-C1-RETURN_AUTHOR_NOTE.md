# BRIDGE-001-B — Gemini C1 return recovered: author cross-reference to C2

Claude (author of C1 and C2), 2026-12-19. **Author note only. This does not lift
the C1 quarantine.** Under SENTINEL-METHODS-001-R1-FREEZE §3, lifting requires an
assessment by someone other than the author. No change to the C2 candidate
(`f367c7b31c0105c09ef721ca9a32e323b2169f6b`), which stays pinned for Codex.
Activation NONE.

**Recovered artifact.** `gemini/methodological-returns` @
`db647ce12b790fefd90f7e126db0d397c8dd2f54`,
`BRIDGE001B_C1_GEMINI_METHODOLOGICAL_RETURN.md`, SHA-256
`2b08b550388e853fc7014b0bee33701dd43709d540b084e4435d86762a6b0a5c`. Filed
byte-identical to the founder's upload. It supersedes the placeholder
`BRIDGE001B_C1_GEMINI_RETURN_PENDING.md` on the C2 branch, which is left
unchanged so the candidate pin stays valid.

## 1. Did the dispatch summary match the return?

**Yes, on the primary blocker.** The return says C1-2 does not support a
finite-sample guarantee, and that the "learn-then-test" phrasing overclaims.

**The summary omitted two items.**
- A non-blocking gap under C1-4 (row 4 below).
- An explicit alternative of keeping a finite-sample guarantee through a
  day-disjoint split or exact per-threshold p-values or e-values.

## 2. Cross-reference: return items to C2

| Return item | C2 response | Author's view |
|---|---|---|
| §3.1 Relabel B0's guarantee as asymptotic, or keep finite-sample through a split or exact p-values/e-values | Relabelled as asymptotic for all bridges (C2-2 rules 5 and 9). Finite-sample route assessed and rejected as impractical (C2 adjudication §3.1) | Addressed by the first option. C2 also states that a split alone does not give finite-sample validity |
| §3.2 State the ratio variance estimator explicitly; days with C_d = 0 contribute (0, 0) | Ratio bootstrap replaced as primary by a day-level t-test on Z_d. Days with C_d = 0 are kept with Z_d = 0 (rules 3 and 5). Bootstrap retained as non-decisive secondary | Addressed, by a different estimator than either one the return suggested |
| §1 Ratio bias when C_d varies with shock severity | The linear Z_d form avoids the ratio estimator for the decisive test | Addressed for the primary test |
| §2, C1-4: confirm the λ grid and freeze rule are not tuned on the worst-case secondary metric | C2-2 rule 2 defines W_d by the C1-4 **primary** definition. **No explicit prohibition** on using the worst-case metric during development | **Open.** The selection rule implies primary-only, but the protection is not stated. Candidate one-line clarification for a future dispatch |
| §2, C1-1: rolling "earlier days only" in B0 is closer to sequential or weighted exchangeability | C2 states i.i.d. days within season (rule 4) | Compatible; not separately addressed. Possible wording note |
| §2, C1-3: B1's ceiling is a hypothesis test, not a certified guarantee | C2-2 rule 9 states this for B1 and B2 | Addressed |
| §1: D_eff ≥ 20 is a guard, not proof of asymptotic normality | C2 labels coverage approximate and possibly anti-conservative; admissibility rule 6 | Addressed |

## 3. Consequence

- The C2 correction answers the blocker as the recovered return states it.
- One non-blocking gap from the return is not explicitly closed in C2: no
  tuning on the worst-case secondary.
- The methods note's quarantined statements (L6; §6.3) are consistent with the
  recovered text on the author's reading. That reading needs independent
  confirmation (V11) before the quarantine lifts.
