# SL-PT-001 Strike I-8R Return: Reconciliation and Direct Advancement

**From:** Claude  **To:** Founder  **CC:** GPT
**Patch:** EAR-0017, on top of EAR-0016
**Network, credentials, orders, push and expenditure:** none. The remote was read once (`git ls-remote`).

Every statement below carries one of these labels:

| Label | Meaning |
|---|---|
| **[OBS]** | observed in a recorded artifact |
| **[COMP]** | computed here from recorded artifacts |
| **[INF]** | inferred |
| **[HYP]** | hypothesis |
| **[VER]** | independently verified |

## 1. Repository standing

- **[VER] Remote `main` is `4bea81df`** (tree `132e9128`), which is EAR-0015, the first ten-minute observation finding record. That is the latest committed file on GitHub. Its purpose is to record the observation result and defect I7-D01.
- **[VER] EAR-0016 (Strike I-8, tree `6faaa5d3`) is NOT on the remote.** The push reported in the dispatch did not reach `main`: `git ls-remote` shows only `4bea81df`. GPT's last verified HEAD and the remote agree, and neither contains the I-8 work.

## 2. I-8 inventory (closed in EAR-0016, verification pending until pushed)

| Finding | Status | Evidence |
|---|---|---|
| I8-G01/G02 NOT_EVALUATED semantics | closed | `test_i8_closure.NotEvaluated` (2); mutations I8-G01 ×2 and I8-G02 detected |
| I8-G03 volatility concentration | closed (descriptive fields); **historical TRUMP cause pending §4A** | `VolConcentration` (2); I8-G03 mutation detected |
| I8-G04 final quote refresh | PROPOSED evaluation only; not built | evaluation note |
| I8-G05/G06 monotonic time, HTTP-date Retry-After, cooldown carry-over | closed | `RetryAndCooldown` (5), `Discontinuity` (1); 4 mutations detected |
| I8-G07 observability and censoring | closed | `Observability` (1); 2 mutations detected |
| I8-G08 reference provenance, zero reference | closed | `ReferenceProvenance` (3); 2 mutations detected |
| I8-G09 pre-flight completeness and readiness | closed | `PreflightReadiness` (3); 2 mutations detected |
| I8-G10 committed-artifact integrity | closed | 2 interruption tests; 2 mutations detected |
| I8-G11 clean mutation control | closed | Control passes. EAR-0014 re-measured at 85/87, with both gaps closed. EAR-0016: 103/103 on both Pythons. |

**Outstanding from I-8:**
- the D10 push of EAR-0016 (and EAR-0017);
- GPT verification of those commits;
- the forward-outcome collection for the 11 observation snapshots (§3);
- D11 (§6).

## 3. Forward outcomes of `observe_2026-11-29T053544Z_481725`

**[OBS] No outcome report for this session has been returned to me,** so the forward-outcome questions cannot be answered yet. No figure is estimated here.

All 11 population records matured by about 06:23Z. The Founder command in the reply collects them, keyless, in about 11 requests. Each report will give, per slot and horizon:
- observed counts;
- gross and cost-adjusted hypothetical returns;
- reference provenance (`RAW_CLOSE` / `DEADLINE_BAR_CLOSE`);
- every non-observed status.

**Prior evidence, for comparison only, from the two earlier scans:** after the scanner had excluded them, 34 of 34 instruments were net-negative at every horizon [COMP]. Comparison records were used, and PEPE, SHIB and BONK were excluded. No counterexample is known yet.

## 4. Surprising observations

### A. TRUMP's volatility: "residual ripeness"

**[OBS]** In the four slots where TRUMP had valid data:
- rv30 was 385.0–385.7 bp;
- spread was 27–31 bp, top-of-book liquidity $154–155, cost burden 0.20–0.21;
- all 300 bars had zero volume.

Earlier the same night (03:43Z), its rv30 was 90 bp.

**[HYP]** A single old one-minute return dominates the trailing 60-return variance. **Unconfirmed:** the scans do not store the bars.

**EAR-0017 adds** `preflight volatility --scan-report … --symbol TRUMP/USD --live-read-only`. It is keyless and read-only:
1. It re-fetches the scan's exact bar window, one symbol, labelled `RETROSPECTIVE_RETRIEVAL`.
2. It reports a decomposition **only if the retrieval reproduces the recorded rv30**.
3. If it does, it reports:
   - the largest single variance share and the top-3 share;
   - each top return's bar time, age at the scan cutoff, size and volume;
   - the leave-one-out rv30 and a **computed, hypothetical** cost burden.

The original artifacts are not changed. A mismatch larger than 0.001 bp (or 1 ppm) gives `NOT_REPRODUCED`, and then nothing is claimed.

### B. Economic bottlenecks: SKY, TRUMP and BTC

Gate results come from Sentinel only in rankable slots 8–11. For slots 1–7 the **measured values** are reported, and **gates were NOT_EVALUATED by Sentinel**.

