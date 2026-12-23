# MARKET-15M-001-A — Cost-clearing opportunity assessment (Claude)

Sentinel Labs / Subutai · 22 December 2026. **Design only.** No market data acquired, no connection
opened, nothing implemented. All economic STOP conditions preserved. Activation NONE.

**Verdict: the design is complete, and I recommend not acquiring data at Alpaca's current fees.**
- **The fee settles it before any data.** A taker round trip needs a price move of about
  **53 bp** to break even. BTC's average 15-minute move is about **14 bp**.
- **The likely result of running this is STOP.** Break-even at 60% directional accuracy would need
  annualised volatility near 620%.
- **Hindsight frequency will mislead.** At 80% volatility, about 40% of windows would contain a
  cost-clearing rise in hindsight. Yet a trader who was always right about direction and held to the
  deadline would still lose on average.
- **Cost is the lever, not data.** At 2 bp per side the question reopens (§3).

The frozen protocol is `MARKET-15M-001-A_PROTOCOL.md`. If you want the measured numbers anyway, its
Stage 1 needs about 320 keyless requests and costs nothing.

## 1. What the record already shows
| Record | Relevant result | Evidence |
|---|---|---|
| **HFX-001** (Ripeness `90215c84`) | BTC, Sep–Nov 2026, 1 h: mean move 28.12 bp, largest tenth 109.36 bp, against a 52.68 bp cost. **STOP** | One sealed run. Its record says independent recomputation is still pending |
| **HALF-LIFE-001** | At fees of 10 bp per side or more, no opportunity outside one thin coin. Its profitable exits were seen for about 1 second | GPT-computed, not reproduced |
| **ORC-001** | Perfect selection and peak exit still showed no opportunity at 8 of 16 one-minute decision points | GPT-computed, not reproduced |
| **Agora SUB-006** | BTC size shown at Alpaca's best prices covered $50 in 96% of samples, $75 in 73%, and **$100 in none** | Founder-run diagnostic |
| **PAPER-TRADER-001** | SOL spread of 12–14 bp. Session abstained on cost | One nine-minute session |

HFX-001 tested 1, 4 and 24 hours. It did **not** test exits inside a window, so 15 minutes is a new
horizon. It is a harder one: typical moves shrink with time and the fee does not.

**One consequence for scope.** HFX-001 used your 0.10 capture limit, meaning cost may be at most a tenth
of the average move. Applied here, 15-minute moves would have to average about 5%. If that limit still
governs, the answer is STOP with no acquisition.

## 2. Cost against movement
Break-even move = spread plus two fees. Alpaca takes the fee from the asset received on each leg.

| Cost case | Break-even move | Accuracy needed, BTC, every window | Accuracy needed, BTC, largest tenth only |
|---|---|---|---|
| **Alpaca taker, 25 bp per side** | **52.9 bp** | 238%: impossible | 98% |
| Alpaca maker, 15 bp per side | 30.1 bp | 157%: impossible | 77% |
| 2 bp per side | 6.7 bp | 74% | 56% |
| Zero fee | 2.7 bp | 60% | 52% |

- **Accuracy needed** = ½(1 + cost ÷ average move), holding to the deadline. Above 100% means buying at
  the average move loses money even when the direction is always right.
- **"Largest tenth"** assumes you already know which windows will move most. You would not.
- BTC moves are HFX-001's 1-hour averages halved (square-root-of-time scaling). That is my extrapolation,
  not a measurement.
- Maker fills are not assured, and historical quotes cannot show whether an order would have filled.

**By volatility, at Alpaca taker cost** (random-walk model with no drift):

| Annualised volatility | Average 15-min move | Windows with a cost-clearing rise in hindsight, after waiting 0 / 1 / 3 / 5 / 10 min | Accuracy needed |
|---|---|---|---|
| 33% (BTC, Sep–Nov) | 14 bp | 0.5 / 0.4 / 0.2 / 0 / 0% | 238% |
| 60% | 26 bp | 20 / 18 / 13 / 9 / 1% | 153% |
| 80% | 34 bp | 43 / 40 / 33 / 26 / 6% | 128% |
| 100% | 43 bp | 64 / 61 / 54 / 45 / 17% | 112% |
| 150% | 64 bp | 93 / 91 / 87 / 81 / 51% | 91% |

- These are model values, not findings. Real prices have fatter tails, so quiet markets will show more
  rare large moves than this.
- **A smarter exit does not fix it.** If price has no predictable drift, every entry and exit rule loses
  the round-trip cost on average. With a profit target T and stop S, the accuracy needed above chance is
  cost ÷ (T + S).

**Size.** At $50, the largest size Alpaca's displayed quotes usually support, a 1% gain nets about
**$0.24** after costs.

## 3. What would change the answer
| Venue, lowest US tier | Maker / taker per side | Status |
|---|---|---|
| **Alpaca** | 15 / 25 bp | Official page |
| Kraken Pro | 40 / 80 bp | Official page |
| Coinbase Advanced | 50 / 90 bp | Press reports of the September 2026 change |
| **Binance.US** | 0 / 2 bp | Press and review sites citing its fee page |

