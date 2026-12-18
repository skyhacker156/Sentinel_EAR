# MARKET-012 — Temporal decay and mechanism falsification: offline candidate (Claude)

Sentinel Labs / Subutai / MARKET-012 · 17 December 2026 · Branch `claude/market-012`, based on the MARKET-008 source commit `2249ae4`.

- Offline candidate on the existing sealed archive and pinned detections. No acquisition, broker access, orders, credentials, threshold optimization or raw-data publication. Activation NONE; HFX-001 economic STOP and all financial holds stand.
- **Tests:** 179/179 pass on Python 3.12.3 and 3.13.18; 16 are new.
- **Unchanged:** existing modules are byte-unchanged.
- **Not yet run on real data:** the founder's run produces the first real MARKET-012 numbers.

## Deliverables

| # | Item | File |
|---|---|---|
| 1 | Independent MARKET-011 audit | `MARKET-011_AUDIT.md` |
| 2 | Frozen protocol | `MARKET-012_PROTOCOL.md` |
| 3 | Offline execution | `market012_local.py` (launcher, verifies the manifest first), `market002/m012.py`, `market002/m012_run.py`, `run_market012.ps1` |
| 4 | Synthetic tests | `market002/test_m012.py` |
| 5 | Aggregate review package (produced by the run) | `MARKET012_review.json`, `MARKET012_REVIEW.md` (relay these); `pairs_local.jsonl.gz` (local only) |
| 6 | PowerShell instructions | below |
| 7 | Checksum manifest | `MARKET-012.sha256` |
| — | Original MARKET-011 script (pinned, used for the reproduction check) | `reference/market011_local.py` |

## Audit findings (summary)

The MARKET-011 code is correct as written. Its comparison has **two material design defects** for the persistence claim:

- **F1 — quiet-control selection.** Controls are barred from any 60 s window after a widening candidate, so the contrast is recent instability against none.
- **F2 — first recovery is a single quote update.** The 1 s window cannot separate oscillation within the same episode from instability after recovery.

**Moderate issues:**
- **F3:** recovery-conditioned cases, with the exclusions not reported.
- **F4:** unmatched cases dropped without comparison (12.0% of D1, 10.8% of D2).
- **F5:** dependence. D1 and D2 overlap, NVDA is 38–41% of pairs, pairs are treated as independent, and it is one session.

**Minor issues:** F6, tail-driven means; F7, no delay structure.

**Rule adopted:** persistence is not interpreted from MARKET-011. MARKET-012 corrects the comparison and keeps MARKET-011's controls as reference C0.

## What MARKET-012 does

**Comparisons:**
- Equal 1 s windows at 0, 0.1, 0.5, 1, 5, 10, 30 and 60 s after first recovery, each re-anchored at the current observable quote.
- Same-side, opposite-side, midpoint and spread-widening peaks at 2, 5 (primary) and 10 bp.
- Explicit censoring.
- Unconditional and stable-conditional curves.
- A detection-anchored sensitivity for recovery-conditioned selection.

**Controls:**
- **C0:** MARKET-011 reproduced.
- **C1:** unrestricted, outside episodes, with follow-up ending at least 1 s before the case onset.
- **C2:** C1 plus matching on prior instability, activity, spread variability and midpoint range.

**Reporting:**
- per-symbol results, leave-NVDA-out, and strata (k8_f20 nesting, prior-instability bucket, sustained first recovery);
- matching adequacy (standardized differences, matched vs unmatched cases);
- effective events, clusters and symbols;
- a cluster bootstrap;
- D1/D2 overlap;
- a mechanical oscillation indicator (windows returning to the detection-time displaced level).

**Reproduction gate.** C0 pairs are recomputed and compared with the **original** MARKET-011 `match()` (loaded from the pinned script) and with the review counts. On synthetic data they agree exactly.

**Verdict.** The protocol's decision rule is applied in code (`m012.verdict`): NOT_FALSIFIED, PERSISTENCE_NOT_SUPPORTED or INCONCLUSIVE per detector, with every criterion shown.

## Founder execution (Windows PowerShell 5.1, Python 3.12.10)

1. **Download.** On GitHub, open branch `claude/market-012` and choose Code → Download ZIP. Extract it to, for example, `%USERPROFILE%\SentinelRuns\Sentinel_EAR-claude-market-012`.
2. **Run** in PowerShell:

   ```powershell
   cd "$env:USERPROFILE\SentinelRuns\Sentinel_EAR-claude-market-012"
   powershell -ExecutionPolicy Bypass -File .\run_market012.ps1
   ```

   This is equivalent to `py -3.12 -I -S .\market012_local.py`. The run:
   - verifies every file in `MARKET-012.sha256` (CRLF checkouts accepted);
   - uses the default archive `SentinelRuns\MARKET004_20261217_tyqog0jj\archive`;
   - finds the detections by SHA-256 under `SentinelRuns\MARKET008_E_*\`;
   - then verifies the archive seal, the detections hash and the MARKET-011 script hash.

   To point at other locations, add `-Archive <dir>` and/or `-Detections <file>`.
3. **Output** goes to a new `SentinelRuns\MARKET012_*` folder:
   - relay `MARKET012_review.json` and `MARKET012_REVIEW.md`;
   - keep `pairs_local.jsonl.gz` on the machine.

   Every check prints `STOP: …` and exits on failure.

**Expected cost:** one archive load; the MARKET-011 pool (as before); about 1,000 recovery evaluations; measurements at eight delays; three control searches; about 150 bootstraps. Roughly the MARKET-011 run plus some minutes. This is extrapolated, not measured on the real session.

## Remaining limitations

- **One IEX session, top of book only.** Nothing generalizes. Consolidated liquidity and the reasons for quote changes are unobservable.
- **C2 may match a minority of cases.** Its matched subset could differ systematically; adequacy and matched-vs-unmatched means are reported so this can be judged.
- **Delay windows are not independent.** Windows at 0, 0.1 and 0.5 s overlap, and successive cases may share periods (next onset within 61 s is reported).
- **Bootstrap scope.** It reflects within-session cluster resampling only.
- **Detection-cell dependence is partial.** The k2_f5 cell is not re-evaluated, because recovery evaluation per event is costly; dependence is shown through the k8_f20-nested stratum and through D1 against D2.
- **Detection-anchored sensitivity is descriptive.** It reuses controls matched at the recovery anchor.
- **Untested environments.** The PowerShell wrapper and Windows execution have not been run here. The scripts use only syntax compatible with PowerShell 5.1 and Python 3.12.
