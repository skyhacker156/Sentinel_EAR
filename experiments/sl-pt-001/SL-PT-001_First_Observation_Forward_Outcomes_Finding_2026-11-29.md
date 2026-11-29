# SL-PT-001 Finding: Forward Outcomes of the First Ten-Minute Observation

**Session:** `observe_2026-11-29T053544Z_481725`, 11 slots, 05:35:44Z to 05:45:44Z
**Outcomes:** collected keyless at 19:17Z under EAR-0016/0017. There are 11 `outcome_report.json` files; each verifies against its SHA256SUMS and against the hashes printed in the terminal.
**Code at collection:** `11fcb3b`. Raw market data is not committed; only the summary figures below are.

Labels:

| Label | Meaning |
|---|---|
| [OBS] | recorded in the artifacts |
| [COMP] | computed here from them |
| [INF] | inferred |
| [HYP] | hypothesis |

**Primary record:** `comparison_outcome_record`, where every member is measured from the common decision deadline (cutoff + 5 min), with the reference taken from the deadline bar close (`DEADLINE_BAR_CLOSE`). The scan-time record is reported secondarily.

**Costs are HYPOTHETICAL:** the spread at the scan plus 2 × 25 bp taker fees. No slippage, size or latency is modelled. Horizons are PROPOSED and not frozen.

## 1. Population

**[OBS]** All 211 valid members across the 11 slots were observed at every horizon, with no missing or withheld outcomes. Provenance was RAW_CLOSE for every scan-time outcome and DEADLINE_BAR_CLOSE for every deadline outcome.

**[COMP] Dependence:** consecutive slots overlap in time and share one market. The 211 rows per horizon are **not independent samples**.

## 2. Gross versus cost-adjusted (decision-deadline record)

| Horizon | n | Median gross | 10th–90th percentile | Max | Gross > 0 | **Net > 0** |
|---|---|---|---|---|---|---|
| 5 min | 211 | +14.4 bp | −0.6 to +32.1 | +113.6 | 180 | **2** (HYPE, SKY; slots 2 and 5) |
| 15 min | 211 | +21.4 bp | −2.8 to +56.0 | +147.6 | 181 | **12** (6 symbols) |
| 30 min | 211 | −0.5 bp | −38.3 to +44.3 | +141.1 | 98 | **3** (HYPE; slots 1, 2 and 4) |

The scan-time record is directionally the same (net > 0 counts of 4 / 18 / 20). Its windows start earlier, and it is reported in the outcome files.

**[OBS] Market context:**
- The cross-section rose broadly from the deadlines. The slot-median 15-minute move was +12.6 to +34.3 bp.
- BTC rose +7.9 to +28.1 bp at 15 minutes, then gave much of it back by 30 minutes; the slot medians were −15.4 to +26.6 bp.
- Typical round-trip costs of 50–150 bp exceeded the typical move.

## 3. Counterexamples (preserved)

### Evaluated slots 8–11, where Sentinel applied the economic gates

**[OBS] LINK/USD:**
- Excluded in all four slots for cost burden only: 1.68–1.83, against a limit of 1.00.
- It had a MOMENTUM setup each time.
- Spread 20–24 bp; top-of-book liquidity about $10.6k.

**[OBS] Net-positive at 15 minutes in all four slots:**

| Slot | Gross 15 min | Cost | Net | Excess over the slot median |
|---|---|---|---|---|
| 8 | +103.1 bp | 74.0 bp | **+29.2 bp** | +87.0 bp |
| 9 | +103.5 | 70.0 | **+33.4** | +81.1 |
| 10 | +114.1 | 71.4 | **+42.6** | +96.6 |
| 11 | +109.7 | 71.8 | **+38.0** | +97.1 |

**[OBS] At other horizons:** at 5 minutes it was +25.8 to +50.8 gross, and at 30 minutes +35.1 to +56.3. Both are **below cost, so net-negative**.

**[COMP] How to count it:**
- It is **one episode**: four overlapping windows on one instrument's move, positive at **one of three** horizons.
- In the evaluated slots, 4 of 110 member-horizon outcomes at 15 minutes were net-positive, and all four were LINK. At 5 and 30 minutes, 0 of 110 were.

**This is a genuine counterexample** to the earlier description that exclusions were "correct in hindsight": an instrument excluded on cost burden produced a hypothetical net gain at one horizon. One episode does not evaluate the gate.
- **[INF]** A cost burden of 1.7 means the trailing volatility estimate was well below the round-trip cost. A single large move after the deadline neither contradicts nor confirms that.
- **[HYP]** Momentum setups with a burden somewhat above 1 may sometimes precede moves that cover costs. That is untested, and no threshold change is proposed.

### Unrankable slots 1–7, where the gates were NOT_EVALUATED by Sentinel

**[OBS] Net-positive at 15 minutes:**
- HYPE: slots 1 and 2;
- SKY: slots 1, 2 and 3;
- PEPE, UNI and SOL: slot 2 or 1.

**[OBS] At 30 minutes:** HYPE in slots 1, 2 and 4. **At 5 minutes:** HYPE in slot 2 and SKY in slot 5.

These instruments were never economically evaluated, so their outcomes cannot be read as tests of any exclusion.

**[OBS] For reference:** SKY's *measured* cost burden in those slots was 1.06–1.21. HYPE's in slots 8–11 was 1.74–2.44.

## 4. Near-qualifying instruments (evaluated slots, decision-deadline record)

| Instrument | Why excluded | Gross 5 / 15 / 30 (bp, typical) | Net 15 |
|---|---|---|---|
| SKY | burden 1.19–1.28, no setup | +9 / −20 / −70 (slot 8); 0 / +2 / −91 (slot 11) | negative |
| TRUMP | liquidity $154–155 | −18 / −32 / −102 (slot 8); +45 / −75 / −103 (slot 11) | strongly negative |
| BTC | liquidity $59–60; burden 3.5–4.0 | +9 to +15 / +11 to +16 / −4 to +0.5 | −38 to −43 |
| WIF | burden 1.40–1.53 | mixed; 30 min −46 to −70 | negative |
| SOL | liquidity; burden 2.3–2.7 | +17 to +29 / +26 to +39 / +5 to +16 | −20 to −31 |

**[COMP]** SKY, the instrument nearest the cost-burden threshold, was negative at 15 and 30 minutes in both evaluated slots. TRUMP, with the lowest measured burden (whose volatility estimate is suspect; see the I-8R return), fell sharply.

## 5. Consistency with the exclusions

**[COMP] In the evaluated slots:**
- 106 of 110 member-horizon outcomes at 15 minutes, and 110 of 110 at 5 and 30 minutes, were net-negative after estimated costs;
- the exceptions are the single LINK episode.

**[INF]** That is consistent with costs dominating typical moves in this window. It is not evidence that the gates are optimal, because they were never tested against alternatives and none is proposed.

## 6. Limits

- One session, ten minutes, one market regime: a broad rally.
- Serial and cross-sectional dependence throughout.
- Horizons PROPOSED; costs hypothetical; no fills.
- **The LINK result depends on the horizon** (15 minutes only). Selecting horizons after seeing outcomes would be data-snooping; they stay as declared.
- No predictive or superiority claim is made.