Binance.US lists Massachusetts as supported. I have **not** checked whether new accounts are open there,
its real spreads, or its depth. Thin books could return the saving as spread. A lower fee is
**necessary, not sufficient**: BTC would still need about 74% accuracy across all windows, and no Sentinel
study has shown a directional edge.

## 4. Reuse inventory
| Asset | Use here |
|---|---|
| **Agora `csl001_alpaca_probe.py`** @ `97b743f` | **Base collector.** Keyless, paged, sealed, budgeted. Its completed run made 2,380 requests in 910 s with no retries and 1,041,783 quote rows |
| **ORC-002-P** @ `15b38844` | **Reuse definitions:** buy at ask, sell at bid, size gate, missing-data reasons, hindsight kept separate |
| Agora Attempt 06 archive (founder-local) | Published aggregates only. BTC only, quote windows are 4 minutes long, and it was admitted for HFX-001 alone |
| CCR-001 archive, Coinbase BTC 15-min candles 2016–2025 (founder-local) | Could bound BTC at zero delay. Cannot test delays or the other coins |
| OP01, `raw(10).jsonl` | Has all four instruments, but only 15 minutes. Test fixture at most, and needs your reuse grant |
| ORC-002-C1 and PRED-002 WebSocket collectors | Not needed. Live recording would take months to match the history |

## 5. Data sources
| Source | Quotes? | Requests for one year, four coins | Decision |
|---|---|---|---|
| **Alpaca 1-minute bars** | Prices include quote midpoints | About 211 | **Stage 1**, plus about 100 quote checks |
| **Alpaca historical quotes** | Yes, best bid and ask with size | About 1 to 2 per window | **Stage 2, only if Stage 1 survives** |
| Coinbase Exchange 1-minute candles | No, trades only | About 7,008 | Rejected: 33 times the requests and a costlier venue |
| Kraken bulk trade files | No, trades only | 14 parts of about 2 GB | Rejected: size, no quotes |
| Public WebSockets | Yes | Live only | Rejected: no history |

**Cheapest adequate source: Alpaca historical REST.** It is free, needs no key, and is the venue whose
costs we face. **Limit:** I found no historical depth beyond the best price, so sizes above the
displayed quote cannot be assessed.

## 6. How the ten requested measures are covered
| # | Measure | Protocol |
|---|---|---|
| 1, 2, 3 | Hindsight return, delays 0/1/3/5/10 min, 15-minute deadline | §3, §4 |
| 4, 5 | Spread, fees, slippage | §5 |
| 6 | Cost-clearing frequency | §6 |
| 7 | Maximum adverse excursion | §4. Measured from a fixed entry, because a hindsight entry is at the low and hides it |
| 8 | Required accuracy | §6 |
| 9 | Position size | §5 |
| 10 | Instruments and volatility regimes | §2, §6 |

## 7. Before anything could run
1. Your ruling that the HFX-001 STOP does not bar this, as you gave for CCR-001.
2. A charter amendment. The charter bars new research lines and closed the MARKET sequence.
3. Your choice of the two policy thresholds in the protocol (§7 there).
4. Collector changes, verified by Codex before any request.
5. A one-run authorization naming the protocol and code hashes.

## 8. Limits
- My own work, with no independent check. HFX-001 and Agora figures are cited, not recomputed.
- `planning.py` holds closed forms and published aggregates. It reads no market data.
- Fee schedules were read on 22 December 2026 and can change. Alpaca's page does not say whether paper
  accounts are charged.

## Sources
- Alpaca crypto fees — https://docs.alpaca.markets/us/v1.1/docs/crypto-fees
- Alpaca historical crypto data and quotes — https://docs.alpaca.markets/docs/historical-crypto-data-1 and
  https://docs.alpaca.markets/us/v1.4.2/reference/cryptoquotes-1
- Alpaca SDK (no key needed for crypto data) — https://alpaca.markets/sdks/python/api_reference/data/crypto/historical.html
- Kraken Pro fees — https://www.kraken.com/ca/pro/fees
- Coinbase Advanced change — https://cryptodaily.co.uk/2026/09/coinbase-advanced-fees-usdc-vip-tiers
- Coinbase candles, 300 per request — https://docs.cdp.coinbase.com/exchange/reference/exchangerestapi_getproductcandles
- Binance.US fees — https://www.tradingview.com/news/cointelegraph:8f14f44a5094b:0-binance-us-cuts-spot-trading-fees-to-near-zero-in-push-to-undercut-rivals/
- Binance.US states — https://support.binance.us/en/articles/9842798-list-of-supported-and-unsupported-states-and-regions
- Kraken bulk files — https://support.kraken.com/hc/en-us/articles/360047543791-Downloadable-historical-market-data-time-and-sales-
- Sentinel: `claude/sl-know-001-c` (ORC, HALF-LIFE), `claude/paper-trader-001-claude`, `claude/ccr-001-acq`,
  `claude/pred-001a-v`; Ripeness `claude/hfx001-protocol`; Agora `claude/csl001-d02`
