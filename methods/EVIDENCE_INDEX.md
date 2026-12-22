# Evidence index — SENTINEL-METHODS-001

Reconstructed from the repository record on 2026-12-19 by Claude (author).
Revised at R3 after the non-author review `bb126e92`, which matched all 26 A1
hashes and times but could not confirm the raw author names. Revised at R4 after
the publication review `4e70ccab`.

## Appendix A1 — Evidence index: 26 selected MINI-008 to MINI-011 commits

Reconstructed from the repository record on 2026-12-19. Times are commit
timestamps set by the committing client (UTC−5, 15 Dec 2026). "Git identity" is
the raw commit author name, read by the author with `git log --format=%an`. It
does not identify a model or a person. "Role" is the author's reading of the
branch prefix and commit text. Reachability from a branch does not show where a
commit was first made. The table is a selection, not a census; A4 lists known
exclusions. Outcome labels are sourced in A1-S. The P/R column is the
author's classification. **P** = prospective (fixed before the observations it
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
| 23:01 | MINI-010-R assessment | assessor, author (claude/) | Claude | `33535168363a0f4f68441ff2d6bc2664f480d309` (ratio correction; first filed at `a415a4a`) | SOURCE-WEAK stands | R |
| 23:05 | MINI-011-P final replication and terminal rule, chosen after MINI-010 | orchestrator (gpt/) | Gosu_Thunder | `250d9838561869f3cb022cf247c543d7a229a694` | one launch; series closes | R (selection) / P (rules) |
| 23:17 | MINI-011-I implementation | implementer (claude/) | Claude | `3f2cb4cd5ef7112a1b438bbe529f8e2ef92a2b26` | candidate | — |
| 23:20 | MINI-011-I verification | verifier (codex/) | Gosu_Thunder | `527c7d9afe2539805f495cd35b8880b006cbc4eb` | PASS | — |
| 23:28 | MINI-011-E execution | executor (codex/) | Gosu_Thunder | `45cb8f82449c4b17fb0ac99e790789fb10e7f39b` | SIGN-MISMATCH DOMINANT; 9/9 controls; sequence CLOSED | — |
| 23:53 | MINI-011-R note-review addendum; tree also holds the final assessment | assessor, author (claude/) | Claude | `cc2ceeb3dbd8e5145161b75a7fdafcb8e2e6213b` (assessment first filed 23:34 at `58a792c`) | formally valid; known phenomenon | R |

### A1-S · Direct sources for the outcome labels

Paths are relative to the commit in the same row. "Stated" means the label is in
the file. "Interpretation" means it is the author's summary.

