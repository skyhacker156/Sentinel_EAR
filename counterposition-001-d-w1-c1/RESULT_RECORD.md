# MARKET-COUNTERPOSITION-001-D-W1-C1 | Readiness record

Recorded by Claude, 25 December 2026, from the founder's pasted window text. **Verdict: PASS. The single W1-C1 attempt is spent.**

The report was rebuilt byte for byte in `W1_C1_READINESS_REPORT.txt`. Its SHA-256 equals the printed one:
`022a001650a006d19774f32d81236f22eb95eb3a9998444babb9307524d69f45`.

**Authorization.** The founder's W1 dispatch forbade a retry. W1 ended in HOLD from a defect in my script. I said a corrected attempt needed the founder's
go-ahead, and the founder then ran the supplied W1-C1 block. That is the authorization relied on. There was no separate written dispatch.

## Results

| Dispatch item | Result |
|---|---|
| 1. Machine | Windows 10.0.26300, PowerShell 5.1.26100.9818, Git 2.56.1, Python 3.12.10 64-bit, 374.6 GB free |
| 2. Exact commit | `63a0a1240b4ec30c6381a69ce169811dc346ab04` fetched and confirmed |
| 3. Hashes | Manifest, code identity and launcher match. 36 of 36 files match. Nothing unlisted |
| 4. Packages | `numpy` 2.2.6 and `tzdata` 2026.6 in the private environment, installed with the launcher's hash checks |
| 5. Offline tests | SelfTest passed: suites of 23, 11, 29 and 76. Full-size synthetic scenarios 7 of 7 |
| 6. Refusals | E3 and E4 refuse directly and through the launcher, before any key prompt. No lock, log, data or report was created |
| 7. Report | This record |

This closes the "Windows PowerShell 5.1 untested" limit for Setup, SelfTest and the refusals.

## Not shown by this run

- **The live acquisition path on Windows:** the two hidden key prompts, the requests and a long unattended run.
- **Access to 2016 to 2024 data,** and whether pages are full enough for 324 requests. If not, the result is A3, NO CONCLUSION.
- The readiness script was not independently verified. The code it tested was.

## State of the machine

`SentinelRuns\cp001_d` holds the verified Version D code. `SentinelRuns\MARKET_COUNTERPOSITION_001` holds only the package environment. Both should stay
as they are for E3. The four W1 tool and report folders should stay as evidence.

E3 and E4 remain unauthorized. HFX-001 STOP preserved. ENG-001-A holdout sealed. **Activation NONE.**
