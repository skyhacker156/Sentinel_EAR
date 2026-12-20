# Claims ledger — SENTINEL-METHODS-001 (R2, rows L1–L37)

Each substantive assertion in `METHODS_NOTE.md` maps to one row.

**Revision R1 rule.** No row has been checked by a third party. Rows whose
support depends on an open item in `VERIFICATION_REQUIREMENTS.md` carry
**pending V#** in their status. "Demonstrated" therefore means "shown by the
author's reading of the record", never "independently confirmed".

**Status values:**
- **Demonstrated:** shown by the repository record.
- **Demonstrated (author report):** rests on an author's assessment, not
  re-checked.
- **Not established:** the record cannot show it.
- **Unverified:** a positive claim with no supporting comparative evidence.
- **Not checked:** not examined for this note.
- **Not claimed:** explicitly disclaimed.

Short SHAs resolve in `EVIDENCE_INDEX.md`. Author: Claude; this ledger is itself
an author review.

| Row | Statement | Status | Evidence / what would be needed | Cited in |
|---|---|---|---|---|
| L1 | Predictions and verdict rules were committed before the executions they govern | Demonstrated; pending V1 | Commit order, e.g. `d840e920` → `9d2a5211`; each MINI-009–011 design precedes its execution | §3.1, §10.2 |
| L2 | Verifier holds were closed by separate corrections before execution | Demonstrated; pending V1 | MINI-009-I `8277fb48` → `a36005b2` → `3c2c5224`; MINI-010-I `2c6d36dd` → `89f18985` → `a1b0bc72` | §4.1, §10.2 |
| L3 | A weak result was kept weak and not pooled or replaced | Demonstrated; pending V5 | MINI-010-E `70cf092e` SOURCE-WEAK; cited unchanged in MINI-011-P `250d9838` and the MINI-011 terminal record | §5, §6.1, §10.2 |
| L4 | A run that could not meet its pins did not run | Demonstrated; pending V1 | `a8e5dbdb` (no seeds consumed) | §5, §10.2 |
| L5 | A terminal rule closed the sequence as declared | Demonstrated; pending V5 | `250d9838` → `45cb8f82` | §5, §10.2 |
| L6 | An overstated statistical claim (C1) was withdrawn (C2) after a review finding | **Demonstrated, narrow** (R2): recovered review `db647ce1`; quarantine lifted by non-author assessment (Codex `2dd27d81`, V11) with qualifications: at best asymptotic; no exclusive causation, measured effect or design readiness | `2873d9a1` → `db647ce1` → `f367c7b3` | §6.3, §7.3, §10.2 |
| L7 | Every MINI-010/011 verdict can be re-derived from published aggregates | Demonstrated (author report); pending V5 | MINI-010-R `33535168`, MINI-011-R `cc2ceeb3`; no third-party re-derivation | §3.1, §7.1 |
| L8 | Roles were performed by the models the branches name | Not established | 11 of 26 MINI commits carry the founder's Git identity; would need platform attestation or separately keyed signatures | §1.3, §7.2, §11 |
| L9 | Reviewers were statistically or institutionally independent | Not established | One account, founder relay, overlapping model training; would need outside reviewers | §1.3, §11 |
| L10 | The arrangement is more reliable than conventional practice | Unverified | Would need a controlled comparison on matched questions | §1.3, §11 |
| L11 | The arrangement accelerates research | Unverified | ~23 h elapsed has no baseline; would need matched timing including verification | §1.3, §11 |
| L12 | The worked example's finding generalises | Not claimed | One generator, fold and seed set; would need external replication and real data | §1.3, §10.1, §11 |
| L13 | Nothing was discarded outside Git | Not establishable | The record shows what was kept, not what was never committed | §6.4 |
| L14 | A preflight refused on missing inputs before any seed was consumed | Demonstrated (author report); pending V8 | MINI-011-R §1; MINI-011-E README | §5, §10.2 |
| L15 | The assessor of MINI-010/011 also implemented them | Demonstrated | Branch authorship; MINI-011-R §1 item 3 | §4.3, §11 |
| L16 | Error correlation between participating models is unknown | Demonstrated as unknown | No measurement exists | §8.2, §11 |
| L17 | Gemini's returns enter Git only via another participant's commits | Demonstrated | `7d3b926d`, `eb1c935a` authored "Claude" | §7.2, §11 |
| L18 | Board contributor labels are self-selected | Demonstrated (observed application behaviour) | SL-KNOW-001-E; COMMAND-CENTER-002-A §3 (`95c54742`) | §7.2, §11 |
| L19 | The BRIDGE C1 HOLD return was missing from the record at the R1 freeze | **Historical** (R2): recovered and filed verbatim at `db647ce1`; narrow quarantine cleared (V11). Provenance rests on the Git filing and the founder's upload attestation | placeholder `1f0b46f6…`; `db647ce1`; Codex `2dd27d81` | §6.3, §7.3, §8.4 |
| L20 | A participant declined a self-verification dispatch, and the founder accepted | Demonstrated, partly outside Git | Refusal and acceptance in conversation; handoff in CODEX-HANDOFF-001 (`95c54742`) | §7.3, §8.4 |
| L21 | Verification effort rose with consequence | Demonstrated as pattern; not a written rule | §4.1 table; no governing document prescribes it | §4.1 |
| L22 | MINI-008 reported mixed and contrary outcomes beside its headline | Demonstrated; pending V3 | `9d2a5211` prediction scorecard | §6.1 |
| L23 | Termination was rule-bound only from MINI-011-P; the forward source gate is thin | Demonstrated (gate frequency is author estimate); pending V6 | `250d9838` after `33535168`; MINI-011-R §1 limit 2 | §5 |
| L24 | The scientific result is a known phenomenon (concept shift) in one synthetic generator; split between response and drift unidentified (L35) | Demonstrated (author assessment); pending V5 | MINI-011-R `cc2ceeb3` §0 | §1.2, §10.1, §11 |
| L25 | Each study after MINI-008 was selected after seeing the previous result | Demonstrated; pending V1 | MINI-009-P cites MINI-008; MINI-010-P follows MINI-009-R; MINI-011-P states selection after MINI-010-R | §1.4, §11 |
| L26 | Git/board precedence was adopted as a correction after status drift | Demonstrated | SL-KNOW-001-E `f2b10654` | §2 |
| L27 | MINI commits: 6 design, 5 implementation, 10 review/verification/assessment, 5 execution (1 halted) | Demonstrated (classification by this author); pending V2 | `EVIDENCE_INDEX.md` table A; classification not independently checked | §4.3, §11 |
| L28 | Pins, budgets, cutoffs and evidence gates were code-enforced from MINI-009-I-C1 onward | **Unchecked**: asserted in commit text, code not read; pending V7 | `a36005b2` commit text and downstream records; code not re-read for this note | §5, §8.3 |
| L29 | Checksums have been re-verified for most files | Not established; pending V9 | Re-hashing reported only in MINI-010-R, MINI-011-R and the Gemini C2 byte comparison | §7.2 |
| L30 | Founder coordination is a throughput bottleneck and an unmonitored relay point | Demonstrated as structure; impact unmeasured | §2 arrangement; no relay-error audit exists | §8.2, §11 |
| L31 | Branch protection prevents cross-prefix pushes | Not checked | Would need repository administrator view | §8.3 |
| L32 | The cited other lines ended STOP or INCONCLUSIVE; "most" is uncompiled | **Unchecked** portfolio characterization: cited verdicts pending V13; no tally | HFX-001 STOP (`723bbf01` cites it), CCR-002-A STOP `6c8da5a0`, MARKET-012 INCONCLUSIVE `3ce8d3c1`, DSM-001 STOP `7c7f1ef5`; full portfolio tally not done | §9, §11 |

