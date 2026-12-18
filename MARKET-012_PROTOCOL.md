# MARKET-012 — Frozen protocol: temporal decay and mechanism falsification

Frozen at commit time, before any historical execution. The code in `market002/m012.py` and `market002/m012_run.py` implements exactly this. `MARKET-012.sha256` covers both files, this protocol, the audit, the launcher and the reference script. Any change requires a new dispatch, and both versions would be reported.

**Status.** Retrospective exploratory. One IEX session (17 December 2026). IEX top of book only, not the consolidated NBBO. The results are associations, not mechanisms, predictive advantage or profitability. Activation NONE; HFX-001 economic STOP stands.

## Inputs (pinned)

| Input | Value |
|---|---|
| Archive seal | `5960405711b100df8290310d11e7f31a77cc7886fe20fa816a9e7ccf30e45390` |
| MARKET-008 detections.json SHA-256 | `5bb842a862ca1a6d352adb417882aa5f1c67f86cd34ae4067ce703ce5c79a7c9` |
| MARKET-008 source commit | `2249ae4d510c3d880dabd196a44aaa7c5fe626ad` (unchanged modules) |
| MARKET-011 script SHA-256 | `1d57b9a9ebf7b5a17e421bfdec16b037dfb515b06a0d2982819d4f25ad7dc5d0` (`reference/market011_local.py`) |

## Cases

- **Source:** MARKET-008 frozen detections, cell k4_f10, widening class. Motivating-window events are excluded.
- **Recovery:** the first recovery is computed with `census.evolve`, exactly as in MARKET-011. Events without one are excluded and counted.
- **Anchors:** the recovery anchor is t = the first recovery update. The detection anchor (r) is a case-side sensitivity.
- **Detectors:** D1 and D2 are analysed and reported separately.

## Windows and measures

- **Delays:** d ∈ {0, 0.1, 0.5, 1, 5, 10, 30, 60} s.
- **Window:** (t+d, t+d+1 s], re-anchored at the as-of quote at t+d.
- **Measures,** each in bp of the anchor midpoint:
  - same-side outward peak;
  - opposite-side outward peak;
  - |midpoint| peak;
  - spread-widening peak.
- **Thresholds:** 2, **5 (primary)** and 10 bp. All are reported; none is selected.
- **Censoring.** A window is censored (status recorded) unless all of these hold:
  - the anchor is USABLE (frozen rule);
  - every update in the window is USABLE;
  - the as-of quote at the window end is USABLE;
  - no halt overlaps the window.
- **Stability.**
  - *Unconditional:* every usable window.
  - *Stable:* the same side stays within max(anchor spread, $0.01) of its price at the d = 0 anchor, continuously observable (updates at most 2 s apart, all USABLE) up to t+d. The same rule applies to controls.
- **Oscillation indicator** (cases): whether the window's same side reaches the detection-time displaced price.

## Controls

**Common rules:**
- Same symbol.
- Greedy matching in chronological case order.
- Nearest earlier candidate update.
- No reuse within ±1 s.
- Unmatched cases are reported with the failing criterion and never replaced.

| Set | Rule |
|---|---|
| **C0** (reference) | MARKET-011 controls reproduced line for line: quiet pool (no primary candidate in the preceding 60 s), same dollar spread, more than 1 s before onset, within 900 s of recovery. At each delay, a control window that would reach the case onset is excluded as CONTAMINATED. |
| **C1** (unrestricted) | Usable update, same dollar spread, valid baseline not required. Outside every detected displacement episode [onset, first recovery + 1 s] (or onset + 300 s). Not in a motivating window. The longest follow-up (60 s + 1 s) ends at least 1 s before the case onset: u ≤ r − 62 s and u ≥ r − 900 s. No restriction on prior detections. |
| **C2** (instability-matched) | C1, plus a valid baseline, plus all of: same prior-60 s widening-candidate bucket (0, 1, 2–3, 4+; D1 and D2 unsuppressed candidates); prior-5 s update count within ×2 (+1 floor); prior-60 s spread excursion (max/median spread) within ×2; prior-60 s midpoint range within ×2 (+1 bp floor). |

## Comparisons reported (every cell, no selection)

**Grid:** detector × control set × anchor (recovery: unconditional and stable; detection: unconditional) × delay × measure × threshold.

**For each comparison:**
- usable pairs;
- censoring by status and side;
- case and control rates;
- paired difference in percentage points;
- discordant pairs;
- medians;
- effective events, clusters and symbols.

**Inference:** a cluster bootstrap 95% interval (1,000 resamples of MARKET-008 clusters, seed "MARKET-012|detector|set|delay|condition") for the primary same-side 5 bp difference. It is within-session uncertainty only.

**Breakdowns:**
- per symbol and leave-NVDA-out;
- strata: nested in k8_f20 (displacement ≥ max(8·s₀, 20 bp)), case prior-60 s candidate bucket, and first recovery sustained 10 s.

**Matching adequacy and dependence:**
- standardized mean differences of the matching covariates;
- matched-vs-unmatched case means;
- unmatched reasons;
- D2 cases sharing a D1 anchor;
- cases whose next onset falls within 61 s.

**MARKET-011 reproduction:** C0 counts are compared with the original `match()` and with the MARKET-011 review. A mismatch is flagged, not hidden.

## Decision rule (fixed now; applied mechanically by `m012.verdict`)

Minimum 20 usable C2 pairs per delay ≥ 5 s, in both the unconditional and stable comparisons; otherwise INCONCLUSIVE. Oscillation counts as dominant when at least 50% of case windows with a same-side move ≥ 5 bp reach the detection-time displaced level.

**Persistence beyond recovery is "not falsified"** only if, for a detector, all of the following hold:
- C2 shows a positive same-side 5 bp difference at delays ≥ 5 s;
- the cluster-bootstrap interval excludes 0;
- the difference persists in the stable-conditional comparison;
- it persists excluding NVDA;
- it is not carried by windows reaching the detection level.

**Otherwise the reading is one of:**
- **clustering:** the C0 difference shrinks under C1/C2;
- **within-episode oscillation:** the difference is confined to short delays or unstable windows, or detection-level returns dominate;
- **inconclusive:** too few matched or usable pairs.

Even "not falsified" remains a single-session description.

## Prohibitions

No threshold, delay or specification selection. No new acquisition, broker access, orders or credentials. No publication of raw market data: the review contains aggregates and basis-point statistics only, and `pairs_local.jsonl.gz` stays local.
