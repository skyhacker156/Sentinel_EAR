# MARKET-005-B — Allocation-confound design and feasibility (Claude)

Sentinel Labs / Subutai / MARKET-005-B · 17 December 2026 · Offline methodological design only.

- No implementation, execution, acquisition, optimization or financial activation. Activation NONE.
- Branch `claude/market-005-b`, from `ce65163` (MARKET-004-I-C1), so the frozen code being referred to sits next to this document.
- The MARKET-004-E figures below come from the dispatch. No MARKET-004-E artifact exists in the repository, so I could not check them against the ledger.

## 1. What the frozen engine actually does (it shapes the confound)

Read from `market002/engine.py` (`step`) and `ledger.py` (`placebo_index`):

| Mechanism | Frozen behaviour | Consequence for 004-E |
|---|---|---|
| Budget hour | `block = (p − session_start) // 3600 s`, so hours run from **09:30**: [10:05–10:30), [10:30–11:30), … [15:30–15:54:30] | This gives **seven** budgets. 3 observers × 7 × K = 6 = **126**: every budget was filled. |
| Qualification count | 15 consecutive top-5 seconds; the count **does not reset** at budget renewal | At each :30 renewal, symbols that are already qualified are candidates in the first second. This is the mechanism behind "exhausted within ~5 minutes". |
| Issue rule | At each second, issue qualified candidates in score order until the budget, the cap of 5 open, or the 300-second per-symbol cooldown binds | Several alerts can issue **in the same second**, so outcome windows overlap heavily. |
| Placebo | Same second; uniform over symbols that are **eligible and not alerted by any observer at that second** (`sha256(date|seed|seq)`) | The placebo matches on time but is **composition-biased by construction**: it is drawn from the symbols the scores rejected. |
| Score | S_A = \|m5\| − spread_bp + ln(1 + n5/Bn) (± Δρ) | The −spread term pushes selection toward tight-spread moments. Wider-spread moments land in the placebo pool. |

**Implication.** The 004-E placebo already controls for time-of-day exactly. The selected-versus-placebo gap (7.80 bp against 15.87 bp) therefore cannot be a timing artifact *within* a pair. It can only come from **which symbols and spread states each leg contains** at those times.

First-qualified allocation enters through a different route. It decides *which seconds* are sampled: the first minutes after renewal, when qualification is stale and many decisions fall in the same second. That can change the gap's size and its precision. The two questions are separate, and the design keeps them separate.

**Arithmetic notes:**
- 102/126 complete pairs means 24 missing (**19.0%**), just under the 20% gate limit.
- 004-E is retrospective (RETROSPECTIVE_EXPLORATORY), not prospective evidence. If it is a single session it is far below the gate of 20 sessions and 200 discordant decisions.
- **Confirmation needed: how many sessions does the sealed archive hold?**

## 2. Questions and hypotheses (fixed before any replay)

**Q.** Does first-qualified allocation, rather than observer scoring, produce the observed selected-versus-placebo gap?

**Competing explanations,** each with what it predicts:

| ID | Explanation | Predicts |
|---|---|---|
| H-T (timing) | Post-renewal seconds are unrepresentative | Gap changes from A to B to C |
| H-S (spread) | −spread selects tight-spread moments; wide spread inflates placebo midpoint moves | Gap shrinks within spread strata, in every arm |
| H-C (composition) | Placebo pool over-represents TSLA/NVDA | Gap shrinks after symbol standardization and when TSLA/NVDA are left out, in every arm |
| H-F (freshness) | The 2-second quote-age rule makes frequently quoted symbols eligible more often (open blocker B1) | Eligibility share differs by symbol; arm D shows it |
| H-G (genuine) | Scores pick low-continuation moments | Gap persists after standardization, in every arm, including C |

## 3. Arms (one sealed archive; only the allocation rule varies)

All arms share, unchanged:
- the scorer, the 15-second qualification rule, eligibility from 10:05, 2-second freshness, κ, the 15:54:30 admissibility limit;
- cap 5 open, 300-second cooldown, ℓ ∈ {30, 60}, outcomes M (primary) and SA, the O2 fee scenarios;
- the frozen same-second placebo rule, with the placebo pool computed inside each arm's own replay.

