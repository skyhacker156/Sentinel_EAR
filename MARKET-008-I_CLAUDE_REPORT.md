# MARKET-008-I — Asymmetric IEX quote-disturbance census: implementation (Claude)

Sentinel Labs / Subutai / MARKET-008-I · 17 December 2026 · Implementation against MARKET-008-A (`925efc2`).

- Existing sealed archive only. Synthetic tests only. No acquisition, credentials, optimization, detector or threshold selection, financial execution or activation.
- **Unchanged:** every earlier module (frozen engine, MARKET-005-I allocation, MARKET-007-I reconstruction) is byte-unchanged.
- **Tests:** 156/156 pass on Python 3.12.3 and 3.13.18; 15 are new.

## Detectors (reported separately; neither is selected)

| | Reference prices | Spread scale s₀, m₀ | Evaluable only if |
|---|---|---|---|
| **D1** (MARKET-008-A, unchanged) | 60 s whole-second medians b₀, a₀ over [r−60, r−1] | Same baseline | Current update USABLE, baseline valid (≥ 80% USABLE seconds, no halt, feed gap or reset) |
| **D2** (local) | The immediately preceding quote update's bid and ask | Historical baseline (retained for scaling and context) | As D1, **and** the preceding update is USABLE and at most 2 s old |

Both detectors use the same frozen rules:
- **Displacement:** ≥ max(k·s₀, f bp × m₀).
- **Opposite-side tolerance:** ≤ max(s₀, $0.01).
- **Grid:** k ∈ {2, 4, 8} × f ∈ {5, 10, 20} bp, primary k4_f10. Every cell is reported, and no cell or detector is ranked.

Synthetic tests reproduce the calibration finding's structure:
- An abrupt one-sided drop is detected by both detectors.
- An opposite side that moved 5 s earlier fails D1's historical stability but passes D2.
- A gradual drift is caught by D1 only.
- D2 is not evaluable after a 3 s quote silence, and counts that reason.

## Mandatory corrections

1. **Freeze before outcomes.**
   - Phase 1 uses only data received at or before each update: displacement, baseline, quote age, update and trade-print intensity, and detection-time-only clustering.
   - It writes `detections.json` and records its SHA-256 in `DETECTIONS.sha256` and `GATE.json`.
   - Phase 2 reads the file back, re-checks the hash, and only then computes outcomes. A test shows frozen lists carry no outcome fields.
   - Duplicate suppression is now a fixed 60 s same-symbol refractory period (300 s sensitivity), not "until the episode ends", because the episode end is outcome information. This replaces MARKET-008-A §6.
2. **Motivating events.**
   - NVDA 12:05:30, NVDA 12:50:30 and AMZN 15:25:30 are excluded on their symbol from the alert second −300 s to +720 s. That covers the alert second and every MARKET-007 offset up to +420 s, plus 300 s.
   - The exclusion applies to every count, rate, cluster, horizon, duration, control (drawn seconds there are UNAVAILABLE) and economic figure.
   - They appear only in a `calibration` table labelled *CALIBRATION ONLY*.
   - In the contamination report, *excluding_motivating* is a separate variant.
3. **First recovery, sustained recovery, repeated displacement.**
   - The event-time path over (r, r+300 s] records:
     - first recovery;
     - **sustained recovery**: recovered at an update, at every update in the next 10 s, and at the as-of quote 10 s later;
     - first opposite-side adjustment and first resolution;
     - re-entries into displacement before first recovery;
     - repeated displacements after recovery, and the first one's time.
   - The fixed horizons 1, 2, 3, 5, 10, 30, 60 and 300 s are kept.
4. **Overlapping classes.**
   - Every flag is kept as a separate label: recovered, adjusted, deteriorated, still_displaced, persistent_wide.
   - A deterministic precedence also applies: UNOBSERVABLE > DETERIORATED > ADJUSTED > RECOVERED > STILL_DISPLACED > PERSISTENT_WIDE > OTHER.
   - STILL_DISPLACED was added because a quote that is still displaced is mechanically "wide" (spread ≥ 2·s₀). Without it, continuing displacement would be counted as spread persistence.
