# MARKET-003-A — From synthetic replay to founder-local passive observation (Claude)

Sentinel Labs / Subutai / MARKET-003-A · 17 December 2026 · Documentary assessment only. Candidate: 2c78ac2 (12/12 checksums, 66/66 tests, 3/3 ledger hashes independently verified). No implementation, credentials, live connections, acquisition, broker access or orders. HFX-001 STOP. Activation NONE.

Sources (accessed 17 December 2026; snippets or stored copies):

- Alpaca, Real-time stock pricing data: https://docs.alpaca.markets/docs/real-time-stock-pricing-data
- Alpaca, WebSocket stream: https://docs.alpaca.markets/us/docs/streaming-market-data
- Alpaca, About Market Data API: https://docs.alpaca.markets/docs/market-data/getting-started/ and https://alpaca.markets/docs/market-data
- Alpaca, earlier v2 real-time documentation (deprecated): https://alpaca.markets/deprecated/docs/api-documentation/api-v2/market-data/alpaca-data-api-v2/real-time

## Smallest credible route

**Record now, decide later.**

1. A record-only collector captures raw IEX frames during the regular session, each stamped with its local receipt time.
2. At session end, the recording's SHA-256 is committed.
3. The existing frozen engine then replays the recording **offline**, through a thin schema adapter.

The live process never scores or decides anything. Point-in-time integrity rests on the engine's existing no-leakage property and on the committed recording hash. Rules are frozen before recording, so the shadow decisions remain prospective by design.

## 1. Data available with existing resources

- **Plan:** the free Basic plan gives real-time US equities from IEX only, with a WebSocket limit of 30 symbols.
- **Connections:** one concurrent stream connection is the norm; a second returns error 406.
- **Endpoint:** `wss://stream.data.alpaca.markets/v2/iex`.
- **Universe:** the frozen universe (at most 30 symbols) fits the plan.
- **Credentials:** paper-account API keys are required. Collecting them is outside this review and needs separate authorization.

## 2. Schema compatibility (real versus synthetic)

| Message | Real fields (Alpaca docs) | Synthetic engine | Adapter requirement |
|---|---|---|---|
| Trade `t` | S, i, x, p, s, c (conditions), t (RFC-3339, nanoseconds), z | S, i, p, s | Parse t to µs (rule: truncate). **Trade-condition policy undefined (blocker B3).** |
| Quote `q` | S, bx, bp, bs, ax, ap, as, c, t, z | S, bp, ap, t | Map directly. Sizes and conditions are recorded but unused. |
| Correction `c` | S, x, **oi, op, os, ci, cp, cs**, t, z | `c` keyed by i | Map oi to the original. **Register ci as a new id** so later cancels referencing ci resolve. Engine change via the adapter (B4). |
| Cancel/error `x` | S, i, x, p, s, a (C/E), t, z | `x` keyed by i | Treat both C and E as removal (decision to pin). |
| Status `s` | S, sc, sm, rc, rm, t, z | Boolean halted | **Status-code to halt/resume table undefined (B5).** |
| LULD `l` | S, u, d, i, t, z | Ignored | Consistent with C2: an LULD update is not a halt. |
| Batching | Data arrays of one or more messages; control messages are arrays of one | Frames with arrays | Compatible. Receipt time applies per frame. |

The documentation does not state which of `c`, `x`, `s` and `l` actually arrive on the IEX feed. It says corrections and cancels are subscribed automatically with trades. Delivery must be observed, not assumed.

## 3. Recording duration, storage, bandwidth, compute

These are estimates and must be confirmed by a pilot.

- **Duration:** about 09:25–16:01 ET per session. Eligibility starts at 10:05; the last decision is at 15:54:30.
- **Volume:** an IEX share of a few percent, with quotes sent on change, suggests roughly 50–300 messages per second across 30 liquid names. At about 150 bytes each, that is **0.1–1 GB of raw JSON per session**, and roughly 10–100 MB compressed. Bandwidth is about 10–50 KB/s: negligible.
- **Compute:** recording is trivial. Offline replay, however, has only been exercised on fixtures of about 40–100 minutes with thousands of messages. A full session of millions of quotes held in Python lists could need **1–3 GB of RAM**, and its runtime is unmeasured. A scale test on a synthetic full-session generator is required before admission (B6).

## 4. Windows PowerShell 5.1 and Python 3.12

