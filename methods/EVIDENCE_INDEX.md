# Evidence index — SENTINEL-METHODS-001

Reconstructed from the repository record on 2026-12-19 by Claude (author; not independently checked).

## Appendix A1 — Evidence index: MINI-008 to MINI-011

Reconstructed from the repository record on 2026-12-19. Times are commit
timestamps (UTC−5, 15 Dec 2026). "Git identity" is the commit author field; it
records submission identity, not model authorship. Role is taken from the branch
prefix and commit text. **P** = prospective (fixed before the observations it
governs); **R** = retrospective (formed after results were seen).

| Time | Step | Role (branch) | Git identity | Commit | Outcome | P/R |
|---|---|---|---|---|---|---|
| 01:05 | MINI-008 pre-execution declaration (P1–P10) | implementer (claude/) | Claude | `d840e920186e4c1106fa311cdd2e21e105e9515c` | predictions frozen | P |
| 01:20 | MINI-008 results | implementer + executor (claude/) | Claude | `9d2a52114d83551e6bd7fb94e134843b7de5176a` | 2 SUPPORTED, 8 MIXED (P8 term opposite in sign) | — |
| 20:46 | MINI-009-P design, chosen after MINI-008 | designer (codex/) | Gosu_Thunder | `39aed15b6ee0ef9bed5e164e2e4c7eb9140bef07` | proposed | R (selection) / P (rules) |
| 20:50 | MINI-009-P design review | reviewer (claude/) | Claude | `06331a95cff69da7c8cff3192aaff403e1ae3be7` | HOLD (narrow): leak undetectable | — |
| 20:52 | MINI-009-P-C1 amendment | designer (codex/) | Gosu_Thunder | `51c8c48e1ad769687d00de15226289dd0782c463` | transforms frozen, controls added | P |
| 20:53 | MINI-009-P-C1 verification | reviewer (claude/) | Claude | `20e9ba1a378c46bcb09dec778d72de2104da2ca9` | PASS | — |
| 21:09 | MINI-009-I implementation | implementer (claude/) | Claude | `76a6bb902f7aa50de614a70aa69b94782e5eb2fc` | candidate, no execution | — |
| 21:12 | MINI-009-I verification | verifier (codex/) | Gosu_Thunder | `8277fb4813eafcbedfde68a4cdc0c4e4f2ff5453` | HOLD: B1–B3 | — |
| 21:22 | MINI-009-I-C1 correction | implementer (claude/) | Claude | `a36005b2851ee8e0b8f21f87fe3fdf3ca04c190b` | B1–B3 addressed | — |
| 21:24 | MINI-009-I-C1 verification | verifier (codex/) | Gosu_Thunder | `3c2c5224bd04d63735557085cfe738c0115d14c3` | B1–B3 closed | — |
| 21:36 | MINI-009-E execution | executor (codex/) | Gosu_Thunder | `28c73138f0c0b8d30e17a02c8a83d25e23132ad5` | 4/4 SUPPORTED; source CONFIRMED | — |
| 21:41 | MINI-009-R assessment | assessor, author (claude/) | Claude | `86180df30d5dfe8e4fffc5ef9d20f39a93861005` | documentary | R |
| 21:52 | MINI-010-P design | designer (claude/) | Claude | `ba38f677d975d28e090185463bdaa2727e3db912` | design only | R (selection) / P (rules) |
| 21:58 | MINI-010-P-C1 amendment | designer (claude/) | Claude | `194c17066cc6991d4f6f69a8fccfecdf4d0a5121` | controls, gates | P |
| 22:27 | MINI-010-I implementation | implementer (claude/) | Claude | `055125775a12d54629ad6dfe3593749382d3bc4f` | candidate | — |
| 22:30 | MINI-010-I verification | verifier (codex/) | Gosu_Thunder | `2c6d36dd80ec4e4139155d7f73b907b677a5de36` | HOLD: fixtures, report integrity | — |
| 22:42 | MINI-010-I-C1 correction | implementer (claude/) | Claude | `89f18985a8761cd9a53d8492b5317b1d257d19a0` | corrective candidate | — |
| 22:45 | MINI-010-I-C1 verification | verifier (codex/) | Gosu_Thunder | `a1b0bc72d4164ce2dc7f8fcea87e6805503ff43d` | B1, B2 closed | — |
| 22:46 | MINI-010-E attempt | executor (claude/) | Claude | `a8e5dbdb6244a35bf3facecb46b9b4d28c6bd8fb` | HOLD: pinned CPython unavailable; no seeds consumed | — |
| 22:54 | MINI-010-E execution | executor (codex/) | Gosu_Thunder | `70cf092eab2b3c3cd060c6f0b9862d10c4fb006f` | SOURCE-WEAK; no mechanism class | — |
| 23:01 | MINI-010-R assessment | assessor, author (claude/) | Claude | `33535168363a0f4f68441ff2d6bc2664f480d309` | SOURCE-WEAK stands | R |
| 23:05 | MINI-011-P final replication and terminal rule, chosen after MINI-010 | orchestrator (gpt/) | Gosu_Thunder | `250d9838561869f3cb022cf247c543d7a229a694` | one launch; series closes | R (selection) / P (rules) |
| 23:17 | MINI-011-I implementation | implementer (claude/) | Claude | `3f2cb4cd5ef7112a1b438bbe529f8e2ef92a2b26` | candidate | — |
| 23:20 | MINI-011-I verification | verifier (codex/) | Gosu_Thunder | `527c7d9afe2539805f495cd35b8880b006cbc4eb` | PASS | — |
| 23:28 | MINI-011-E execution | executor (codex/) | Gosu_Thunder | `45cb8f82449c4b17fb0ac99e790789fb10e7f39b` | SIGN-MISMATCH DOMINANT; 9/9 controls; sequence CLOSED | — |
| 23:53 | MINI-011-R final assessment (+ note review) | assessor, author (claude/) | Claude | `cc2ceeb3dbd8e5145161b75a7fdafcb8e2e6213b` | formally valid; known phenomenon | R |

