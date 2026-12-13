# Subutai | CCR-001-B-C2 | Conditional continuation and reversal after abnormal BTC-USD moves | FROZEN PROTOCOL | Claude

**Verdict: FREEZE.** This document is the protocol. Freezing it does not authorize execution. Execution gates are in §1.

Correction C2 of CCR-001-B-C1 @ 9008c4c805fe1adc2781be7ffb139ffd07109c05 (SHA-256 014c0cdfcde72839fdac35de8cd761ed85ea74831db79713f0d502c51435cc3b). C2 changes only the causal event-selection rules (§3 eligibility wording, §4, the §6 counts, the §5 placebo exclusion) and adds §14. Everything else is unchanged from C1. The C2 request text was not available to Claude on any branch or in the chat, so the defect is derived from the frozen text and stated in §14 for GPT to confirm.

Prior: correction C1 of CCR-001-B @ 0c4d012eabc54d4bc2d292210950c0ac79923c75 (CCR-001-B.md SHA-256 c16edf7b233927808d350eaa8bf2ca9fd54941fe4b37e5779971bed57afe04fc). Founder G1 narrow research exception accepted for Part I; the HFX-001 economic STOP is preserved, so Part II stays descriptive only. C1 changes only §3, the empty-group rules in §5–§7 and §9, and §13. Every other definition is unchanged from CCR-001-B.

Original parent candidate: CCR-001-A @ 2269306b664534b083331dcb7a9008190bc9cd77. CCR-001-A is superseded wherever this document differs; §12 lists every change. No data was acquired or examined. Activation NONE. All holds preserved. Inputs to the GPT review were the four findings as relayed in the CCR-001-B dispatch. The review itself is not published in the repository.

## 1. Execution gates (all required, in order)
- **G1 (founder):** a ruling that the HFX-001 STOP consequence does not bar Part I.
  - What the consequence says: "stop selector and complexity research on BTC/USD at these horizons and this assumed cost". Source: Ripeness `claude/hfx001-protocol` @ 90215c848a36fd124dde21333fa5d6e44bf64367, `HFX001_PROTOCOL.md` and `HFX001_RESULT.md`. HFX-001 is "not yet adopted", pending independent recomputation.
  - Part I is gross, directional research with no assumed cost. Part II is descriptive only and cannot produce an economic admission while HFX-001 stands. If the founder rules that Part I falls within the consequence: **STOP**, with no acquisition.
- **G2:** authorization of the public candle acquisition in §2.
- **G3:** an implementation that follows this text exactly, independently verified by a party other than its author, before any data is opened.

## 2. Data, boundaries and warm-up
- **Source:** Coinbase Exchange public candles for BTC-USD, granularity 900 s, UTC-aligned (:00, :15, :30, :45). No keys.
- **Acquisition span:** 2016-12-01T00:00:00Z ≤ candle start < 2026-01-02T01:00:00Z, about 319k candles in about 1,065 requests. Each response's raw bytes are hashed into a manifest at acquisition time.
- **Warm-up:** 2016-12-01 to 2016-12-31 supplies σ only. No events are formed from it.
- **Periods** (assigned by event time t, the close time of the event hour):
  - **Replication (descriptive):** 2017-01-01T00:00Z ≤ t < 2022-01-01T00:00Z.
  - **Confirmatory:** 2022-01-01T00:00Z ≤ t < 2026-01-01T00:00Z. Exits may extend to 2026-01-02T00:30Z.
- **Why 2026 is excluded:** Sentinel already exposed 2026 BTC data (E21/E22 from 2026-07 to 2026-10; HFX-001 from 2026-09 to 2026-11), and excluding the year keeps the confirmatory window fixed and clear of those exposures.
- **Processing:** one continuous chronological pass over the whole span. Cooldown state carries across period boundaries.

