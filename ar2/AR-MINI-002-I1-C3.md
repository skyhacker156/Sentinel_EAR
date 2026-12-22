# AR-MINI-002-I1-C3 — Terminal failure preservation (Claude)

- Founder ruling: AMEND FIRST.
- Base candidate `60ad33565993b6cf0507a943779810c7ce8e1bfe`; author assessment `a51cce1b11a0ceb4b40581522ba0fbe7a5facb68`.
- Amended protocol AR-MINI-002-B-C2: commit `4a659ab38162be42bb5ba45cb1b3a93f50605ff7`, SHA-256 `a0233d15105a8ea57ef91636dde4d9741f4955bdb5b3b268e982b6bc358315d3`. §§1–8 are byte-identical to B-C1; §9 is new.
- Synthetic AR2FIX fixtures and stubs only. No calibration, confirmation, experimental seeds or acquisition. Activation NONE.
- Status: author-tested. Neither C2 nor C3 has a published independent verification.

## Requirement map
| # | Requirement | Implementation |
|---|---|---|
| 1 | CAL terminal record | `run_reserved` wraps everything after marker reservation; `fail_terminal` writes `AR2_TERMINAL_ERROR.json` and its sidecar |
| 2 | E1 records, including post-N1 and H1 | Same wrapper. Phases: `reserve_marker`, `create_output`, `confirmation`, `confirmation_seal`, `h1_transfer`, `h1_seal` |
| 3 | Sealed confirmation preserved | Never rewritten; the record lists its hash and "STANDS AS SEALED". `publish` refuses to replace any result |
| 4 | Markers kept, no retries | No path deletes a marker. Marker names stay bound to the B-C1 hash, so the new protocol hash opens no new run |
| 5 | Failure is not a scientific result | Separate `EXECUTION_FAILURE` record type, `scientific_result: null`, no decision field, exit code 3 |
| 6 | Limits documented | Protocol §9 and below |
| 7 | Fault-injection fixtures | Class `C3Terminal`, 17 tests, each passing when run alone |

## Behaviour to verify
- **Result files:** content and sidecar are written in full first, and the result's final name appears last. A failed write leaves no result that looks complete.
- **Record location:** output directory, then beside the marker, then printed with its digest.
- **N1-30:** an ordinary error stays INVALID_PIPELINE, as in C2. Ctrl-C there is an execution failure.
- **Completion:** an error after a stage's last result is published, such as a lost console, is not a failure.
- **Exit codes:** 0 completed (including INVALID_PIPELINE), 2 refused, 3 execution failure. The launcher already passes the code through.
- An error before the marker exists consumes nothing and leaves no record.

## Results
- **C3:** 68/68 pass (Python 3.13.18, NumPy 2.5.3, Linux); 51 carried forward unmodified, 17 new.
- **Direct comparison:** the same injected faults on C2 gave a traceback and no record; on C3 they give exit 3 and a checksummed record, with the sealed confirmation still present.
- **C2/C3 parity on AR2FIX** (small sizes; w = 3, 9, ∞): calibration weights and table, confirmation output outside the gate blocks and H1 output outside its gate block are identical; gate results agree.
- **Existing functions changed:** `cmd_cal`, `cmd_e1`, `reserve` and `write_json` only. No scientific function changed.
- The real marker folder was not created.

One fixture isolates one fault. To run one:
`python -I test_ar2.py C3Terminal.test_h1_failures_preserve_sealed_confirmation`

## Limits
- **No record is guaranteed** after power loss, an OS crash, forced termination or an interpreter crash. The same applies if all storage and the console fail together, on a second interrupt while the record is being written, or in the instant between creating the marker and entering protected execution.
- A marker with neither a complete result nor a record counts as an execution failure of unknown cause, and still may not be rerun.
- Files are flushed to disk, but directory entries are not. Power loss could therefore lose a recent file, including the marker; the founder's no-rerun commitment then governs.
- Partial scientific values from a failed step are deliberately not recorded.
- `run_ar2.ps1` and the fixtures were not run on Windows. The launcher runs the fixtures before any marker is reserved, so a failure there refuses safely.

## Use
Adopt the amended protocol by its SHA-256. After independent verification, follow `AR-MINI-002-I1.md` from this branch at its PIN commit. Its branch name, protocol hash and test counts are historical. CAL and E1 each remain separately authorized.