### A.1 Observations from the reconstruction

1. **Every study after MINI-008 was chosen after seeing the one before it.** The
   rules inside each study were frozen first; the decision to run it was not.
2. **Each implementation passed through a verifier HOLD before execution**
   (MINI-009-I, MINI-010-I) or a design HOLD (MINI-009-P). Each HOLD was closed
   by a separate correction commit and a separate closure commit.
3. **Submission identity differs from recorded role.** Eleven of the 26 commits
   carry the founder's Git identity (`Gosu_Thunder`) while their branch prefixes
   assign them to the codex or gpt roles. The record establishes that the
   commits exist and when; it does not establish which model, if any, produced
   them.
4. **The assessor of MINI-010 and MINI-011 also implemented them.** Those
   assessments are author reviews and say so. The independent elements are the
   verifier's checks and the separately performed pinned executions; there is no
   second implementation and no third-party re-derivation.
5. **One run refused to start** because its pinned interpreter was unavailable,
   and one later preflight refused because four inherited inputs were missing
   (MINI-011-R §1). Neither consumed seeds; both are in the record.
6. **The elapsed time was about 23 hours.** This is reported as a fact of the
   record, not as evidence of speed: there is no comparison baseline.
7. **Grading.** The knowledge consolidation graded MINI-009 as E2 (systematic,
   limited; not independently reviewed) on branch `claude/sl-k-0002`
   (`955bacdf838a5184dd194e72d68c6b47721fb992`); that grade is itself an
   unreviewed draft.

### A.2 Not checked for this draft
- No rerun, re-hash of raw arrays or audit of any run host.
- Verifier and orchestrator branch contents were read only where cited above.
- The draft research note on MINI-008–011 reviewed in `cc2ceeb` was not re-read
  for this outline beyond its review file.


## Appendix A2 — BRIDGE-001-B review sequence (19 Dec 2026, UTC−5)

