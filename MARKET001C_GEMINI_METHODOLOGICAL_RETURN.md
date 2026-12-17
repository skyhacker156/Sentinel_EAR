Verdict: HOLD
Reason: Single-exchange IEX data (`v2/iex` on Basic) omits consolidated liquidity/quotes across venues, and a faster timer or earlier alert does not establish human inspection benefit without separating sampling artifacts, overlapping-window persistence, and unverified manual ticket/account behavior.

IEX Coverage, What Can & Cannot Be Learned
Alpaca's Basic plan streams real-time stock trades, quotes, and bars from IEX alone (`wss://stream.data.alpaca.markets/v2/iex`), while consolidated SIP data is either 15-minute delayed (`v2/delayed_sip`) or requires a higher tier (`v2/sip`). Because IEX is one exchange rather than the consolidated tape, single-venue activity, spreads, and liquidity rankings can diverge from consolidated NBBO or cross-exchange volume.

* What a human can learn: Which symbols among the ≤30-name IEX slice show local IEX trade/quote bursts or 5-minute movement bursts, and how local 1-second capped alerts compare against a 30-second refresh or 5-minute mover list on identical IEX messages.
* What cannot be inferred: Consolidated market depth/NBBO, guaranteed execution or fillability (especially under the $15 paper buy cap, single-position/long-only rules, or unverified TradingView ticket/broker acceptance), or trading profitability.

Outcome, Episode, Baseline & Sampling Artifact

* Window-Independent Outcome & Episode: Define an episode on a fixed symbol-date regular-session window by a pre-registered ex-post persistence criterion over raw IEX ticks/bars (independent of any alert threshold or trigger window), with a window-independent outcome such as whether sustained IEX activity persists for a fixed post-onset horizon after excluding overlapping-window mechanical carry-over.
* Fair Baseline: Compare the 1-second-capped local WebSocket rule against a 30-second refresh and a 5-minute percentage-mover list using identical IEX messages, clock origin, eligibility, and a past-only volume baseline (no look-ahead or post-hoc alert edits).
* Sampling-Artifact Lead Time: Suppose a burst starts at `10:00:01` and fades by `10:00:12`. The 1-second screen fires at `10:00:02`, while the 30-second poller only samples at `10:00:30`—creating 28 seconds of apparent lead time for an event that already ended before the poller's tick, leaving zero real inspection window for an already-stale burst.

Biases, Edge Cases & Separate Reporting

* Required Separate Reporting: Always report method-exclusive alerts (seen only by one method) and missing-data/gap intervals separately from paired detections, counting no-alert episodes and incomplete follow-ups explicitly.
* Key Risks: Look-ahead/selection bias from filtering on known movers or post-hoc episodes; stale quotes/repeated alerts when bursts oscillate around a threshold; manual delay where human inspection exceeds remaining active duration; and halt/reopen or late trade updates (Alpaca's docs note trading statuses, LULDs, trade cancels/corrections, and `updatedBars` when late trades arrive).
* Unresolved Questions: Exact IEX share of volume/quotes for the candidate ≤30 symbols, exact manual TradingView ticket/order/exit behavior on Alpaca Paper, and PDT/intraday margin application to live eligibility.

Simplest Falsification Test
Test on a frozen historical IEX log whether the 1-second rule's lead time over the 30-second baseline disappears—or yields fewer non-stale episodes with ≥15s of genuinely remaining IEX activity—once sampling-boundary artifacts and overlapping-window persistence are removed.

(HFX-001 economic STOP and all existing holds preserved. Activation NONE.)
