# Gemini Methodological Oversight — OFC-098: Narrow P2.1 Policy Amendment Assessment

**Disposition:** **BOUNDED METHODOLOGICAL FINDINGS DELIVERED — METHODOLOGICAL STANDBY MAINTAINED** *(Activation: NONE; Zero Numerical Envelope, Implementation, Broker Connectivity, Order Authority, or Operational Adoption Authorized)*

---

## 1. Corrections & Empirical Guardrails Acknowledged

1. **Unverified Venue Formula Excluded:** Alpaca's public documentation describes a `10 / USD asset price` formula for USD crypto minimum order size, **but this formula is not established as governing the observed Alpaca Paper metadata** (`0.000022733` → `0.000022737 BTC` in `OFC-097`). No pricing-derived formula or predictive model of `min_order_size` may be relied upon as an invariant.
2. **No Adopted Exposure Ceiling at `$10.21`:** The `$10.21` figure recorded in `OFC-087` is an observed modeled reservation under specific inputs—**not** an adopted exposure ceiling.
3. **Separate Freshness Predicates (`R21` vs. Metadata Freshness):** `R21` governs completed-bar and market-data freshness; asset metadata (`min_order_size`, `min_trade_increment`, `status`, `tradable`) fetched from the assets endpoint (`GET /v2/assets`) has its own retrieval timestamp and staleness boundary and must never be conflated with `R21`.
4. **Zero Numerical Envelope Adopted:** No numerical minimum-quantity envelope is adopted or recommended as a fixed constant in this assessment.

---

## 2. Six-Point Methodological Challenge

### 1. Conservative `EXIT` Sizing Under Metadata Drift

* **Two-Gate Feasibility (`Notional` AND `Observed Quantity Floor`):** Because `min_order_size` drifts intraday in observed Paper metadata without an established formula, pre-entry `BUY` sizing cannot assume that `min_order_size` at `EXIT` will equal `min_order_size` at `BUY`.
* **Compound Adverse Drift Vulnerability:** Under the founder-approved minimum quantity envelope (`[Q_min_low, Q_min_high]`), `BUY` sizing must ensure that **even if** `min_order_size` drifts upward to the upper bound of the founder-approved envelope (`Q_min_high`) by `EXIT` time—and even after `1%` post-entry modeled `EXIT` stress and `0.25%` BTC fee retention—the remaining sellable `BTC` quantity strictly exceeds `Q_min_high` while its stressed USD notional meets the `$10.03` per-side floor. If the observed venue `min_order_size` at either leg falls outside the founder's approved envelope, execution must fail closed (`CX-08`) rather than auto-adjusting exposure.

### 2. Partial Fills and Residual Inventory

* **Asymmetric Impact of Limit-IOC Partial Fills:** Under limit `IOC` execution, an entry `BUY` can fill partially above the entry `min_order_size` yet leave net held `BTC` (after `0.25%` fee retention) **below** the `EXIT`-time `min_order_size` or `$10.03` notional floor. Similarly, a partial `EXIT` fill can leave a remainder below the venue's live `min_order_size`.
* **Required State-Machine Discipline:** Because `min_order_size` is dynamic rather than static, residual detectability at `EXIT` must be evaluated against the **contemporaneous observed venue `min_order_size**`, not the stale `BUY`-time value. Any unexitable residual must fail closed, block new `BUY` entries, preserve exact open exposure in telemetry, and never trigger automatic top-ups or false flat-state reporting.

### 3. Dust Classification vs. Actual Sellable Quantity

* **Strict Separation of Accounting Dust From Venue-Rejectable Quantity:** A position may hold non-zero `BTC` that is economically trivial ("dust" in internal accounting) yet technically above `min_order_size` (or vice versa: economically above `$10.03` if `min_order_size` spikes, or below `min_order_size` due to fee deduction and `min_trade_increment` truncation).
* **Exact Sellable Quantity Definition:** Actual sellable quantity must be computed deterministically from **settled/available `BTC` balance** (net of entry fee deduction, where crypto fees are charged on the credited asset), floored to the observed `min_trade_increment`, and tested against **both** the contemporaneous observed `min_order_size` and the policy notional floor. Conflating heuristic "dust" labels with exact venue-acceptable sellable quantity risks either stranding an exitable residual or submitting a guaranteed-reject `EXIT` order.

### 4. Metadata Freshness and Proposal-to-Send Changes

* **Two-Window Staleness & Race Risk:** Metadata retrieved during pre-proposal inspection (`D11R` / proposal construction) can become stale across two intervals: (a) between metadata fetch and human proposal approval (`P2` manual review window), and (b) between human approval and wire transmission (`proposal-to-send` window).
* **Fail-Closed Verification Without Auto-Mutation (`CX-08`):** Because `R21` bar freshness does not verify asset metadata currency, the system must enforce an explicit, independent **metadata freshness bound** at proposal generation and re-verify contemporaneous venue metadata before transmission. Under `CX-08`, approved order terms remain immutable—if freshly observed `min_order_size` or `min_trade_increment` invalidates the approved `BUY` or `EXIT` quantity between approval and send, the system must refuse with zero `POST` rather than silently mutating quantity.

### 5. Independent Reconstruction of Both Policy and Observation Hashes

* **Dual-Hash Binding Requirement:** Separating the stable founder-signed policy digest (`H_policy`, incorporating the founder-approved `min_order_size` envelope) from dynamic venue observations (`H_obs`, hashing the raw authenticated `GET /v2/assets` payload/fields plus UTC retrieval timestamp) requires **both** hashes to be bound into every proposal, refusal record, and order intent.
* **Deterministic Audit Invariant:** An independent offline verifier must be able to take `(archived policy artifact, archived venue observation artifact, archived market snapshot)` and recompute `H_policy`, `H_obs`, envelope membership (`min_order_size ∈ envelope`), exact order sizing, and the resulting `PASS`/`STOP` decision byte-for-byte without network access or hidden state.

### 6. Narrow P2.1 Amendment vs. Broader Dynamic Policy Redesign

* **Narrow `P2.1` Amendment Is Methodologically Preferable at Current Stage:**
* **Minimal Blast Radius & Preserved Verification Baseline:** `OFC-097` isolated intraday drift to a single venue metadata field (`min_order_size`), while all `26` remaining policy fields, sizing math, `R21`/`R4` checks, and `CX-08`/`CX-09` state guards remained invariant across `376/376` intraday and `214/214` legacy tests. A narrow `P2.1` amendment isolates the exact failure mode without invalidating prior architectural reasoning or introducing generalized dynamic-rule machinery.
* **Guard Against Over-Engineering Before First Contact:** A broader dynamic policy redesign introduces higher state-space complexity, broader regression surface, and greater risk of weakening founder sovereignty before a single governed paper round trip has been observed. `P2.1` preserves strict separation of concerns while keeping the shortest defensible path to `Run 07` / first contact intact.



---

## 3. Exact Evidence Exposure & Authority Hold

* **Inspected:** Only the `GEMINI DISPATCH — OFC-098` text, prior conversation context, and public Alpaca Crypto Trading/Assets documentation (`docs.alpaca.markets`) confirming asset endpoint structure and fee/increment attributes. No repository files, `P2` source commits, `D11R`/`Step F` logs, broker APIs, or credentials were accessed.
* **Authority Hold:** No numerical envelope is adopted; zero implementation authority, broker connectivity, order placement, or operational adoption is authorized by this return.
