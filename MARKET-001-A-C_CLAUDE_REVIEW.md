# MARKET-001-A-C — Economic feasibility (Claude)

Sentinel Labs / Subutai / MARKET-001-A · 16 December 2026 · Documentary review and hypothetical arithmetic only. No quotes, account access, orders, code or activation. MINI closed. HFX-001 economic STOP. Activation NONE.

Dispatch: `MARKET-001-A_Claude.txt` on `dispatch/market-001-a-c` at 343da17cdd0b8da38723149096fa22348a217bd1.

## Sources

All accessed 16 December 2026 through search snippets only, not full pages.

- Alpaca, Crypto Spot Trading Fees (docs page updated 2025-09-24): https://docs.alpaca.markets/docs/crypto-fees
- Alpaca, Crypto Trading (US docs, updated 2026-04-20): https://docs.alpaca.markets/us/docs/crypto-trading
- Alpaca, What regions support cryptocurrency trading (as of Oct 9, 2025): https://alpaca.markets/support/what-regions-support-cryptocurrency-trading
- Alpaca, Fractional Trading: https://docs.alpaca.markets/docs/fractional-trading
- Alpaca, minimum notional FAQ: https://alpaca.markets/support/can-we-submit-orders-smaller-than-1-usd-in-notional-value
- Alpaca, Regulatory Fees: https://docs.alpaca.markets/docs/regulatory-fees
- Alpaca, regulatory fees support page: https://alpaca.markets/support/regulatory-fees
- FINRA Regulatory Notice 26-10 (effective June 4, 2026; phase-in ends Oct 20, 2027): https://www.finra.org/rules-guidance/notices/26-10
- Alpaca, "FINRA Retires the PDT Rule" (updated 2026-06-04): https://alpaca.markets/blog/finra-retires-the-pdt-rule-introducing-alpacas-new-intraday-margin-framework/
- Alpaca, Intraday Margin Rule for Non-Leverage Margin Accounts: https://docs.alpaca.markets/docs/understanding-the-new-intraday-margin-rule

**Not verified:**

- the current brokerage fee schedule PDF, including the CAT rate;
- the Massachusetts crypto listing on the current page;
- the crypto minimum order size;
- whether TradingView's Alpaca ticket supports fractional or crypto orders in paper;
- whether paper accounts charge fees.

## Trading rules: three regimes

- **Old PDT regime (equities in margin accounts):** a pattern day trader was anyone with four or more day trades in five business days, subject to a $25,000 minimum.
- **New intraday regime:** in force since June 4, 2026 under RN 26-10. Alpaca says it removed the PDT designation and the $25,000 minimum in production for Trading API users on June 4, 2026. Firms may keep their own house requirements.
- **Cash account settlement:** equities settle T+1. Unsettled proceeds limit how soon money can be reused, independent of PDT. Whether this account is a cash or margin account is unknown.
- **Crypto:** not marginable and not subject to PDT.

**What applies to the founder (pending evidence):**

- Massachusetts appears on Alpaca's eligible-jurisdiction list as of Oct 2025; the current page is unverified.
- Alpaca says all paper accounts have crypto.
- A paper fill implies nothing about live permission.
- $100 and $500 cannot clear the $2,700 floor. $3,000 can.

## Hypothetical $10 notional, regular session

- **Crypto fees:** Tier 1 is 0.15% maker and 0.25% taker. The fee is charged in the asset received: crypto on a buy, USD on a sell. A limit order is not assumed to be a maker fill.

| Market | Fee-only round trip | +1% move | −1% move | Fee-only break-even |
|---|---|---|---|---|
| Fractional stock / broad ETF | about $0.01–0.02 (penny rounding of TAF, SEC and CAT fees; granularity unverified) | +$0.08–0.09 | −$0.11–0.12 | about 0.1–0.2% |
| Spot crypto, taker both sides | 1 − 0.9975² = 0.499% | +$0.050 | −$0.149 | 0.502% |
| Spot crypto, maker both sides | 0.300% | +$0.070 | −$0.130 | 0.300% |

**Excluded from the table** — they add to it and are unknown until observed:

- the bid/ask spread (about one relative spread per round trip);
- slippage from delay in manual entry.

**Account size:**

- Crypto fees are proportional, so account size changes nothing.
- Equity fees are a penny floor, so their percentage shrinks only as notional grows. The $15 ceiling caps notional at the same level for the $100, $500 and $3,000 scenarios, so the economics are identical across them.
- The equity CAT fee on a buy is charged on top of the notional, so a $15 order would exceed the ceiling. Notional must therefore be at most $14.99.
- The crypto buy fee comes out of the quantity received, so a $15 buy stays within $15.

## Result

- **Best candidate for a manual paper ticket check:** a fractional broad-market unleveraged ETF in the regular session. It has the lowest documented cost, a $1 minimum, and PDT no longer binds. This is ticket mechanics only, not an economic claim.
- **Disqualifying observation:** if the TradingView-connected ticket cannot submit a notional or fractional order, a whole ETF share costs more than $15 and the candidate fails.
- **Smallest missing evidence:**
  - the current Alpaca fee schedule: the CAT rate and rounding granularity;
  - confirmation that the TradingView paper ticket accepts fractional orders.
- **A net economic claim would also need:**
  - the bid/ask at decision time and at fill time, with timestamps;
  - fee records;
  - slippage over a sample declared in advance;
  - a signal specified in advance. HFX-001 STOP forbids this, so no economic claim is made.
