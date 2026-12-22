# AR-MINI-002-I1-C4 — Publication evidence corrections (Claude)

- Base candidate `09b27a724d1c584dd732bc7528bc83829c9bd2fc`; independent HOLD `5212b2528861dbf77f5abaf039d306ae257ec249` (AR-MINI-002-I1-C3-V).
- **Protocol B-C2, adopted by the founder on 21 December 2026:** commit `4a659ab38162be42bb5ba45cb1b3a93f50605ff7`, SHA-256 `a0233d15105a8ea57ef91636dde4d9741f4955bdb5b3b268e982b6bc358315d3`. Not amended here.
- Synthetic AR2FIX fixtures and stubs only. No calibration, confirmation, experimental seeds or acquisition. Activation NONE.
- Status: author-tested; independent verification pending.

## Corrections
**1. Declared terminal publication.** The file that completes the stage is declared before its publication starts, and recorded as `declared_terminal`.

| Stage and outcome | Completing file |
|---|---|
| CAL | `AR2_CAL_SEAL.json` |
| E1, INVALID_PIPELINE | `AR2_CONFIRMATION.json` |
| E1, every other outcome | `AR2_H1_TRANSFER.json` (also written when H1 is skipped) |

If `confirm` fails, the outcome is unknown and nothing is declared.

**2. Digest ledger.** `Run` records each digest immediately before the final rename and marks it renamed when the rename returns.

**3. Four publication states**, in the record's `publication_status`:

| State | Condition |
|---|---|
| `PUBLISHED_RECHECKED` | Publication attempted; a reread matches the recorded digest and the sidecar |
| `PUBLISHED_RECHECK_UNAVAILABLE` | The rename returned, but the reread failed |
| `NOT_PUBLISHED` | Publication never reached the final rename, or the rename did not return and the file is certainly absent |
| `INDETERMINATE` | The rename did not return and could not be confirmed, or the file or sidecar is now missing or altered |

Only the first two count as published or complete a stage. INDETERMINATE completes nothing and is recorded as an execution failure.

**4. Absence must be proven.** A failed existence check used to count as "absent". `presence` now separates absent from unknown. Publication refuses unless both names are certainly free, and cleanup keeps the sidecar unless the result is certainly absent. This tightens the no-overwrite rule.

## Regression results
Python 3.13.18, NumPy 2.5.3, Linux: **77/77 pass**; 68 carried forward unmodified, 9 new (`C4Publication`).

| Case | C3 | C4 |
|---|---|---|
| Codex 1: interrupt just after a sealed invalidation | exit 3, execution failure | exit 0, complete |
| Codex 2: H1 fails, confirmation reread denied | "NOT PUBLISHED", digest lost | "STANDS AS SEALED - RECHECK UNAVAILABLE", digest kept |
| CAL seal published, then error, reread denied | exit 3 | exit 0, complete |
| H1 published, then error, reread denied | exit 3 | exit 0, complete |

**Boundaries,** for CAL, invalidation, H1 after CROSSOVER and H1 after INCONCLUSIVE:
- interrupt or I/O error just before the final rename: failure, `NOT_PUBLISHED`, no file left;
- just after it: complete, file intact;
- just after it with rereads denied: `INDETERMINATE`, file intact, no claim made.

An interrupt after a nonterminal confirmation is still a failure, with the confirmation standing.

**C3/C4 parity on AR2FIX** (small sizes; w = 3, 9, infinity): calibration weights and table, confirmation output outside the gate blocks and H1 output outside its gate block are identical; gate results agree. No scientific function changed. The real marker folder was not created.

Most other new assertions fail on C3 only because C3 lacks the new record fields. They are not counted as separate defects.

## Limits
- An INDETERMINATE calibration seal must not be used for E1: the record reports a failed CAL, and the marker stays consumed.
- `load_seal` checks the seal and its digest. It does not look for a terminal record beside the seal, so that rule is an operator control.
- Publication assumes no other process writes to the run directory.
- The §9 limits (power loss, forced termination and the rest) are unchanged.
- `run_ar2.ps1` and the fixtures have not been run on Windows.

## Use
Follow `AR-MINI-002-I1.md` from this branch at its PIN commit. Its branch name, protocol hash and test counts are historical. Seals from earlier candidates are refused. CAL and E1 each remain separately authorized.