## 3. Candle validity and missing data (no imputation, no substitution)
- **Valid candle:** present in the response, with finite O, H, L, C > 0; H ≥ max(O, C); L ≤ min(O, C); volume > 0. Anything else counts as missing.
- **Duplicate start times:** if any start time appears twice with differing values, **STOP** (acquisition integrity). Identical duplicates are collapsed and counted.
- **Timestamp convention (C1).** Every hourly quantity is labelled by its **actual closing time** τ, a whole UTC hour (HH:00:00Z). Candle k is labelled by its start s_k and covers [s_k, s_k + 15 min).
- **Hour close:** C(τ) is the close of the candle starting at τ − 15 min. That is the last trade in [τ − 15 min, τ), so it is known at τ.
- **Hourly return:** r(τ) = ln(C(τ) / C(τ − 1 h)), labelled τ. It is defined only if both candles are valid. It uses trades up to, but not including, τ.
- **Event time:** t is a whole UTC hour τ. "r_t" means r(τ = t).
- **Scale (C1, 720 returns):** σ_t is the sample SD (ddof = 1) of the defined r(τ) for τ ∈ {t − 720 h, t − 719 h, …, t − 1 h}. That is exactly 720 hourly returns, closing times t − 720 h through t − 1 h inclusive, written as the closed interval [t − 720 h, t − 1 h]. CCR-001-B's half-open (t − 720 h, t − 1 h] held only 719 and is superseded.
  - σ_t is **defined** only if at least 648 of the 720 (90%) are defined **and** σ_t > 0. Otherwise hour t is ineligible.
  - r(t) itself is never part of σ_t.
- **Causal alignment (C1).** Each quantity, the data it uses, and when it is available:

| Quantity | Uses trades in | Last possible input time | Known at |
|---|---|---|---|
| σ_t | [t − 721 h − 15 min, t − 1 h): candles up to the one ending t − 1 h | < t − 1 h | t − 1 h |
| r(t), d, event class | [t − 1 h − 15 min, t): the candles ending t − 1 h and t | < t | t |
| Cooldown and exclusion checks | Event classes at closing times < t, or ≤ t for the abnormal-candidate check | < t | t |
| P_in | Open of the candle starting t + 15 min: the first trade at or after t + 15 min | ≥ t + 15 min | ≥ t + 15 min |
| P_out(H) | Open of the candle starting t + 15 min + H | ≥ t + 15 min + H | ≥ t + 15 min + H |

  - Every input to eligibility and direction precedes t.
  - Every outcome price comes from at or after t + 15 min.
  - The candle [t, t + 15 min) is used by nothing. It is the manual delay.
  - **Selection is fully causal (C2).** Which hours become events depends only on information available at t. The validity of later entry and exit candles decides **measurability** only, never selection or cooldown (§4).
- **Entry:** P_in is the open of the candle starting at t + 15 min, which is the manual delay.
- **Exits:** P_out(H) is the open of the candle starting at t + 15 min + H, for H ∈ {15 min, 1 h, 4 h, 24 h}.
- **Missing entry or primary exit (C2):** a selected event with a missing P_in or P_out(24 h) is **unmeasured** for all horizons. It remains selected and still drives the cooldown (§4). A missing secondary exit makes only that horizon unmeasured.
- **Coverage STOP:** missing candles exceed 1.0% of the expected count over the confirmatory span (t from 2021-12-01 through exits).

