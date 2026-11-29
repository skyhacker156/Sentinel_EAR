# SL-PT-001 Strike I-7 Return: Persistent Market Observation

**From:** Claude  **To:** Founder  **CC:** GPT
**Baseline:** `e9a82ea` (tree `e4db4695`)  **Patch:** EAR-0013
**Network, credentials, orders, push, expenditure:** none. Everything here was built and tested offline.

## 1. Milestone preserved

Session `session_2026-11-29T034316Z_6f20e4` is unchanged: the first valid, rankable genuine scan, with result NO_QUALIFYING_OPPORTUNITY.

| | |
|---|---|
| Coverage | 19 of 36 eligible (52.8%) |
| BTC/USD reference | refreshed |
| Future quotes | 0 |
| Responses | 5 OK |
| Attempts used | 1 |

All three files verify against the session's SHA256SUMS. Nothing in this strike reads or rewrites them.

## 2. The zero-outcome finding (§7)

**Finding:** the first scan's follow-up returned `5: 0, 15: 0, 30: 0`. This was a Sentinel defect in how the outcome path handled bar timestamps. It was not missing data and not the market.

### What was inspected

The first scan's `scan_report.json` (`scan_2026-11-29T031613Z_d1660a`) holds 73 population members:

| Status | Members | Reference close |
|---|---|---|
| EXCLUDED | 15 | present for all 15 |
| NO_VALID_DATA | 21 | none |
| INELIGIBLE | 37 | none |

So outcome research had 15 admissible members, and the follow-up should have observed them.

### The cause, against each hypothesis in §7

| Hypothesis | Verdict | Why |
|---|---|---|
| Missing reference closes | No | All 15 EXCLUDED members have one |
| Population-record construction | No | Members, statuses and record id are correct |
| Treatment of excluded instruments | No | `observe_outcomes` follows rejected members by design |
| **Bar timestamp alignment** | **Yes: root cause** | See below |
| Missing or incomplete later bars | No | Gaps give PARTIAL, which is still used; this was INVALID |
| Replay-feed behaviour | No | The feed returned nothing because it was given no bars |

**Mechanism:**
1. Alpaca documents the bars `end` parameter as **inclusive**.
2. The outcome fetch asks for `[start, end]`, so Alpaca also returns the bar stamped exactly at `end`.
3. Completeness checks the half-open grid `[start, end)`. It treats the `t == end` bar as out-of-interval, which makes the symbol **INVALID**.
4. INVALID symbols are not replayed. Every symbol carries that boundary bar, so every symbol was voided, and all 15 members stayed PENDING at every horizon.

**Why the scan path was unaffected.** It already set aside bars with `t >= end` (the forming-candle fix in Strike I-6). At scan time the `end` bar usually doesn't exist yet: the session scan set aside 0. At outcome time the `end` bar is complete and published, so it is always returned.

**Why the tests missed it.** The offline fixture served half-open `[start, end)` windows, which is not what Alpaca does.

**Reproduction.** The same fixture was given Alpaca's inclusive `end`:

| Code | Outcome completeness | Observed at 5 / 15 / 30 min |
|---|---|---|
| Before the fix | `INVALID` for 8 of 8 | 0 / 0 / 0 |
| After the fix | `COMPLETE` for 8 of 8 | 8 / 8 / 8 |

**Confirmation still needed from you.** In the first follow-up's `outcome_report.json`, the field `acquisition[].completeness` should show `INVALID` for all 15 symbols. I have not seen that file yet.

### Correction (the smallest possible)

The boundary set-aside moved into the shared `_fetch_bars`, so the scan, the outcome follow-up and the account check all apply it:
- each batch reports `boundary_bars_set_aside`;
- an off-grid bar *inside* the window still voids its symbol, so nothing was weakened.

**Evidence handling:**
- **Rewritten:** none. The first follow-up folder stays as the record of the defect.
- **Recollected:** running `outcomes` again against the unchanged first-scan file writes a new folder, from historical bars.
- **Invented:** no reference prices and no outcomes.

**Regression tests** (`ZeroOutcomeCorrection`, 5):
- Alpaca-inclusive windows give a full set of outcomes;
- rejected members keep their dispositions and outcomes;
- an off-grid bar inside the window still voids its symbol;
- the scan's boundary set-aside behaves as before;
- a snapshot without a population record (failed acquisition) returns `NO_POPULATION_RECORD` instead of crashing the follow-up.

## 3. I6-G01 and I6-G02: closed

| Finding | Defect in code | Correction | Tests |
|---|---|---|---|
| **I6-G01** | `_wait` clipped a required wait to `min(required, 30 s, time left)` and then **retried anyway**. A 45 s Retry-After became a 30 s wait plus an early request. | A required wait is honoured **in full or not at all**. If it is longer than 30 s, or leaves less than 1 s before the deadline, the request is **not retried** and a `NOT_RETRIED` event records the required wait. The rate-limit reserve reset works the same way: it either waits in full or the request is held as `NOT_SENT_REQUIRED_WAIT_EXCEEDS_ALLOWANCE`. | 4 |
| **I6-G02** | The deadline was only checked after a failure. A first request, or a reserve wait, could start past it. | The deadline is checked **before every network operation**. A request is sent only with at least 1 s left, and its socket timeout is capped at the time left. A held request is recorded as `NOT_SENT_DEADLINE` in the response records, and attribution reports `ACQUISITION_BOUND_REACHED` rather than blaming Alpaca. | 4 |

One I-6 test encoded the old behaviour (a truncated wait, then a retry). It now asserts a single request.

The Strike I-6 session command inherits both fixes.

