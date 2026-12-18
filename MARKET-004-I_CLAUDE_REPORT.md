# MARKET-004-I — Historical IEX replay implementation (Claude)

Sentinel Labs / Subutai / MARKET-004-I · 17 December 2026 · Bounded implementation based on MARKET-004-A (1e90986) and the verified MARKET-002-I-C3 (2c78ac2).

- Synthetic testing only: **no acquisition was performed, no credential was accessed, nothing touched the network.**
- No financial execution. No optimization and no threshold changes. Activation NONE.

## What was built

| File | Purpose |
|---|---|
| `market002/hist.py` | Fetcher, sealed raw archive, adapter and metrics |
| `market002/hist_run.py` | Founder-local CLI: `fetch`, `replay`, `verify` |
| `market002/test_hist.py` | 21 synthetic tests (fake paged API) |
| `market002/report.py` | Gate changes: explicit latency (R1); permanent retrospective classification |

`engine.py`, `fixtures.py`, `ledger.py` and `m001.py` are **unchanged.** The observer formulas, budgets, cooldowns and thresholds are frozen, and the three reference ledger hashes are reproduced: `c3fc5249…a811`, `37371f30…39bd`, `32d10b14…97c3`.

## Requirement coverage

| Requirement | Implementation | Tests |
|---|---|---|
| Windows PowerShell 5.1 / Python 3.12 | Standard library only. Windows peak memory via ctypes `GetProcessMemoryInfo`. US/Eastern DST computed without `zoneinfo`, which needs tzdata on Windows. | Run on 3.12.3 and 3.13 (Linux); Windows not run |
| Complete pagination | Loops `next_page_token` to exhaustion for quotes and trades. `limit` 10,000; `feed=iex`; `sort=asc`; at most 190 calls/min; retries with backoff on 429 and 5xx. | `test_complete_pagination_and_retry` |
| Chronological merging | Records sorted by (nanoseconds, quotes before trades, symbol, page order). Equal-microsecond records share one frame. | `test_chronological_merge` |
| Original timestamp precision | The raw RFC-3339 string and the integer nanoseconds are kept in the archive and records. The engine clock truncates to µs (declared). | `test_rfc3339_precision`, `test_original_precision_preserved` |
| Explicit latency selection | `replay --ell 30|60` is required, with no default. `comparative_report(..., ell=)` is keyword-only and required. Rows without a valid `ell_s` give STOP. **This closes R1.** | `test_ell_required`, `test_ell_argument_required`, `test_ell_row_required_in_gate` |
| Raw archive seal | Each page is stored as gzipped bytes exactly as received (mtime 0). MANIFEST holds the per-file SHA-256 and a seal over (date, symbols, request, digests, assumptions). Verification recomputes everything and rejects missing, extra or altered files. | `test_seal_deterministic_and_tamper`, `test_extra_file_detected` |
| Report binding | The ledger header seed equals the archive seal. `verify` recomputes the archive seal, the ledger SHA-256, the hash chain and `session_id = sha256(et_date \| final hash)`, and compares them with `report.json`. **This covers R2 for historical runs.** | `test_replay_report_and_binding` (tamper gives False) |
| Frozen observer logic | The replay runs the unchanged engine. A synthetic session converted to Alpaca format and back gives identical scores and identical alert sequences. | `test_replay_equivalent_to_synthetic` |
| Eligibility, disagreement, missingness, runtime, storage | `report.json` records the fresh-quote share per symbol (the B1 question), the eligible share per symbol, every pair's concordant/discordant/missing counts, record and frame counts, load and replay seconds, peak RSS, archive bytes and ledger bytes. | `test_cadence_and_eligibility_metrics`, `test_replay_report_and_binding` |
| Permanent retrospective classification | `HistFixture` has `retrospective = True` and `synthetic = False`. The gate returns **RETROSPECTIVE_EXPLORATORY** for any retrospective session, with counts and a labelled diagnostic only. A session lacking an explicit boolean `retrospective` gives STOP. Retrospective sessions never reach the prospective minimums. | `test_classification`, `test_missing_retrospective_flag_stops` |
| Safety | Keys are read from the environment at call time. They are absent from the archive, the manifest and the URLs. The code contains no host other than `data.alpaca.markets` and no order endpoints. It refuses a window ending within 16 minutes, and refuses non-empty directories. | `test_keys_never_stored`, `test_only_market_data_host`, `test_missing_keys_refused`, `test_recent_window_refused`, `test_nonempty_archive_refused` |

**87 tests pass in total** (66 MARKET-002 + 21 MARKET-004). The MARKET-002 tests were adapted only to pass `ell` explicitly and to give fake sessions an explicit `retrospective` flag.

## Synthetic scale smoke test (not real data)

Ten symbols, quotes every second and trades every 2 s, 09:00–16:05: **355,510 records**, run in a separate process from the sealed archive on Linux.

| Measure | Value |
|---|---|
| Load | 4.8 s |
| Replay | 4.8 s |
| Peak RSS | **422 MB** |
| Archive | 1.3 MB |
| Binding | valid |

**Extrapolation (an assumption).** MARKET-004-A estimated 0.6–3.5 M IEX records per session. At about 1.2 KB of peak memory per record during loading, that is roughly **0.7–4 GB.** The **single-session pilot is the measurement.** If it reports peak RSS too close to available RAM, a streaming adapter is the next step — an implementation change, not a rule change.

## Founder-local instructions (Windows PowerShell 5.1)

Keep archives **outside the repository.** Never commit raw data.

```powershell
cd <path>\Sentinel_EAR
git fetch origin claude/market-004-i; git checkout claude/market-004-i
py -3.12 -m unittest -v market002.test_market002 market002.test_hist      # expect OK (87)

# Keys: free paper-account market-data keys. Type them at the prompt so they never enter command history.
$env:APCA_API_KEY_ID     = Read-Host "Alpaca key id"
$env:APCA_API_SECRET_KEY = Read-Host "Alpaca secret"

# PILOT: one complete session first
$A = "$env:USERPROFILE\m004\2026-12-16\archive"
$O = "$env:USERPROFILE\m004\2026-12-16\run_ell30"
py -3.12 -m market002.hist_run fetch  --date 2026-12-16 --archive $A
py -3.12 -m market002.hist_run replay --archive $A --out $O --ell 30
py -3.12 -m market002.hist_run verify --archive $A --out $O

Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY
```

**Return from the pilot:**

- the `fetch` seal;
- the `replay` console output (ledger SHA-256, resources, fresh-quote share, gate status);
- `binding valid : True`.

Expand to five sessions **only after** reviewing the pilot's peak RSS and fresh-quote share. Use one archive directory per date.

## Remaining limitations (beyond those in MARKET-004-A)

1. **Real responses have never been seen by this code.** The pagination, field names and response shape follow the documentation and are exercised only by a fake API.
2. **Windows has not been run.** That covers byte reproducibility, the ctypes memory call and PowerShell behaviour.
3. **Memory** may exceed available RAM on busy sessions, as extrapolated above. The pilot decides.
4. **Halt handling:** halts are unmodelled and there is no automatic exclusion rule yet. Any session known to contain a universe halt should be excluded by declaration before results are read.
5. **B1 (2-second freshness on event-driven quotes)** is expected to starve eligibility. The pilot's `quote_cadence_fresh_share` measures this directly. No rule has been changed.