## 4. Deterministic event eligibility
Hours t are processed in ascending order. The first hour that qualifies wins.
- **Abnormal candidate:** σ_t defined, r_t defined, |r_t| ≥ 3σ_t.
- **Ordinary candidate:** σ_t defined, r_t defined, 1σ_t ≤ |r_t| < 2σ_t. Moves of 2σ to 3σ are excluded from both classes as a buffer.
- **Selected abnormal event (E-selected, C2):** an abnormal candidate with no E-selected hour in [t − 24 h, t).
- **Selected ordinary event (O-selected, C2):** an ordinary candidate with no O-selected hour in [t − 24 h, t) and **no abnormal candidate in [t − 24 h, t]**. This keeps ordinary events out of the aftermath of abnormal moves.
- **Measured events (C2):** E and O are the E-selected and O-selected hours whose P_in and P_out(24 h) are valid. Statistics use measured events only. Unmeasured selected events are counted and reported by class, sign and year. They are never replaced, and the next candidate is not promoted.
- **No look-ahead (C2):** selection and cooldown depend only on r, σ and candidate status at closing times ≤ t (§3 table). In CCR-001-B and C1, acceptance required valid future entry and exit candles. Because the cooldown keyed on *accepted* events, an earlier event dropped for a missing future candle could release the cooldown and admit a later hour. Selection could therefore depend on data availability after t. C2 removes this.
- **Direction:** d = sign(r_t), which is ±1 because r_t ≠ 0 by construction.

## 5. Part I: directional market research (confirmatory, gross, no costs)
- **Aligned gross return:** G = d × 10⁴ × ln(P_out(24 h) / P_in) bp.
- **Drift-balanced class mean:** B(X) = ½[mean(G | X, d = +1) + mean(G | X, d = −1)], for X ∈ {E, O}. A constant drift μ contributes +μ to up-events and −μ to down-events, so it cancels exactly.
- **Primary statistic:** Δ = B(E) − B(O), the incremental directional information carried by abnormality beyond an ordinary move. The test is two-sided.
  - Δ > 0: abnormal moves continue more, or reverse less, than ordinary moves.
  - Δ < 0: abnormal moves reverse more.
- **Supporting statistics, reported with CIs but not tested for the decision:** B(E) (abnormal continuation or reversal against no move) and B(O).
- **Inference:** a moving-block bootstrap with calendar months as blocks. There are 48 confirmatory months; each event and placebo point belongs to the month of its t. Resample months with replacement, 48 per replicate, 10,000 replicates, NumPy PCG64 seed 20261213. Recompute the statistic on the pooled resampled events. The percentile 95% CI uses linear interpolation (NumPy default). The bootstrap p-value is 2 × min(share of replicates ≤ 0, share ≥ 0).
- **Empty directional groups (C1), deterministic.**
  - **When a group counts as empty:** B(X) needs both sign groups (X, d = +1) and (X, d = −1). A group is empty if it has zero events. For placebo statistics, a group is empty if its total weight is zero.
  - **Statistic undefined:** if any group required by a statistic is empty, the statistic is undefined. Δ requires all four groups: E+, E−, O+, O−.
  - **Point estimates:** the §6 minimum of 20 events per sign makes an empty group impossible for the primary statistic. If any is empty anyway, **STOP**.
  - **Bootstrap replicates:** the 10,000 index draws come in fixed order from the seed. A replicate whose statistic is undefined is recorded as **invalid** and is **not redrawn or replaced**, so every valid replicate is identical across reruns.
    - The CI and p-value are computed over valid replicates only, and the invalid count is reported.
    - **Primary Δ and placebo B_pl:** more than 50 invalid replicates (0.5%) → **STOP (coverage)**.
    - **Secondary statistics:** the same rule applies, but exceeding 50 invalid replicates makes that statistic "UNDEFINED (sparse)" instead of a STOP.
- **Placebo, gross scale only (finding 1):**
  - For each accepted E, form placebo times t + 168 k h for k ∈ {±1, ±2, ±3, ±4, ±5, ±6}, which preserves the hour of day, and carry over the event's d.
  - Drop a placebo time if it is an abnormal candidate, falls within 24 h after any abnormal candidate, lies outside the confirmatory span, or has an invalid entry or exit. Placebos are formed from E-selected hours, measured or not (C2). An invalid placebo entry or exit makes only that placebo unmeasured.
  - Statistic: B_pl, the drift-balanced mean of G at placebo times, each weighted 1/(number of retained placebos for that event). It uses the same month-block bootstrap.
  - **Weighted means and emptiness (C1).**
    - Each sign's weighted mean is Σ w·G / Σ w over that sign's retained placebo points, and B_pl = ½(sign +1 mean + sign −1 mean).
    - An event with zero retained placebos contributes nothing, and its weight is never computed (no division by zero).
    - In the bootstrap, a placebo point goes with the month of its own placebo time. Its weight stays fixed at the full-sample value; it is not recomputed per replicate.
    - If either sign's total weight is zero in the point estimate, **STOP (placebo coverage)**. In a replicate, the replicate is invalid and the rule above applies.
  - Placebo inference is never combined with costs.