5. **Controls.**
   - Primary controls are drawn by calendar hash in the event's session-hour and use only information at the control second:
     - no detected event on the symbol in the *previous* 300 s;
     - a valid baseline and a USABLE quote;
     - the same half-hour;
     - baseline-spread and update-intensity ratios to the event's within [0.5, 2].
   - Unavailable controls are reported with their reason and never replaced.
   - `future_clean` (no event in the next 300 s) defines a **retrospective sensitivity** contrast only.
6. **Contraction asymmetry.**
   - A toward-move cannot exceed the reference spread plus the tolerance without crossing the quote. Contraction counts therefore use a per-cell denominator of **feasible** opportunities.
   - Cells with none are marked `mechanically_infeasible`, with no rate. Under D1 with typical spreads, every cell is infeasible.
   - D2 contractions are split by whether a widening candidate occurred on the symbol in the previous 60 s (detection-time information only). A test shows that the return of a displaced side otherwise appears as a "contraction" against the disturbed quote before it.
7. **Observable descriptions only.** Fields describe quote prices, states, ages and IEX trade prints (for example `iex_print_at_previous_bid_or_ask_1s`). Nothing labels cancellation, execution, NBBO behaviour or intent. Cluster labels are `single_symbol` or `multi_symbol` (plus an ETF-membership flag), not "venue-local" or "market-wide".
8. **Separate levels.** Event-level and cluster-level reporting are kept separate, cluster level using the earliest member, with clusters touching a motivating window removed. Each level covers:
   - counts;
   - missingness (NOT_EVALUABLE reasons per detector, UNOBSERVABLE states per horizon, unavailable controls);
   - durations;
   - economic measurement contamination.
9. **Integrity.** Results are released only after these checks, in order:
   1. archive seal;
   2. MARKET-005 ledgers A/B/C (chain, header, declared policy, A reference hash, B/C given hash or byte-for-byte re-derivation);
   3. MARKET-007 reproduction of every RESOLVED frozen outcome.

   Any failure writes only `GATE.json` (STOP, exit 3).
10. **Founder-local interface.** `market002\run_market008.ps1` (PowerShell 5.1, Python 3.12); the seal and the A reference are built in:

    ```powershell
    powershell -ExecutionPolicy Bypass -File market002\run_market008.ps1 -Archive <sealed archive> -Ledgers <MARKET-005-E dir> -Out <new dir> [-ExpectLedgerB <sha>] [-ExpectLedgerC <sha>]
    ```

## Outputs

- `GATE.json`.
- `detections.json` with `DETECTIONS.sha256`: frozen lists for all 2 × 9 × 2 lists. Contains IEX prices, so **keep it local**.
- `results.json` and `RESULTS.md` (aggregates):
  - per detector × cell × class: counts, opportunities, rates, clusters, side, symbol, session-hour, and horizon class mix at event and cluster level;
  - primary cell only: event-time evolution, 1 s-grid visibility, controls and contrasts (primary and future-clean), IEX-displayed economics;
  - the calibration table;
  - `contamination_market007`: grid means for A/B/C × window × leg × weighting under *all legs*, *excluding census D1/D2 episodes*, *excluding motivating*, and both;
- `events_outcomes.jsonl.gz`: per-event primary-cell detail. Contains IEX prices, so keep it local.

## Limitations

- **Not run on real data or Windows here.** No PowerShell is available in this workspace. The real gate and the real counts come from the founder's run.
- **Detail and economics are partial.**
  - Event-time evolution, controls and economics are computed for the primary cell only. Other cells report counts and fixed-horizon classes, with no ranking.
  - Contamination uses primary-cell widening episodes; contraction episodes are not used as exclusions.
  - Economics remain IEX-displayed and CONSOLIDATED_UNKNOWN.
- **Approximations.**
  - Baseline halt, gap and reset checks use the whole-second window.
  - Updates sharing one receipt microsecond are treated as one, using the last.
- **Descriptive only.** One session, with no inference.
