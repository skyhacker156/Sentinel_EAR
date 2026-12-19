# MARKET-014-A-C1 — Corrections to the SIP feasibility probe (Claude)

Sentinel Labs / Subutai / MARKET-014-A-C1 · 18 December 2026.

- **Base:** candidate `0e130ae35992c6151ee2a1ce0b1fc70f7ecab9bf`. **Findings source:** independent verification `15c6f92de48cb7d02ae291717e86ebcb74fa3281` (codex/market-014-a-v, HOLD).
- Only the four blocking findings are corrected. There were no live requests, no feature expansion, no paid resources and no execution.
- HFX-001 economic STOP preserved. Activation NONE. **Founder-local execution still requires separate authorization.**

## Corrections
| # | Finding | Correction (`market014/probe.py`) | Regression tests (`market014/test_probe.py`) |
|---|---|---|---|
| 1 | Redirects followed with credentials | The opener uses `NoRedirect`, whose `redirect_request` raises before any follow-up request is built. The default following handler is absent. The result is category `REDIRECT_REJECTED`, and the probe stops. | `R1Redirect`: a loopback 302 to `example.invalid` is refused with exactly one server hit; the opener has no following handler; a redirect stops the run before quotes. |
| 2 | An unreadable page passed as terminal; quotes requested after a bars 403; completeness PASS despite 403 | A page counts only if HTTP 200 and structurally valid (`next_page_token` key present and well-formed; symbol map limited to SPY/QQQ; lists of objects). Pagination state is `COMPLETE`, `TRUNCATED_AT_CAP` or `FAILED`, and PASS requires `COMPLETE`. Any non-OK bars page means quotes are `NOT_REQUESTED` and their verdicts are `NOT_RUN`. | `R2Pagination`: truncated JSON on the last quote page fails 4 verdicts; a missing token key or bad structure fails; a bars 403 makes no quote request; a quotes 403 fails completeness. |
| 3 | Timestamp suffix ignored; closing boundary counted | Strict pattern `YYYY-MM-DDTHH:MM:SS[.1–9 digits]Z`; anything else is counted as invalid and fails integrity and coverage. Coverage counts **unique** minute starts in **[14:30, 21:00) UTC**. "Within requested interval" is reported separately. | `R3Time`: the `.000000000XZ` case and four other malformed forms; the exact verifier scenario (ten SPY bars removed, final bar moved to 21:00Z) gives 379, so COVERAGE fails. |
| 4 | Arbitrary text in shared output | Server messages are never copied; only fixed categories (`OK`, `UNAUTHORIZED`, `FORBIDDEN`, `FORBIDDEN_RECENT_SIP`, `RATE_LIMITED`, `SERVER_ERROR`, `REDIRECT_REJECTED`, `NETWORK_ERROR`, `UNPROCESSABLE`, `HTTP_OTHER`). Content-Type is reduced to `application/json` or `OTHER`. Rate-limit headers are kept only as 1–7 digit integers. Exchange codes must be a single uppercase letter and tapes must be A/B/C; anything else is counted, not echoed. Bar field names are no longer listed (a count of unexpected fields only). Raw bodies, errors included, stay in local `raw\`. | `R4Sanitized`: the CANARY message, dummy secret and price-like text are absent; injected headers are dropped; invalid codes, tapes and fields are counted and fail identity; no price keys. |

**Preserved unchanged:**
- request ceilings: bars 4 pages × 500 and quotes 40 pages × 10,000, with a 0.4 s interval (test `test_request_ceilings_preserved`, including repeating-token cases);
- symbols, session date, windows, the SIP-only feed, the parameter allowlist, single-use output, environment-only credentials and the exit codes.

**Tests:** 21/21 pass offline (`python3 -I`, Python 3.13). They make no Alpaca request; R1 uses a 127.0.0.1 server only.

## Pinned files (SHA-256)
| File | SHA-256 |
|---|---|
| `market014/probe.py` | `99037e1c9ef853bfca354137fb99da07027f3ed2dc76cdf568b625bf7d0204b4` |
| `market014/test_probe.py` | `6e58c0a7cf2567f664862391e748766ce9baf68488aa43655780814e4feddb72` |
| `market014/run_market014.ps1` | `f53865c8088f0046581ff3668f47c6447474908a3e1659d185545264d851514b` |

The launcher now embeds the two Python hashes rather than reading a colocated manifest. Verify the launcher's own hash against this table, or against the copy of this table in the chat return, before running. The pinned commit is recorded in `market014/PIN.txt`, a follow-up commit, because a file cannot contain its own commit hash.

## Founder-local instructions (only after authorizing MARKET-014-A-C1 execution)
In a normal (non-admin) Windows PowerShell 5.1 window:
```powershell
cd $env:USERPROFILE\SentinelRuns
git clone https://github.com/skyhacker156/Sentinel_EAR.git market014c1_src
cd market014c1_src
git checkout --detach <CODE_COMMIT from market014/PIN.txt on claude/market-014-a-c1>
cd market014
Get-FileHash -Algorithm SHA256 probe.py, test_probe.py, run_market014.ps1 | Format-Table Hash, Path
# All three must equal the table above. If any differs, stop.
powershell -ExecutionPolicy Bypass -File .\run_market014.ps1
```
Share back **only** `SANITIZED_SUMMARY.json` and `SANITIZED_SUMMARY.sha256`. Python exit code 0 means only that the run completed; the verdicts decide. The interpretation rules are unchanged from MARKET-014-A:
- any 403, redirect or FAILED state means STOP, with no paid subscription and no IEX substitution;
- no rerun on a disappointing result.
