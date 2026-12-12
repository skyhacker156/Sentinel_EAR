# RADAR-001 consolidated operational path | Claude return

Base: C3 26363549 (PASS, offline). This return supersedes the path sections of RADAR-LITE-001 and the operational consolidation; their findings stand.
Account state is treated as NOT flat: LTC-EXT-001 (founder-reported 0.29925 LTC, external, unreconciled).

## Material blockers

- B-A. **Screening is gated on a flat account.** `radar001.eligibility.inventory()` refuses unless positions == [] and cash == equity. While LTC is open, RADAR cannot screen anything. Market intelligence should not depend on account state; only governed execution should.
- B-B. **Coinbase spread is not the executable spread.** Pricing must come from the Alpaca quote (≈10× observed).
- B-C. **No continuous mode.** Acquisition is a recording, the screen is fixed at about t0+10 s, and monitoring needs a simulated fill.
- B-D. **Authorization latency.** Every recording and every read-only check is a separate founder decision.

## Shortest path (existing components plus minimum changes; no broker-capable code)

| Change | Reuses | Clears |
|---|---|---|
| Advisory flag: skip the flat/cash=equity gate for screening only; list existing positions as disclosed exposure | `inventory()` | B-A |
| Live Coinbase WebSocket source into `Feed`, rolling re-screen every N s | bb002 connection, `Feed.screen` | B-C |
| Alpaca keyless quote per candidate; `plan()` recomputed on it; spread ratio shown; drop if friction > budget | `LiveMarket(ReadOnlyTransport())`, `plan()` | B-B |
| Post-entry intelligence: track any held position (LTC now) against founder-set stop and target; fill and quantity imported by read-only GET of positions/activities, otherwise typed | `monitor`, `crossing`, preflight GETs | B-C, fewer manual transfers |
| JSON per refresh: candidates, Alpaca-repriced plan, evidence and counterarguments, heuristic label | `session.jsonl` | - |

BUY and SELL remain manual in TradingView; the tool logs a typed founder confirmation. No submission path.

## Founder decisions (three replace per-run approvals)

1. **FD-RECON-STANDING:** continuous public market data (Coinbase WebSocket plus Alpaca keyless quotes) during founder-attended sessions, without per-run approval. No credentials.
2. **FD-READ-STANDING:** GET-only paper account, positions and activities reads during attended sessions. Keys kept in the shell only, never persisted. No order endpoints.
3. **FD-LITE-BUILD:** authorize the five changes above as one bounded offline build, independently verified, no broker order code.

Plus **FD-LTC-EXT-1** (record the LTC trade as external; hold or close at founder discretion). LTC no longer blocks reconnaissance under the advisory flag. It still blocks every governed harness path (D11R, Step F, trip) until the account is flat.
