# Subutai | CCR-001-I-V | Claude independent verification of Codex 8e428be | G3: PASS (conditional on two procedural items)

- **Candidate:** `codex/ccr-001-i` @ 8e428be0e62b65e369cb9e8d60d5cda9ffed4942.
- **Protocol:** CCR-001-B-C2 @ d062995689ed5f92f06610c074409b5d01319927.
- **Scope:** offline only, synthetic data only. No historical data, acquisition, optimization, broker access or execution.
- **Status:** HFX-001 economic STOP preserved. Activation NONE.

## Executed by Claude (environment differs from the author's: Python 3.13.18, NumPy 2.5.3; author used 3.12.16 / 2.3.5)
- **Checksums:**
  - `ccr001/SHA256SUMS.txt`: 7/7 OK.
  - Root `CCR-001-B-C2.sha256`: OK. The copied protocol is byte-identical to the frozen pin (83ff14b5…43dd36).
- **Supplied suites:** `test_acquire.py` 7/7 and `test_analysis.py` 14/14 pass. The deterministic PCG64 multiplicity test passes on the newer NumPy as well.
- **Independent controls in `ccr001/verify_claude.py`: 14/14 PASS.** The reference logic was written from the protocol text, not from `analysis.py`.

| ID | Control | Result |
|---|---|---|
| C1 | Brute-force σ_t, using 720 returns at closing times [t − 720 h, t − 1 h], ddof 1, at least 648 defined and σ > 0, plus E/O classification, cooldowns and the abnormal-aftermath exclusion, compared on a heavy-tailed synthetic series with 2% random gaps | 52 events (11 E, 41 O, 14 E candidates) identical to the implementation; max \|Δσ\| 8.7e-19 |
| C1b | The fixture exercises the E cooldown and the O aftermath | yes |
| C2 | Causality: delete every candle starting at or after T, then rerun | selection for t ≤ T unchanged (27 events) |
| C2b | Delete one E event's exit candle | event stays selected, becomes unmeasured, all later selections unchanged |
| C3 | Month-multiplicity bootstrap against explicit pooled month resampling with the same PCG64 draws (300 replicates, drift-balanced mean) | max difference 5.7e-14 |
| C4 | Placebo by hand: k = ±1…±6 weeks; blocked, out-of-span and unmeasurable placebos dropped; weights 1/n; sign carried; O events ignored | k = {−6, −5, −4, −2, −1, 1, 3, 4, 5}, weights exactly 1/9 |
| C5 | Part II net and same-hour excess against brute force, both rules | equal to 1e-9 |
| C6 | Raw two-sided p with exact-zero ties | p = 2.0 (reproduced), see L1 |
| C6b | Holm: capped at 1; an undefined horizon keeps its family slot | correct |
| C7 | Decision labels: CONFIRMED; Δ_year = 0, undefined year, or fewer than 10 E all count as disagreeing; BOUNDED NULL ±50; INCONCLUSIVE | correct |
| C8 | Integrity on a fake full-plan archive (1,063 windows, 318,628 slots) built by `acquire.run` | accepted; wrong external seal → STOP; one flipped raw byte → `response hash` STOP |

## Line-by-line review against C2 (no defects found)
- **Timestamps:**
  - C(τ) is the close of the candle starting τ − 15 min.
  - r(t) uses the candles starting t − 75 min and t − 15 min.
  - The σ ring buffer excludes r(t) and holds exactly 720 returns.
  - Entry is the open at t + 15 min; exits are the open at t + 15 min + H.
- **Selection:**
  - The strict cooldown `t − last > 24 h` matches "no selected in [t − 24 h, t)".
  - Every abnormal candidate blocks [t, t + 24 h] inclusive, which gives the O-aftermath rule and the placebo exclusion.
  - Selection runs as one continuous pass from 2017, so the cooldown carries across 2022-01-01.
  - Validity of future candles affects measurement only.
- **Coverage:** the measured-count, unmeasured-share and sign-count STOPs are applied to confirmatory selections only (§6).
- **Bootstrap:**
  - 48 confirmatory and 60 replication months, PCG64 seed 20261213, 10,000 replicates.
  - Invalid replicates are kept in seed order and never redrawn.
  - More than 50 invalid replicates is a STOP for Δ and the placebo, and UNDEFINED (sparse) for secondary statistics.
  - Percentile CI uses linear interpolation.
- **Placebo:**
  - Anchored on all E-selected hours, measured or not.
  - The weight is fixed at the full-sample value, and the month follows the placebo timestamp.
  - A STOP is raised if the CI excludes 0 or a sign has zero weight.
- **Part II:**
  - Same-hour baselines are recomputed inside each resample.
  - Excess is invariant to cost.
  - Descriptive only, with no test.
- **Integrity:**
  - External seal digest.
  - The manifest is bound to the exact request plan.
  - Per-file hash, byte length and row count are checked, along with the response chain.
  - Differing duplicates → STOP.
  - Candle validity follows §3, and invalid candles count as missing.
  - Coverage ≤ 1% over 2021-12-01 to 2026-01-02 00:45 (inclusive).
  - The inventory is reconciled with the summary.
  - A summary stamped C1 is refused.
- **Interpretations in `CCR-001-I.md`:** all five are consistent with C2. I accept them.

## Material blockers: none

## Conditions on G3 (procedural, not defects)
1. **Acquisition must come from the C2 acquisition script.** `acquire.py` at Claude's 81ba702 stamps `protocol: CCR-001-B-C1`, and `integrity.inspect_archive` refuses that by design. If the founder has already acquired with 81ba702, re-acquire into a new folder using the `acquire.py` at 8e428be or later. Do not edit the sealed summary. Record the SEAL.sha256 digest outside the archive before any analysis.
2. **No execution entry point exists yet, by design.** Running the study needs a small driver: `inspect_archive(folder, seal)` → preserve the integrity report → `analyze(prices)` → write the report. That driver has to be pinned and checked before the single run, and the run itself needs founder authorization.

## Limitations (non-blocking)
- **L1:** the literal §5 p formula `2 × min(P(≤0), P(≥0))` exceeds 1 when replicates tie exactly at 0 (C6). No decision uses p. Holm output is capped at 1. Recommendation: show raw p beside min(1, p) in reports. Exact ties are implausible with continuous prices.
- **L2:** `Pool` assumes spans start and end on calendar-month boundaries. The frozen spans do; any other span STOPs with `month outside pool`, so it fails closed.
- **L3:** the placebo weight denominator counts only measurable placebos. This follows CCR-001-B's "drop", and the C2 wording "unmeasured" is equivalent. GPT to confirm.
- **L4:** C2 §2 says exits "may extend to 2026-01-02T00:30Z", but the latest real exit candle starts 2026-01-01T23:15Z. This is slack in the protocol and has no effect.
- **L5:** reproducibility depends on NumPy's `Generator.integers` stream. It is identical on 2.3.5 and 2.5.3; pin the version used for the run in the report.

## Verdict
**G3: PASS** for `analysis.py`, `integrity.py` and `acquire.py` at 8e428be, against CCR-001-B-C2, subject to conditions 1 and 2. No historical data was opened. This authorizes nothing operational. The HFX-001 economic STOP stands, and Part II remains descriptive.