| | Spread (≤ 50 bp) | Top-of-book liquidity (≥ $2,000) | Cost burden (≤ 1) | Setup (evaluated slots) |
|---|---|---|---|---|
| **BTC** (valid 11/11) | 1.1–3.7 bp, satisfied every slot [OBS] | $59–60, failed every slot [OBS] | 3.53–4.02, failed every slot [OBS] | PULLBACK (slot 8), MOMENTUM (9, 11), none (10) [OBS] |
| **SKY** (valid 6/11) | 15.5–23.8 bp, satisfied | $6,436–6,523, satisfied | 1.06–1.28, failed narrowly every time measured | none in slots 8 and 11 |
| **TRUMP** (valid 4/11) | 26.9–31.4 bp, satisfied | $154–155, failed every slot | 0.20–0.21, satisfied, but see §4A | none in slots 8 and 11 |

**[COMP] BTC's cost:** about 52–54 bp, of which 50 bp is the assumed 2 × 25 bp taker fee. Its rv30 was only 13–15 bp. BTC is blocked by fees relative to quiet-market volatility and by a thin top of book, not by its spread.

**[COMP] Near-misses in the rankable slots.** No instrument passed all three economic gates in any rankable slot [OBS]. Those failing exactly one gate, recurring:
- ADA, ARB, DOGE, LINK, RENDER, UNI, WIF and XRP: cost burden only, in 4 of 4 slots;
- AAVE, FIL and POL: 3 of 3;
- HYPE and SKY: 2;
- TRUMP: liquidity only, 2 of 2.

**LINK** combined a MOMENTUM setup with a cost-only failure in all four rankable slots. Its burden was 1.68–1.83, persistent but not close [OBS].

### C. Evidentiary redundancy

**[VER from code]** `rv15_bps = sd₁ × √15 × 10⁴` and `rv30_bps = sd₁ × √30 × 10⁴` come from the same population standard deviation of the same 60 one-minute log returns, so rv30 / rv15 = √2 exactly. TRUMP confirms it in the data: 272.2 × √2 = 385.0.

They are one measurement, not two.
- Only `cost_burden` (cost / rv30) enters the score, through WEIGHTS, so ranking does not double-count.
- The descriptive `vol_concentration` uses the same 60 returns and is also not independent.

### D. Market observability, slots 1–7 versus 8–11

**[OBS] Measured quote freshness:**

| | Slots 1–7 | Slot 8 onward |
|---|---|---|
| Median quote age | 12.0–21.9 s | 6.4–12.0 s |
| Quotes over 15 s | 17–24 | 3–14 |
| Valid instruments | 11–17 | 22–31 |

**[OBS] Measured trading:** the median instrument had **300 of 300 zero-volume one-minute bars** in every slot, before and after the change.

**[INF] Interpretation:** the change at slot 8 was in **quote updating**, not in measured trade activity. Nothing here measures participation, so any claim about participants is unsupported. FEED_LIMITATION stays an operational attribution, not proof of a provider fault.

### E. What the existing measurements support

**[COMP] Already recorded per instrument per slot:** spread, top-of-book liquidity, cost, rv15/rv30 (one measure), cost burden, momentum, acceleration, relative strength, relative volume, quote age, setups (when evaluated), score, reasons, and, from EAR-0016, volatility concentration.

That is enough to describe gate-by-gate trajectories (as in §4B), which bottleneck binds, its recency, and the margin to each threshold across slots. These descriptions would be [COMP]-level only.

**Not recorded:** quote sizes beyond the top of book, trade prints, or bars after the scan window except through the outcome follow-ups.

Ripeness velocity, composition, recency and bottleneck analysis stay **hypotheses**. No scoring system is authorised or built.

## 5. Next genuine observation

**Prepared:** the same command, a 60 s grid, 11 slots and unchanged thresholds. It should run **after** EAR-0016 and EAR-0017 are applied, so that it records `NOT_EVALUATED` states, provenance and concentration fields correctly. It will not stop early.

## 6. Operational track

| Decision | Content | Status |
|---|---|---|
| D11 | Live read-only pre-flight. Now 15 checks, including BTC bar completeness and readiness evidence. | Commands ready |
| D2 | Adopt the exact digest, after the numbers are reviewed | Follows D11 |
| D15 | Declined smoke test; there is no order client in that process | Follows D2 |
| D13 | First governed paper round trip: BTC/USD, long only, IOC limit, every order manually approved | **Separately authorised; not by this dispatch** |

The I2-G06 milestone gap found by the clean mutation control (a position flat without a Sentinel exit fill) is now tested.

## 7. Standing (EAR-0017)

| | |
|---|---|
| New suite | 269/269 on Python 3.12.3 and 3.13.18 |
| Frozen suite | 214/214; frozen listing verifies |
| Mutations | **107/107 detected on Python 3.12 and 3.13** against a clean control of 269 tests; every detection names its tests. The first run found one weak test (leave-one-out checked only as "less than recorded"); it now checks an independent computation. |