| Commit | Label | Source file | Basis |
|---|---|---|---|
| `d840e920` | predictions frozen | `trx001_mini008/PLAN.md` | Stated |
| `9d2a5211` | 2 SUPPORTED, 8 MIXED; P8 term opposite | `trx001_mini008/TRX-001-MINI-008.md`, prediction scorecard | Stated; counts by the author, V3 passed |
| `39aed15b` | proposed | `trx001_mini009/PLAN.md` | Stated |
| `06331a95` | HOLD (narrow): leak undetectable | `trx001_mini009/REVIEW_TRX-001-MINI-009-P-R.md` | Stated |
| `51c8c48e` | transforms frozen, controls added | `trx001_mini009/PLAN.md` | Interpretation of the amendment |
| `20e9ba1a` | PASS | `trx001_mini009/REVIEW_TRX-001-MINI-009-P-C1-V.md` | Stated |
| `76a6bb90` | candidate, no execution | `trx001_mini009/IMPLEMENTATION.md` | Stated |
| `8277fb48` | HOLD: B1–B3 | `trx001_mini009/REVIEW_MINI009_I_V.md` | Stated |
| `a36005b2` | B1–B3 addressed | `trx001_mini009/IMPLEMENTATION.md` | Stated by the implementer |
| `3c2c5224` | B1–B3 closed | `trx001_mini009/REVIEW_MINI009_I_C1_V.md` | Stated |
| `28c73138` | 4/4 SUPPORTED; source CONFIRMED | `trx001_mini009_e/VERDICTS.md` | Stated; V4 passed on the four predictions |
| `86180df3` | documentary | `trx001_mini009_r/REVIEW_TRX-001-MINI-009-R.md` | Stated |
| `ba38f677` | design only | `trx001_mini010_p/PLAN.md` | Stated |
| `194c1706` | controls, gates | `trx001_mini010_p_c1/DELTA.md` | Interpretation of the amendment |
| `05512577` | candidate | `trx001_mini010/IMPLEMENTATION.md` | Stated |
| `2c6d36dd` | HOLD: fixtures, report integrity | `trx001_mini010/REVIEW_MINI010_I_V.md` | Stated |
| `89f18985` | corrective candidate | `trx001_mini010/IMPLEMENTATION_C1.md` | Stated |
| `a1b0bc72` | B1, B2 closed | `trx001_mini010/REVIEW_MINI010_I_C1_V.md` | Stated |
| `a8e5dbdb` | HOLD: pinned CPython unavailable; no seeds consumed | `trx001_mini010_e/HOLD_MINI010_E.md` | Stated by the executor |
| `70cf092e` | SOURCE-WEAK; no mechanism class | `trx001_mini010_e/run/aggregate.json` | Recorded output; V5 passed |
| `33535168` | SOURCE-WEAK stands | `trx001_mini010_r/REVIEW_TRX-001-MINI-010-R.md` §0 | Stated by the assessor |
| `250d9838` | one launch; series closes | `trx001_mini011/PLAN.md` | Stated |
| `3f2cb4cd` | candidate | `trx001_mini011/IMPLEMENTATION_DELTA.md` | Stated |
| `527c7d9a` | PASS | `trx001_mini011/REVIEW_MINI011_I_V.md` | Stated |
| `45cb8f82` | SIGN-MISMATCH DOMINANT; 9/9 controls; CLOSED | `trx001_mini011_e/run/terminal.json`, `README.md` | Recorded output; V5 passed |
| `cc2ceeb3` | formally valid; known phenomenon | `trx001_mini011_r/REVIEW_TRX-001-MINI-011-R.md` §0 | Author's assessment, not a checked fact |

### A.1 Observations from the reconstruction

1. **Every study after MINI-008 was chosen after seeing the one before it.** The
   rules inside each study were frozen first; the decision to run it was not.
2. **Two implementations drew a verifier HOLD before execution** (MINI-009-I,
   MINI-010-I), and one design did (MINI-009-P). Each of these was closed by a
   separate correction commit and a separate closure commit. MINI-011-I passed at
   its first verification.
3. **Submission identity differs from recorded role.** Eleven of the 26 indexed commits
   carry the founder's Git author name (`Gosu_Thunder`) while their branch
   prefixes assign them to the codex or gpt roles. The record establishes that
   the commits exist, with client-supplied names and times. It does not establish
   which model, if any, produced them.
4. **The assessor of MINI-010 and MINI-011 also implemented them.** Those
   assessments are author reviews and say so. The non-author elements are the
   verifier-role checks and the separately performed pinned executions; there is
   no second implementation and no non-author re-derivation.
5. **Two starts did not proceed.** The executor's record says one run was not
   started because its pinned interpreter was unavailable (`a8e5dbdb`). A later
   preflight log names four inputs that differed from their pinned digests
   (`45cb8f82`). Their omission, the timing before launch and the absence of seed
   use are participant testimony (`a8e5dbdb`, the `45cb8f82` README, MINI-011-R
   §1).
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

Times and names are those supplied by the committing client. "Filing" separates
first filings from checksums, later additions and snapshots.

