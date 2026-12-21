# MARKET-RADAR-001-A-VIS-C1 — Evidence reconciliation and bounded retest (Claude)

Founder dispatch SUBUTAI — MARKET-RADAR-001-A-VIS-C1, 2026-12-20, following Codex's screenshot review of
`VIS_REPORT.md` @ `d8a9098`. Source unchanged (`abdde6eb…bffb`, hashed in-page again before install).
Activation NONE.

## 1. Codex's finding is correct
I re-read captures 03–07 at 4× (`vis/e1_enlarged_03-06.png`, `vis/e2_enlarged_07.png`). The original
table mixed dashboard values with overlapping price-scale badges, and it misread small text.

| Capture (UTC) | RVOL | BW pct | VWAP disp | Bull div | Bear div | BTC−ETH gap |
|---|---|---|---|---|---|---|
| 03, 23:59:5x | 0.48x | 47 | −1.14 | 66 | **obscured** (BTCUSD badge) | obscured |
| 04, after 00:00 close | 0.24x | obscured | −1.22 | 67 | 282 | 0.01 |
| 05, ~00:00:07 | 0.24x | 49 | **obscured** ("−0.00%" is the BTCUSD badge) | 67 | 282 | 0.01 |
| 06, 00:00:29 | 0.24x | 49 | partly obscured | 67 | 282 | 0.01 |
| 07, 00:00:41 | obscured | 49 | −1.22 | 67 | 282 | 0.01 |

**Corrections to VIS_REPORT §3:**
- "Bear 26/27 → 282" is **withdrawn**. 282 was shown throughout the 00:00 bar, and the earlier value was
  hidden behind a badge, not 26 or 27.
- The "near-zero VWAP displacement" is **withdrawn**. It was the BTCUSD badge, not the dashboard.
- The table's "RVOL 0.24 < 0.48" argument is withdrawn. The two values belong to different confirmed bars,
  23:58 and 23:59.

**Corrected reading of the original session:** every readable value is identical across 04–07, inside the
00:00 bar. Values changed only across the 00:00 close. **No within-bar instability is supported.**

## 2. Bounded retest (3 consecutive 1-minute closes)
Setup:
- Founder layout and symbol unchanged: COINBASE:LTCUSD, 1m.
- RSI divergence removed temporarily. MR-001 installed from the verified source.
- Inputs fixed throughout: COINBASE:BTCUSD and COINBASE:ETHUSD.
- Pine Editor and account panel collapsed.

**Deviation:** `top_left` overlapped the Buy/Sell widget and the indicator legend, and `bottom_left`
overlapped the TradingView logo, so the dashboard was set to `bottom_right` **before** observation. The
position input is display only. Captures were timed by the browser clock (UTC).

| Capture (UTC) | Bar shown (last confirmed) | RVOL | BW pct | VWAP disp | Bull div | Bear div | Gap |
|---|---|---|---|---|---|---|---|
| r1 00:08:50 | 00:07 | obscured | 12 CMP | 1.02 | 75 | 290 | 0.12 |
| r2 00:09:05 | 00:08 | 0.45x | 0 CMP | −0.16 | 76 | 291 | 0.03 |
| r3 00:09:30 | 00:08 | 0.45x | 0 CMP | −0.16 | 76 | 291 | 0.03 |
| r4 00:09:52 | 00:08 | 0.45x | 0 CMP | −0.16 | 76 | 291 | 0.03 |
| r5 00:10:05 | **still 00:08** | 0.45x | 0 CMP | −0.16 | 76 | 291 | 0.03 |
| r6 00:10:30 | 00:09 | 1.14x | 1 CMP | 0.34 | 77 | obscured | 0.04 |
| r7 00:10:52 | 00:09 | 1.14x | 1 CMP | 0.34 | 77 | obscured | 0.04 |
| r8 00:11:05 | 00:10 | 0.89x | 1 CMP | 0.61 | obscured | 293 | 0.07 |

Findings:
- **Within-bar stability: observed.** In both bars captured more than once (r2–r4; r6–r7), every readable
  value was identical. No reading changed mid-bar.
- **Close-to-close behaviour: consistent.**
  - Values change only across closes.
  - Bull-divergence age steps 75 → 76 → 77, one per bar.
  - Bear-divergence age steps 290 → 291, then 293 two bars later.
- **Update latency: observed once.** At 00:10:05 the dashboard still showed the 00:08 bar. It had updated
  by 00:10:30. The 00:11 close had updated by 00:11:05.
  - That is consistent with the bar being confirmed only when the next bar's first update arrives. This
    account shows "Indicative data", and quiet 1m bars can start late.
  - That is a display delay, not a change of a value already shown.
  - It is inferred from screenshots. The cause was not measured.

## 3. Status
- No reproducible defect has been demonstrated, so the source is unchanged.
- Remaining limits:
  - 3 closes on one symbol and timeframe.
  - Readings come from screenshots, and some cells are hidden by price badges.
  - Divergence-marker timing on the chart was still not inspected.
- Layout restored: all four studies present, **0 input differences** against the record taken at the start
  of this session, same symbol, resolution and pane count. The account panel was re-opened.
- Correction to VIS_REPORT §2: a search of Indicators for "Sentinel Market Radar" (including My scripts)
  returned **no match**. The script does **not** appear to be saved to the account.
- The tab again could not be closed (TradingView asked to confirm leaving). It is left open for the founder.
