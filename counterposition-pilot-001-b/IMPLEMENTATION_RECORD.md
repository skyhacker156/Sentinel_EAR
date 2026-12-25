# MARKET-COUNTERPOSITION-PILOT-001-B | Implementation record

Sentinel Labs / Subutai · Claude · 25 December 2026. Basis: assessment `810790ee24bc64165eeba4763ce588ca1cee694d`, option 1. No market data
requested by Claude. **Not independently verified.**

## Founder ruling

ENG-001-A's December 2026 restriction is waived for SPY regular-session data on the ten dates only. The holdout from 2 January 2025 to 30
November 2026 stays sealed. The pilot consumes no E3 or E4 authority and may not change Version D.

## How the returns are concealed

- The event scan is the verified file, byte for byte. That file also measures returns, so its one return function is swapped for one that gives
  nothing while the scan runs. **The returns are not hidden. They do not exist.**
- The number of upward and downward breakouts is also left out.
- A test turns every price upside down and requires an identical report, so the report cannot reveal direction.
- Output is limited to named counts, sizes, times and hashes. Anything else stops the write.

## What is verified and what is new

| Part | Status |
|---|---|
| `verified/`: scan, page and timestamp checks, download function, constants | Byte-identical to `682bc4b17c46a7968530b82c29240b43174fe6ba` |
| `pilot.py`, `run_pilot.ps1`, `test_pilot.py` | New. Tested by the author only |

## Tests

| Check | Result |
|---|---|
| Synthetic tests, CPython 3.12.3 on Linux | 18 of 18 |
| Deliberate faults | 25 of 25 caught |
| Blocks 1 and 3 in PowerShell 7.4.6, fake data source | Correct, including both kinds of refused rerun. No key left behind |
| Block 2, and Windows PowerShell 5.1 itself | Untested |

## Limits

- The run folder is the lock. It stops mistakes, not deliberate deletion.
- The failure count is known before the entry price, so it is not an outcome. It is still real information about SPY on these dates.
- Later returns need a separate authorization and a small addition to this code.
