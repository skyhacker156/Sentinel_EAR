# MARKET-013-A — Conditional abstention and decision reliability: problem selection (Claude)

Sentinel Labs / Subutai / MARKET-013-A · 18 December 2026. Documentary assessment only.

- MARKET-012 is not reopened and HFX-001 economic STOP is preserved; MARKET single-session sequence, CCR, MINI and PP-001/ODA-001 remain closed.
- No implementation, data acquisition, optimization, broker access or execution. Activation NONE.
- **Compute:** one arithmetic cell (Claude Science run `run_za9y5bee205wkhek51vxhpvd4x`), scaling HFX-001's adopted 1 h magnitudes. It used no market data.

**Bottom line: all three candidates are STOP.** No existing admissible dataset supports a genuinely distinct, falsifiable pre-entry abstention question under the dispatch's constraints. The binding reason is arithmetic already adopted in HFX-001, not a lack of ideas.

## 1. Overlap audit (what is already exhausted)
| Prior study | What it established | Consequence for MARKET-013 |
|---|---|---|
| **HFX-001** (adopted STOP, 2026-12-07) | BTC/USD Arm B round-trip cost is **52.68 bp** (spread 2.675 plus 50 bp assumed fees). Mean \|move\|, all windows versus the ex-post top decile: 1 h 28.12/109.36 bp, 4 h 55.69/215.48, 24 h 144.52/521.62. Required capture at 1 h is 1.87 (all windows) and 0.48 (top decile). | **An ex-post top-decile selector is an upper bound on any pre-entry abstention gate that keeps 10% of windows.** No gate chosen beforehand can select windows with larger mean \|move\| than hindsight does. |
| **CCR-001 / CCR-002-A** | BTC continuation and reversal after abnormal moves (15 m–24 h): INCONCLUSIVE. The up-move "lead" breaks down as time-varying drift, and no adequate unexposed BTC evidence remains. | Volatility-event conditioning on BTC 15 m candles is exhausted, and the 2017–2025 data are exposed. |
| **MRS-001/002** | Signed trade pressure, 30 s horizon, BTC-USD (OP01) | Sub-minute order-flow conditioning is already designed; not a 5–60 min question. |
| **MARKET-004 to 012** | Ten-symbol IEX single session, 17 Dec: quote disturbances and decay. The mechanism was not supported. | Closed; the IEX tape is exposed and is a single session. |
| **CSL-001 / SL-PT-001** | SMA 20/50 BTC 5 min primary rule; closed within tested scope | No admitted primary rule exists to abstain *from*. |

## 2. Structural finding (scaled from adopted HFX-001 figures)
Square-root-of-time scaling of the 1 h means. This is an approximation: microstructure noise and fat tails will distort it.

| Horizon | Mean \|move\|, all windows | Mean \|move\|, ex-post top decile | Capture needed (all) | Capture needed (top decile) |
|---|---|---|---|---|
| 5 min | 8.1 bp | 31.6 bp | 6.49 | **1.67 (impossible)** |
| 15 min | 14.1 | 54.7 | 3.75 | 0.96 |
| 30 min | 19.9 | 77.3 | 2.65 | 0.68 |
| 60 min | 28.1 | 109.4 | 1.87 | 0.48 (adopted figure) |

At Alpaca crypto tier-1 fees (maker 0.15%, taker 0.25%), BTC at 5–60 min is **cost-foreclosed**. A trader who knew in advance which decile of windows would move most, and their direction, still could not cover costs at 5 min. Pre-entry abstention can only reduce losses toward zero, and "always abstain" is optimal. Any question of this form on BTC/Alpaca is a relabel of HFX-001.

## 3. Candidates (ranked by evidentiary quality × economic relevance)

### C1. US equity ETFs, 5–60 min: can a pre-entry cost-to-volatility screen identify windows where costs do not bind? — **STOP (no admissible data)**
- **Why it is the strongest idea:**
  - The cost structure differs fundamentally: commission-free stocks with roughly 1 bp spreads in liquid ETFs, versus 50 bp round trip in crypto.
  - The regulatory constraint changed. FINRA's intraday margin standards replaced the pattern-day-trader rules and the $25,000 minimum, effective 4 June 2026, with a phase-in to 20 October 2027.
  - It is genuinely distinct from HFX, CCR and MRS: a different asset class and cost regime.
- **Why STOP now:**
  - The only admissible equity intraday data is the exposed, closed 17 Dec IEX single session, which is also only a fraction of consolidated volume.
  - The dispatch prohibits acquisition.
  - The broker's actual adoption of the new margin standard is unverified.
- **If revived:**
  - It would need a separately authorized acquisition: consolidated or SIP-quality bars plus quotes, at least 12 months, with a chronological holdout.
  - Baselines: always-trade, hour-of-day, and trailing range.
  - Non-overlapping windows; costs set at the measured quoted spread plus a slippage haircut.

### C2. BTC/ETH 5–60 min pre-entry "unfavorable condition" gate (volatility, time-of-day, spread state) — **STOP (relabel of HFX-001; cost-foreclosed)**
- §2 shows that even ex-post selection fails at 5–15 min and needs at least 68% capture at 30 min.
- Intraday volatility periodicity and HAR-type forecastability in crypto are already well documented (Hansen–Kim–Kimbrough 2021; the HAR literature). The "is volatility predictable" half is known, and the economic half is foreclosed.
- Reopening it by changing fee assumptions would be retuning HFX ("not to rescue this result").

### C3. Meta-labeling abstention over an existing primary rule (SMA 20/50, CCR continuation) — **STOP (no primary edge; relabel)**
- Meta-labeling (López de Prado 2017) is exactly this construct. A secondary model only filters a primary's signals, so its value is bounded by the primary's accuracy.
- Sentinel has no admitted primary: CSL-001 is closed, CCR is INCONCLUSIVE and HFX is STOP.
- Multiday comparators (BTC 24 h–5 d) leave too few independent unexposed observations. The 2026-01 to 06 segment gives about 180 daily windows, and the rest of 2026 is exposed by E21/E22 and HFX.

## 4. Recommendation
- **Close MARKET-013-A with no admissible candidate.**
- **If the founder wants a financial-markets line**, the only non-relabelled path is C1 (equity ETFs under the new intraday margin regime). It needs a separate, bounded acquisition authorization, plus a free check of the broker's current margin and PDT treatment, before any protocol design.
- **Not recommended:** any further BTC or Alpaca crypto 5–60 min work.
