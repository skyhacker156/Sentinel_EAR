# MARKET-014-A — Alpaca historical SIP feasibility preflight (Claude candidate)

Sentinel Labs / Subutai / MARKET-014-A · 18 December 2026. **Preparation only; execution needs separate founder authorization.**

- MARKET-013-A STOP is accepted within tested scope.
- No outcome analysis, returns or prices. No IEX fallback. No paid subscription, account changes, order endpoints or execution.
- HFX-001 economic STOP preserved. Activation NONE.

## What the probe does (fixed, predetermined)
- **Feed:** `feed=sip` only. The code refuses any other feed, endpoint or query parameter, and any host other than `data.alpaca.markets`. It sends GET requests only.
- **Symbols and session:** SPY and QQQ, on 2026-12-15 (Tuesday, a regular session). This avoids the exposed 17 December IEX date.
- **Bars:** 1-minute bars from 14:30Z to 21:00Z (the full regular session), `adjustment=raw`, `limit=500`. The low limit forces pagination; at most 4 pages.
- **Quotes:** 17:00:00Z to 17:01:00Z (one midday minute), `limit=10000`, at most 40 pages.
- **Rate:** 0.4 s between requests, well under the Basic plan's 200 requests/min. Worst case is 44 requests.

## What it verifies (verdicts in `SANITIZED_SUMMARY.json`)
| Check | PASS condition |
|---|---|
| ENTITLEMENT_BARS / _QUOTES | Every page returns HTTP 200. A 403 is recorded with Alpaca's message, for example "subscription does not permit querying recent SIP data". |
| FEED_IDENTITY_SIP | Each symbol has quotes from ≥ 3 distinct exchange codes and not only `V` (IEX). Tapes are recorded; expected B for SPY and C for QQQ. |
| PAGINATION | Bars span ≥ 2 pages and finish within the page cap. |
| TIMESTAMP_INTEGRITY | Bars are strictly increasing, minute-aligned and free of duplicates; quotes are non-decreasing. All fall inside the requested interval. Nanosecond RFC-3339 timestamps are parsed in UTC only. |
| COVERAGE_BARS | At least 380 of the 390 regular-session minutes per symbol. |
| QUOTES_COMPLETE_WITHIN_CAP | The quote minute completes within 40 pages. |
| Burden (recorded) | Requests, bytes, elapsed time, and a naive per-session extrapolation of quote bytes and requests (midday only, so an underestimate). |

**What is saved and shared**
- **Sanitized output:** statuses, counts, exchange codes, tapes, timestamp flags, bytes, page SHA-256s and rate-limit headers.
- **Excluded:** no o/h/l/c, vwap, bid/ask prices or sizes, and no returns. Raw pages stay in `raw\`, founder-local, never committed.
- **Credentials:** typed into `Read-Host -AsSecureString`, held only in the process environment and cleared in `finally`. They are never printed or written.

## Offline verification (Claude)
- Synthetic tests: 9/9 pass on Python 3.13 (`market014/test_probe.py`).
- They cover the happy path, IEX-only codes failing identity, a 403 entitlement failure, page-cap truncation, refusal of a non-SIP feed, a foreign parameter or an order endpoint, nanosecond and non-UTC timestamps, missing credentials, single-use output, and the absence of price values in the summary.
- **Not tested:** live API and Windows PowerShell 5.1. Neither has been run.

## Founder-local instructions (run only after authorizing MARKET-014-A execution)
In a normal (non-admin) Windows PowerShell 5.1 window:
```powershell
cd $env:USERPROFILE\SentinelRuns
git clone --branch claude/market-014-a --single-branch https://github.com/skyhacker156/Sentinel_EAR.git market014_src
cd market014_src\market014
Get-FileHash -Algorithm SHA256 probe.py, test_probe.py, run_market014.ps1 | Format-Table Hash, Path
# Compare against SHA256SUMS.txt. The launcher also refuses on mismatch.
powershell -ExecutionPolicy Bypass -File .\run_market014.ps1
```
1. The launcher verifies checksums, requires Python 3.10 or later, and runs the offline tests.
2. It then prompts for the key ID and secret (paper-account data keys work; input is hidden).
3. It probes once, into a new folder `SentinelRuns\MARKET014A_<UTC stamp>`.
4. **Share back only** `SANITIZED_SUMMARY.json` and `SANITIZED_SUMMARY.sha256`, uploaded or pasted. Never share `raw\`.

## Interpretation rules (fixed now)
- **All verdicts PASS:** historical SIP bars and quotes are usable on the current entitlement. The burden figures size any later acquisition proposal. This does **not** authorize acquisition.
- **Any 403:** entitlement is not available as described. STOP; no paid subscription and no IEX substitution.
- **FEED_IDENTITY_SIP FAIL** with 200 statuses: the feed is not consolidated. STOP.
- **No rerun on a disappointing result.** A rerun is allowed only for a network or transport failure with no 200 page received, and it must be recorded.

## Files (branch `claude/market-014-a`)
`market014/probe.py`, `market014/test_probe.py`, `market014/run_market014.ps1`, `market014/SHA256SUMS.txt`, `market014/.gitattributes` (bytes preserved), and this document with its `.sha256`.
