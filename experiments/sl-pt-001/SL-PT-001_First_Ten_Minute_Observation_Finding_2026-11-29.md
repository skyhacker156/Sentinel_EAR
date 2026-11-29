# SL-PT-001 Finding: First Ten-Minute Read-Only Observation

**Session:** `observe_2026-11-29T053544Z_481725` (folder kept outside the repository)
**Code:** EAR-0014 (tree `bfaf96a4`)  **Source:** LIVE_READ_ONLY_PAPER  **Order authority:** NONE
**Window:** 05:35:44Z to 05:45:44Z, 11 slots on a 60 s grid
**Evidence:** all 35 artifacts verify against the session's SHA256SUMS.txt, on the Founder's machine and on independent extraction.
Raw market data is not committed; only the summary figures below are.

## 1. Acquisition

| | |
|---|---|
| Slots | 11 of 11 completed; none missed, rejected as overdue or affected by a clock discontinuity |
| Responses | 55 of 55 OK; no retry, cooldown or rate-limit event |
| Speed | Median latency 156–329 ms per slot; acquisition span 1.0–1.5 s |
| End | Hard end not exceeded |
| Termination reasons | FEED_LIMITATION in 7 slots (1–7); MARKET_CONDITIONS in 4 (8–11) |

## 2. Coverage and feed

| Slots | Valid of 36 | Median quote age | Quotes over 15 s | Result |
|---|---|---|---|---|
| 1–7 | 11–17 | 12.0–21.9 s | 17–24 | INSUFFICIENT_COVERAGE (fewer than the 18 needed) |
| 8–11 | 22–31 | 6.4–12.0 s | 3–14 | NO_QUALIFYING_OPPORTUNITY |

Coverage ranged from 0.306 to 0.861, median 0.444. BTC/USD was valid in all 11 slots. There were no future-dated quotes.

## 3. Economics (rankable slots 8–11)

**Qualifying opportunities:** 0 in every slot; no instrument ever qualified.

**Gate failures**, out of 22–31 valid instruments per slot:
- cost burden: 22–30;
- top-of-book liquidity: 9–14;
- spread: 5–9.

**No valid instrument passed all three economic gates in any rankable slot.** The nearest:

| Instrument | Cost burden | Failed only | Notes |
|---|---|---|---|
| SKY | 1.19–1.28 | cost burden | Liquidity about $6.5k |
| PEPE | about 1.38–1.45 | — | |
| WIF | about 1.40–1.53 | — | |
| TRUMP | 0.21 | liquidity ($154–155) | See §4 |
| BTC | 3.5–4.0 | — | Spread 1–4 bp, top-of-book $59–60 every slot; PULLBACK setup in slot 8, MOMENTUM in slot 11 |

## 4. TRUMP volatility: a suspected artifact, unconfirmed

**What was measured:**
- In every slot where it had valid data: rv15 about 272 bp, rv30 about 385 bp.
- Those figures changed by less than 0.3% across ten minutes.
- r15 ranged from −1.36% to +0.15%.
- All 300 bars had zero volume (quote-midpoint bars).
- Earlier the same night (03:43Z), rv30 was 90 bp and cost burden 0.85.

**Interpretation (hypothesis only).** A single large one-minute midpoint jump in the trailing 60-return window would dominate the standard deviation and hold it nearly constant until it left the window. That would understate the cost burden.

**Status:**
- **Unconfirmed:** the scan reports do not retain raw bars.
- **No effect on the outcome:** the liquidity gate excluded TRUMP regardless.

## 5. Defect found: economic and setup state in unrankable snapshots (I7-D01)

**Cause.** When a scan is not rankable (INSUFFICIENT_COVERAGE), the radar applies no economic gates and detects no setups. The only reason it records is "scan not rankable". `observe.instrument_state()` nevertheless records these instruments as:
- economic: ELIGIBLE, because no gate reason is present;
- setup: none.

**Consequences:**
- Slot 8, the first rankable slot after unrankable ones, recorded **12 spurious ECONOMIC_ELIGIBLE_TO_EXCLUDED and 2 spurious SETUP_GAINED transitions**.
- The display showed `failing: spread 0, liquidity 0, cost_burden 0` for slots 1–7, meaning not evaluated rather than nothing failing.

**Not affected:**
- data-validity transitions;
- coverage;
- cost-burden measurements;
- qualification and rank comparisons, which already required two rankable snapshots;
- every per-slot scan report.

**Proposed correction (not built; needs a Founder decision):**
- record economic state and setup as NOT_EVALUATED in unrankable snapshots;
- count economic and setup transitions only between two evaluated snapshots;
- show `-` in the display.

**Evidence handling.** The recorded session stays unchanged, and these transitions are superseded by this note.

## 6. Limits

- Eleven serially dependent snapshots of one market are not independent samples.
- Persistence: no instrument qualified, so there are no runs.
- Outcome follow-ups for the 11 population records are pending. They mature after about 06:23Z.
- The thresholds are exploratory and unchanged.
