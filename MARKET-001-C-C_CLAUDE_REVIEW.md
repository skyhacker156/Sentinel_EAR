# MARKET-001-C-C — Equity attention screen: offline design and reuse audit (Claude)

Sentinel Labs / Subutai / MARKET-001-C · 16 December 2026 · Design review only. No implementation, data retrieval, connections, credentials, orders or automation. HFX-001 economic STOP. Activation NONE.

Dispatch: `MARKET-001-C_Claude.txt` on `dispatch/market-001-c` at 91d8da57889d2dd7cd613b8fe8bc0e43dd13309f. Inspected on that commit:

- `radar001/feed.py`
- `radar001/lite.py`
- `radar001/test_lite.py` (test names)
- `radar001/README.md`
- `bb002/stream.py` (index)

Schema source: https://docs.alpaca.markets/us/docs/real-time-stock-pricing-data, a stored copy retrieved 2026-12-16. The Basic plan's symbol limit and the error frames are not stated there and remain unverified.

## Reuse audit

**Reuse as patterns — copy them; do not import:**

- `lite.Session`: duration bound, quit polling, at most one outstanding call.
- `lite.RawCap`: byte cap.
- `MAX_MINUTES = 240`.
- `feed.recording()`: line format `{received, body}`.
- `Feed.advance`:
  - refuses an error frame or a reversed receive clock;
  - validates quotes (0 < bid < ask, sizes > 0, exchange time ≤ receipt);
  - excludes stale quotes and rejects identity mismatches;
  - sorts deterministically, using the symbol as tie-break.
- The C1 tests' intent: a bounded live source, raw data that can be replayed, and freshness measured at both receipt and publication.

Importing `lite` would pull in the following modules. They must not be imported:

- `terminal.plan` / `FEE`;
- `eligibility.inventory`;
- `PAPER`;
- `alpaca_quote` / `reprice`;
- `read_account` / `http_get`;
- `GRANTS` / `authorization`;
- `watch`.

**Crypto-specific — do not reuse:**

- `bb002` continuity through the Coinbase heartbeat `last_trade_id`. Stock frames have no equivalent.
- The `match`, `ticker`, `heartbeat` and `/products` schema.
- Depth measured as top-of-book size × price. IEX-only sizes are not representative.
- The `BASE-USD→BASE/USD` identity mapping.
- 24/7 assumptions: no sessions, no halts.
- The 25 bp fee, the $10.03 floors and level planning.
- The Coinbase score.

## Smallest isolated design

A new package, `radar_eq/`, using the Python 3.12 standard library only. It has no network module in the offline stage. Modules:

- `parse.py`: turns a frame (a JSON array) into normalized events. Message types are `t`, `q`, `c`, `x`, `s`, `l` and `subscription`. Any other `T` value, or an unparsable time, refuses the frame.
- `state.py`: 5-minute windows on the receipt clock, with trades keyed by id.
- `rule.py`: the scoring rule.
- `replay.py`: runs the event-driven display and the 30-second display from one stream.
- `row.py`: the terminal row.

PowerShell 5.1 constraints:

- run with `py -3.12 -m radar_eq.replay --fixture X --out <new temp dir>`;
- ASCII output only, with no ANSI or VT dependence;
- one line per refresh, at most 1 Hz.

**Terminal row:**

`10:41:07.412 SPY m5=+0.31%IEX spr=1.9bp(IEX) act=14/5m b=6.0 sc=.. q_age=0.4s pub_lag=0.11s ep=3 ACTIVE`

**Synthetic fixtures** (deterministic and seeded, with a fixed expected-output hash):

- a quiet day;
- a sustained burst and a spike shorter than 30 s;
- a batched array containing mixed symbols;
- exchange time later than receipt (clock skew);
- a correction and a cancel for known and unknown ids;
- a 90-second gap;
- a halt and its resume;
- a reconnect;
- a stale quote, a crossed quote and a locked quote;
- a subscription acknowledgement missing one symbol;
- a pre-open message and a post-close message.

**Resource bounds:**

- at most 30 symbols;
- at most 50,000 trades per symbol window; exceeding this refuses;
- at most 1 GiB of raw output;
- sessions of at most 240 minutes.

**Refusals (reject unknowns safely):**

- Unknown `T` value or schema: refuse.
- Reversed receipt clock: stop.
- Clock skew: exchange time more than 2 s after receipt marks the event untrusted.
- Stale quote: a quote more than 2 s old by receipt is ineligible. Crossed or locked quotes are ineligible.
- Batched messages: processed in array order, all sharing the frame's receipt time.
- Correction or cancel: replaces or removes the trade by id. An unknown id marks the symbol dirty until that trade leaves the window.
- Halt (`s` status, or LULD): the symbol is ineligible until it resumes and then warms up for 5 minutes.
- Gap: a quiet symbol is not an error. No frames at all for 30 s raises a STALE banner, and ranking stops.
- Reconnect: drops all windows. The 5-minute warm-up and 30-minute baseline restart.
- Subscription mismatch: every listed symbol must be acknowledged before any ranking.
- Outside the regular session: ignored.

## Exact scoring proposal

**Eligibility.** A symbol must be in the regular session, not halted, past warm-up, with a fresh quote that is not crossed.

**Score.** Movement is measured in magnitude, so there is no forecast of price direction:

S = |m5_bp| − spread_bp + ln(1 + n5 / B)

where:

- m5_bp is the 5-minute price movement in basis points;
- spread_bp is the displayed IEX spread in basis points;
- n5 is the trade count over the last 5 minutes;
- B is the past-only median 5-minute trade count over the preceding 30 minutes of the same session.

**Flag rule.** Flag a symbol when S ≥ 25 for 15 seconds in a row. Unflag it after 60 seconds below 25. The threshold of 25 is declared in advance and never tuned on outcomes.

**What the two displays are compared on:**

- the paired lead (30-second detection time minus event-driven detection time);
- missed alerts and extra alerts;
- alerts per hour;
- stale-display seconds;
- **the share of episodes still active at detection + 15, 30 and 60 s, which is the primary measure.**

Episodes cut short by session end, a gap or a halt are counted as censored, not as successes or failures.

**Ranking comparison.** The same scores are also compared with a plain 5-minute %-mover top 5 at equal cadence, using overlap and lead.

## Independent outcome definition

An **activity episode** uses IEX share volume only. Neither price nor spread enters it.

- It starts when 60-second volume is at least 3 times the past-only median 60-second volume over the preceding 30 minutes, for two consecutive buckets.
- It ends at the first bucket below 1.5 times that median.

It is partly correlated with n5, but no input is shared with |m5| or the spread.

## Falsifier

A 30-second cadence produces a mechanical mean lead of about 15 s for any rule. So lead time proves nothing.

**Falsifier:** if the event-driven display's share of episodes still active at detection + 30 s is no higher than the 30-second display's share shifted by the cadence alone — computed from the observed episode-duration distribution — the screen adds nothing beyond a faster timer.

## Prerequisites

- **Before implementation:** none. The fixtures are synthetic and the baseline is past-only within the session.
- **Before any live use:**
  - verify the Basic plan's symbol limit and error frames;
  - verify whether `c`, `x`, `s` and `l` messages arrive on the IEX Basic feed;
  - check the fractionable flags of the list, which is read-only and needs separate authorization.
- **Names selected:** zero.

## Verdict

**ADMIT FOR OFFLINE DESIGN.**

**Smallest next step:** a frozen design document with the fixture specification and expected outputs. No code yet.