## 4. The ten-minute observation command (§3–§8)

`py -3.12 -B -m sl_pt_001i.preflight observe --live-read-only --out <folder outside the repo>`

### Schedule

| | |
|---|---|
| Grid | Fixed: T+0, T+60 … T+600 s, giving **11 scheduled snapshots**. It does not depend on what the snapshots find. |
| Each snapshot | One complete, unchanged `run_scan`, with its own information cutoff and population record. BTC/USD refresh and all cutoff safeguards come with it. |
| Overlap | None: each slot's requests stop 45 s after it starts, so a cycle ends before the next one begins. |
| Missed slot | A slot reached more than 15 s late is recorded as `MISSED` and skipped. It is never caught up with extra requests. |
| Window and allowance | The 600 s observation window is separate from the bounded final acquisition allowance. The last slot's 45 s is the only time spent past T+600, and the hard end is T+645 s. |
| Request volume | About 5 requests per slot, about 55 in all, far under Alpaca's 200 per minute. Rate limits and Retry-After are honoured under the G01 rule. |
| Failure isolation | An invalid snapshot, or one that errors, is recorded and the grid continues. |
| Thresholds | `radar.LIMITS`, unchanged; the session record carries a copy. |

### Transitions and persistence (bookkeeping only)

**Per instrument and snapshot:**
- data valid or invalid;
- economically eligible or excluded, with which gate failed (spread, liquidity or cost burden);
- setup;
- ranked;
- score, burden, spread, liquidity and quote age.

The full measurements (momentum, acceleration, relative strength, relative volume, realised volatility, cost, reasons, volume validity) stay in each snapshot's own scan report.

**Transitions recorded:**
- invalid ↔ valid;
- economically excluded ↔ eligible;
- setup gained or lost;
- qualified, and qualification lost (with the reasons it was lost).

**When a change is attributed:**
- Only between **consecutive scheduled slots that both completed**.
- Qualification changes need both snapshots to be rankable. Otherwise the display says *not comparable*.
- A change across a missed slot is not attributed to any moment, and no intermediate state is inferred.

**Persistence.** A run is the set of consecutive ranked slots for one instrument.
- The record gives "persisted at least (k−1)×60 s" and, where both ends were observed, "less than (k+1)×60 s".
- A run that touches the window edge, a missed slot or an unrankable slot is marked **censored**, with no upper bound.
- The record states that consecutive observations are **not independent samples**.

### Evidence

**Written as each slot finishes** (an interrupted session keeps every completed slot):
- `observation_NN_scan_report.json`
- `observation_NN_terminal_snapshot.txt`
- `observation_NN_display.txt`
- `SHA256SUMS.txt`, rewritten each time to cover every file so far

**Written at the end:** `observation_session_report.json`, which contains:
- scheduled, completed and missed observations;
- valid and invalid snapshots;
- coverage distribution;
- qualifying count per slot and unique qualifiers;
- entries into and departures from qualifying;
- persistence runs;
- economic constraints per slot;
- acquisition failures, with origin, evidence and transport events;
- each snapshot's population record id, kept for the 5, 15 and 30-minute follow-ups.

### Economics

For each slot with ranked instruments, `economics.analyse` reports:
- the favourable move needed to break even;
- the moves needed for $1, $2 and $3 net;
- at the research sizes $25 through $3,000.

These are hypothetical position sizes, not authorised ones.

### Terminal display (§6)

**Per observation:**
- elapsed time;
- observation n of 11;
- eligible and valid counts;
- BTC reference state;
- qualifying count;
- new, persisting and lost qualifications;
- data, economic and setup transitions;
- the cost-burden range and gate failures;
- the top 5 ranked;
- order authority NONE.

`-` marks information that was not measured.

**Sample:** `harness/tests_i/results/sample_observation_display_FIXTURE.txt`. It runs over a **scripted synthetic** market: SOL/USD's spread is widened at slot 2 and ETH/USD's quote is made stale at slot 3. It illustrates the format only and is not a market outcome.

## 5. Standing

| | |
|---|---|
| New suite | **230/230** on Python 3.12.3 and 3.13.18. New: `test_i7_observation.py`, 23 tests. |
| Frozen suite | **214/214**. The frozen listing verifies, and frozen paths are untouched. |
| Mutations | **74/74 detected** (13 new for I-7). The two I-6 patterns re-targeted to moved code also still pass. |
| Development restrictions | No scanner redesign, new indicators, weights or strategies. Market Interpretation Mapping stays deferred. Mode A is untouched. |

## 6. Remaining blockers

| | |
|---|---|
| D19 | **Authorisation for one ten-minute read-only observation session** (requested below) |
| D12a | Re-run outcomes for the first scan and the session scan after EAR-0013 (keyless, read-only) |
| D10 | Push EAR-0011, EAR-0012 and EAR-0013 |
| Confirmation | `outcome_report.json` from the first follow-up, to confirm the predicted `INVALID` signature |
| First governed paper round trip | D11, D2, D15, D16, D18, D8, D9 and D13 (unchanged; none is blocked by this strike) |

## 7. Authorisation requested

One manually initiated, read-only, ten-minute observation session:
- 11 snapshots on a 60-second grid, hard end at T+645 s;
- paper keys entered through `Invoke-WithPaperKeys`, used only to list assets;
- no order client exists in this path, and there are no orders.

## Sources

- [Alpaca crypto bars reference (`end` is inclusive)](https://docs.alpaca.markets/reference/cryptobars-1)
- [Alpaca Historical Crypto Data](https://docs.alpaca.markets/docs/historical-crypto-data-1)
