# MARKET-15M-001-B — Execution economics reconnaissance (Claude)

Sentinel Labs / Subutai · 22 December 2026. Documentation only. No market dataset, account, deposit, order
or execution. MARKET-15M-001-A acquisition stays on hold and its thresholds are **not** adopted. HFX-001 STOP
preserved. Activation NONE.

**Verdict: the best practical choice is SPY shares at Alpaca.** A complete trade costs about **0.5 bp**, against
52.9 bp for Bitcoin there. The usual 15-minute move is roughly **18 to 35 times** that cost.
- **Cost stops being the barrier. The missing piece is a signal.** No Sentinel study has shown a directional edge at
  15 minutes, and nothing here shows one.
- **The dollars are small.** On $3,000 of SPY, being right 55% of the time would net about **$0.14 to $0.35 per
  trade**. That accuracy is an illustration, not a finding.
- **More dollars means more leverage.** One Micro Nasdaq contract has a similar or better cost ratio, but controls
  about $56,000. A normal day's move is about 27% of a $3,000 account.

## 1. Ranking
| Rank | Combination | Round-trip cost | Average 15-min move | Move ÷ cost | Break-even accuracy | At 55% accuracy, per trade |
|---|---|---|---|---|---|---|
| **1** | **SPY shares, Alpaca** | 0.5–0.6 bp | 11–17 bp | 18–35 | 51–53% | +$0.14 to +$0.35 |
| **2** | **TQQQ shares (3× Nasdaq-100), Alpaca** | 2.2–4.1 bp | 43–67 bp | 11–30 | 52–55% | +$0.08 to +$1.34 |
| **3** | **MNQ, one Micro Nasdaq-100 future, NinjaTrader** | 0.4–0.7 bp\* | 14–22 bp | 21–53 | 51–52% | +$4.18 to +$10.12 |
| **4** | **SPY same-day option, one contract, Alpaca** | $7–$11, decay included\* | $40–$61 | 4–9 | 56–64% | −$7.27 to −$1.09 |
| **5** | **IBIT shares (Bitcoin ETF), Alpaca** | 4.4–8.3 bp | about 14 bp | 2–3 | 65–80% | −$2.06 to −$0.88 |
| — | Bitcoin, Binance.US | 4 bp in fees, **spread unknown** | about 14 bp | below 3.5 | above 64% | below −$0.78 |
| — | Bitcoin, Alpaca | 52.9 bp | about 14 bp | 0.3 | impossible | −$15.44 |

\* Spread is assumed, not sourced (§3).

**Why this order**
- **SPY first:** lowest verified cost, no leverage, and your existing paper account and data route work.
- **TQQQ second:** three times the movement without borrowing, and SQQQ offers the opposite direction. Losses are
  also tripled.
- **MNQ third:** the best ratio but the worst fit for $3,000. It also needs a new account and paid data.
- **Options fourth:** the loss is capped at the premium, about $313 in my example. Time decay, not fees, is most of the hurdle.
- **IBIT fifth:** the cheapest verified Bitcoin exposure found, about a twelfth of Alpaca's spot cost. It still
  fails at 55% accuracy.
- **QQQ is a close twin of SPY.** I left it out only because I could not retrieve its published spread.

## 2. How the numbers were built
- **Low cost** is the issuer's published median spread or one price tick, plus regulatory fees rounded up to the
  cent. **High cost** doubles the spread (four ticks for MNQ, five cents for options). It is a stress case, not
  a measurement.
- **Index moves** come from the VIX (17.0) and VXN (22.7) closes on 21 December. The high end puts all of that volatility
  in trading hours. The low end assumes 65% of it falls there and that actual volatility runs 20% below the index.
  Both of those are my assumptions.
- **Bitcoin moves** halve HFX-001's 1-hour average. That covers all hours, so IBIT's trading-hours move could be larger.
- **Break-even accuracy** = ½(1 + cost ÷ average move), holding for 15 minutes.
- **No maker fills are assumed.** Every case buys at the ask and sells at the bid.

## 3. Verified documentation
**P** = provider or regulator page. **S** = secondary source. **U** = not verified.

