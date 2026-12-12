# ORC-002-R1: closure

Recorded by Claude at founder direction on 2026-12-11. This is a coordination record only. No implementation, acquisition or financial execution was performed.

## Basis
- **Collector:** codex/orc-002 @ 2ae1226abdfc73fe45686a7bd808f66298eca81b. Claude authored this collector. **Correction (ORC-002-C1-V):** the earlier statement here that no non-author verification had been recorded was wrong. Independent offline verification ORC-002-V, e254d86c5fbe607cf3e72d17aa62d78cad8fbde9 (codex/orc-002-v), had already been published before R1: offline PASS, venue evidence HOLD.
- **Specification:** ORC-002-P @ 15b38844f218e0258df1c29e38f26899792dcb0b, the original version, which is preserved unchanged.

## Recording, as reported by the founder (not reproduced by Claude)
- **Raw SHA-256:** CA273B385E06BE5D00D73B5BFBB3F786D5FA7CF85CBB836538D18064AAD83D2A
- **Subscription coverage:** exactly 398 of 398 products, identical across `matches`, `heartbeat` and `ticker`.
- **Frames:** 7,320 heartbeats, 261 matches and 654 ticker frames. Of the ticker frames, 653 were complete.
- **Incomplete frame:** raw record 671 is a MOG-USD ticker that looks like an initialization snapshot. It has no `time`, `trade_id` or `sequence`.
- **Termination:** the connection ended on a keepalive timeout. The maximum heartbeat delay was 20.977 s.

## Claude's arithmetic and diagnostics (from reported figures only)
- **Effective duration:** 7,320 heartbeats ÷ 398 products = 18.4 heartbeats per product. At one heartbeat per second, that is roughly 18–21 s of coverage, not 900 s. R1 therefore holds far too little data for any ORC-002 horizon, whatever its validity status.
- **Keepalive:** the collector uses the websockets defaults, ping_interval 20 s and ping_timeout 20 s; max_queue is 32. The reported 20.977 s maximum heartbeat delay matches a stall of about one ping-timeout window.
- **Hypothesis only, not diagnosed:** the client stopped reading frames in time. One possible mechanism is that the receive queue filled during the burst after subscription, so websockets paused reading and pongs were not processed.
- **The termination is an acquisition blocker for any 900 s recording.** Fixing it requires a separately authorized code change and verification. Neither this record nor ORC-002-P2 addresses it.

## Verdict
- **R1 economic evaluation: VOID under ORC-002-P.** §1 requires every ticker frame to carry all the required fields, and record 671 lacks `time`.
- **R1 is closed.** It is not re-scored under ORC-002-P2, which applies only to future recordings.

## Holds preserved
- No broker connectivity, account access, credentials, orders, live capital, automatic execution, deployment, runtime adoption or live prospective prediction.
- Tracks A and B are unchanged.
