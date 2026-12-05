### OPERATION SUBUTAI — OFC-173 Methodological Oversight Assessment

* **Role:** Methodological Oversight (Gemini)
* **Candidate Referenced:** `f08bc400a229f3b386060375ccc414a5e97eb853` (documented report; no independent repository inspection or test execution performed in this session)
* **Activation / Standing Constraints:** `NONE` / Paper brokerage only, BTC/USD only, 1 manually governed round trip, $\le \$15$ reservation, no live capital, no silent waivers.

---

### 1. Necessity of Independently Corroborated Intraday Inventory

**Verdict: Stronger than the bounded paper experiment warrants, provided residual uncertainty is explicitly bounded rather than flattened.**

* Requiring a second, independent intraday source of net sellable BTC inventory prior to execution imposes a production-grade multi-feed reconciliation standard onto a $15 single-round-trip paper probe.
* Because the engine now classifies unattributed inventory discrepancies as `EXITED_PENDING_ATTRIBUTION` rather than falsely asserting flatness, the primary safety invariant (never misclassify uncertain exposure as flat) is preserved without a secondary intraday feed.

### 2. Defensibility of Authenticated Venue Position + Terminal Order Status + Gross Fill Evidence

**Verdict: Yes, for establishing a bounded, explicitly limited execution experiment—not full accounting closure.**

* Authenticated venue position queries, terminal order states (`FILLED`), and gross fill records are sufficient to observe order lifecycle mechanics, fee-deduction behavior on the credited asset, and venue response latency under real paper-brokerage conditions.
* The scope must remain explicitly labeled as **execution-lifecycle observation**, acknowledging that venue-reported net inventory is treated as an uncorroborated single-source observation until end-of-day (EOD) account activity records settle.

### 3. Minimum Evidence: Successful Order Execution vs. Fully Certified Round-Trip Closure

| Classification Tier | Minimum Required Evidence | Permitted Claim |
| --- | --- | --- |
| **Successful Order Execution** | Authenticated `BUY` and `SELL` terminal `FILLED` order records, timestamps, order IDs, gross filled quantities/prices, and post-exit venue position snapshot (`0` or dust within fee tolerance). | Both legs executed on venue under manual governance; exit did not deadlock on gross-vs.-net quantity mismatch. |
| **Fully Certified Round-Trip Closure** | All execution evidence above **plus** EOD Alpaca account activities ledger entries, unambiguous fee-to-fill mapping, and exact reconciliation of `gross_buy - buy_fee - gross_sell == residual_position`. | Complete deterministic accounting closure; promotion out of `EXITED_PENDING_ATTRIBUTION` to verified `FLAT`. |

### 4. Circular Experimental Dependency on Post-Trade Fee Evidence

**Verdict: Yes—requiring verified account-specific fee posting before executing the first trade creates a strict circular dependency.**

* Alpaca's crypto fee treatment and EOD activity posting format for this specific paper account cannot be empirically observed without generating an actual fill.
* Attempting to resolve exact fee-to-fill attribution purely through synthetic tests or documentation inference before running a $15 paper round trip consumes remaining compute (e.g., Codex's ~5% reserve) on untested assumptions rather than capturing primary empirical data.

### 5. Pre-Entry Mandatory Requirements vs. Explicitly Deferred Post-Trade Observations

* **Mandatory Before Entry (Non-Negotiable):**
1. Completion of Claude's two targeted fixes: **fresh account eligibility verification** and **closure evidence binding** on candidate `f08bc400a229f3b386060375ccc414a5e97eb853` (or its immediate successor pin).
2. Strict enforcement of the `EXITED_PENDING_ATTRIBUTION` state when post-sell venue position or fee attribution remains unresolved (no automatic flattening).
3. Manual human approval gates on both entry and exit orders, $\le \$15$ notional cap, and single-round-trip termination.


* **Legitimately Deferred Under Explicit Founder Amendment:**
1. Secondary independent intraday source of net sellable BTC inventory.
2. Pre-trade verification of account-specific crypto fee treatment and EOD activity ledger mapping (to be captured empirically from the round trip and its subsequent EOD statement).


### 6. Assumptions, Falsification Conditions, and Residual Risks

* **Key Assumptions:**
* Documented reports of the 15/15 preflight checks and 742 regression tests accurately reflect the active candidate state.
* Alpaca Paper applies fee mechanics (charging on the credited asset and posting via EOD activities) consistently enough to observe in a single round trip.


* **Falsification Conditions (Experiment Fails / Halts Immediately):**
* The engine refuses a valid exit due to fee-adjusted inventory mismatch (falsifying the F-4 remediation).
* The engine classifies an unverified or nonzero post-exit balance as `FLAT` instead of `EXITED_PENDING_ATTRIBUTION` (falsifying the core safety invariant).
* Any order submits without explicit manual authorization or exceeds the $15 reservation.


* **Residual Risks:**
* **Unattributed Dust / Concealed Residual:** Consistently truncated or understated venue position responses could leave microscopic BTC dust unrecorded until EOD activities post; mitigated by preserving `EXITED_PENDING_ATTRIBUTION` and prohibiting subsequent entries.
* **Compute Exhaustion:** With Codex at ~5% allowance, any post-trade schema adjustments should remain minimal and strictly scoped to observed EOD activity records rather than architectural expansion.