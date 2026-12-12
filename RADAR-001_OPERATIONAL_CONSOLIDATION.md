# RADAR-001 operational consolidation | Claude return

C3 26363549fb2260264aa638bbcb7cca2a6064a84c stays PASS (offline). This return does not repeat those controls.
No acquisition, broker access, orders or implementation under this dispatch. Historical holds preserved.

## 1. External LTC position (LTC-EXT-001): blocks every governed path

- Founder-reported: TradingView BUY 0.30 LTC at $39.8837 = $11.96511.
- 0.30 × (1 − 0.0025) = 0.29925 exactly. The displayed position matches a 25 bp base-denominated fee (0.00075 LTC ≈ $0.0299).
- This is consistent with the C2 fee model but not reconciled. No order id, fill id or account activity record is in evidence.
- While any position exists: the RADAR snapshot requires positions == [] and cash == equity; preflight positions identity refuses a non-BTC symbol with positions; and D11R, Step F and trip require a flat, unblocked account. **Every governed path refuses until LTC is flat.**
- Disposition: a founder manual TradingView SELL of the full 0.29925 LTC (qty_available). Then confirm the position is zero with no dust. If the LTC increment leaves dust, governed execution stays blocked until the dust is cleared.
- Evidence: export the Alpaca/TradingView order history (BUY and SELL rows with fees) and record its hash. The record is classified **external, ungoverned, outside Sentinel journal**. It is never merged into the harness ledger.

## 2. Spread finding: a methodological correction

Alpaca's displayed spread was about 10× the Coinbase reconnaissance spread. The RADAR score, friction and break-even use Coinbase quotes, so they understate Alpaca cost. A Coinbase screen ranks; it does not price. Every candidate must be repriced on an **Alpaca quote** before it is shown with entry, quantity, loss, target or break-even. A keyless path exists: `LiveMarket(ReadOnlyTransport(), symbol=...).quote()` against `data.alpaca.markets/v1beta3/crypto/us`.

## 3. Bounded session vs per-instrument release chains

Current code (C2-V continuation): the pair must be bound before D11R, Step F and trip; START scope refuses a pair key; P3 (Track B, 88f2b610) is offline, unadopted and BTC-only. **A bounded multi-instrument session needs a new release type and implementation.**

Minimum design (FD-SESSION-M, for a later build dispatch):
- **Release fields:** snapshot hash (the declared candidate universe), session start and end (for example ≤ 2 h), maximum trips (for example 3), maximum one position at a time, $15 reservation per trip, R20 daily loss stop, entry and exit windows, one-use session release.
- **At selection:** sealed asset GET plus `freeze()` for the chosen pair, which reuses the D11R/Step F logic in-session. Requirements: the pair is a member of the snapshot; terms match; the policy digest is logged before the BUY prompt.
- **Unchanged:** typed BUY and SELL tokens, fresh Alpaca quote plus marketability check, one SELL per trip, BREACH blocks, flat between trips, no automatic exits.
- **Kept:** the 1200 s exit cutoff, replaced by the session end for exit only, with founder discretion inside the session.

## 4. Shortest operational path today: advisory mode (no harness orders)

The founder executes on TradingView; Sentinel acquires, screens, reprices, sizes and observes. Minimum changes, all reusing existing code, none broker-capable:

| # | Change | Reuses | Size |
|---|---|---|---|
| M1 | Live WebSocket source to `Feed` | bb002 connection, Feed iterator | one function |
| M5 | Automatic refresh: screen every N s on a rolling window | `Feed.screen` | small loop |
| M6 | Alpaca quote comparison per candidate; recompute `plan()` on the Alpaca quote; flag spread ratio; exclude if friction > budget | LiveMarket keyless quote, `plan()` | small |
| M2/M3 | Full plan plus rule-based evidence and counterarguments in JSON | `plan()`, measurements | small |
| M4 | Observe-only: founder enters TradingView fill; monitor tracks stop and target; S logs a founder SELL decision | `monitor`, `crossing` | small |

"Founder-confirmed BUY/SELL" in this mode = a typed token logged against the displayed Alpaca-repriced plan. No submission.

## 5. Founder decisions

1. **FD-LTC-EXT-1:** classify the LTC trade as external and ungoverned; dispose by manual SELL of 0.29925 LTC; export and hash the order history; confirm flat. Governed execution and screening snapshots stay blocked until then.
2. **FD-LITE-1:** TradingView manual paper execution is permitted as the interim path: paper only, never while a harness trip is open, evidence by export after each trade.
3. **FD-PRICE-1:** candidates are priced on the Alpaca quote only; Coinbase is a ranking input.
4. **Build authorization** for M1, M5, M6, M2/M3 and M4 (offline build, independent verification, no broker code). Live acquisition then needs FD-ORC002-R2 or a live-feed authorization.
5. Optional, later: a **FD-SESSION-M design dispatch** to replace per-pair release chains for governed harness execution.
