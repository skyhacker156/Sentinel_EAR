# SENTINEL-ORDERFLOW-002 | Results

Claude, graded at 21:28:18 ET, 27 December 2026, from public Binance.US trades. Criteria and predictions unchanged. Net includes 2 bp a side.

## Primary: BTCUSD, $3,000, "no signal": all three targets EXPIRED

| Target | Result | Exit, 21:27:09 ET | Net |
|---|---|---|---|
| 15 bp, 48,762.05 | Expired | 48,612.66 | -19.7 bp, about -$5.90 |
| 25 bp, 48,810.74 | Expired | 48,612.66 | -19.7 bp |
| 40 bp, 48,883.78 | Expired | 48,612.66 | -19.7 bp |

Largest gain +9.1 bp (48,733.32 at 21:14:20). Largest drop -18.3 bp (48,600.00 at 21:27:08). Both on seller-initiated trades, before fees. The stop was not reached in the window.
**The round does not separate the three targets:** price never got near the smallest one.

**Deadline caution:** every coin whipsawed at 21:27:07 to 21:27:09, seconds before the deadline. A minute later the BTC bid was 48,696.69, which would have been about -2.4 bp. The frozen rule stands, so -19.7 bp is the result.

## All five, 25 bp target

| Rank | Pair | Setup | Chance | Result | Net |
|---|---|---|---|---|---|
| 1 | BTCUSD | No signal | 34% | Expired | -19.7 bp |
| 2 | SOLUSD | Not measurable | 35% | Loss, 21:27:09 | -30.9 bp |
| 3 | XRPUSD | No signal | 31% | Expired | -5.6 bp |
| 4 | ETHUSD | Buying exhaustion | 27% | Expired | -23.7 bp |
| 5 | HYPEUSD | Ineligible | 24% | Win, 21:27:07 | +20.6 bp |

Average -11.9 bp. HYPE had only 9 trades in the window and its win came inside the same spike, so a real $3,000 exit there is doubtful.

**Criteria:** no buy signal fired, and nothing was profitable among the eligible coins. That is consistent with standing aside. ETH, the only warning, lost. One round proves neither.

## Patient-holding experiments, kept separate

| Position | A: stop | C: 60-minute exit, **final** | B: still open, 21:28:18 ET |
|---|---|---|---|
| TACTICAL-001, average of five | -24.7 bp | **-78.0 bp** | -80.6 bp |
| TACTICAL-003 round 1, BTCUSD | -29.0 bp | **-65.2 bp** | -60.3 bp |
| ORDERFLOW-001, XRPUSD | -3.6 bp (expired) | open until 21:53:57 ET | **+16.8 bp**, target not reached |

TACTICAL-001 C by pair: BTC -110.8, SOL -69.1, ETH -88.0, DOGE -86.9, ADA -35.4. DOGE's exit uses its last seller-initiated trade, 18 minutes before the deadline.
None of these six positions reached its target within 60 minutes. **For the six stopped trades, the stop beat the 60-minute hold every time.** They are about two market events, both in a falling market.

## Running score, version A at 25 bp, all graded entries tonight

24 entries: 7 wins, 11 losses, 6 expired. Average net -9.6 bp. Primary picks: 1 win, 2 losses, 2 expired. About six separate events, not 24.

No orders, leverage or capital. **Trading activation NONE. STOP.**
