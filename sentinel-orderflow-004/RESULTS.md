# SENTINEL-ORDERFLOW-004 | Results

Claude, 27 December 2026. Hunt 22:03:07 to 22:18:07 ET. Plan and both trade records unchanged. No feed gaps. The observer was shut down after its last comparison finished at 22:30 ET.

## Both approaches lost, at every target

| Approach | Pair | Trigger (ET) | Entry | Stopped (ET) | Exit | Net, all three targets | On $3,000 |
|---|---|---|---|---|---|---|---|
| A: original | BTCUSD | 22:03:16 | 48,564.27 | 22:06:04 | 48,435.73 | **-30.5 bp** | -$9.14 |
| B: context + persistence | SOLUSD | 22:10:14 | 59.1299 | 22:20:36 | 58.98 | **-29.3 bp** | -$8.80 |

Best and worst bid moves: A -1.2 and -25.4 bp; B +8.5 and -25.4 bp. A was committed 11 seconds after its trigger, B 19 seconds after, both before any level was hit.

## No-signal comparisons

| Group | Entries | 15 bp: wins, average | 25 bp: wins, average | 40 bp: wins, average |
|---|---|---|---|---|
| **Clock baseline**, every 3 minutes | 24 | 10, **-5.1 bp** | 3, **-5.7 bp** | 0, -8.8 bp |
| Other coins at A's moment | 4 | 1, -16.4 bp | 0, -20.8 bp | 0, -20.8 bp |
| Other coins at B's moment | 4 | 2, -2.0 bp | 0, -2.0 bp | 0, -2.0 bp |
| A's later GREENs, first per coin | 4 | 1, -9.8 bp | 0, -11.0 bp | 0, -11.0 bp |

**Entering on a timer beat both signals tonight.** B's coin was the only one of its group, apart from HYPE, to be stopped. One trade each is far too few to rank the approaches.

Clock baseline at 25 bp by entry time: 22:03 -23.3, **22:06 +12.6**, 22:09 +0.2, 22:12 -10.7, 22:15 -7.8 bp.

## What the context filter did

| Time (ET) | Median | Advancing | Direction |
|---|---|---|---|
| 22:03 | +0.4 bp | 51% | FLAT |
| 22:05 | -6.3 bp | 32% | DOWN |
| 22:07 | -18.0 bp | 7% | DOWN |
| 22:10 | +5.1 bp | 63% | UP |
| 22:13 | +20.8 bp | 90% | UP |
| 22:17 | -0.9 bp | 37% | FLAT |

- **Persistence did useful work:** A gave 16 GREENs, B gave 1. A's losing BTC signal lasted about 10 seconds.
- **The trend filter was late.** The best entries came at 22:06, near the low, when it read DOWN. It turned UP only after much of the rebound.
- **It blocked a better SOL entry.** SOL's signal had held 30 seconds by 22:08:08 but was refused on direction and breadth. A's shadow of that same signal, entered at 22:07:43 ET, won at 15 bp and ended +6.2 bp at 25 and 40 bp.
- Two other persistent signals (ETH 22:10:04, BTC 22:13:05) were refused for weak relative strength.

These are observations for a later version, not changes to this one.

## Coverage

52 Binance.US, 398 Coinbase and 624 Kraken USD pairs scanned. 41 assets tracked for context, order flow on 18, and 4 or 5 cheap enough to trade.

## Running score at the 25 bp target

27 graded entries: 7 wins, 14 losses, 6 expired, average about -11.8 bp. Primary picks: 1 win, 5 losses, 2 expired.
Older patient-holding positions (TACTICAL-001, TACTICAL-003) were not checked this session and remain separate.

No orders, leverage or capital. **Trading activation NONE. STOP.**
