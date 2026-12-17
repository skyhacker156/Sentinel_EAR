### Recommendation: **HOLD** (Manual Paper Workflow Pending Ticket & Account Evidence)

For a U.S. individual in Massachusetts using a manual TradingView ticket connected to **Alpaca Paper** (long-only, no borrowing, one position, $15 paper BUY reservation ceiling inclusive of costs, and a $2,700 equity floor; $100, $500, and $3,000 treated strictly as hypothetical unleveraged scenarios), **HOLD** is the disciplined choice. The $100 and $500 standalone scenarios sit below the $2,700 floor, and key manual TradingView-to-Alpaca ticket mechanics and live account/permission state are unverified from public snippets alone.

---

### Regulatory & Settlement Regimes (2026)

* **Legacy PDT Regime vs. Intraday Margin Framework:** Under legacy FINRA Rule 4210 pattern day trader rules, margin accounts executing 4+ day trades in 5 business days faced a $25,000 minimum equity requirement. Secondary/regulatory summaries indicate the SEC approved eliminating that $25,000 PDT threshold in April 2026 with a June 4, 2026 effective date transitioning toward risk-based intraday margin requirements (and up to an 18-month broker implementation window where applicable). *Unresolved conflict / verification limit:* Full FINRA Rule 4210 text in the retrieved snippet is from a December 2025 proposed rule filing (`SR-FINRA-2025-017`), and exact Alpaca live-account margin/intraday adoption terms were not directly confirmed in an official Alpaca rule notice snippet.
* **Cash Account & T+1 Settlement:** Cash accounts are not subject to margin day-trading rules but remain governed by **T+1** settlement and unsettled-funds/good-faith/free-riding restrictions until proceeds settle.
* **Simulator vs. Live Permission:** Alpaca's paper environment simulates order fills without simulating real-world latency/slippage, queue position, regulatory fees, or dividends, and paper fills **never** establish live trading permission or account status.

---

### Market & Execution Comparison (Regular Session, 1 Position, ≤$15 BUY Cap)

| Dimension | Fractional US Stocks | Fractional Broad-Market ETFs | Spot Crypto (Alpaca) |
| --- | --- | --- | --- |
| **Order Minimums & Increments** | $1 minimum notional on fractionable equities; supports `qty` or `notional` (not both) | Fractionable exchange-listed ETFs subject to Alpaca `fractionable` flag | Separate asset class; crypto TIF/order rules differ from equities (snippet confirms `GTC`/`IOC` for crypto) |
| **Entry & Complete Exit** | Long-only on fractional orders; fractional sells marked long; full position close requires closing entire remaining `qty` | Same fractional/long mechanics when enabled; full exit must clear full remaining share quantity | Separate crypto order/execution path; manual TradingView ticket support not confirmed in snippets |
| **Settlement & Buying Power** | Margin vs. cash / **T+1** rules apply in live accounts; paper balance resets manually | Same equity settlement/buying-power rules as US stocks | Distinct from equity T+1 settlement; verify live vs. paper availability separately |
| **Costs, Spread & Delay** | Zero-commission framing in docs, but spread/NBBO at submission and paper simulator limits apply (no regulatory fees/slippage/queue modeling in paper) | Same NBBO/spread & paper simulator caveats; verify ETF fractionability | Separate crypto venue/TIF rules; fee/spread/ticket details unverified in snippets |
| **Practical Movement Evidence** | Regular session NBBO/price movement; $15 cap restricts single-position size heavily | Broad index movement; $15 cap restricts notional exposure | 24/7 market structure rather than regular equity session alone |

* **API vs. Manual TradingView Gap:** Alpaca's Trading API documents `POST /v2/orders` fractional/notional and limit order parameters (`qty` or `notional`, `time_in_force`, `limit_price`), whereas **manual TradingView order-ticket support for fractional equity/ETF limit orders on both buy and sell/full-close sides** is **not verified** from official TradingView/Alpaca docs in retrieved snippets and must be treated as unknown until checked.

---

### Smallest Non-Trading Check & Source Citations

* **Smallest Non-Trading Check:** Inspect the non-executed TradingView order-entry ticket connected to Alpaca Paper (without submitting any order or touching live credentials) to verify whether the ticket exposes fractional quantity/notional fields and limit-order selection on both buy and sell/close controls.
* **Sources (all snippet-only in retrieved results):**
* Alpaca Docs — *Fractional Trading* (`[https://docs.alpaca.markets/us/docs/fractional-trading](https://docs.alpaca.markets/us/docs/fractional-trading)`)
* Alpaca Docs — *Paper Trading* (`[https://docs.alpaca.markets/us/docs/paper-trading](https://docs.alpaca.markets/us/docs/paper-trading)`)
* Alpaca Learn — *Trading API Order Types and Time in Force Explained* (Mar 4, 2022) (`[https://alpaca.markets/learn/13-order-types-you-should-know-about](https://alpaca.markets/learn/13-order-types-you-should-know-about)`)
* FINRA — *Text of the Proposed Rule Change (SR-FINRA-2025-017)* (Dec 2025) (`[https://www.finra.org/sites/default/files/2025-12/SR-FINRA-2025-017.pdf](https://www.finra.org/sites/default/files/2025-12/SR-FINRA-2025-017.pdf)`)
* Tastytrade / Britannica — 2026 PDT transition & T+1 summaries (`[https://tastytrade.com/learn/markets/industry/pattern-day-trading/](https://tastytrade.com/learn/markets/industry/pattern-day-trading/)`, `[https://www.britannica.com/money/pattern-day-trader-rule](https://www.britannica.com/money/pattern-day-trader-rule)`)



*(MINI closed. HFX-001 economic STOP. Activation NONE.)*