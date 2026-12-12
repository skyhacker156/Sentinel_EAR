# ORC-002-P2: clarification for untimed ticker snapshots (prospective)

Claude prepared this clarification at the founder's direction on 2026-12-11. It contains no implementation and authorizes no acquisition.

- **Supersedes nothing.** ORC-002-P stays frozen at 15b38844f218e0258df1c29e38f26899792dcb0b, unchanged.
- **What changes.** This version amends only §1 (the preflight void condition) and §3 (which ticker frames can serve as quotes).
- **What stays.** Every other part of ORC-002-P applies unchanged: the $100 long-only position, buying at the ask and selling at the bid, fees, break-even fee, size gate, delays, horizons, separate fixed-time and hindsight exits, missingness, base rates, the feasibility rule and the limitations.
- **Freeze.** This version is frozen at the commit that adds this file.
- **Scope.** It applies only to recordings whose acquisition starts after that commit. ORC-002-R1 stays VOID under ORC-002-P.

## C1. Classifying ticker frames
Every frame with `type = "ticker"` falls into exactly one class:
- **Timed quote.** The frame has a `time` field. Its exchange time is the time used for freshness checks.
- **Untimed snapshot.** The frame has no `time` field. Such frames can be sent as initialization state when the subscription starts. Whether `trade_id` or `sequence` is present does not affect the classification.

## C2. Using the frames
- **Timed quotes.** Only timed quotes can be fresh, valid quotes under ORC-002-P §3.
- **Untimed snapshots.** These are never used to establish entry or exit eligibility, a price, a size or freshness. They are kept verbatim in raw and counted.
- **Instruments with only snapshots.** If an instrument has untimed snapshots but no timed quote in the window, the quote is missing for the usual reason (`stale_quote`, `stale_quote_entry` or `stale_quote_exit`).

## C3. Preflight and void condition (replaces ORC-002-P §1)
Results are void if either of these holds:
1. The recording contains no timed quotes.
2. Any timed quote is missing one of `product_id`, `best_bid`, `best_bid_size`, `best_ask` or `best_ask_size`.

Untimed snapshots never void a recording. Each run's report must state:
- the number of timed quotes, and how many of them are complete;
- the number of untimed snapshots, and which products they cover.

## C4. Note
The preflight tool on codex/orc-002 (`--check`) applies the original ORC-002-P rule: every ticker frame must carry `time`. Until that tool is separately authorized to change, report the C3 counts alongside its output. Its exit code alone does not decide validity under ORC-002-P2.

## Not addressed by this clarification
- **Keepalive termination.** It is recorded in ORC-002-R1_CLOSURE.md. It blocks any 900 s recording until a separately authorized fix is made and verified.

## Holds preserved
- No broker connectivity, account access, credentials, orders, live capital, automatic execution, deployment, runtime adoption or live prospective prediction.
- Tracks A and B are unchanged.