| Time | Step | Git identity | Commit |
|---|---|---|---|
| 18:21 | Scoping note | Claude | `98829cc981ab7b4c56b38d08132d464df724c5b1` |
| 18:34 | Literature review and design candidate | Claude | `de5b2ead71de1785a28f064fbee8084a519ccf7f` |
| 18:37 | Gemini REVISE, filed verbatim | Claude | `7d3b926d20cb829972d318818ce1a3e7983b9c09` |
| 18:40 | C1 corrections and field check | Claude | `2873d9a109bd66257b60a821f695959ea89a4174` |
| — | Gemini HOLD on C1 | — | **not in record** (placeholder `1f0b46f645938e25750dec03555fb4ce81abfeed3867bd7436b6692de421e087` in `f367c7b3`) |
| 20:02 | C2 correction | Claude | `f367c7b31c0105c09ef721ca9a32e323b2169f6b` |
| 20:05 | Gemini PASS on C2, filed verbatim | Claude | `eb1c935ab362c865187b3126b2c9dd84045d7d8b` |
| — | Codex design verification | — | pending (CODEX-HANDOFF-001, `95c547424bf1d1d66bcb54aa7511460594f74df3`) |

## Appendix A3 — Other records cited

| Record | Commit |
|---|---|
| Governance SL-KNOW-001-E | `f2b106545cf23a89a6960fa0c7c501f5baeeb5fb` |
| SL-KNOW-001-E-C1 (DSM closure; prior handoff) | `6bff71735330b31bbcad01717196be9161dd669e` |
| HFX-001 STOP (cited in) | `723bbf01468fbf622a3d5ed715c0b4902f9b8205` |
| CCR-002-A STOP | `6c8da5a0f55bfbed1fae46675d7b49c40d7fe0b8` |
| MARKET-012 INCONCLUSIVE | `3ce8d3c1593a0362383355b08311c4d76e4bcf23` |
| DSM-001-A-C1 STOP | `7c7f1ef5179f6aace6d55a2b8047959e19270ff3` |
| SL-K-0002 (MINI-009 graded E2) | `955bacdf838a5184dd194e72d68c6b47721fb992` |
| Campaign documents (Command Center assessment, Codex handoff) | `95c547424bf1d1d66bcb54aa7511460594f74df3` |

## Appendix A4 — Commit classification used for L27

Design/protocol (6): `d840e920`, `39aed15b`, `51c8c48e`, `ba38f677`, `194c1706`, `250d9838`.
Implementation/correction (5): `76a6bb90`, `a36005b2`, `05512577`, `89f18985`, `3f2cb4cd`.
Review/verification/assessment (10): `06331a95`, `20e9ba1a`, `8277fb48`, `3c2c5224`, `86180df3`, `2c6d36dd`, `a1b0bc72`, `33535168`, `527c7d9a`, `cc2ceeb3`.
Execution (5, one halted): `9d2a5211`, `28c73138`, `a8e5dbdb` (halted), `70cf092e`, `45cb8f82`.

## Appendix A5 — References added at R2

| Record | Commit |
|---|---|
| R1 manuscript (preserved) | `b192d696eaeecf4f3b5b3286161edb1791d36534`; freeze `9bb945a11f2321d56dfc4181bbf1fe84f8905a24` |
| P8 interpretation | `claude/mini-evidence-p8` @ `c85160a04bceb72d9a503fb926f775c8160b473c` |
| MINI-010-P-C1 (P8 and class definitions) | `194c17066cc6991d4f6f69a8fccfecdf4d0a5121` |
| Recovered Gemini C1 return | `db647ce12b790fefd90f7e126db0d397c8dd2f54` (SHA-256 `2b08b550…`) |
| Codex C2-V final (includes V11) | `2dd27d81fbe16aec418f56b01f52ac02e4752b25` |
| C3, C3.1 | `52b241a6c5c92e3fe03ab7cdff88b50b6e32bf4b`, `980125b23fbde1981bed3b10a6c9013bb60c343c` |
| Gemini C3 return (non-blinded) | `0c6c404dfd7dc3570f82257cc55ba9f5ecfc0372` |
| Codex C3.1-V Stage 1 (sealed) | `70d9df693196f27a5a9f15728762f3cc1e02d5e2` |
| Mathematical STOP assessment | `a5616a6214a9263978989682f3b2995442e8e341` |
| BRIDGE terminal closeout | `a469d7cb6cde7c880af3e620c40abec255bc81ff` |
| SL-GOV-FOUNDATION-001 | `87a0d74fdee4d35d3f2c94b93fd4ef3f388118f9` |