Budget per 60-minute session-hour stays at **K = 6** in A, B and C, so the total opportunity budget is the same.

| Arm | Allocation rule | Isolates |
|---|---|---|
| **A** First-qualified (existing) | The frozen rule. The replay must reproduce the 004-E ledger **byte for byte** | Baseline |
| **B** Distributed 10-minute | Each session-hour has six 10-minute blocks from 09:30, with one slot per block. The first qualified candidate (top score) in the block takes the slot. Unused slots **do not carry over**. The 10:05–10:10 block is partial; noted, not adjusted | A vs B: **concentration** of decisions, same first-qualified logic |
| **C** Exogenous random timing | In each 10-minute block, one decision time drawn uniformly from the eligible seconds by `sha256(date|seed|"C"|block)`. These common random numbers are shared by all three observers. At that second, the top-scored qualified, non-cooling, non-open symbol is selected. If none exists, the decision is recorded as **NO_OPPORTUNITY**, never redrawn | B vs C: **endogenous timing** within the block. A vs C: total allocation effect |
| **D** Unrestricted diagnostics | No budget and no cap; cooldown and qualification frozen. Logs every qualification episode (a contiguous qualified run) with score, symbol, spread, quote age and outcomes | **Opportunity supply.** Diagnostic only, never entered into the evidence gate |

B and C share a block structure on purpose. The ladder A → B → C changes one factor per step.

The block length (10 minutes) and K are taken as given by the dispatch. **Nothing is tuned.** No alternative block lengths, seeds or cutoffs will be searched.

## 4. Estimands

**Primary,** per observer, at ℓ = 30, outcome M, complete pairs only:

> Δ_arm = Σ_s w_s · mean(M_sel − M_plc | selected symbol s)

Weights w_s are **fixed equal weights over the 10 frozen symbols** with at least one pair. This is symbol-standardized, so it answers H-C.

That gives **9 primary contrasts** (3 observers × arms A, B, C). Each is reported with its unstandardized counterpart. The arm differences (Δ_B − Δ_A, Δ_C − Δ_A, Δ_C − Δ_B) are the confound test. Holm adjustment is applied across the 9 primary contrasts; everything else is descriptive.

**Secondary** (descriptive):
- ℓ = 60;
- outcome SA;
- O2 net of fees at 0, 1 and 2 cents per side, as recorded and not re-optimized;
- per-symbol differences;
- leave-out-TSLA, leave-out-NVDA, leave-out-both.

## 5. Confounder handling

1. **Missingness** (19% in 004-E).
   - Tabulate by cause, separately for the selected and placebo legs: stale quote at the outcome, admissibility, κ correction, halt, end of session.
   - Break it down by arm, observer, symbol and session-hour.
   - Gate condition: the selected-versus-placebo missing gap must be ≤ 5 pp.
   - Primary analysis keeps a pair only when both legs are complete.
   - Sensitivity: worst-case/best-case bounds, filling missing outcomes with the observed per-symbol 5th/95th percentile of M.
   - If the bounds include 0, the conclusion is reported as missingness-limited.

2. **Symbol composition.**
   - Primary estimand is symbol-standardized (§4).
   - Report the per-symbol selection and placebo shares for each arm.
   - Diagnostic only, not a frozen outcome: M divided by the symbol's 30-minute realized volatility before the decision, computed only from data before p.

3. **Spread.**
   - Spread_bp at the decision second is recorded for both legs. The selected leg's spread is already in the ALERT record; the placebo's comes from the score log.
   - Stratify by **pooled tertiles of decision-time spread**, fixed from all arms' decision-time spreads **before any outcome is read**. Report Δ within each stratum, plus a within-symbol-and-spread-tertile matched contrast.
   - Mechanical component: report the share of M occurring while spread changed versus while it was unchanged.
   - The 004-E restriction cutoffs are not known here. **Confirmation needed: should they be reused?** If not, the tertiles stand.