## 6. Part I decision (reconciled with the CIs and power in §8)
Evaluated in order:
1. **STOP (integrity or coverage)** if any of:
   - the §3 STOPs trigger;
   - n_E < 100 or n_O < 100, counting measured events;
   - unmeasured E-selected or O-selected events exceed 5% of their class (C2), which would mean missing data is affecting selection-time coverage;
   - fewer than 20 events of either sign within E or within O;
   - the placebo 95% CI for B_pl excludes 0, which indicates a construction or drift artefact.
2. **CONFIRMED** if the 95% CI for Δ excludes 0 and sign(Δ) holds in at least 3 of the 4 confirmatory calendar years. Each year's Δ is computed on that year's events. A year with fewer than 10 E events counts as disagreeing.
   - **Empty groups in a year (C1).** A year whose Δ is undefined counts as **disagreeing**. That happens when any of E+, E−, O+ or O− has zero events that year. A year whose Δ is exactly 0 also counts as disagreeing.
   - The count of agreeing years is therefore always defined over all 4 years. No year is dropped from the denominator.
3. **REGIME-DEPENDENT (not confirmed)** if the CI excludes 0 but the years disagree.
4. **BOUNDED NULL** if the CI includes 0 and lies within ±50 bp.
5. **INCONCLUSIVE** otherwise.

Every label is about historical gross direction only. None implies profit, causality, prediction of future periods, or tradability.

## 7. Part II: long-only economic applicability (descriptive only; no admission; finding 2)
- **Why long-only:** the Sentinel paper venue (Alpaca spot) cannot short. Part I's direction finding is therefore not by itself an applicable economic result.
- **Rules (fixed in advance):**
  - L-cont: buy after E with d = +1.
  - L-rev: buy after E with d = −1.
  - Both hold 24 h, entry and exit as in §3.
- **Net return:** N = 10⁴ ln(P_out/P_in) − 60 bp. That is Alpaca tier-1 taker fees on both legs (50 bp) plus a 10 bp slippage allowance. Sensitivity case: 40 bp (maker 30 + 10).
- **Baseline:** the same-hour-of-day unconditional long. Mean N over all eligible days in the confirmatory period, entering at the same UTC hour, holding 24 h, at the same cost. Each rule is reported minus the baseline (excess) and in absolute terms.
- **Reported:** n, mean, median, hit rate, and month-block bootstrap CI for N and for the excess. No hypothesis test, no decision, and no "SUPPORTED" label.
- **Empty groups (C1).** Each rule's group is single-sign.
  - **n = 0 for a rule:** report n = 0 and every statistic for that rule as undefined.
  - **Bootstrap replicates:** a replicate with an empty rule group or an empty baseline is invalid, under the §5 handling. More than 50 invalid replicates makes that CI "UNDEFINED (sparse)".
- **Economic hurdle:** 60 bp per round trip; this replaces CCR-001-A's 115 bp minimum detectable effect, which no longer applies.
- **Governance:** while the HFX-001 STOP stands, Part II cannot admit anything economic. Any economic claim needs a new prospective protocol and a founder decision.

## 8. Power (planning assumptions, not measured; finding 3)
Two-sided α = 0.05 matches the 95% CI used in §6. Power target 80%, so MDE ≈ 2.80 × SE(Δ).

