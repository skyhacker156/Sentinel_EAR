# Gemini Methodological Oversight — OFC-097: Empirical Intraday Venue Metadata Drift

**Disposition:** **INTRADAY VENUE METADATA DRIFT RECONCILED — THREE-TIER SEPARATION METHODOLOGICALLY SOUND SUBJECT TO STRICT INVARIANT & EXIT-FEASIBILITY CONSTRAINTS (STANDBY MAINTAINED)** *(Activation: NONE; Center of Gravity: First governed round trip and scalable bounded autonomy; Zero Tolerance/Waiver, Implementation Authority, Broker Connectivity, Order Authority, or Operational Adoption Granted)*

---

## 1. Empirical Diagnosis: Why `min_order_size` Drifted Intraday (`0.000022733` → `0.000022737 BTC`)

* **Observed Founder Evidence (`2026-12-05T03:03:06Z` → `03:24:37Z`):** Across a `21m 31s` interval between initial `D11R` and `Step F`, Alpaca's reported `min_order_size` for `BTC/USD` moved by `+0.000000004 BTC` (`+0.0176%`), shifting the canonical policy digest from `e66c81df...` to `da0f11a6...` and causing deterministic fail-closed refusals across every replay offset (`+0s`, `+2s`, `+5s`, `+10s`, `+15s`).
* **Structural Mechanism:** Alpaca defines USD-pair crypto `min_order_size` dynamically as `10 / USD asset price` rounded to 9 decimal places (`10 / 0.000022733 ≈ $439,889` or scaled `1 / USD asset price ≈ $43,989` vs. `1 / 0.000022737 ≈ $43,981` — a `~$7.74` / `-0.0176%` reference price tick). Because `min_order_size` is a **price-indexed venue variable** rather than a static rule constant, hashing raw venue asset metadata into a founder-signed static policy digest couples founder governance to continuous intraday price ticks.

---

## 2. Methodological Validity of the Three-Tier Separation

Separating **stable founder-governed policy**, **authenticated dynamic venue observations**, and **exact proposal-specific evidence and authorization** is **methodologically valid and eliminates a category error**—provided strict boundaries prevent dynamic venue values from weakening risk or governance invariants:

| Layer | Content & Mutability | Governing Authority & Verification Rule |
| --- | --- | --- |
| **1. Stable Founder-Governed Policy** | Immutable governance rules, risk invariants (`R21`, `R4`, `CX-08`, `CX-09`), notional floor (`$10.03`), fee buffer (`0.25%`), proposal headroom (`20 bp`), modeled `EXIT` stress (`1%`), hold/retry ceilings, and **hard invariant bounds** (e.g., upper/lower safety rails on acceptable venue parameters). | Signed/pinned by founder (`D2` / session grant). Cannot be altered by runtime observations or autonomous logic. |
| **2. Authenticated Dynamic Venue Observations** | Timestamped, authenticated `GET /v2/assets` and market-data snapshots (`min_order_size`, `min_trade_increment`, `status`, `tradable`, `bid`/`ask`, completed bars) fetched at runtime. | Authenticated via TLS/broker response provenance, freshness-checked (`R21`), and validated against **founder-governed invariant bounds** (never treated as unconstrained overrides). |
| **3. Exact Proposal-Specific Evidence & Authorization** | Deterministic binding of `(Layer 1 Policy Digest + Layer 2 Observed Snapshot SHA-256 + Computed Order Parameters)` into each `BUY`/`EXIT` proposal, its immutable `CX-08` execution record, and its authorization/consumption token. | Reconstructable byte-for-byte post hoc; in `P2`, founder signs the exact proposal; in `P3`, session executes only if deterministic reconstruction passes all Layer 1 invariants against Layer 2 snapshot. |

---

## 3. Critical Challenge: Can Dynamic Observations Be Incorporated Without Weakening Controls?

Incorporating dynamic venue metadata preserves all four governance pillars **only if** four strict conditions hold:

