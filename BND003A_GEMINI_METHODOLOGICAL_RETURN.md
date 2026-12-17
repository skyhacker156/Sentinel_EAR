### Verdicts & Core Premise Challenge

* **Public Flight-Level Claim Verdict:** **UNRESOLVED** (not established as a hard exclusion from public evidence alone at cutoff $T$, nor proven impossible under every conceivable assumption).
* **Historical Testability Verdict:** **PARTIALLY TESTABLE WITH STRICT BOUNDARIES** — post-hoc records can test *outcomes* and *retrospective tail-number attribution*, but **cannot** reliably reconstruct unarchived live public display states, update-receipt timestamps, or silent substitutions/swaps that were not logged at $T$.

The underlying premise—that a public observer at cutoff $T$ can rule out an outbound gate departure before deadline $D$ because the associated inbound aircraft $A$ is airborne—fails as a **hard exclusion** on three structural grounds:

1. **Aircraft-to-Flight Non-Equivalence:** An association between outbound flight $F$ and inbound aircraft $A$ at $T$ is a current assignment/display state, not an immutable contract. Airlines can perform aircraft swaps, assign spare/idle aircraft already on the ground, or re-sequence rotations before pushback.
2. **Gate Departure vs. Takeoff & Cancellation:** Gate departure (pushback/off-block) is distinct from wheels-off/takeoff and distinct from cancellation (which produces no measured departure delay).
3. **Public Visibility & Timing Lag:** Public feeds/displays reflect what the airline/aggregator publishes at $T$, not necessarily real-time operational dispatch state, exact timestamp granularity, or full version history.

---

### Minimum Evidence for a Defensible Prospective Guarantee

To establish a **hard exclusion** (rather than a probabilistic forecast or historical correlation) that flight $F$ cannot push back before $D$ given evidence by $T$:

* **Complete Aircraft-Feasibility Proof:** Proof that *every* aircraft capable of operating $F$ (both inbound $A$ and any grounded/spare/swap candidate at the airport) cannot legally/physically reach the gate and complete minimum required ground turn before $D$—which public observers generally cannot verify because unannounced ground swaps/spares and internal airline dispatch constraints are not fully exposed publicly.
* **Known, Auditable Cutoff State:** Exact clock alignment, timestamp provenance showing receipt at or before $T$, and explicit handling of missing/stale updates.

---

### Prior-Art & Evidence Findings

1. **Planned Assignment, Version History, Update Receipt & Access:**
* **14 CFR § 234.4 & BTS Form 234 (Technical Directive No. 40):** Mandates monthly reporting by covered carriers including **Aircraft tail number**, scheduled/actual departure and arrival times, wheels-off/on, cancellation codes, delay causes, and post-diversion tail numbers. *Crucial distinction:* This is a **historical post-flight reporting regime**, not a live feed or an immutable versioned log of *when* a public display showed an assignment at cutoff $T$. Live flight-status/display feeds and historical replay services vary by provider in update latency, field completeness, historical replay availability, and commercial/API access terms (unverified beyond public regulatory/overview snippets).


2. **Lower Bounds on Gate Turnaround:**
* Turnaround time (in-block/chocks-on to off-block/pushback) encompasses passenger deplaning/boarding, baggage/cargo handling, servicing/refueling/cleaning, and dispatch.
* **Categories differ sharply:** *Physical/operational minima* depend on aircraft size, ground equipment, and parallel task critical paths; *regulatory/crew rules* govern duty limits and minimum connection times (e.g., crew change vs. same-aircraft turn); *airline schedule targets* are planning buffers (often ~25–35+ min for narrow-bodies and longer for wide-bodies in reported industry/academic contexts, varying by carrier and sector); *statistical percentiles* reflect realized distributions rather than a universal hard floor across all operations. A hypothesized "20-minute gate-in to gate-out minimum" is a modeling hypothesis, not a universal physical or regulatory law across all aircraft and airports.


