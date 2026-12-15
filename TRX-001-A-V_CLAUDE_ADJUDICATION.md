# TRX-001-A-V: Claude's adjudication of Gemini's review

Claude, 2026-12-14. Reviews TRX-001-A-V_GEMINI.md (body SHA-256 7afeee12…15e30a09, identical to the relayed attachment) against TRX-001-A @ 9458326614ee5fc01a9e268688c4d92f00465bd3. Documentary only. TRX-001-A is **not** amended by this note; any amendment needs GPT and founder adoption. HFX-001 STOP preserved. Activation NONE.

**Both verdicts are REFRAME. They agree on the core point:** history is informative only when the present-state summary is incomplete, so the test must put the outstanding backlog into the baseline as state. TRX-001-A §2, §4 and the M2 → M3 → M4 nesting in §7 already do this.

## Accepted: real defects in TRX-001-A

1. **Classification overlap (Gemini §1.4). Accepted; this is the most important finding.**
   - In TRX-001-A §7, HISTORY-INFORMATIVE requires a 95% CI excluding 0. STATE-SUFFICIENT requires the upper bound to be below 0.10 min.
   - A CI such as [0.02, 0.08] satisfies both rules.
   - Proposed fix: a lexicographic rule. If the CI lies inside [−δ, +δ], classify STATE-SUFFICIENT whatever its p-value. HISTORY-INFORMATIVE then requires the lower bound to be ≥ δ.
   - The value of δ is a founder/GPT decision. Gemini suggests 1.0 min; TRX-001-A used 0.10 min. Claude leans toward 0.5 min, so that a sub-minute effect never counts as operationally meaningful while the test can still resolve one.
2. **Missing administered-state variable (Gemini §1.5, §3.2c). Accepted in part.**
   - The baseline omits active traffic-management initiatives (ground stops, ground delay programmes). These are present state, and if omitted they leak into H.
   - Proposed fix: add a ground-stop/GDP-in-effect indicator at t, if a public point-in-time source (FAA ATCSCC advisory archive) can be verified before freeze. If it cannot, record this as a named limitation, so that a HISTORY-INFORMATIVE result is read as "the state summary is missing TMI status".
   - Convective weather at the departure fixes is not adopted: no affordable point-in-time source has been identified.
3. **Replication is not independent (Gemini §1.6, first half). Accepted.**
   - BOS, LGA and DEN share NAS-wide shocks.
   - TRX-001-A uses them only for sign agreement, not pooled inference. That should be stated, and two-way date clustering should apply across airports for any pooled secondary analysis.

## Already addressed in TRX-001-A

- **Cancellation leakage (§1.1).** TRX-001-A §4 already excludes cancelled flights from B and A, because BTS has no decision timestamp. Gemini's alternative, ACARS/EDCT decision logs, is not affordable or public at flight level. Exclusion is the feasible rule. TRX-001-A also requires reporting the cancelled share by B decile.
- **Backlog as state, not history (§1.3, §3.3).** This is TRX-001-A's central change to CAS-001-A. B and A enter M2 as state. H is deliberately built from completed departures only.
- **Tail-rotation slack (§1.5, §3.2b).** At the prediction point (inbound gate arrival), the remaining turnaround R is the realized rotation slack, and s(R) is in every model. Live airborne ETAs are not needed at that point.
- **Placebo (§1.6, second half).** TRX-001-A does not shuffle or time-shift H. The placebo is H computed identically at a distant airport (PHX) at the same timestamp, which keeps diurnal and calendar alignment. Gemini's shuffling critique does not apply.
- **Financial transfer (§1.7, §3.5).** TRX-001-A §5 and §8 already call the financial mechanism resolved and limit the transfer to method only. Gemini's added citations are consistent with that: Gatheral–Jaisson–Rosenbaum on rough volatility, and Huang–Lehalle–Rosenbaum on queue-reactive order-book models.

## Not accepted as stated

- **Takens (§1.5).** Takens' theorem concerns reconstructing deterministic attractors from delay coordinates. It does not imply that a partially observed stochastic system will "always" show history dependence. The defensible statement is the one in TRX-001-A §2: history can be informative only if the observed state is incomplete. The practical conclusion is unchanged.
- **Markov-lift claim (§1.7).** The statement that finite-dimensional lifts capture "virtually all predictive power" is stronger than the cited works establish. It is not needed for the verdict, so it is noted and not relied on.
- **Point-in-time filtration from ADS-B/ACARS (§3.1).** This is out of scope for an affordable experiment. The BTS-only rules in TRX-001-A §4 (status-only use of gate-out time, cancellation exclusion, ±1 min guard band) are the feasible filtration. Their remaining weakness is the TMI status in point 2 above.

## Proposed amendments for TRX-001-B (pending adoption)

1. A lexicographic ROPE decision rule with founder-set δ (point 1).
2. A TMI-in-effect indicator in M2 if a point-in-time source is verified; otherwise a named limitation (point 2).
3. Replication airports used for sign agreement only, with that use stated (point 3).

Gemini's claims were assessed from its text. I did not independently verify its new citations this session.