| Item | Alpaca shares and ETFs | Alpaca options | NinjaTrader micro futures | Binance.US spot |
|---|---|---|---|---|
| **Commission** | $0 (P) | $0 (P) | $0.39 per side, free plan (P) | 0% maker, 0.02% taker (P) |
| **Other charges** | On sales: SEC $20.60 per $1M (P), FINRA $0.000195 per share (P)†. CAT tiny (P) | Exchange, clearing and FINRA fees, about $0.13 per round trip (P) | MES all-in **$1.88** per round trip (P). MNQ assumed equal (U) | None found (U) |
| **Massachusetts** | US address in the 50 states (P) | Same account, plus options approval (P) | **U** | Listed as supported (P). New sign-ups U |
| **Minimum size** | One share or a fraction | One contract, whole numbers (P) | One contract: MNQ about $55,800, MES about $36,700 | U |
| **Day trading** | $25,000 rule ended 4 June 2026. $2,000 now gives 4× intraday (P) | Same account | Not under that FINRA rule | None found (U) |
| **Settlement** | Accounts open as margin accounts (P, older page). Cash-account rules U | Position sold in the last hour if you could not fund exercise (P) | Daily | Immediate |
| **Short selling** | Needs $2,000 equity. $0 borrow on easy-to-borrow names (P) | Buy puts | Yes | None found (U) |
| **Live data** | Free feed is **IEX only**; full feed $99 a month (P) | Free feed is **indicative only** (P) | CME top of book $4 a month (P) | Public WebSocket (S) |
| **History** | Since 2016, except the latest 15 minutes (P). All-exchange access on the free plan is what MARKET-014-A would test | Except the latest 15 minutes (P) | U | Candles only found (S) |
| **Paper trading** | Yes (P) | Yes, on by default (P) | Free simulator. Live data trial is 14 days (P) | None found (U) |
| **Capital** | $0 minimum | $0 minimum | MNQ $100 intraday. **Overnight about $4,021 or more, above your $3,000** (P) | U |

† FINRA filed to pause this fee for October to December 2026. It is under two cents here either way.

**Published spreads (30-day median, 21 December):** SPY 0.00%, IBIT 0.04%, TQQQ 0.02% (P). A one-cent spread is
about 0.14 bp on SPY, 1.9 bp on TQQQ and 4 bp on IBIT, so a **low share price raises the cost**.

## 4. Advertised cost is not executable cost
- **Zero commission still leaves the spread and rounding.** On $2,926 of SPY, one-cent rounding makes fees about $0.10.
  That is more than the spread.
- **Alpaca paper results will look too good.** Its documentation says paper fills ignore market impact, latency
  slippage, queue position and regulatory fees, and do not check displayed size.
- **Binance.US's low fee does not settle its cost.** I found no published spread. Adding even Alpaca's 2.7 bp Bitcoin
  spread would take break-even accuracy to about 74%.
- **$2,000 matters.** Alpaca drops margin and shorting below it, so a $1,000 loss changes what the account can do.

## 5. Cheapest measurement that could reject each candidate
**Proposed rule, with no threshold to tune:** reject any candidate whose measured move-to-cost ratio is no better than
SPY's, unless it offers something SPY cannot.

| Candidate | Cheapest rejecting step | Data cost |
|---|---|---|
| **1. SPY** | Run the **existing MARKET-014-A probe** (SPY and QQQ, at most 44 requests, already passed by Codex, never run). It rejects the free data route if access fails. Rejecting SPY itself needs a **named signal** | Free |
| **2. TQQQ** | Average 15-minute move and sampled spreads over the same sessions as SPY. Reject on the rule above | Free, after step 1 passes |
| **3. MNQ** | **Your leverage limit.** One contract is about 19 times $3,000. If that is too much, reject it today | None |
| **4. SPY option** | Decay alone puts its estimated ratio (4–9) below SPY's (18–35). Reject now unless you want the capped loss | None. Measuring the real spread needs the $99 feed |
| **5. IBIT** | **Your ruling on HFX-001 first**, since this is Bitcoin exposure. Then measure its average move in trading hours | None, then free |

