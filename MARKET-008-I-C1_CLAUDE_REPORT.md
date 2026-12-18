# MARKET-008-I-C1 — Targeted corrections (Claude)

Sentinel Labs / Subutai / MARKET-008-I-C1 · 17 December 2026 · Corrections against `83bb1a0`.

- **Synthetic tests only.** No acquisition, optimization, credentials or financial execution. Activation NONE.
- **Scope of change:** only `market002/census.py` and `market002/test_census.py` changed. D1/D2 definitions, the threshold grid, frozen horizons, controls, archive and ledger integrity checks, the runner and the PowerShell script are unchanged.
- **Tests:** 162/162 pass on Python 3.12.3 and 3.13.18, 6 of them new regression tests. Run against the original `census.py`, the B2 and B3 tests fail with exactly the reported values (sustained recovery at 1.0 s and at 299.0 s). The B1 tests exercise functions that did not exist before.
- **Manifest:** `MARKET-008-I-C1.sha256` replaces `MARKET-008-I.sha256`.

## B1 — Motivating-event exclusion

**Cause.** The windows were anchored at the *disturbance* seconds (alert −300 s was assumed). The audit's alert seconds, NVDA 12:00:00 and AMZN 15:20:00, precede their disturbances by 330 s, so `excluding_motivating` kept two of the three selections.

**Fix:**

1. **Explicit selections.** `MOTIVATING_SELECTIONS` holds NVDA 12:00:00 and AMZN 15:20:00 as given by the audit.
2. **Overlap rule for alert legs** (`motivating_selection`). A leg is motivating if it is an explicit selection, or if its MARKET-007 measurement span [p, p + 420 s] overlaps a motivating disturbance ± 300 s on its symbol. This catches the third selection (NVDA, disturbance 12:50:30), whose alert second was not stated. Any NVDA alert from 12:40:30 to 12:55:30 is excluded.
3. **Census windows** (`in_motivating`, used for detections, opportunities and control seconds). They are the union of:
   - each disturbance ± 300 s;
   - each explicit selection's span [alert − 300 s, alert + 420 s + 300 s].
4. **Denominators.** Quote updates inside these windows are counted only in `motivating_window_updates`. They never enter `evaluable_updates`, `not_evaluable` or `contraction_feasible`. A test checks that scanned = evaluable + not evaluable + motivating.
5. **Refractory independence.** Motivating-window candidates are thinned in their own stream, with separate "M" clusters, so they cannot suppress an admissible detection. The 300 s sensitivity count uses only the evidentiary stream. A test keeps a detection 30 s after an in-window candidate.

## B2 — Sustained recovery across stale intervals

`sustained_at(ctx, e, T)` now requires recovery to be **continuously observable** over [T, T + 10 s] under the frozen freshness rule:
- every quote update in the interval is inspected, and each is USABLE and recovered;
- consecutive updates, and T itself, are at most 2 s apart, so the as-of quote never becomes STALE;
- the as-of quote at T + 10 s is USABLE and recovered;
- no halt overlaps the interval.

Reproduction: recovery at +1 s, then no update until +11 s. The sustained recovery is now **11.0 s**, not 1.0 s.

## B3 — Confirmation boundary

**Cause.** Confirmation used the episode list, which stops at r + 300 s. Updates after +300 s were never inspected.

**Fix.** `sustained_at` reads updates directly from the archive's quote stream for the whole confirmation interval, whatever the episode boundary. If the archive ends before T + 10 s, the result is **CENSORED**: recorded per event as `sustained_recovery_censored`, counted in the summaries, and never certified.

Reproduction: recovery at +299 s, deterioration at +301 s, recovery again at +305 s. The result is now no sustained recovery within the episode, with +299, +299.5 and +300 s all rejected. Confirmation starting at +305 s succeeds when called directly.

## Effect on outputs

- `results.json` parameters now list the motivating disturbances, the explicit selections, the exclusion windows and the selection rule.
- Opportunity blocks gain `motivating_window_updates`.
- List blocks gain `candidates_in_motivating_windows`.
- Evolution summaries gain `sustained_recovery_censored`.
- The founder-local command is unchanged: `market002\run_market008.ps1`.
