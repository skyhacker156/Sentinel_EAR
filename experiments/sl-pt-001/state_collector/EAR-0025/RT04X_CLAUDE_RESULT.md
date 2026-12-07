# RT04-X result: first completed governed paper round trip

2026-12-06 (ET). **ROUND_TRIP_COMPLETED_FLAT, certified=no.** Source: founder terminal output under FD-RT04X-RUN, release `a32477d0f3bfd1c7ecc9ede8b89a58eca6dfefebe5fdb4491a96c35a0726dacf` (used), exit code 0.
Claude has not inspected the journal or closure file. Track A HOLD. Activation NONE.

| Item | Value |
|---|---|
| RT04 BUY | 0.000220568 BTC at 46169.75 |
| RT04-X SELL | 0.000220016 BTC, founder-approved `d89d43983eb0`; limit 46489.0356, proposal bid 46582.2 |
| BTC bought less sold | 0.000000552, **unattributed** |
| RT04 opening cash | $3,000.00 |
| Final broker cash | $3,000.04 |
| **Net** | **+$0.04** |
| Linked closure SHA-256 | `bd4b44d15ae498c9403f8efb782d52cd781021b4580b341a1528081ed3758072` |
| Predecessor (RT04) closure | `8453cfd96b132ea11dcaa47ccc7f8fdc917cf51d6359537ba02b83a446a77b39` |

The FLAT classification is issued only when broker BTC is exactly zero, the adopted cash bound holds and the linked closure re-derives from the journal.

## Limits

- Net is at this checkpoint. Alpaca posts fees end of day; a later posting could change it. No fee is attributed.
- **No edge is shown.** This is one operational trade, held during a price rise, with no signal. It shows that the governed process works end to end.
- The RT04 closure itself stays UNRESOLVED and unchanged; the linked closure carries the completed outcome.

## Next

1. Founder: keep the `rt04x-*\exit` folder and the private journal unchanged. Do not rerun.
2. Codex (optional): verify the linked closure if the founder shares the sanitized file.
3. Certification, only if wanted: a new GET-only fee read after end-of-day posting, under a new release. If Alpaca's fee rows do not link to fills, the per-fill requirement needs a founder decision.
4. Before any further entry: the zero-cash-tolerance defect in the accepted harness remains and would block the next exit the same way.
