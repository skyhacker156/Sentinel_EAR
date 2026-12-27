# SENTINEL-LIVE-INTELLIGENCE-001-C-V

**HOLD** for first live collection. Activation NONE. 2026-12-27.

Candidate 22df4bd7c048efa95d4e891b3b1e231ce8a6dfb6 matched the requested branch. SHA256SUMS db0658925961fa6d2c7aef75df5f7e433cab860ebc57e64c4c5eb6657073418e verified 5/5. The correction disables newline translation in the test writer. Collector and launcher unchanged.

## Material blockers reproduced offline

1. Storage exceeds dispatch authority. live.py MAX_BYTES is 1,073,741,824 and both authorization stages specify 1 GiB. The required 250 MB ceiling is absent.
2. Grant replay and PASS binding. A fabricated all-zero verification commit passed. Identical bytes in the same root were refused on reuse, but converting CRLF to LF admitted the same grant again in that root. Changing --root also admitted the original bytes. Each admitted fixture consumed a marker and stopped on simulated Q before dialing. The marker depends on raw bytes and the selected folder. Bind the approved verification identity and consume one stable grant identity independent of serialization and output location.
3. Duration. Session.listen checks before recv only. A synthetic 150 ms receive starting at 3599.90 s persisted a frame at 3600.05 s before stopping for duration. Recheck the deadline after blocking operations, including connect before sending.
4. Duplicate quotes. Two identical BTCUSD bookTicker frames with update ID 10 counted as two updates, both unflagged. State.book rejects only lower IDs. Preserve raw repeats and exclude duplicates from update counts.

## Verification limits

Linux Python 3.12.16, 26/27 unmodified tests passed including synthetic replay, tamper, interruption and clock cases. Only websockets 16.0 available. Loopback failed with legacy=True and passed with that keyword omitted in a test adapter. Pinned 17.4 transport behavior remains unverified. Static review found six fixed public streams, LIST_SUBSCRIPTIONS per connection, protocol traffic and a separate Windows time query. No credential, account, order or backfill path found.

PowerShell 5.1 Check, Authorize and Run reviewed statically. Native Windows file writing, py handoff, w32tm output, console Q and page launch unexercised. Python handoff fixtures simulated ASCII CRLF, version gate, interactive console and Q. No real grant, live acquisition or implementation changes. ENG-001-A untouched and sealed. All existing STOP dispositions preserved. STOP.
