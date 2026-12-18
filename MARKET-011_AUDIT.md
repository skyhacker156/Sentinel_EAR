# MARKET-011 — Independent methodological audit (Claude, for MARKET-012)

Audited:
- `reference/market011_local.py` (SHA-256 `1d57b9a9…d5c0`, identical to the founder's script);
- `MARKET011_review.json` (SHA-256 `428a2d98…066f`);
- the MARKET-008 code at `2249ae4`.

This is a code and design audit: I have not seen the archive. The MARKET-012 runner re-checks the code findings on the real data (C0 reproduction).

## Verdict

The **code does what it states**. The **comparison has two material design defects** for the claim that "instability persists beyond observable recovery" (F1, F2). The MARKET-011 association is a valid description of *quote behaviour after a first recovery compared with quiet periods*. As designed, it cannot separate persistence after recovery from (a) ordinary short-horizon clustering of quote instability, or (b) continued oscillation within the same episode.

MARKET-012 corrects the comparison (C1/C2 controls, delay curve, stability conditioning) and keeps MARKET-011 as reference C0. **Persistence should not be interpreted from MARKET-011 alone.**

## Findings

| # | Severity | Finding | MARKET-012 correction |
|---|---|---|---|
| F1 | **Material (design)** | **Quiet-control selection.** The control pool excludes any anchor with a primary widening candidate (D1 or D2, unsuppressed) in the preceding 60 s, including the anchor itself. Every case is, by construction, seconds after such a candidate. The contrast is therefore "recent instability vs. none in 60 s", which short-horizon volatility clustering alone would produce. Matching on the prior 5 s update count does not repair this: the case count includes the disturbance's own updates, and prior volatility is not matched. | C1: no restriction on prior detections. C2: matched on prior-60 s candidate bucket, prior-5 s activity, prior-60 s spread excursion and midpoint range. C0 kept as reference. |
| F2 | **Material (interpretation)** | **"Recovery" is MARKET-008's *first* recovery, a single quote update.** The 1 s window that follows cannot tell continued oscillation inside the same episode (the side flickering back to its displaced level) from new instability after recovery. MARKET-008 already records repeated displacement after first recovery and sustained (10 s) recovery; MARKET-011 used neither. | Delays 0–60 s, re-anchored at the current quote. Results conditional on the same side remaining continuously stable. A stratum by whether the first recovery was itself sustained 10 s. A "reached detection level" oscillation indicator. |
| F3 | Moderate | **Recovery-conditioned case set, exclusions not reported.** Events with no first recovery within 300 s, and motivating-window events, are dropped. The review reports only the recovered count (451 D1, 530 D2), not how many events were excluded. | Exclusions counted. A detection-anchored curve (r + d) as a case-side sensitivity that does not condition on recovery. |
| F4 | Moderate | **Unmatched cases dropped without comparison.** D1: 54 of 451 (12.0%); D2: 57 of 530 (10.8%). Their characteristics are not compared with the matched cases. | Unmatched counts and reasons; matched-vs-unmatched case feature means; standardized differences of matching covariates. |
| F5 | Moderate | **Dependence not addressed.** D1 and D2 largely describe the same disturbances, so they are not two replications. Pairs are treated as independent. NVDA is 37.8% (D1) and 41.4% (D2) of pairs. No uncertainty is reported, and everything comes from one session. | Effective events, MARKET-008 clusters and symbols; cluster bootstrap (1,000 resamples, fixed seed); count of D2 cases sharing a D1 anchor; per-symbol results and leave-NVDA-out. |
| F6 | Minor | **Mean deltas are tail-driven.** Example: QQQ D1 has a median case peak of 1.75 bp but a mean paired delta of 21.8 bp. AMD, META and SPY have n ≤ 4. | Rates and medians reported; means not used. |
| F7 | Minor | **No delay structure.** One 1 s window at the recovery instant, so decay cannot be assessed. | Eight fixed delays; unconditional and stable-conditional curves. |

**Checked and found sound:**
- Integer recovery timestamps survive the float round-trip.
- Control windows end before the case onset (u < r − 1 s), so there is no contamination at 1 s.
- Controls are spaced and not reused.
- Motivating exclusions are applied.
- At delay 0 the anchors are update times, so the anchor quote stays fresh through the 1 s window.

MARKET-012's C0 pairs reproduce the original `match()` exactly on synthetic data (test). On the real session, the runner compares them with the original function and with the review counts: D1 397/289/116 and 387/280/107; D2 473/372/134 and 464/366/132.

## Interpretation rule carried into MARKET-012

The persistence interpretation survives falsification only if, at delays beyond the episode, three things hold:
1. a positive case-minus-control difference remains against C2 (prior-instability-matched controls);
2. it holds conditional on the same side remaining stable;
3. it is not concentrated in NVDA or in windows that return to the detection-time displaced level.

Anything less is reported as clustering or within-episode oscillation, not persistence. One session supports no claim beyond description.