| L33 | SIGN-MISMATCH DOMINANT is the protocol's operational class (P1, P2, P3, P4a, P5 SUPPORTED, no other class), obtained once on a second attempt; it is not a causal attribution | Demonstrated (author reading; pending V5) | MINI-010-P-C1 `194c1706` §7; `45cb8f82` terminal.json; MINI-011-R §4; `c85160a0` | §1.2, §10.1, Appendix B |
| L34 | Transfer harm replicated across nine fresh seeds (MINI-009–011, descriptive, not pooled); the mechanism class did not replicate | Demonstrated (pending V4, V5) | `28c73138`, `70cf092e`, `45cb8f82` | §1.2, §10.1 |
| L35 | Measured recovery cannot be apportioned between learned response and baseline drift: P8 failed in all MINI-011 seeds (Rem 0.04–0.06 vs baseline shift 0.23–0.27; differences −0.17 to −0.21 with intervals below −0.10) | Demonstrated (author reading of terminal.json; pending V17) | `45cb8f82`; `c85160a0`; MINI-010-R `33535168` §4 | §1.2, §10.1, §11 |
| L36 | BRIDGE-001-B ended in a design STOP: B2 certification claim false (counterexample); eligible population empty as defined | Demonstrated (independent counterexample, Codex Stage 1 `70d9df69`; author derivation `a5616a62`; pending V18) | `70d9df69`, `a5616a62`, `a469d7cb` | §1.2, §6.3, §10.2 |
| L37 | The fatal BRIDGE defects were present from the first design and detected only at the fifth review round | Demonstrated (author reconstruction of the record; pending V18) | `de5b2ead` → `70d9df69`; closeout `a469d7cb` §4 | §6.3, §8.4, §11 |

**Disclaimed positive claims:**
- L10 (reliability) and L11 (acceleration) remain **Unverified**.
- No novelty claim is made (§1.3).