3. **Closest Published Methods & Public Estimates:**
* Airline disruption/recovery optimization models (e.g., mixed-integer aircraft/crew recovery formulations and benchmark frameworks) model aircraft swaps, spare/reassigned aircraft, turnaround times, and network propagation. However, they typically optimize airline operational schedules using internal fleet/crew/airport constraints rather than providing a **public-observer hard impossibility proof** before $D$ under arbitrary unlogged swaps.
* Public departure estimates visible at $T$ are **operational estimates or predictive/statistical ETAs**, not formal proofs of impossibility.



---

### Evidence Table

| Source / Evidence Type | Author / Issuing Body & Date | Stable URL | Field / Section & Access Depth | Role & Limitation for Claim |
| --- | --- | --- | --- | --- |
| 14 CFR § 234.4 (On-Time Performance Reporting) | U.S. DOT / eCFR (current as of 12/10/2026; amended 11/23/2026) | [https://www.ecfr.gov/current/title-14/part-234/section-234.4](https://www.ecfr.gov/current/title-14/part-234/section-234.4) | Reporting items (1)–(26), incl. tail number, times, delays, cancellations; **snippet-only** | Confirms official tail-number reporting post-operation; no live $T$-timestamped display history |
| BTS Technical Directive No. 40 (2026) | Bureau of Transportation Statistics (2026) | [https://www.bts.gov/explore-topics-and-geography/modes/aviation/number-40-technical-directive-reporting-time](https://www.bts.gov/explore-topics-and-geography/modes/aviation/number-40-technical-directive-reporting-time) | Form 234 data requirements & tail-number rules; **snippet-only** | Clarifies post-hoc reporting conventions (including swaps/diversions); not real-time public proof |
| Large-Scale Airline Crew Recovery Using Mixed-Integer... | INFORMS *Transportation Science* (Dec 23, 2025) | [https://pubsonline.informs.org/doi/10.1287/trsc.2025.0105](https://pubsonline.informs.org/doi/10.1287/trsc.2025.0105) | Sec. 2.1 Crew Recovery, FDP & turnaround/connection times; **snippet-only** | Models aircraft/crew connections & turn times; relies on internal/operational parameters |
| RecovAir: Model-driven airline scheduling tool... | *Frontiers in Built Environment* (May 11, 2025) | [https://www.frontiersin.org/journals/built-environment/articles/10.3389/fbuil.2025.1545491/full](https://www.frontiersin.org/journals/built-environment/articles/10.3389/fbuil.2025.1545491/full) | Sec. 2.1 Scenarios (ATT, ART, MDBC, BTS tail-num mapping); **snippet-only** | Illustrates swap/reassignment tolerances and BTS-based modeling; not a public impossibility bound |
| Aircraft Turnaround: What Happens in 25 Minutes | MiGFlug / industry summary (Nov 19, 2026) | [https://migflug.com/afterburner/aircraft-turnaround-explained-25-minutes-refuelling-catering-ground-handling/](https://migflug.com/afterburner/aircraft-turnaround-explained-25-minutes-refuelling-catering-ground-handling/) | Turnaround workflow & reported turn benchmarks; **snippet-only** | Secondary summary of turn mechanics/averages; does not establish a universal hard floor |

---

### Most Decisive Falsifier

Any **single documented case** (strictly using evidence timestamped at or before $T$) in which inbound aircraft $A$ is reported airborne at $T$ too late to land, reach the gate, and complete the assumed minimum turnaround before $D$, yet the specified flight **still departs its gate before $D$**—whether via an unannounced aircraft swap onto a spare/already-present airframe, a shorter actual turn than hypothesized, a stale/inaccurate airborne status at $T$, or a clock/timestamp discrepancy—**falsifies** the claim that public evidence of $A$ being airborne at $T$ suffices to rule out pre-$D$ gate departure.

*(All existing experimental holds preserved. MINI closed. HFX-001 STOP. Activation NONE.)*