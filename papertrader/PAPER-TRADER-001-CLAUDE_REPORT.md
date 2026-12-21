# PAPER-TRADER-001-CLAUDE — Session report

Founder dispatch SUBUTAI — PAPER-TRADER-001-CLAUDE, 2026-12-20 (ET). Charter amendment **A5**
(`claude/sl-charter-90d` @ `83d9905`): one paper session only. Live activation NONE. HFX-001 STOP preserved.

## Result: **0 trades. Realized P&L $0.00. Abstained.**

## Venue and account (confirmed simulated)
- Alpaca **PAPER** account via TradingView's trading panel. The panel label reads "Paper"; no live account
  was touched.
- Balance and equity at start and end: **$2,999.90**. Positions: none. Open orders: none.
- **Ledger note:** the dispatch states combined equity $2,999.92 ($3,000 − $0.08). The account shows
  $2,999.90, a $0.02 difference that predates this session and is unexplained here.
- Order history shows only earlier orders (2026-12-05/06). None were placed in this session.
- Tradable symbols: COINBASE-prefixed symbols route to Alpaca (COINBASE:SOLUSD showed an Alpaca DOM).
  `ALPACA:` symbols are invalid on TradingView. Alpaca crypto is **spot long only**, so short selling is
  unavailable.

## Session log (UTC, 2026-12-21)
| Time | Observation | Decision |
|---|---|---|
| 01:03 | Paper account confirmed. Scan of SOL/USD (most volatile major available): 5m downtrend since 00:20, sharp flush at 01:02 to the prior swing low, RSI(14) ≈ 23–25. BTC also weak | Candidate: oversold bounce long |
| 01:04 | Alpaca quote ~58.52 / 58.60 (spread ≈ 14 bp). Modeled cost at $15: spread ~0.1–0.14% + Alpaca crypto taker fee 0.25% per side (modeled; paper may not charge it) ≈ **0.6% round trip ≈ $0.09** | Best structural plan: entry ~58.60, stop 58.25 (−0.6%), target ~59.3 (+1.2%). After costs: win ≈ +$0.09, loss ≈ −$0.18, so it needs >~67% win rate. Not taken |
| 01:06 | Bounce began (RSI 23 → 30) | Remaining upside to session VWAP ≈ 0.5–0.8%, about equal to modeled cost. Not taken |
| 01:11 | SOL rallied about +0.6% to VWAP (58.80; spread 12 bp), BTC rebounding | Hindsight: the bounce would have netted roughly $0.00 after modeled costs. A continuation entry here offered ~0.7% to next resistance vs ~0.45% risk plus ~0.6% cost. Not taken. Session ended |

No entry met the rule I set before entry: **reward ≥ 2× risk and ≥ 3× modeled round-trip cost**. At
$15 notional, Sunday-night liquidity and 12–14 bp spreads, a 30-minute window did not offer moves large
enough to clear friction.

## Limits compliance
- Positions opened: 0. Orders placed: 0. Round trips: 0 of 3. Loss: $0.00 of the $1 limit.
- Session duration: about 9 minutes, 01:02:51 to 01:11:39 UTC.
- Pre-existing orders and positions: none open, none disturbed.

## Restoration
- The chart symbol was changed for scanning (SOL 5m/1m) and restored to COINBASE:LTCUSD 1m.
- Studies unchanged. Account panel re-opened on Positions. Layout **saved** ("All changes saved").
- Tab closed cleanly.

## Assessment (no economic claim)
- This is consistent with Codex's −$0.08 and with HFX-001: at this size and horizon, transaction cost is
  the binding constraint, not signal.
- One session proves nothing about edge either way. The abstention is a cost judgment, not a market
  forecast.
- The trading non-goal resumes under the charter now that the session is over.