**Smaller futures exist.** CME's E-nano contracts, listed from August 2026, are a tenth of the micro size: about $5,600
for the Nasdaq-100. That fits $3,000. NinjaTrader's pages disagree on their commission ($0.09 or $0.39 per side), so I
have not ranked them.

## 6. What this means
1. **Cheaper crypto is not the way forward.** IBIT gives Bitcoin exposure at a twelfth of the cost and still fails at 55%.
2. **The venue question is mostly answered.** Of the five ranked, only SPY, TQQQ and MNQ clear their costs at 55%
   accuracy.
3. **The next question is the signal.** The only frozen candidate is MARKET-EDGE-001-C1 (SPY's last half hour). It holds
   for 30 minutes, not 15, and amendment A6 is not adopted.

## 7. Limits
- Author work, not independently checked.
- **Reference values:** I read published closes, index levels and fund prices from web pages. No dataset was pulled.
- **Not verified:** NinjaTrader eligibility in Massachusetts, MNQ's exact fees and spread, real option spreads, QQQ's
  spread, and Binance.US spreads, minimums and new sign-ups.
- Option figures use a textbook approximation at the open. Taxes are not covered.
- MARKET-EDGE-001-C1 assumes 2 bp for a SPY round trip, which is about four times my low case. Its assumption is the safer one
  until real fills exist.

## Sources
- Alpaca: [margin and short selling](https://docs.alpaca.markets/docs/margin-and-short-selling),
  [end of the day-trader rule](https://alpaca.markets/blog/finra-retires-the-pdt-rule-introducing-alpacas-new-intraday-margin-framework/),
  [market data plans](https://docs.alpaca.markets/docs/about-market-data-api),
  [paper trading](https://docs.alpaca.markets/docs/paper-trading),
  [options](https://docs.alpaca.markets/docs/options-trading),
  [option fees](https://alpaca.markets/support/what-are-the-fees-associated-with-options-trading),
  [plans](https://alpaca.markets/elite),
  [account requirements](https://alpaca.markets/support/requirements-alpaca-brokerage-account),
  [older account page](https://alpaca.markets/deprecated/docs/trading-on-alpaca/account-plans)
- Regulators: [FINRA notice on the SEC fee](https://www.finra.org/rules-guidance/notices/information-notice-20260317),
  [SEC rate, Federal Register](https://public-inspection.federalregister.gov/2026-04233.pdf),
  [FINRA fee schedule](https://www.finra.org/rules-guidance/rule-filings/sr-finra-2024-019/fee-adjustment-schedule),
  [FINRA fee pause filing](https://www.finra.org/sites/default/files/2026-09/SR-FINRA-2026-021.pdf),
  [CAT fee](https://www.sec.gov/file/34-105449)
- Funds: [SPY](https://www.ssga.com/us/en/intermediary/etfs/spdr-sp-500-etf-trust-spy),
  [TQQQ](https://www.proshares.com/our-etfs/leveraged-and-inverse/tqqq),
  [IBIT](https://www.ishares.com/us/products/333011/ishares-bitcoin-trust-etf)
- Futures: [NinjaTrader costs](https://ninjatrader.com/futures/blogs/how-much-does-ninjatrader-cost),
  [NinjaTrader pricing](https://ninjatrader.com/pricing/), [margin table](https://www.ninjatrader.com/eu/pricing/),
  [CME micro contracts](https://www.cmegroup.com/articles/faqs/micro-e-mini-equity-index-futures-frequently-asked-questions.html),
  [CME E-nano contracts](https://www.cmegroup.com/markets/equities/files/e-nano-equity-index-futures-fact-card.pdf)
- Binance.US: [fees](https://www.binance.us/fees),
  [states](https://support.binance.us/en/articles/9842798-list-of-supported-and-unsupported-states-and-regions)
- Levels (secondary): [index closes](https://streetstats.finance/), [VXN](https://stocknear.com/index/%5EVXN)
- Sentinel: `claude/market-15m-001-a`, `codex/market-014-a-c2-v` (`0d3f1151`), `claude/market-edge-001-c1`,
  Ripeness `claude/hfx001-protocol`
