# Subutai | CCR-001-B | Conditional continuation and reversal after abnormal BTC-USD moves | FROZEN PROTOCOL | Claude

**Verdict: FREEZE.** This document is the protocol. Freezing it does not authorize execution. Execution gates are in §1.

Parent candidate: CCR-001-A @ 2269306b664534b083331dcb7a9008190bc9cd77. CCR-001-A is superseded wherever this document differs; §12 lists every change. No data was acquired or examined. Activation NONE. All holds preserved. Inputs to the GPT review were the four findings as relayed in the CCR-001-B dispatch. The review itself is not published in the repository.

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
- **Hour close:** C_h is the close of the candle starting at h + 45 min.
- **Hourly return:** r_h = ln(C_h / C_{h−1h}) is defined only if both candles are valid.
- **Scale:** σ_t is the sample SD (ddof = 1) of the defined r_h for h in (t − 720 h, t − 1 h], i.e. the 720 hourly returns ending one hour before t. It requires at least 648 defined values (90%); otherwise hour t is ineligible.
- **Entry:** P_in is the open of the candle starting at t + 15 min, which is the manual delay.
- **Exits:** P_out(H) is the open of the candle starting at t + 15 min + H, for H ∈ {15 min, 1 h, 4 h, 24 h}.
- **Missing entry or primary exit:** a missing P_in or P_out(24 h) makes the hour ineligible for all horizons. A missing secondary exit removes only that horizon.
- **Coverage STOP:** missing candles exceed 1.0% of the expected count over the confirmatory span (t from 2021-12-01 through exits).

## 4. Deterministic event eligibility
Hours t are processed in ascending order. The first hour that qualifies wins.
- **Abnormal candidate:** σ_t defined, r_t defined, |r_t| ≥ 3σ_t.
- **Ordinary candidate:** σ_t defined, r_t defined, 1σ_t ≤ |r_t| < 2σ_t. Moves of 2σ to 3σ are excluded from both classes as a buffer.
- **Abnormal event (E):** an abnormal candidate whose entry and 24 h exit are valid, with no E accepted in [t − 24 h, t).
- **Ordinary event (O):** an ordinary candidate whose entry and 24 h exit are valid, with no O accepted in [t − 24 h, t) and **no abnormal candidate in [t − 24 h, t]**. This keeps ordinary events out of the aftermath of abnormal moves.
- **No look-ahead:** events never depend on anything after t, apart from the validity of the entry and exit candles, which affects eligibility only and does not depend on returns.
- **Direction:** d = sign(r_t), which is ±1 because r_t ≠ 0 by construction.

## 5. Part I: directional market research (confirmatory, gross, no costs)
- **Aligned gross return:** G = d × 10⁴ × ln(P_out(24 h) / P_in) bp.
- **Drift-balanced class mean:** B(X) = ½[mean(G | X, d = +1) + mean(G | X, d = −1)], for X ∈ {E, O}. A constant drift μ contributes +μ to up-events and −μ to down-events, so it cancels exactly.
- **Primary statistic:** Δ = B(E) − B(O), the incremental directional information carried by abnormality beyond an ordinary move. The test is two-sided.
  - Δ > 0: abnormal moves continue more, or reverse less, than ordinary moves.
  - Δ < 0: abnormal moves reverse more.
- **Supporting statistics, reported with CIs but not tested for the decision:** B(E) (abnormal continuation or reversal against no move) and B(O).
- **Inference:** a moving-block bootstrap with calendar months as blocks. There are 48 confirmatory months; each event and placebo point belongs to the month of its t. Resample months with replacement, 48 per replicate, 10,000 replicates, NumPy PCG64 seed 20261213. Recompute the statistic on the pooled resampled events. The percentile 95% CI uses linear interpolation (NumPy default). The bootstrap p-value is 2 × min(share of replicates ≤ 0, share ≥ 0).
- **Placebo, gross scale only (finding 1):**
  - For each accepted E, form placebo times t + 168 k h for k ∈ {±1, ±2, ±3, ±4, ±5, ±6}, which preserves the hour of day, and carry over the event's d.
  - Drop a placebo time if it is an abnormal candidate, falls within 24 h after any abnormal candidate, lies outside the confirmatory span, or has an invalid entry or exit.
  - Statistic: B_pl, the drift-balanced mean of G at placebo times, each weighted 1/(number of retained placebos for that event). It uses the same month-block bootstrap.
  - Placebo inference is never combined with costs.

## 6. Part I decision (reconciled with the CIs and power in §8)
Evaluated in order:
1. **STOP (integrity or coverage)** if any of:
   - the §3 STOPs trigger;
   - n_E < 100 or n_O < 100;
   - fewer than 20 events of either sign within E or within O;
   - the placebo 95% CI for B_pl excludes 0, which indicates a construction or drift artefact.
2. **CONFIRMED** if the 95% CI for Δ excludes 0 and sign(Δ) holds in at least 3 of the 4 confirmatory calendar years. Each year's Δ is computed on that year's events. A year with fewer than 10 E events counts as disagreeing.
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
