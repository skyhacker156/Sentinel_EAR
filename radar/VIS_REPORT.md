# MARKET-RADAR-001-A-VIS — Visual demonstration report (Claude)

> **Superseded in part by `VIS_C1_RECONCILIATION.md`.** The within-bar instability reported in §3 is
> **withdrawn**: the values were misread or hidden by price badges. The bounded retest observed no
> within-bar change. The "My scripts" note in §2 is also corrected there.

Founder dispatch SUBUTAI — MARKET-RADAR-001-A-VIS, 2026-12-20. Candidate `7ad72d3` (Codex static PASS
`c73e34f`). One chart connection, founder layout `oM2VMYn0`, COINBASE:LTCUSD 1m, unchanged.
No broker, orders, alerts, subscriptions or webhooks. Source not modified. Activation NONE.

## Outcome
- Install, runtime and restoration: **succeeded.**
- Confirmed-bar stability: **not demonstrated.** One within-bar change of dashboard values was observed.
  It is unexplained (§3).

## 1. Restoration record (taken before removal)
| Study | Recorded settings |
|---|---|
| RSI divergence indicator (removed temporarily) | built-in `STD;Divergence%1Indicator`; in_0=14, in_1=close, in_2=5, in_3=5, in_4=60, in_5=5, in_6=true, in_7=false, in_8=true, in_9=false, in_10="", in_11=true |
| VWAP auto-anchored (retained) | Anchor Auto, hlc3, 14, Std Dev, bands 1 on (×1), 2 and 3 off |
| Overlay (retained) | CRYPTO:BTCUSD |
| Volume (retained) | 20 |

Restoration assurance before removal: a built-in script, the API's create and remove functions present,
TradingView's "Undo remove" available, and inputs recorded.

**Restored:** re-added from Indicators › Technicals. The pine ID is identical and the recorded inputs show
**0 differences**. Study list, symbol, resolution and pane count (2) match the "before" state
(`vis/01`, `vis/08`).

## 2. Install
- The source pasted into the editor hashed to `abdde6eb…bffb` in-page, equal to the verified file.
- Compiled and added without errors.
- Comparison inputs were set to `COINBASE:BTCUSD` / `COINBASE:ETHUSD` through the study's input API.
- TradingView stored the script under a `USER;…` pine ID. The script may now exist under **My scripts**.
  It was not deleted (founder's call).

## 3. Observations (dashboard = last confirmed bar)
| Capture (UTC) | Forming bar | RVOL | BW pct | VWAP disp | Bull div | Bear div | BTC−ETH gap |
|---|---|---|---|---|---|---|---|
| 23:59:5x (`vis/03`) | 23:59 | 0.48x | 47 | −1.14 | 66 | 26 | hidden |
| ~00:00:07 (`vis/05`) | 00:00 | 0.24x | 47 | −0.07 | 67 | 27 | hidden |
| 00:00:29 (`vis/06`) | 00:00 | 0.24x | 47 | ≈0.0 | 67 | 27 | 0 |
| 00:00:41 (`vis/07`) | 00:00 | blank | 49 | **−1.22** | 67 | **282** | 0.01 |

- **As expected:** the age counters stepped by exactly 1 at the 00:00 bar close. Values held between
  ~00:00:07 and 00:00:29 inside one bar.
- **Not as expected:**
  - Within the same 00:00 bar, VWAP displacement went from ≈0 to −1.22, and the bear-divergence age went
    from 27 to 282. That is a recalculation that changed displayed history.
  - Separately, a near-zero VWAP displacement and a smaller RVOL appeared for the "confirmed" 23:59 bar
    right after 00:00, the UTC session reset for VWAP. That pattern is consistent with values from the
    forming bar or the new session leaking into the realtime path.
  - Root cause is **undetermined**. Candidates:
    - TradingView recalculating on a data refresh (this account shows "Indicative data");
    - a realtime-versus-historical difference in `conf()` at a session boundary;
    - an input-change recalculation.
  - Not resolved within minimum compute, so not claimed either way.
- **Divergence timing:** markers were not examined bar by bar. The price pane was too small, because the
  Alpaca account panel takes most of the height.

## 4. Visual conflicts and practical limits
- The top-right dashboard overlaps price-scale badges (BTCUSD and LTCUSD labels hide rows 5–6). Use the
  `top_left` position input.
- The layout is in percentage scale (Compare overlay). The MR-001 legend shows shape series as "−100.00%".
  This is cosmetic.
- The Basic 2-indicator limit means MR-001 can only run by displacing one founder indicator.
- The test spanned about 1.5 minutes on one 1m symbol. That is not a representative behaviour sample.

## 5. Residual state (founder action)
- The demonstration tab **could not be closed**: TradingView asked to confirm leaving (unsaved editor or
  layout state). It is left open and holds **one chart connection**. Close it and choose to leave. The
  layout content already equals the original.
- A GIF of the session (21 frames) was saved to the founder's Downloads folder as
  `market_radar_001_a_vis.gif`.

## 6. Recommended next step (not executed)
A targeted stability check. Leave MR-001 on a 1m chart over several bar closes, including a session
boundary. For each bar, compare the realtime-path dashboard values with values after a page reload. If
they diverge, apply a scoped fix, for example deriving confirmed values only from `barstate.isconfirmed`
snapshots held in `var`.
