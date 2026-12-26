# MARKET-COUNTERPOSITION-001-D-E3 | Acquisition record

Recorded by Claude, 25 December 2026, from the founder's pasted window text. **INTEGRITY PASS. The single acquisition attempt is spent.**
No price, return or event has been seen by Claude or reported.

## Digests of record

| Object | SHA-256 |
|---|---|
| `INTEGRITY_SUMMARY.json` | `fd85164d3009c5e4fdb98d5b0f42aa866f7f3f0ee151ce4b61accbaccb7ac80c` |
| `REQUEST_LOG.jsonl`, founder-local | `8358248458fd5adb2e2adf313cda54111fd735c7ae27dfa0aaf31606c3fd802e` |
| List of the 217 raw pages, founder-local | `48ffaa680e4ba85c1fe3b483a7a8c44092abc379f531a7299b410d366648ab48` |
| `E3_AUTHORIZATION.txt` | `1a87a750ee24ee2511c22c50e5c1e827f818d4667aa64074319228add96593fc` |
| `E3_EVIDENCE.txt` | `d3d0511b2f784f44df11cbe311d3711bc5e5f3968343e31e2ae65330ad058821` |

This commit is the independent record of those digests, outside the run folder. The summary, its digest file and the evidence text in `evidence/` were
rebuilt from the pasted text. Each matches its printed hash exactly. The log and raw pages stay on the founder's machine.

## Result

| Item | Value |
|---|---|
| Started | 2026-12-26T02:30:47Z, once |
| Ended | COMPLETE. Exit label INTEGRITY PASS. Checks I1 to I7 all PASS |
| Requests | **217 of 324.** All pages valid. No retry |
| Bars | 1,774,445: 875,866 in required sessions, 888,489 outside regular hours, 10,090 on other dates |
| Required sessions | 2,246 of 2,246 have data |
| Missing regular minutes | 74 of 875,940, by subtraction |

- **Usable-session test.** A session is unusable only with 8 or more missing minutes, or with none of the last five. So 74 missing minutes can spoil at most
  14 sessions. The limit is 44. The coverage part of rule B1 should therefore pass. The evaluator decides it.
- Bars outside regular hours and on other dates are expected, and the frozen rules discard them.
- `REFUSED` lines during the offline tests are normal output of the probe's own tests.

## Status

- E3 is spent. There is no second acquisition. **E4 is locked:** no E4 record, lock or report exists.
- If E4 is authorized, its record must carry `INTEGRITY_SHA256=fd85164d3009c5e4fdb98d5b0f42aa866f7f3f0ee151ce4b61accbaccb7ac80c`.
- ENG-001-A holdout sealed. HFX-001 STOP and all other STOPs preserved. No trading. **E3 activation has ended. Activation NONE.**
