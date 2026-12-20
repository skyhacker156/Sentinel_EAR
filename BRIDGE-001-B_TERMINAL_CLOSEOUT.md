# BRIDGE-001-B — Terminal closeout

Founder dispatch SUBUTAI — BRIDGE-001-B TERMINAL CLOSEOUT, 2026-12-19. Recorded by
Claude, the author of every design version. Activation NONE.

**Status: STOP, adopted.** BRIDGE-001-B is recorded as a **negative design
assessment, not an empirical result.** No data were acquired and nothing was
executed or simulated.

## Preserved record (unchanged)

| Item | Reference |
|---|---|
| Scoping, literature review, design | `98829cc9…`, `de5b2ead…` |
| C1 corrections and field check | `2873d9a109bd66257b60a821f695959ea89a4174` |
| C2 | `f367c7b31c0105c09ef721ca9a32e323b2169f6b` |
| C3 | `52b241a6c5c92e3fe03ab7cdff88b50b6e32bf4b` |
| C3.1 candidate | `980125b23fbde1981bed3b10a6c9013bb60c343c` |
| Codex C2-V (Stage 1, final) | `5fdfb7b9…`, `2dd27d81fbe16aec418f56b01f52ac02e4752b25` |
| Codex C3.1-V Stage 1 (sealed) | `70d9df693196f27a5a9f15728762f3cc1e02d5e2`. **Stage 2 unopened; no further Codex verification** |
| Gemini returns (`gemini/methodological-returns`) | REVISE `7d3b926d`; C1 HOLD (recovered) `db647ce1`; C2 PASS `eb1c935a`; C3 REVISE `0c6c404d`. The last is a non-author, non-blinded review: both stages were received at once |
| Mathematical STOP assessment | `a5616a6214a9263978989682f3b2995442e8e341` |
| V11 narrow evidence clearance | `BRIDGE-001-B-C3_V11_RECORD.md` at `52b241a6`, per Codex final `2dd27d81` |
| Blind-first governance and packets | `claude/blind-first-governance` |

## 1. Fundamental defects

1. **B2's certification claim is false.** Under absolute loss with the discrete
   menu {b − z, b, b + z}, a median inside action m's cell does not make m
   expected-loss optimal. Codex's example gives losses of 6.94 against 3.06.
   - It also does not make m likely to win on the realized outcome (author
     example: 10%).
   - The B2 score measures robustness of median-cell membership, which is
     neither target. Its link to the bridge assumption is lost.
2. **The eligible population is empty as declared.** With ℓ_T = T − A and
   s = D − A, z = max(0, T − D) = 0 whenever D > T. C3-1 requires z > 0.
3. **Any genuine-lower-bound repair makes the decision near-forced.** With the
   same aircraft (final-record linkage) and minimum turn time τ ≥ 0, y ≥ z + τ.
   - So retain realizes as the winner unless b > z/2 + τ, and the predictable
     verdict is NO ADVANTAGE (TRIVIAL).
   - The B0 and B1 scores ignore this floor, so the "pending outcome"
     information never reaches them.

## 2. Components that remain valid on their own

None of these has been verified for use outside this design.

- **Day-level excess-error transform.** R\* ≤ 0.10 holds exactly when
  E[Z_d] ≤ 0 with E[C_d] > 0, and zero-certification days are retained (C2-2).
  Gemini and Codex both confirmed the algebra.
- **Asymptotic confirmation test** on a frozen rule over sealed months, with
  development used for selection only (C3-4).
- **Intersection-union superiority logic.** P(false USEFUL) ≤ 0.05 at every
  configuration, asymptotically (C3.1-4(a); Codex Q3).
- **Constant-action comparator states** and a first-match decision table that
  cannot override minimum-data or STOP gates (C3-5, C3-6).
- **B0/B1 interval-inside-cell rule.** It is a valid **realized-win**
  criterion; only its stated rationale was wrong.
- **Process artifacts.** Verbatim line-range evidence packets, the two-stage
  blind-first protocol, exposure registers, and the information-boundary and
  concealment test pattern.

## 3. Why salvage is not justified

The minimal salvage would drop B2, define ℓ_T from wheels-off and a prospective
a_min, and keep B0 and B1. It would require:
- new prospective constants;
- another review cycle;
- written BTS terms and time-zone confirmation;
- acquisition.

Its likely verdict is TRIVIAL. Its scores would still ignore the floor that
defines its population, and fixing that needs new scores, which means a new
design. The expected scientific value does not justify the cost.

## 4. Late detection of foundational errors

- The fatal defects lay in inputs that were present from the first design
  (`de5b2ead`): the definition of z and the inherited DSM margin.
- They surfaced only at the **fifth** review round (C3.1-V Stage 1), after four
  correction cycles that each fixed inference-level issues correctly.
- **Contributing causes, from the record:**
  - Reviews were scoped to the corrections under review ("material blockers
    only", "targeted").
  - Each round inherited earlier sections as given.
  - B2's foundation came from DSM-001-A, whose derivations were never
    independently verified, and the design treated it as settled.
  - No step required a worked numerical example of the core decision rule, or a
    check that the eligible population was non-empty.
- **Process lesson (recorded, not adopted):** before any inference-level review,
  check foundations with:
  - one worked example per decision rule;
  - an algebraic non-emptiness check of the study population;
  - a status check on every inherited result.

## 5. Foundation-challenge questions for future research

These are questions only. They are not authorized and do not open a line.

1. For a discrete action menu under absolute or pinball loss, what is the correct
   sharp robustness radius (in total variation or another metric) for
   expected-loss optimality, and for realized-win probability? Does a
   clipped-mean criterion give a tractable robust certificate?
2. When pending information enters as a hard floor (y ≥ z + τ), is a
   retain/remove decision ever non-trivially uncertain? Or does the substantive
   question move to magnitude, not direction?
3. Can conformal certification that conditions on known censoring bounds
   (floor-aware intervals) be defined with the same day-level selective-risk
   test?
4. Do DSM-001-A's sharp-margin results hold for continuous actions only? DSM-001
   is closed STOP and its derivations are unverified.

## 6. Charter

**SL-CHARTER-90D Goal 2 remains unmet.**
- BRIDGE-001-B produced a completed negative design assessment, not a real-data
  study.
- Q-SEIS is **not** activated, and no other line is opened.
- Any change to Goal 2 requires a founder amendment.

## Command Center: archival instructions (founder action)

Archive, citing this closeout commit, in this order:

| Entry | Title (abridged) | Suggested decision note |
|---|---|---|
| `SL-D-95F0CA1B6689` | P1 · BRIDGE-001-B-C2-V two-stage verification | Completed: Codex HOLD (`2dd27d81`); superseded by C3/C3.1; BRIDGE-001-B closed STOP (`<this commit>`) |
| `SL-D-9F54A3EDF855` | P1 · BRIDGE-001-B-C2-V (superseded) | Superseded by SL-D-95F0CA1B6689; BRIDGE closed STOP |
| `SL-D-4DC7C9D47078` | BRIDGE-001-B-C1 design | Superseded; BRIDGE closed STOP |
| `SL-D-5DF85D846053` | DSM-001-A/C1 (still "In review") | Closed STOP (`6bff7173`); note: its unverified margin underlies the B2 defect |

- **Do not** create a new BRIDGE assignment.
- Remove BRIDGE-001-B from the Codex queue (CODEX-HANDOFF-001 item 1). Items 2–4
  keep their order.
- If the C3.1-V dispatch was posted on the board, archive it as "stood down;
  Stage 2 unopened".
