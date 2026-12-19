# MARKET-014-A-C2 — Residual corrections to the SIP feasibility probe (Claude)

Sentinel Labs / Subutai / MARKET-014-A-C2 · 18 December 2026.

- **Base:** candidate `efd50e9267cc7418c4258fa1527d7e667da2eb06`. **Findings:** `16fa4325031858c4e04432e086909370c5096f56` (MARKET-014-A-C1-V, HOLD).
- Only the two residual blockers are corrected. There were no live requests, no feature expansion and no execution.
- HFX-001 economic STOP preserved. Activation NONE. **Founder-local execution still requires separate authorization.**

## Corrections
| # | Residual | Correction (`market014/probe.py`) | Regression test (`C2Residual`) |
|---|---|---|---|
| 1 | Terminal page missing the requested payload key was accepted | `valid_page` now requires the requested key (`bars` or `quotes`). A **missing** key is invalid, so the state is FAILED. An **explicit `null`** is still accepted as an empty page. | `test_terminal_page_missing_requested_key_fails`: the verifier's q3 body `{"bars":{"SPY":[]},"next_page_token":null}` now gives a FAILED state and fails completeness and entitlement. The explicit `{"quotes":null,...}` case still completes. |
| 2 | Rate-limit headers sanitized twice, giving a TypeError through the default getter | `http_get` now returns only the raw selected header strings. `fetch_paged` sanitizes exactly once. `safe_headers` also accepts only `str` values. | `test_default_http_get_sanitizes_headers_once`: mocks only `OPENER.open`, calls `run_probe` with its **default** `http_get`, and gets 2 dispatches, headers `{"Content-Type": "application/json", "X-RateLimit-Limit": 200}`, and no CANARY. |

**Unchanged:** every C1 control and every request ceiling (4 × 500 bars, 40 × 10,000 quotes, 0.4 s pacing), plus the symbols, dates, windows and SIP-only feed. Tests: **23/23** pass offline (`python3 -I`, Python 3.13).

## Pinned files (SHA-256)
| File | SHA-256 |
|---|---|
| `market014/probe.py` | `cf6e9e23737f6ad982dd4adb1abdad67b9444c8e1f15b68b25f53829d7bcb53c` |
| `market014/test_probe.py` | `669cce2b850f46c0d4ab1a32e6085f89fbde1cd9b75dd0f3b03164bd507dfa87` |
| `market014/run_market014.ps1` | `fde09e775bc2fc0d84743db3ec37c346ef3289efe8da9ade41a88725ff834d7b` |

The launcher embeds the two Python hashes. Verify the launcher's own hash against this table. The code commit is recorded in `market014/PIN.txt`, a follow-up commit on `claude/market-014-a-c2`; the C1 `PIN.txt` was removed.

## Founder-local instructions (only after authorizing MARKET-014-A-C2 execution)
In a normal (non-admin) Windows PowerShell 5.1 window:
```powershell
cd $env:USERPROFILE\SentinelRuns
git clone https://github.com/skyhacker156/Sentinel_EAR.git market014c2_src
cd market014c2_src
git checkout --detach <CODE_COMMIT from market014/PIN.txt on claude/market-014-a-c2>
cd market014
Get-FileHash -Algorithm SHA256 probe.py, test_probe.py, run_market014.ps1 | Format-Table Hash, Path
# All three must equal the table above. If any differs, stop.
powershell -ExecutionPolicy Bypass -File .\run_market014.ps1
```
Share back **only** `SANITIZED_SUMMARY.json` and `SANITIZED_SUMMARY.sha256`. The interpretation rules are unchanged:
- any 403, redirect or FAILED state means STOP, with no paid subscription and no IEX substitution;
- no rerun on a disappointing result.