1. **Risk Limits Cannot Be Relaxed by Venue Metadata:**
* Dynamic venue fields (`min_order_size`, `min_trade_increment`) may **tighten** order sizing or trigger fail-closed refusal (`CX-08`), but must **never weaken** founder-set risk limits. Even if Alpaca reports a lower `min_order_size`, the founder's `$10.03` per-side notional floor, `1%` adverse stress, `0.25%` fee retention, and maximum reservation ceiling (`~$10.21`) remain strictly binding. Conversely, if `min_order_size` rises above a founder-defined sanity ceiling, execution must fail closed rather than silently scaling exposure upward.


2. **Evidence Reconstruction Must Bind Both Hashes Separately:**
* Removing `min_order_size` from the static founder policy digest (`Layer 1`) does not permit omitting it from auditability. Every order intent and refusal must hash and persist the exact authenticated `Layer 2` venue metadata snapshot (`SHA-256` + UTC retrieval timestamp) alongside the `Layer 1` policy digest so any independent verifier can deterministically reproduce the exact arithmetic (`0.000022737 BTC` vs. `0.000230878 BTC`) from archived artifacts alone.


3. **Founder Authority Remains Sovereign Over Bounds & Exposure:**
* Founder authority is preserved when the founder defines **both** the static policy parameters **and** the permissible invariant envelope for dynamic fields (e.g., `tradable == true`, `status == active`, explicit upper bound on `min_order_size` and `min_trade_increment`, zero upward exposure scaling). Dynamic observations supply runtime inputs within founder-authorized rails—they never grant self-modifying authority.


4. **Inventory-Reducing `EXIT` Feasibility Must Account for Post-Entry `min_order_size` Drift:**
* **Key Operational Vulnerability:** Because `min_order_size` varies inversely with `BTC/USD` price (`10 / USD price`), a post-entry drop in `BTC/USD` price **increases** `min_order_size` while simultaneously reducing the USD value of held `BTC`.
* Therefore, pre-entry `BUY` sizing must evaluate `EXIT` feasibility not only against the `$10.03` notional floor under `1%` adverse price stress, but also against the **stressed `EXIT` `min_order_size`**` (`min_order_size` implied at `bid × (1 - 0.01)` plus rounding margin), so a `1%` adverse move neither drops `EXIT` notional below `$10.03` nor pushes net sellable quantity (`filled_qty - 0.25% fee`) below the venue's updated `EXIT`-time `min_order_size`.



---

## 4. Observed Intraday Drift vs. Unproven Assumptions About Venue Update Cadence

| Epistemic Category | Exact Status Under Current Evidence | Methodological Rule |
| --- | --- | --- |
| **Observed Intraday Metadata Drift** | **Empirically Established (2 Observations):** Between `2026-12-05T03:03:06Z` and `03:24:37Z` (`21m 31s`), `BTC/USD` `min_order_size` changed from `0.000022733` to `0.000022737 BTC` (and previously from `0.000016867` in `OFC-087`). The diagnostic replay (`+0s` to `+15s`) proved that digest pinning across multi-minute gaps fails deterministically when this field updates. | Treat `min_order_size` as **non-stationary intraday** across any non-zero time horizon. |
| **Venue Update Cadence & Trigger Mechanism** | **Unproven / Unknown:** Two snapshots separated by `21m 31s` (plus a 5-point replay within a single short window) establish *that* `min_order_size` changes intraday, **not** *how frequently* Alpaca recomputes it (e.g., per-tick, every `N` seconds, per minute bar, on a fixed price-move threshold, or asynchronously across cache nodes). | **Do not assume** a fixed refresh interval, a cache-stability window (e.g., "safe for 60 seconds"), or monotonic consistency between `GET /v2/assets` and the order-matching engine. Always fetch `min_order_size` atomically alongside proposal construction and fail closed (`CX-08`) on venue rejection. |

---

## 5. Exact Evidence Exposure & Authority Hold

* **Inspected:** Only the `GEMINI DISPATCH — OFC-097` text, prior conversation context, and public Alpaca Crypto Trading documentation (`docs.alpaca.markets`) confirming the `10 / USD asset price` `min_order_size` formula. No repository files, `D11R`/`Step F` logs (`2026-12-05T03:03:06Z`, `03:24:37Z`), digest artifacts (`e66c81df...`, `da0f11a6...`), replay logs, broker APIs, or credentials were accessed.
* **Authority Hold:** No tolerance or waiver is adopted; zero new implementation authority, broker connectivity, order placement, or operational adoption is authorized by this return.
