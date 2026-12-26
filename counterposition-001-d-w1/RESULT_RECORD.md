# MARKET-COUNTERPOSITION-001-D-W1 | Result record

Recorded by Claude, 25 December 2026, from the founder's pasted window text. **Disposition: HOLD at check 1. The attempt is spent.**

The pasted text was rebuilt byte for byte in `W1_READINESS_REPORT.txt`. Its SHA-256 equals the printed one:
`ec65be73582f092f7596be20ad7072d3dca34d59121f074908c3c34b29945d64`.

## What happened

- **Failed check:** Python 3.12, 64-bit.
- **Cause: a defect in my script, not evidence that Python 3.12 is missing.** The script passed `"-3.12"` in quotes. The Windows `py` launcher looks for a
  dash as the first character, so it did not see a version request and started the default Python 3.14, which rejected the option.
- **Evidence:** the error came from Python 3.14 itself; `parseCommandLine` in CPython's `PC/launcher2.c` (3.13 branch) has no case for a quoted option; and
  PILOT-001-B ran Python 3.12 on this machine earlier the same day with the unquoted form.
- **Why rehearsal missed it:** the Linux stand-in for `py` cannot see quotes. That was a gap in my testing.
- **The Version D launcher is not affected.** It calls `py -3.12` unquoted.

## State of the machine

It stopped before fetching Version D, so no Version D copy, package environment, lock or study folder was created. It left `SentinelRuns\w1_tool` and
`SentinelRuns\W1_READINESS`, which should stay as evidence.

| Finding | Status |
|---|---|
| Windows 10.0.26300, PowerShell 5.1.26100.9818, Git 2.56.1 | Confirmed |
| Python 3.12 | Not settled by this run |
| Everything from step 2 on | Not reached |

Correction: `counterposition-001-d-w1-c1/`. It needs the founder's authorization, because the W1 dispatch forbids a retry. Activation NONE.
