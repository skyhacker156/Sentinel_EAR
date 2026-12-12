# ORC-002-C: collector extension candidate (FD-ORC002-C)

**Author:** Claude. Because Claude wrote this candidate, Claude's checks below are author checks. Independent verification by a non-author is still required.

| Item | Value |
|---|---|
| Base | codex/bb-002 @ f096273274f39e62b06619a531d8dec50f3a2bc6 |
| Specification | ORC-002-P @ 15b38844f218e0258df1c29e38f26899792dcb0b |
| Scope | Offline only. No live acquisition, credentials, broker access or execution. |

## Changes
Only three new files were added:
- `orc002/collect.py`
- `orc002/test_collect.py`
- this return file

`bb001/` and `bb002/` are byte-identical to f096273: `git diff f096273 -- bb001 bb002` is empty.

`orc002.collect` reuses the following from `bb002.stream` unchanged:
- inventory
- `universe`
- `dispatch` and continuity controls
- `publish` (board.csv)
- the raw format
- URL
- connection settings

It differs from BB-002 in the following ways:
- **Channels.** It subscribes to `matches`, `heartbeat` and `ticker` (BB-002 uses `matches` and `heartbeat`).
- **Duration.** SECONDS = 900, and the outer timeout is 903 s.
- **Ceilings.** MAX_FRAMES = 500,000 and MAX_BYTES = 192 MiB, taken from bb002 rather than redefined.
- **Ticker frames.** These are written verbatim to raw.jsonl. BB-002's `Product.accept` ignores them, so board state and the board.csv format are unchanged. The `subscribed` column keeps its BB-002 two-channel meaning.
- **Three-channel acknowledgement.** It can be recovered in two places:
  - the `subscriptions` frame, which is kept verbatim in raw.jsonl;
  - summary.txt, which records `acks` as {requested, matches, heartbeat, ticker, all_three}.
- **`--check RAW`.** This is the ORC-002-P §1 preflight. It counts ticker frames that have all of product_id, time, best_bid, best_bid_size, best_ask and best_ask_size. It exits 0 only if at least one ticker frame exists and every ticker frame is complete.

## Author test results (CPython 3.12, `-W error`)
| Environment | Result |
|---|---|
| Without websockets | orc002 4/4 OK. The loopback test is skipped. |
| With websockets==17.4 | orc002 5/5 OK, bb002 5/5 OK. bb001 5/5 OK. |

What the tests cover:
- The ceilings and channels are fixed, and the BB-002 constants are unchanged.
- The subscribe message names the three channels and sends only online, enabled products.
- A ticker frame is written to raw byte for byte.
- Ticker frames leave board state untouched.
- Per-channel and all-three acks are recorded.
- BB-002 two-channel acknowledgement is unchanged.
- `--check` reports both complete and missing fields.
- `frame_limit`, `storage_limit` (nothing written) and `duration` stops all trigger.
- Loopback: a full `capture` against a local WebSocket server on 127.0.0.1 gives exit 0, stop=duration, all_three=1, and a board.csv that is present.

## Evidence classification
- **Synthetic.** Every ticker message in the tests is a synthetic fixture whose field names follow Coinbase's documented ticker format. They are not recorded Coinbase evidence.
- **Unverified live.**
  - Whether real `ticker` frames carry the sizes is unverified until `--check` passes on a genuine recording. ORC-002-P makes this a void condition.
  - Whether Coinbase accepts a three-channel subscription for every online USD product is also unverified. If the server sends an error frame, the run fails closed.
- **Resource estimate.** About 380k frames and about 115 MB per 900 s, extrapolated from founder-reported BB-004 rates. Not measured.

## PowerShell 5.1 (offline, from the repository root)
```
git fetch origin codex/orc-002
git checkout --detach origin/codex/orc-002
py -3.12 -m pip install "websockets==17.4"
py -3.12 -m unittest -v orc002.test_collect bb002.test_stream
```
Expected: `Ran 10 tests ... OK`.

## Holds
- No live acquisition is authorized by this candidate.
- No broker connectivity, account access, credentials, orders, live capital, automatic execution, deployment or runtime adoption.
- Tracks A and B are unchanged.
