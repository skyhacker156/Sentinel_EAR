# SENTINEL-ORDERFLOW-003 | Results

Claude, 27 December 2026. Hunt 21:35:01 to 21:50:01 ET. Plan and trade record unchanged. The observer ran without a feed gap and was shut down at 21:54:39 ET.

## Primary: BTCUSD, $3,000, GREEN on selling absorption, entry 48,655.63

| Target | Result | Time (ET) | Exit | Net |
|---|---|---|---|---|
| **15 bp** | **Win** | 21:41:45 | 48,728.61 | **+11.0 bp, about +$3.30** |
| 25 bp | Stop | 21:46:06 | 48,532.80 | -29.2 bp, about -$8.76 |
| 40 bp | Stop | 21:46:06 | 48,532.80 | -29.2 bp, about -$8.76 |

Best bid move +15.7 bp (21:41:46), worst -25.2 bp (21:46:06), before fees.
The 15 bp target was cleared by **under 1 bp, one second before the peak**. Average of the three versions: -15.8 bp.
Trigger 21:35:07; committed 21:35:16, with no target or stop hit.

## Did the signal add anything? Not in this session

| Entry | Pair | Time | 15 bp | 25 bp | 40 bp |
|---|---|---|---|---|---|
| **Primary GREEN** | BTC | 21:35:07 | +11.0 | -29.2 | -29.2 |
| Baseline, no signal | BTC | 21:35:02 | +11.0 | -32.7 | -32.7 |
| Baseline | ETH | 21:35:02 | -34.1 | -34.1 | -34.1 |
| Baseline | SOL | 21:35:02 | -31.4 | -31.4 | -31.4 |
| Baseline | XRP | 21:35:02 | -29.5 | -29.5 | -29.5 |
| Baseline | HYPE | 21:35:02 | -30.8 | -30.8 | -30.8 |
| Shadow GREEN | BTC | 21:36:38 | +11.0 | -31.4 | -31.4 |
| Shadow GREEN | SOL | 21:38:03 | -33.2 | -33.2 | -33.2 |
| Shadow GREEN | ETH | 21:38:43 | -31.5 | -31.5 | -31.5 |
| Shadow YELLOW | BTC | 21:35:02 | +11.0 | -32.7 | -32.7 |
| Shadow YELLOW | XRP | 21:35:02 | -29.5 | -29.5 | -29.5 |
| Shadow YELLOW | SOL | 21:37:13 | -34.4 | -34.4 | -34.4 |
| Shadow YELLOW | ETH | 21:38:38 | -31.0 | -31.0 | -31.0 |
| Shadow RED | ETH | 21:35:02 | -34.1 | -34.1 | -34.1 |
| Shadow RED | SOL | 21:35:52 | -32.7 | -32.7 | -32.7 |
| Shadow RED | XRP | 21:48:33 | unresolved | unresolved | unresolved |

- **BTC with no signal gave the same outcome.** So the win came from BTC's move, not from the trigger.
- **Every 25 and 40 bp version was stopped**, whatever its color. One market-wide fall at about 21:46 decided the session.
- XRP RED was at most -21.8 bp when the observer closed, neither target nor stop hit.

## Weaknesses found in the setup

1. **The states flicker.** 89 changes in 15 minutes and 14 GREENs (BTC 6, ETH 5, SOL 3). Half lasted 10 seconds or less.
2. **It fired at once.** GREEN came on the second check, 6 seconds into the hunt, so the "wait for a setup" part was barely tested.
3. **Absorption fired in a falling market.** The rule ignores the larger trend.

The criteria stay as they are. Any change belongs in a new version, tested on new sessions.

## Patient-holding experiments, kept separate

| Position | A: stop or 15 min | C: 60 minutes | B: no limit, 21:54:26 ET |
|---|---|---|---|
| **ORDERFLOW-001, XRPUSD** | -3.6 bp | **Win, +21.0 bp** | **Win, +21.0 bp** |
| TACTICAL-001, average of five | -24.7 bp | -78.0 bp | -133.7 bp, open |
| TACTICAL-003, BTCUSD | -29.0 bp | -65.2 bp | -105.2 bp, open |

XRP reached 0.785225 at 21:29:43 ET, about 36 minutes after entry. **First case where patience won.** The other six positions have still not reached their targets and are now down 100 to 158 bp.

## Coverage

52 Binance.US, 398 Coinbase (60 in detail) and 624 Kraken USD pairs scanned before the hunt. Order flow watched on 18 coins; 5 met the cost limit at the start.

## Running score at the 25 bp target

25 graded entries: 7 wins, 12 losses, 6 expired, average about -10.4 bp. Primary picks: 1 win, 3 losses, 2 expired.

No orders, leverage or capital. **Trading activation NONE. STOP.**