| Assumption | Value |
|---|---|
| SD of G for E (volatility clustering after shocks) | about 400 bp |
| SD of G for O | about 300 bp |
| n_E | 200–400 (24 h cooldown) |
| n_O | about 1,000 (at most one per day; most days have a 1–2σ hour) |
| Month-block inflation of SE | ×1.2 |

- **Resulting SE(Δ):** about 27–36 bp, so **MDE ≈ 75–100 bp** of gross directional difference.
- **Bounded-null band:** ±50 bp, set below the MDE so that a BOUNDED NULL means the CI excludes effects at least as large as the MDE.
- **Detectability:** effects below about 75 bp are not detectable here.
- **Comparison with costs:** the 60 bp Part II cost is below the MDE, so a Part I effect at the detection limit would be economically relevant only if it carried over to long-only entry.

## 9. Secondary analyses (all descriptive, labelled exploratory)
- **Other horizons:** Δ, B(E) and B(O) at 15 min, 1 h and 4 h, with bootstrap p-values Holm-adjusted across these 3 horizons.
- **Splits:** by event sign; by tercile of σ_t, with tercile cut points from the confirmatory E events' σ_t; by calendar year.
  - **Empty groups (C1):** split cells with an empty required group are reported as undefined, under the §5 rules. Nothing is pooled across cells to fill them.
- **Replication period:** the same statistics for 2017–2021, reported separately and never used to amend anything.
- **Not permitted:** threshold grids, alternative σ windows, alternative delays, alternative venues, or any re-specification after data access. A change after access means **STOP**.

## 10. Prior exposure and overlap (finding 4)
| Item | What was exposed | Overlap with CCR | Material to confirmatory status? |
|---|---|---|---|
| Ripeness E21/E22 and E23–E29 (`E30R_PREFLIGHT.json`, `EXPERIMENT_LOG.md` @ 97b03da) | Cross-sectional selection of the symbol with the minimum preceding hourly displacement among BTC, ETH, SOL, XRP, ONDO and TRUMP; Coinbase candles; 4 h; 47 qualified windows from 2026-07-12 to 2026-10-24. E21 failed its primary criterion; E22 had insufficient coverage. | Conceptual only: short-horizon reversal after hourly moves. No date overlap. Different construct: relative cross-section, not BTC time series conditioned on events. | **No.** It sets a sceptical prior, consistent with CCR-001-A's stated null expectation. No CCR parameter was derived from it. |
| HFX-001 (Ripeness `claude/hfx001-protocol` @ 90215c8) | BTC/USD mean absolute moves at 1 h, 4 h and 24 h, all windows and the largest tenth, 2026-09-01 to 2026-11-30. Direction and dates not exposed. Result: STOP (cost binds). | No date overlap. Magnitudes only. | **No** for Part I's directional confirmatory status. **Yes** for Part II's economic interpretation and for governance: hence gate G1 and Part II's descriptive-only status. |
| Ripeness E14/E15 historical bars | Periods not recorded in the repository. No 2017–2025 date appears in any Ripeness file. | Unknown | Founder to confirm neither covered 2017–2025 BTC in a conditional outcome analysis. Not material unless one did. |
| CSL-001 (Agora-CSL, not inspected) | Unconditional SMA 20/50 on 5-min bars; period unknown | Same momentum family, different construct | Founder to confirm the period. Not material to an event-conditioned design. |
| Published literature (CCR-001-A §1) | Mostly samples before 2021 | Overlaps the replication period, which is why that period is descriptive only | No for 2022–2025. |
| Designer knowledge (Claude, GPT) | General awareness of BTC regimes from 2022 to 2025. No event-level conditional outcomes inspected. | Unavoidable | **No.** The parameters (3σ, 30 d, 24 h, 15 min delay) were fixed in CCR-001-A by convention before any data. This revision changes structure only (§12), not thresholds. Disclosed as residual. |

