# MARKET-RADAR-001-A — Browser integration and observation instrument (Claude)

Founder dispatch SUBUTAI — MARKET-RADAR-001-A, 2026-12-20, under charter amendment A1
(`claude/sl-charter-90d` @ `d516d88`). Observation only: no orders, broker changes,
purchases, alerts, webhooks or persistent collection. No predictive or economic claim.
Economic STOPs preserved. Activation NONE.

## Result in one line
The indicator **compiles** on TradingView (Pine v6, Basic account). **Visual testing stopped at a
plan boundary:** Basic allows 2 indicators per chart, and the founder's only layout already uses both.
No founder layout, indicator or script was changed.

## 1. Browser capability report (Stage 1)

| Item | Finding | Evidence |
|---|---|---|
| Browser | Claude in Chrome = the founder's own Chrome, signed in as `gosu_ryu_x` | page user object, 2026-12-20 ~23:43 UTC |
| Independence from Codex | **Not independent at account level.** Same TradingView account, so the same 2-connection pool. Browser process is separate | plan rule below |
| Plan | Basic (`pro_plan` empty; in-app modal "Current plan: Basic · 2") | screenshot, ~23:46 UTC |
| Broker | No active broker on the user object; an Alpaca **paper** panel is docked on the layout and was not used | read only |
| Connection use | One /chart tab, ~23:44–23:48 UTC, opened once, closed at end. No reconnects | session log |
| Founder layout | "Unnamed" (`oM2VMYn0`): Compare overlay, VWAP auto-anchored, Volume, RSI divergence indicator — **unchanged** before and after | `getAllStudies()` before and after |
| Side effect, reverted | Closing the Pine Editor left the order/DOM side panel open (showed "Non-tradable symbol"); closed it. No order control used | screenshot |

## 2. Subscription limitation matrix (Basic)

| Limit | Value | Source | Consequence |
|---|---|---|---|
| Indicators per chart | **2** | Observed in-app upgrade modal | Founder's 2 slots are full; a consolidated single script is the main value of MR-001 |
| Simultaneous chart connections | 2; opening one past the limit closes the **oldest** | TradingView GoPro page; support article "Why chart connections are limited?" | Founder + one agent at most; Claude and Codex at once can displace the founder |
| Charts per tab | 1 | Plan comparison (secondary) | No multi-chart layout to save connections |
| Pine Script | Available; private untitled scripts compile and can be added | Observed | — |
| `request.*()` calls | 40 unique per script (64 on Ultimate) | Pine User Manual | MR-001 uses 2 |
| Alerts | Limited on Basic; **not used** (out of scope) | — | — |
| Bar Replay | Available on Basic with restrictions per plan page; **not tested** (no free indicator slot) | — | — |
| Historical intraday | Limited minute history on Basic (plan page) | — | Percentile lookback 200 fits |

## 3. Pine Script source
`radar/market_radar_001.pine` — SHA-256 `d92744f178ad2690452a9691a80d8af5506c51600cf03d36bff645f49b3da9ed`.

Components: RVOL (baseline excludes current bar); Bollinger band-width percentile
(expansion/compression); session VWAP displacement in ATR units; regular RSI/price pivot divergence;
BTC vs ETH return-gap disagreement (sign disagreement and gap ≥ threshold); dashboard table.

Temporal integrity:
- Dashboard and flags use the **last confirmed bar** (`conf()` helper; shapes require `barstate.isconfirmed`).
- Divergences are marked on the **bar they become known** (pivot + right bars), with no negative offset.
- Both `request.security()` calls use the **chart's own timeframe** with `lookahead_off`. No
  higher-timeframe requests, so no HTF repainting path.
- Table is created once (`var`) and written on the last bar only.

Native TradingView equivalents (custom work partly unnecessary): VWAP / Anchored VWAP, RSI divergence,
Bollinger BandWidth, Relative Volume at Time, Compare symbol. The founder already uses two of them.
MR-001's value under Basic is **consolidation into one slot**, not new measurement.

## 4. Compilation and visual testing

| Check | Result |
|---|---|
| Compile, Pine v6, BINANCE:BTCUSDT 1h | **"Compiled."** in the Pine Editor console, 6:46:52 PM ET. Zero editor error markers |
| Add to chart | **Blocked by plan:** "You've applied 2 indicators — the maximum available on your plan" |
| Visual test, dashboard, non-repainting check | **Not done** (blocked above). Not claimed |
| Script saved to account | **No.** Left as an unsaved untitled script; nothing published |

## 5. Recommended operating configuration
1. **Founder decision (only one needed):** free one indicator slot. Either temporarily remove one of
   VWAP AA / RSI divergence for a test session, or replace both with MR-001, which covers both functions.
   This changes the founder's layout, so it was not done here.
2. One agent on TradingView at a time. Founder plus one agent fits the 2-connection limit.
3. Claude handles development and the single visual test. Codex does static review only, with no browser,
   unless the founder asks for a demonstration.
4. GitHub is the coordination layer. Test screenshots and the exact pine checksum are committed per session.

## 6. Parallel-agent assessment (Stage 4)

| Arrangement | Feasible on one Basic account? |
|---|---|
| Claude as primary browser operator and developer | Yes |
| Codex as intermittent verifier | Yes, static review. Browser only when Claude is not connected |
| Separate chart observation assignments | No, concurrently: the 2-connection limit plus the founder's own session |
| Blind dual-observer assessment | Only sequentially, with the same pinned script, symbol, timeframe and bar range. Same-time is not feasible |
| Shared layout | Conflict risk: one autosaved layout. Any agent change is the founder's layout change |

Duplication to avoid: Codex re-running browser compilation that Claude has already logged. Its value is
an independent reading of the source for leakage.

## 7. Remaining limitations
- No visual or behavioural test yet, so non-repainting is argued from code, not observed.
- Compile tested on one symbol and timeframe only.
- BINANCE symbols may show "indicative data" on this account; the BTC/ETH comparison uses whatever feed loads.
- The divergence rule is a simple last-two-pivots comparison. RVOL is undefined on symbols without volume.
- Thresholds are defaults, not calibrated. Any later calibration would be a study needing its own authorization.

## 8. Codex verification packet
See `radar/CODEX_PACKET.md`.
