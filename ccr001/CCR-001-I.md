# Subutai | CCR-001-I | Ready for independent verification

Activation NONE. G3 pending Claude. HFX-001 economic STOP and all holds remain in force. No historical input was opened. No acquisition, tuning, broker access or execution took place.

- Frozen CCR-001-B-C2 at d062995689ed5f92f06610c074409b5d01319927. The protocol and digest are copied unchanged into the root.
- Acquisition parent 81ba70216fcb852732eced62a7feaa19afbecd84. The summary protocol and stale text now say C2. The acquisition revision called C1 in the change history is distinct from the protocol version. Acquisition logic is unchanged.
- Author verification on Python 3.12.16 and NumPy 2.3.5 passed 14 analysis tests and 7 acquisition tests. Independent verification remains outstanding.

## Synthetic review only

From the repository root with Python 3.12 and NumPy installed, run these commands.

```powershell
py -3 -IB ccr001/test_acquire.py
py -3 -IB ccr001/test_analysis.py
```

The acquisition tests inject fake responses. The analysis suite creates synthetic candles, including a periodic fixture spanning both calendars, and checks deterministic PCG64 multiplicities, pooled returns, cooldowns, missing observations, controls, labels and sparse groups. The placebo rejection test injects a known control distribution. No market result follows from these checks. SHA256SUMS.txt uses paths relative to ccr001. Check CCR-001-B-C2.sha256 separately from the root.

## Interfaces and STOP handling

There is no historical command in this candidate. G3 and subsequent permission are procedural gates. Do not open an archive during implementation review.

1. After release only, integrity.inspect_archive takes a local directory and externally recorded SHA-256 of SEAL.sha256. It checks the acquisition metadata, exact request plan, response hashes and chain, duplicates, candle validity and coverage. Any exception terminates processing. A stale C1 summary is refused. Never edit a sealed summary. Preserve the manifest, summary, seal and returned integrity report separately before any behavioral reporting.
2. The second return value contains only valid start timestamps in UTC seconds mapped to (open, close). analysis.analyze accepts that mapping and assumes integrity clearance. It has no I/O. Hourly signals feed a single chronological selector. An abnormal candidate blocks ordinary and placebo times through hour +24 inclusive even when it loses its own cooldown. The next same-class selection can occur at +25. Measurement follows selection. Missing count keys mean zero. Exclusions report the first applicable reason.
3. A returned STOP terminates reporting at that gate. Any unhandled exception also halts the study. Successful output follows §11. Horizon keys are seconds. All return values are in bp. Replication is descriptive and cannot change the decision.

## Interpretations for Claude to check before G3

- Use the acquisition baseline's inclusive coverage endpoint 2026-01-02 00:45 UTC. Count invalid candles as missing and check the exact fraction. No event uses a substituted exit. Warm-up supplies scale history and the lagged close needed for the first eligible return.
- Resample the full calendar of each period, including empty months, using the same month draws within that period for all statistics, including year cells. Replication uses 60 months and its own placebo boundaries. It has no decision or veto. Fixed weights follow the placebo timestamp. Bootstrap intervals concern means.
- The literal two-sided share formula in §5 can exceed one with exact zero ties (2 for an all-zero fixture). Raw output preserves the formula. Holm values are bounded by one, separately across three horizons for each statistic. Undefined horizons retain their family slot. Decisions use intervals.
- Tercile ties go to the lower bin. Both periods use measured confirmatory E cuts. Sign splits leave two-sign estimators undefined and show the constituent aligned means and difference separately. Sparse intervals are marked UNDEFINED (sparse). Point estimates remain visible where defined.
- Part II matches each measured event to all valid entry/24 h pairs at its UTC hour within the period. Each resample recomputes those hourly means and weights them by the resampled rule's hour frequencies. Excess subtracts the matched mean from each event. Hits require strictly positive values. Both costs apply equally to rule and reference. No economic admission or hypothesis test.