**Determination:** none of these materially compromises Part I's confirmatory status. HFX-001 governs whether execution proceeds (G1) and limits Part II.

## 11. Reporting order
1. Acquisition manifest and integrity: hashes, missing and duplicate counts, STOP checks.
2. Event counts by class, sign and year, and the eligibility exclusions by reason.
3. Placebo.
4. Part I primary decision.
5. Part I secondary analyses.
6. Part II descriptive results.
7. Replication period.

Integrity findings are published before, and separately from, behavioral results.

## 12. Changes from CCR-001-A
1. **Primary hypothesis:** the primary test is now Δ, abnormal versus ordinary, which makes the comparison with ordinary moves explicit. B(E) is reported, not decided.
2. **Drift:** a drift-balanced estimator replaces raw aligned means.
3. **Placebo:** it is defined on the gross scale with its own CI, replacing the ±10 bp net-mixed rule.
4. **Gross and net separated:** costs are moved entirely into Part II (long-only, descriptive). The economic SUPPORTED and FALSIFIED labels are removed.
5. **Power and decisions:** reconciled around a two-sided 95% CI; MDE ≈ 75–100 bp; bounded-null band ±50 bp.
6. **Specification gaps filled:** validity, missing data, σ minimum coverage, warm-up, sample end at 2026-01-01, continuous cooldown, the ordinary-event exclusion window and deterministic ordering.
7. **CCR-001-A §9 corrected:** HFX-001 is directly relevant; it was wrongly left as "confirm"; gate G1 added.
8. **Unchanged:** event threshold, σ window, cooldown, delay, venue and primary horizon.

## 13. Changes in C1 (relative to CCR-001-B @ 0c4d012)
1. **σ window:** corrected from (t − 720 h, t − 1 h], which held 719 returns, to the closed interval [t − 720 h, t − 1 h], which holds exactly 720. The 90% minimum stays 648 of 720. σ_t > 0 is now required, so "defined" is deterministic.
2. **Timestamps:** hourly prices and returns are labelled by actual closing time τ, with C(τ) the close of the candle starting τ − 15 min. A causal-alignment table shows that every eligibility input precedes t and every outcome price falls at or after t + 15 min.
3. **Empty groups:**
   - Undefined statistics are specified.
   - Invalid bootstrap replicates are kept in seed order and never redrawn. The 0.5% threshold leads to STOP for primary and placebo statistics and to UNDEFINED for secondary ones.
   - A year with empty groups or Δ = 0 counts as disagreeing.
   - Placebo weighted means are defined, with zero-weight handling and a fixed weight per placebo point.
   - Part II and split cells: empty means undefined.
4. **Unchanged from CCR-001-B:**
   - event thresholds, ordinary band and buffer, cooldowns and exclusions;
   - delay, horizons, venue, sample boundaries and warm-up;
   - estimators, CI method, seed, placebo construction;
   - decision labels and their order;
   - costs and gates;
   - exposure findings.

## 14. Changes in C2 (relative to CCR-001-B-C1 @ 9008c4c)
1. **Defect:** in §4, event acceptance required valid entry and exit candles, which lie after t, and cooldown keyed on accepted events. Whether hour t became an event could therefore depend on candle availability after t, through an earlier event that was dropped. Placebo anchoring inherited the same dependence.
2. **Correction:** selection and cooldown now run on causal candidates (E-selected, O-selected). Measurability is a separate, later status. Unmeasured events still block the cooldown, are reported, and are never replaced. A new coverage STOP applies when more than 5% of a class is unmeasured. Placebos are anchored on all E-selected hours.
3. **Unchanged:**
   - thresholds, σ window, timestamps, delay, horizons, venue, sample boundaries;
   - estimators, bootstrap and empty-group rules;
   - decision labels, Part II, gates, exposure findings, and the minimum counts (now applied to measured events).
4. **Confirmation needed:** the C2 dispatch text was not visible to Claude. GPT should check that this is the defect it reported.