| Time | Step | Git identity | Commit | Filing |
|---|---|---|---|---|
| 18:21 | Scoping note | Claude | `98829cc981ab7b4c56b38d08132d464df724c5b1` | first filing |
| 18:34 | Literature review and design. Contains z = max(0, ℓ_T − s) and the DSM-001-A margin; no z > 0 rule, no median-cell statement | Claude | `de5b2ead71de1785a28f064fbee8084a519ccf7f` | first filing |
| 18:37 | Gemini REVISE on the original design, filed verbatim | Claude | `7d3b926d20cb829972d318818ce1a3e7983b9c09` | filing of a relayed return |
| 18:38 | C1 corrections (C1-1 to C1-7) | Claude | `6f18667113f39e0863d59de9f9c26a42a1aeef13` | first filing |
| 18:40 | Field check added to the C1 record | Claude | `2873d9a109bd66257b60a821f695959ea89a4174` | later addition; C1 snapshot |
| 20:02 | C2 correction | Claude | `f367c7b31c0105c09ef721ca9a32e323b2169f6b` | first filing |
| 20:05 | Gemini PASS on C2, filed verbatim | Claude | `eb1c935ab362c865187b3126b2c9dd84045d7d8b` | filing of a relayed return |
| 20:38 | Gemini HOLD on C1, recovered and filed verbatim. At the R1 freeze only a placeholder existed (`1f0b46f6…`, in `f367c7b3`) | Claude | `db647ce12b790fefd90f7e126db0d397c8dd2f54` | late filing |
| 22:01 | Codex-role verification of C2, Stage 1 sealed | Gosu_Thunder | `5fdfb7b9d97b475798e392b30bf2aa4d80e9b445` | seal |
| 22:03 | Codex-role verification of C2, final report | Gosu_Thunder | `e286660fc35f29aaefad7273defb1b75d8b1e5f0` | first filing |
| 22:03 | Checksum for that report | Gosu_Thunder | `2dd27d81fbe16aec418f56b01f52ac02e4752b25` | checksum; snapshot cited in the note |
| 22:09 | C3. Adds z > 0 (C3-1) and the median-cell statement (C3-3) | Claude | `52b241a6c5c92e3fe03ab7cdff88b50b6e32bf4b` | first filing |
| 22:13 | Gemini REVISE on C3, filed verbatim; non-blinded | Claude | `0c6c404dfd7dc3570f82257cc55ba9f5ecfc0372` | filing of a relayed return |
| 22:17 | C3.1 amendment | Claude | `1d680894ccdfdeb2f9697126fb44d630c5c0df26` | first filing |
| 22:17 | C3.1 consolidated specification and review packets | Claude | `980125b23fbde1981bed3b10a6c9013bb60c343c` | candidate snapshot |
| 22:19 | Codex-role verification of C3.1, Stage 1 report. Q1: bound and slack undefined, conditional example. Q5: counterexample | Gosu_Thunder | `a2c08cd6566cc798056e3e6046a5aad327ec4028` | first filing |
| 22:20 | Checksum sealing that report | Gosu_Thunder | `70d9df693196f27a5a9f15728762f3cc1e02d5e2` | checksum; snapshot cited in the note |
| 22:24 | Author mathematical assessment. §4 adopts the simple clock differences | Claude | `a5616a6214a9263978989682f3b2995442e8e341` | first filing |
| 22:26 | Terminal closeout; STOP | Claude | `a469d7cb6cde7c880af3e620c40abec255bc81ff` | first filing |

The closeout `a469d7cb` §4 calls C3.1 Stage 1 the "fifth" review round and lists
contributing causes. No counting rule is documented. The reviews listed above cover
the original design, C1, C2 (twice), C3 and C3.1. That account is author
interpretation, preserved as filed.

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
| Campaign documents. `COMMAND-CENTER-002-A_ASSESSMENT.md` §3: author's board observation. `CLAUDE-CAMPAIGN-001_RECONCILIATION.md`: records acceptance of the earlier refusal. `CODEX-HANDOFF-001.md`: does not mention a refusal | `95c547424bf1d1d66bcb54aa7511460594f74df3` |

