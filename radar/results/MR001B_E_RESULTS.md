# MARKET-RADAR-001-B-E — Historical observational evaluation: results (Claude)

Founder dispatch SUBUTAI — MARKET-RADAR-001-B-E, 2026-12-20, under charter **A4** (`claude/sl-charter-90d`
@ `76ced45`). Frozen evaluator SHA-256 `deadae5dd81cc91b499ae3b6e3d6ad52cf0df7409897c481bc7a10ca4f5f1777`
(candidate `2fc466d`, Codex verification `1276df4`). INFERENTIAL mode. One execution per symbol, no changes,
no retries. **Observational only. No economic, trading or selector claim.** HFX-001 STOP preserved.
Activation NONE.

## Outcome
| | **BTC (primary)** | **ETH (replication)** |
|---|---|---|
| Status | FINAL · ACCEPTABLE | FINAL · ACCEPTABLE |
| Integrity | OK | OK |
| **Classification** | **INCONCLUSIVE** | **INCONCLUSIVE** |
| Sample label | LOW-N | LOW-N |
| **Replication judgement (C2-6)** | — | **NOT ASSESSED**: BTC is not POSITIVE, NEGATIVE or NO MATERIAL EFFECT |

**Plain reading:**
- In both series, the point estimate is slightly **below** zero (mean D ≈ −0.06 to −0.07 log units).
- The 90% interval spans both "about 13–14% less range than matched days" and "about 1% more range".
- So it neither excludes zero nor sits inside the ±0.10 equivalence margin.
- The study cannot say whether Radar compression adds information about the next 5 days' range beyond
  the volatility level.
- That is **not** evidence that it adds none.

## Full results (as displayed)
| Row | BTC | ETH |
|---|---|---|
| Symbol / TF / candles | COINBASE:BTCUSD / 1D / standard | COINBASE:ETHUSD / 1D / standard |
| First loaded bar | 2014-12-01 | 2016-05-23 |
| First eligible bar | 2017-01-01 | 2017-01-27 |
| Window bars: no prehistory / warm-up reset | 0 / 0 | 26 / 0 |
| Ineligible: ATR missing≤0 / series undefined | 0 / 0 | 0 / 0 |
| Invalid bars (since start) | 0 | 0 |
| Events classified / resolved | 80 / 80 | 76 / 76 |
| Events excluded (data) / floored | 0 / 0 | 0 / 0 |
| Baseline classified / resolved | 2775 / 2775 | 2735 / 2735 |
| Baseline excluded (data) / floored | 0 / 0 | 0 / 0 |
| Events matched / unmatched | 68 / 12 (15.0%) | 65 / 11 (14.5%) |
| Quarter blocks B | 30 | 32 |
| Mean D (log units) | −0.0631 | −0.0688 |
| SD of D_q | 0.2415 | 0.2547 |
| t crit (df = B−1) | 1.6991 | 1.6955 |
| 90% CI | [−0.138, 0.0118] | [−0.1451, 0.0075] |
| Half-year blocks (descr.) | 18 | 19 |
| Half-year mean / SD (descr.) | −0.1234 / 0.1672 | −0.1211 / 0.2087 |
| Margin δ / floor | 0.1 / 0.01 | 0.1 / 0.01 |

**Arithmetic cross-check (author):** mean ± t·SD/√B reproduces both intervals to the displayed precision.
This checks consistency only.

**ETH prehistory:** ETH's 26 window bars without prehistory (2017-01-01 to 01-26) are unavailable history,
as specified: Coinbase ETH daily data starts 2016-05-23. They are not invalid data.

## Execution record
- Source SHA-256 verified from `2fc466d` and again in-page before pasting (match).
- Pine console: "Compiling…" 7:40:28 PM ET → **"Compiled."** 7:40:31 PM → "Added to chart." No error or
  runtime-limit messages.
- BTC executed first. ETH was executed once, by switching the symbol with the evaluator on the chart.
- **Display handling, not data:**
  - price-scale badges covered some cells;
  - to read them, the Compare overlay was hidden temporarily, the scale was switched from percent to
    normal, and the axis was dragged;
  - all of this was restored afterwards.
  - Every one of the 27 rows is legible in at least one capture per symbol: see `btc/` and `eth/`.
- **Restoration:**
  - layout `oM2VMYn0` is back to COINBASE:LTCUSD, 1m, candles, percent scale, 2 panes;
  - Overlay, VWAP AA, Volume and RSI divergence are present, with **0 input differences** against the
    pre-run record;
  - the evaluator was removed and the editor draft cleared;
  - the account panel was re-opened and the layout **saved explicitly** ("All changes saved", 00:43:13Z);
  - the tab then closed without a prompt.

## Limitations
- One venue, daily bars, two correlated assets. Quarter blocks are treated as approximately independent.
- LOW-N in both series. Power was stated in advance as not assured (C1 §6).
- Results were read from screenshots of a canvas table, not exported.
- Charter Goal 2 is unchanged by this result. This is an instrument-evaluation study under A1–A4, not the
  charter's real-data study, unless the founder decides otherwise.
