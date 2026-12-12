# PRED-002-PRE — Claude return (supplemental historical reference: Albatross)

**Status: hypothesis provenance only. No evidence, no test, no authorization.**
PRED-001A STOP (`claude/pred-001a-v` @ `ae58044db305d5cce4bf89aa634e5b6d807fe5c9`) is preserved. All historical holds are unchanged. No implementation, acquisition, optimization or financial execution.

**Consolidation note:** no prior PRED-002-PRE return or PRED-002 file or commit exists on any Sentinel_EAR branch as of this commit. This file therefore *opens* the PRED-002-PRE return. If GPT holds an unpublished PRED-002 feasibility assessment, it should be merged into this file rather than kept in parallel.

## Source

- `skyhacker156/Sentinel_Hub` @ `427a1bf25fbd08d49e2bd059bd3ba882c04ad6b6`, `s3/albatross.md`, 26,744 bytes. The document is dated November 23, 2025, and its classification line reads "Founder Doctrine".
- The file is a captured shell transcript (a heredoc plus `cat`), so its content appears twice. It is a narrative doctrine document, not a study. It contains **no data, no method, no measured results and no operational definitions** for its terms.
- Static review only. Nothing in it was computed or reproduced.

## Excluded (as instructed, with reason)

- Financial projections ($200 → $10K in 3 days, $50–100M/year, $2–5B/year, 40–60 bp per cycle): unsupported by any data in the corpus, and contradicted by BB-004 FINAL, ORC-001 and HALF-LIFE-001.
- Vaporization, invisibility and "ghost mode": not market-observable hypotheses.
- Scale invariance, cross-domain universality (grids, aviation, robotics, quantum) and "cannot be replicated" claims: assertions, not testable concepts within PRED-002 scope.
- "70%+ edge" and any guaranteed predictive advantage.

## Extracted empirically testable concepts

Each concept is restated as an observable, falsifiable proposition. Here, "pressure" means only something computable from public trades and quotes, for example signed aggressor notional per window. The document's own terms (Transfer Entropy, Shadow Momentum, V(t), coherence, clarity state) are **undefined in the source**. Mapping them to these observables is Claude's proposal and is not given by the source.

1. **Pressure inheritance (carry).** Signed aggressor flow in window *k* is positively correlated with flow in window *k+1*.
   *Caveat:* order-flow persistence is already well documented in microstructure research and is largely absorbed by price impact. Persistence of flow alone is therefore **not** evidence of predictable returns. The testable question is whether inherited flow predicts the *forward mid return* beyond what is already in price.
2. **Hallway stabilization.** A period in which the dispersion of the pressure measure (or short-horizon realized volatility) declines while its sign stays constant, followed by a period of more persistent directional return than the unconditional rate.
   This is testable only once "Hallway entry" and "Hallway collapse" are given numeric, causal definitions frozen in advance (window, dispersion statistic, threshold, minimum duration). The source gives none.
3. **Glide duration.** The run length of same-sign pressure regimes, and specifically whether the hazard of a sign flip *declines* with regime age (duration dependence).
   This is testable as a survival analysis of run lengths against a null that preserves the measure's own autocorrelation, such as a block shuffle or fitted AR surrogate. A plain shuffle would be too easy a null.
4. **Pressure deterioration ("V(t) ≤ 0").** A decline in pressure magnitude (deceleration) precedes the end of directional drift *before* the pressure sign itself flips.
   This is testable as conditional forward return given pressure level × sign of its causal slope.

## Does temporal evolution offer a defensible hypothesis beyond instantaneous imbalance and momentum?

**Yes, as a research question. It is not supported as a claim.** The defensible form is incremental and nested:

> H₀: conditional on instantaneous imbalance at t and trailing return at t, the *age*, *stability* and *slope* of the pressure measure carry no additional information about the forward mid return over a fixed horizon.
> H₁: at least one of {regime age, dispersion decline, slope} improves out-of-sample sign or magnitude prediction over the two-baseline model, with the direction stated in advance.

This form is defensible because it asks a different question from PRED-001A, which tested only levels. It also guards against the three ways the document's narrative can mislead:
- **Collinearity.** Persistent flow, trailing return and regime age move together. Only a nested comparison against both baselines can separate them.
- **Mechanical deceleration.** Flow mean-reverts, so "deterioration" will often precede flat returns by construction. The null must preserve the measure's own dynamics.
- **Construct.** As established in PRED-001A-V, ticker top-of-book size is post-trade and trade-driven. A displayed-liquidity version of these concepts needs a continuous quote channel. The aggressor-flow version does not.

## Prior evidence in this corpus that bears on the operational claims

- The doctrine says entry and exit are "not timing-critical" and that a flip is "instant". HALF-LIFE-001 (GPT-computed, unreproduced) found profitable exit snapshots spanned about 1 s, with no profitable full-quantity exit 5–30 s after exit onset. That is evidence *against* timing-insensitivity on the tested data.
- BB-004 FINAL and PRED-001A-V: no predictive, anticipatory or economic advantage was demonstrated from level features.
- None of these test temporal evolution, so they neither confirm nor refute H₁.

## Feasibility on existing data

- **OP01 cannot test these concepts.** It is one 897 s recording with 14 one-minute decision points. The doctrine places glides 5–60 minutes after Hallway collapse, which is longer than the entire recording. Run-length and hazard estimates need many complete regimes.
- **No existing Sentinel_EAR recording is long enough.** The longest authorized design is ORC-002 at 900 s, and its R1 was keepalive-limited. A test of H₁ would need multi-hour recordings, which require **separately authorized acquisition and code**. Neither is proposed or authorized here.
- **OP01 may be used only as development data** for writing and debugging causal definitions. It must not be used to choose thresholds that are then "validated", which would repeat the PRED-001A selection problem.

## Minimum pre-registration content if PRED-002 proceeds (founder decision)

1. Pressure measure: an exact formula from public trades; the window; the symbol set with direction stated for every symbol.
2. Causal definitions of Hallway entry and collapse, regime age, and slope, all frozen before any new data.
3. Baselines: always-up/drift, instantaneous imbalance only, trailing return only, and imbalance plus return combined.
4. Outcome horizon(s), neutral band, abstention and missingness rules (carried over from BB-004-P and PRED-001A practice).
5. A null that preserves the pressure measure's autocorrelation.
6. Sample size fixed in advance from a power calculation; no result-driven stopping; one primary test plus labelled secondaries with stated multiplicity correction.
7. All recordings must start after the freeze commit.

## Next action

This is a founder decision: whether PRED-002 should be drafted as the nested temporal-evolution hypothesis above. If yes, GPT drafts definitions; Claude reviews them for causality and testability; nothing runs until acquisition is separately authorized.
