# SENTINEL-RAPID-RECON-001-A | Binance.US USD pairs, one pass

Claude, 27 December 2026. Public endpoints read through the founder's Chrome, no login. Snapshot 19:51:00 to 19:51:39 ET (00:51 UTC, 28 December).

## Return: empty shortlist. No paper trade recommended.

**Every measurable candidate is red.** Below are three watch-only entries, kept so the estimates can be graded.

## Funnel (observed)

| Step | Pairs |
|---|---|
| USD spot pairs listed | 173 |
| Open for trading, all scanned | 52 |
| No trade at all in the past hour | 29 |
| Spread of 10 bp or less | 13 |
| Also traded in at least 45 of the last 60 minutes | 6: BTC, ETH, SOL, XRP, ADA, USDT |
| After removing USDT, a stablecoin | **5 examined closely** |

## Market state (observed)

- Broad fall: BTC, ETH, SOL, XRP and ADA were each down 1.3% to 1.5% in 4 hours and near the bottom of their 24-hour range.
- Last 15 minutes: nearly flat, from −8 bp (BTC) to +10 bp (SOL).
- BTC volume in the last 15 minutes was $65,589 against $27,817 in the 15 before. ETH was $28,343 against $18,821.
- Large moves in NEAR, VTHO and ETC came from trades in a single minute of the hour. NEAR's spread was 14 bp, VTHO's over 3,000 and ETC's 127. Rejected.

## Watch-only entries, long, 15 minutes from observation

Target and loss are 25 bp each side of entry, about one typical 15-minute move. Buy at the ask, sell at the bid.

| Rank | Pair | Seen (ET) | Bid / ask | Setup (inference) | Entry | Target | Loss | Flat-price cost | Probability (range) | Class |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | BTCUSD | 19:51:39 | 49,059.63 / 49,059.64 | Possible reversal, volume rising | 49,059.64 | 49,182.29 | 48,936.99 | 4.0 bp | 30% (20 to 40) | RED |
| 2 | SOLUSD | 19:51:39 | 59.61 / 59.62 | Mild relative strength | 59.62 | 59.77 | 59.47 | 5.7 bp | 29% (19 to 39) | RED |
| 3 | ETHUSD | 19:51:39 | 1,572.06 / 1,572.14 | Follows BTC, no own signal | 1,572.14 | 1,576.07 | 1,568.21 | 4.5 bp | 27% (17 to 37) | RED |

After fees a win makes about 21 bp and a loss costs about 29, so **break-even needs about 58% if the trade always reaches one side.**

| Pair | Evidence for | Evidence against | Cancel if |
|---|---|---|---|
| BTCUSD | Volume more than doubled; tiny spread; up 4 bp in 5 minutes | Down 43 bp in the hour; buyers were only 31% of the hour's volume; rising volume in a fall can mean more selling | Trades below 49,005.28, the hour's low |
| SOLUSD | Best 15-minute move of the five; volume above its usual level | Down 28 bp in the hour; buyers 40% of the last 15 minutes; asks within 10 bp only $15,000 | Trades below 59.45, the hour's low |
| ETHUSD | Volume up; $184,000 of bids within 10 bp against $104,000 of asks | Down 36 bp in the hour; buyers 38% of the last 15 minutes | Trades below 1,571.31, the hour's low |

**XRP and ADA:** not listed. Higher costs and weaker recent results.

## Where the probabilities come from

The start point is how often the same 25/25 trade worked from each minute of the past 16 hours or so, then a small subjective adjustment.

| Pair | Hit target first | Hit loss first | Neither | Average net |
|---|---|---|---|---|
| BTCUSD | 27% | 25% | 48% | −3.0 bp |
| SOLUSD | 25% | 28% | 47% | −4.6 bp |
| ETHUSD | 27% | 27% | 46% | −3.5 bp |
| XRPUSD | 22% | 26% | 52% | −5.8 bp |
| ADAUSD | 22% | 35% | 43% | −7.5 bp |

984 overlapping starts, about 66 separate windows per coin, one falling market. This is a rough base rate, not a validated test.

## Problem with the color scheme

**Win probability alone can be made to look good.** With a 10 bp target and a 40 bp loss limit, BTC won 63% of the time, which would be yellow, and still lost 4.7 bp on average.
Colors should compare the probability with that trade's own break-even probability.

## Not available or not checked

News, other exchanges' prices, funding and liquidations, full order book, real fills. Data is a single snapshot and expires at 20:06:39 ET.
Base-rate highs and lows are trade prices, adjusted for one fixed spread, so they are approximate.

Paper proposals only. No account, login, order or funding. **Trading activation NONE. STOP.**