## Appendix A4 — Commit classification used for L27

Design/protocol (6): `d840e920`, `39aed15b`, `51c8c48e`, `ba38f677`, `194c1706`, `250d9838`.
Implementation/correction (5): `76a6bb90`, `a36005b2`, `05512577`, `89f18985`, `3f2cb4cd`.
Review/verification/assessment (10): `06331a95`, `20e9ba1a`, `8277fb48`, `3c2c5224`, `86180df3`, `2c6d36dd`, `a1b0bc72`, `33535168`, `527c7d9a`, `cc2ceeb3`.
Execution (5, one halted): `9d2a5211`, `28c73138`, `a8e5dbdb` (halted), `70cf092e`, `45cb8f82`.

**Scope.** These are the 26 indexed commits only. A non-author classification
filed before the author's packet was opened (`0e061816`) agrees on all 26. That
reviewer had seen this table in earlier work.

**Known exclusions.** Six further commits touched the same study paths on 15
December (UTC−5):

| Commit | Files changed |
|---|---|
| `38e7df0f75ccd140e29b7314dbd2a593c9b29899` | MINI-010 plan and fixture parameters |
| `3ee6d04342951578940ac9484902b24400685331` | MINI-010 fixture addendum |
| `ca9cd0592a4655aefe63d3aff265c3d64dffe858` | MINI-010 code, tests and fixture parameters |
| `9d63a4f557c82bcb412734210090b1a21900a5bf` | MINI-010 fixture-attempt ledger |
| `a415a4adf765b4df1171e3fbe4a484640136e2e2` | MINI-010-R, first filing |
| `58a792cff88893a6b5e8b4347f6530ec643dca90` | MINI-011-R, first filing |

At least 32 commits are therefore evidenced. That the total is exactly 32 is the
author's count by path and date, not an exhaustive one. Including the six would
need a new classification.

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

## Appendix A6 — References added at R3

| Record | Commit |
|---|---|
| R2 manuscript (preserved) | `dfb41d738aafde823e54aef6597f53e99c391ec0` |
| R2 freeze | `dc5a212ffebeeb84223b444a99b9c8baa4960db1` |
| Non-author review of R2 (REVISE); report at `476af325b7a85921bd6210949d8353349d79c87a` | `bb126e92ae66ac30bee058b5ffaa52379a13bafa` |
| MINI-010-R, first filing | `a415a4adf765b4df1171e3fbe4a484640136e2e2` |
| MINI-011-R, first filing | `58a792cff88893a6b5e8b4347f6530ec643dca90` |

## Appendix A7 — References added at R4

| Record | Commit | Kind of evidence |
|---|---|---|
| R3 manuscript (preserved) | `77390f5a14a6a446115a293b2c458968a55000d9` | filed record |
| R3 freeze | `0a8dae9dbd8a36141465c577815df1010d4b1930` | filed record |
| R3 delta verification, PASS | `9fa6772f0b5249ad008fccecbbdc885990e32fba` | non-author check |
| Publication review PUB-V-C1; report at `bb3c6a025d685ca3ae1985f3c804f3519eee67b3` | `4e70ccab4eb53baf8a7ebcde74c478dc5bff3a41` | non-author check |
| Its Stage 1 classification (V2); sealed at `1c5def56da1152eda722a136f7b78857d7a7e67d` | `0e0618163400f30757f3a07edfc1926aaf2d82ad` | non-author check, prior exposure |
| Author evidence packet for the publication review | `8e7930628854a6128c2ab97bfaf41ae17ea5f420` | author report |
| Record of two declined dispatches | `249ef2e73349ceb7e11ec414464d2ab68f3b8d1b` | participant testimony (author) |