- The engine is standard library only, and its ledger hashes are verified identical on Python 3.12 and 3.13 (Linux). **Windows byte reproducibility has not been verified.**
- The standard library has no WebSocket client. A pinned dependency (for example `websockets`) or a minimal client is needed — a new supply-chain item.
- **Clock:** receipt timestamps rely on the Windows clock (w32time). The collector must record clock-offset checks at the start and end of each session.
- **Unattended operation:** the PC must not sleep, update or reboot between 09:25 and 16:05 ET on trading days.

## 5. Minimum evidence and campaign duration

The frozen gate requires at least 20 included sessions, at least 200 resolved discordant decisions per compared pair, and missing outcomes below 20% per arm.

- **Sessions:** one per trading day, so at least 20 trading days.
- **Discordance:** the planning figure was about 11 discordant decisions per pair per session. That is unverified; the C3 fixtures show discordance can be zero.
- **Realistic campaign:** about **5–8 trading weeks**, allowing for lost sessions (outages, missed starts) and below-plan discordance. It could be indefinite if discordance is near zero. That outcome would itself be informative: Δρ rarely changes selections.

## 6. Can passive observation support the frozen comparisons?

**In principle, yes.** Every input to S_A, Δρ, eligibility, the outcomes and the placebo comes from IEX trades and quotes, and decisions never require execution.

**In practice, not without resolving B1–B5.** And the outside-review question from MARKET-001-D still stands unanswered: whether IEX-only volume is a stable proxy for activity on these symbols.

## 7. Founder workload and financial relevance

**Workload:**

- about 5–10 minutes per trading day: start, check, and commit the hash;
- about 30 minutes per week: replay and archive;
- one-time setup: keys, the dependency, power settings and the universe freeze.

**Financial relevance: low and indirect.**

- The result would show whether one price-response term improves an *attention* screen on IEX-only data.
- It establishes no edge, no executable bound and no financial outcome.
- HFX-001 STOP remains in force.

## Pre-acquisition requirements carried forward

- **R1 — Explicit latency identity.** The current gate silently defaults a missing `ell_s` to 30 (`report.py`: `r.get("ell_s", ELL // S)`, at two sites). Every comparison row must carry an explicit, valid `ell_s` in {30, 60}. A missing or invalid value must STOP.
- **R2 — Verifiable session binding.** The ledger header must record the raw recording's SHA-256. `session_id` must be **recomputed** by the gate from the ledger file (et_date and final hash), and the ledger must be re-verified against the recording by replay, not accepted from the report.

## Other material admission blockers

- **B1 — Quote freshness semantics (decision required).** The frozen rule treats a quote older than 2 s as stale. All fixtures refresh quotes every second. A real IEX stream is expected to send quotes **only on change**, so an unchanged, valid quote would make the symbol ineligible after 2 s. That would starve every arm, and the missing outcomes would trip the gate. Settling it means either a GPT- or founder-level decision on the semantics of freshness, or pilot evidence that every universe symbol quotes at least every 2 s. This is an input-validity rule, not an observer redesign, but it changes frozen behaviour.
- **B2 — Liveness versus quiet.** The 30-second gap rule cannot tell an outage from a quiet feed. The collector must record WebSocket ping/pong or other liveness, and the gap definition must use it.
- **B3 — Trade-condition policy.** Which conditions count toward n5, Bn, volume, episodes and SA — for example odd lots or out-of-sequence prints — is undefined.
- **B4 — Correction id lifecycle.** oi/ci mapping and the cancel-of-a-corrected-trade path, implemented as adapter rules with fixtures.
- **B5 — Status-code table.** The sc/rc codes that mean halt and resume.
- **B6 — Full-session scale test** on synthetic data: memory, runtime and Windows hash reproducibility.
- **B7 — Data handling.** Raw IEX recordings must stay local and must not be committed to the repository. Alpaca's market-data terms on storage must be checked. Only hashes and gated reports may be published.
- **B8 — Universe freeze** before any recording, chosen without looking at outcome data.
- **B9 — Credentials** for the collector, under separate authorization, kept out of logs and the ledger.

## Verdict

**HOLD** for a separate passive collector specification.

**Required to move to ADMIT:**

- a decision on B1, or pilot evidence about IEX quote cadence (a pilot needs its own acquisition authorization);
- R1 and R2 implemented;
- B2–B6 specified.

B7–B9 are procedural and can be settled in the specification itself.
