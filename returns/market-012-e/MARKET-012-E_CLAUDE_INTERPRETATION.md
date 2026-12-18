# MARKET-012-E — Interpretation of the founder run (Claude)

**Inputs.** `MARKET012_review.json` (SHA-256 `666af4a8…1555136`) and `MARKET012_REVIEW.md` (SHA-256 `0ac3f5aa…9329865`). The run's manifest is `5a834c6d…f89c81`, matching the launcher check at commit `5bfb616`. Both files hold aggregates only; no prices appear in the JSON.

**Status.** Retrospective exploratory. One IEX session, top of book only. Activation NONE; HFX-001 economic STOP stands.

## Integrity

MARKET-011 is reproduced exactly for both detectors:
- D1: 397/289/116 and 387/280/107;
- D2: 473/372/134 and 464/366/132.

The new comparisons therefore start from the same base as MARKET-011.

## Protocol verdict

**D1 and D2: INCONCLUSIVE.** The trigger was fewer than 20 *stable-conditional* C2 pairs at delays ≥ 5 s. The unconditional C2 comparisons have 235–271 pairs at every delay.

Every other criterion that could be evaluated **fails** for both detectors:
- long-delay differences are not all positive;
- the cluster-bootstrap intervals do not exclude zero at all long delays;
- the excluding-NVDA differences are not all positive;
- the excess is carried by returns to the detection-time level.

Had stable pairs been sufficient, the rule would have returned PERSISTENCE_NOT_SUPPORTED.

**A protocol weakness, acknowledged and not changed after the fact.** The stability tolerance, max(anchor spread, $0.01) held continuously, is too strict for multi-second horizons on these symbols. By 5 s almost no pairs qualify: in C2, 234/243 (D1) and 266/270 (D2) are excluded. The review records exclusions per pair, not separately for cases and controls. The stable arm was therefore uninformative by design; that was my specification error, not a property of the data.

## Findings (same-side outward ≥ 5 bp within 1 s, C2 unless stated)

1. **Quiet-control selection inflated MARKET-011.** At delay 0 the case-minus-control difference falls from C0 to C1/C2:
   - D1: 43.6 → 35.3 / 32.7 pp;
   - D2: 50.3 → 38.1 / 39.1 pp.

   The control rate rises from about 29% to 38–42%. Roughly a quarter of the instant effect came from choosing quiet controls.
2. **The excess decays within seconds.**

   | Delay | D1 | D2 |
   |---|---|---|
   | 0 s | 32.7 pp | 39.1 pp |
   | 0.1 s | 19.1 | 22.9 |
   | 1 s | 17.9 | 18.3 |
   | 5 s | 9.1 [1.2, 17.6] | 6.3 [−1.9, 13.7] |
   | 10 s | 10.5 [2.1, 18.6] | 1.9 [−5.2, 9.0] |
   | 30 s | 3.8 (interval includes 0) | 3.0 (interval includes 0) |
   | 60 s | −3.0 | −4.5 |

   C1 gives the same shape.
3. **The excess is oscillation back to the disturbed price.** Of case windows with a same-side move ≥ 5 bp, the share whose same side returns to the detection-time displaced price is:
   - delay 0: 183/191 (D1), 228/231 (D2);
   - delay 5 s: 73/82, 95/100.

   The displaced side alternates between its normal and disturbed levels. This describes the quote only; it implies nothing about who placed which order or why.
4. **First recovery is almost never sustained.** Exactly 1 case per detector has a first recovery that holds 10 s (stratum `first_recovery_sustained_10s`; C0 and C1, both detectors). The episodes continue past "recovery". This confirms audit finding F2: MARKET-011 measured within-episode behaviour, not behaviour after recovery.
5. **The disturbance is one-sided.**
   - At delay 0, the opposite side moves outward **less** often than in controls: −12.5 (D1) and −13.7 pp (D2) in C2; C1 similar.
   - Midpoint and spread excesses track the displaced side: delay 0 midpoint +22.6 (D1) and +23.6 (D2); spread +20.6 and +19.7 pp. By 10–30 s both are near 0.
6. **The recovery instant is not special after the first window.** The detection-anchored difference is strongly negative at delay 0 (−37.7, −40.5; the quote is already displaced). From 0.1 s on it runs close to the recovery-anchored curve. This fits episode-level clustering, not a recovery-specific effect.
7. **Matching quality and representativeness.**
   - C2 balance is excellent: all standardized differences are ≤ 0.1, none above 0.093.
   - Only 257/451 (D1) and 284/530 (D2) cases matched. Matched cases are higher-activity, tighter-spread and dominated by NVDA (161/257 and 192/284).
   - C2's unmatched-reason labels record the *last* criterion that failed during the backward scan, not the primary cause, so `no_same_dollar_spread` overstates that cause. This is a reporting limitation.
   - C0 at long delays loses 88–201 controls to case-onset contamination. C1/C2 avoid this by design.
8. **Dependence.** 200 of 530 D2 cases share a D1 anchor second, so D1 and D2 are not two replications. Effective clusters are close to events, because clusters merge only across symbols within 5 s.

## Conclusion

The MARKET-011 association is explained, on this session, mainly by **within-episode, one-sided oscillation of the IEX displayed quote** between its normal and disturbed price levels, plus **quiet-control selection**. There is no evidence that instability persists beyond observable recovery. Sustained recovery itself almost never occurs within 300 s of these episodes, so this session cannot test "beyond recovery" as posed.

Under the closing rule agreed before the run (INCONCLUSIVE goes to stop or confirmation, not redesign), this closes the single-session line. Any future question should be posed as a pre-registered test on new sessions, ideally with consolidated quotes, and only if there is a reason beyond curiosity to pay for it.