4. **Overlapping observations.**
   - Report the number of decisions per same second and the maximum concurrent outcome windows.
   - Inference clusters on **session × session-hour**: block bootstrap, and randomization inference by redrawing placebos with 1,000 reseeds under the frozen pool rule.
   - With fewer than about 20 clusters, which is the case for one session (7 clusters), **no p-values are interpreted**. Estimates are reported with the reseed distribution only.
   - Sensitivity: a non-overlapping subset, thinned identically on both legs (earliest first, at pair level).

5. **Unequal opportunity availability.**
   - Arm D gives the qualified-episode supply per block and symbol.
   - Report the NO_OPPORTUNITY rate for C and unfilled slots for B.
   - Cross-arm comparisons are restricted to **common support**: blocks where every arm has at least one decision. Results are also reported on the full set.

6. **Temporal selection bias.**
   - Within pairs, timing is exactly matched by the frozen placebo.
   - Across arms, report Δ by minutes since renewal (0–5, 5–30, 30–60) and by session-hour.
   - Diagnostic placebo **P-sym**, not frozen: same symbol, uniform eligible second in the same 10-minute block, excluding ±300 s around the decision. It separates symbol effects from time effects.
   - The time distributions of D-episodes and A-decisions show how unrepresentative post-renewal sampling is.

## 6. Decision rules (pre-registered; all outputs labelled RETROSPECTIVE_EXPLORATORY)

| Pattern | Reading |
|---|---|
| Standardized Δ ≈ 0 in all arms, while unstandardized Δ < 0 | **Composition confound** (H-C/H-S). The 004-E gap is a placebo-pool artifact, not allocation. |
| Δ_A < 0 but Δ_C and Δ_B ≈ 0 after standardization | **Allocation confound** (H-T) supported |
| Δ < 0 in A, B and C after standardization and spread matching | Gap is **not explained** by allocation or composition (H-G remains) |
| Spread-stratum Δ ≈ 0 but pooled Δ < 0 | **Spread confound** (H-S) |
| Bounds include 0, or fewer than 20 clusters | **INCONCLUSIVE**: report descriptives only |

None of these readings authorizes a change to scores, thresholds, budgets or the placebo rule. Any proposed change would need a new dispatch and fresh data.

## 7. Feasibility

**Data.** The founder-local sealed archive is sufficient: quotes and trades give scores, spread, quote age and outcomes. No new acquisition is needed.

**Implementation route,** for a future dispatch:
1. Replay the frozen engine **once** in a logging mode that writes the per-second scores, eligibility and qualification state it already computes (`score_log`, `qual_log`).
2. Derive A, B and C allocations from that log with a separate allocator that reproduces the cap, cooldown, budget and placebo rules.
3. Engine, fixture, ledger and m001 files stay hash-identical.

**Acceptance gate:** the allocator's arm A must reproduce the 004-E ledger hash exactly before B, C or D are read.

**Compute.**
- One engine pass per session, about the 004-E cost: the synthetic benchmark was 4.8 s and 422 MB for 355k records; real sessions are extrapolated at 0.7–4 GB.
- Allocators and outcome lookups are linear in the log: about 21k seconds × 10 symbols × 3 observers ≈ 0.6M rows per session.
- 1,000 placebo reseeds need outcome lookups only, so they take minutes.
- Verification re-derives (the MARKET-004-I-C1 binding).

**Tests,** synthetic only:
- A-reproduction;
- B never issues more than 1 per block;
- C's times are seed-reproducible and identical across observers;
- NO_OPPORTUNITY is never redrawn;
- spread tertiles are fixed before outcomes are read;
- D excluded from the gate.

## 8. Open items before implementation

1. Number of sessions in the sealed archive.
2. 004-E spread-restriction cutoffs, and whether they should be reused.
3. Whether the 004-E ledger and report are in the founder's archive, for the A-reproduction gate.
4. Blocker B1 (2-second freshness against event-driven IEX quotes) is unresolved. H-F makes it a candidate *cause* of symbol composition, not just a nuisance.
5. A single session cannot reach the evidence gate. Ending in INCONCLUSIVE is the expected result at current data volume.
