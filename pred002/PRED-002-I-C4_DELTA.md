# PRED-002-I-C4 — venue acknowledgement alias (delta vs `61739e6`)

Branch `claude/pred-002-i-c4`, built on `61739e651236829e60ee15e7cf5fb878e037c104`.
New candidate digest: `4eb39e69ffebbc59c8691cbbb29b1a1fbe727385cdc64b2d37f5bacc171d0f2f` (replaces `fcce2357…0003`; the SZ-1 authorization is refused, so a new sizing authorization is needed).
Offline only. No acquisition, broker access, execution or optimization. HOLD-TS1, the 15-minute protocol, the PRED-001A STOP and all historical holds are preserved.

## Trigger

Founder sizing trial SZ-1 stopped with `incomplete_ack` (exit code 2). Coinbase acknowledged the requested `level2_batch` subscription under the name `level2_50`:

```
{"type":"subscriptions","channels":[{"name":"matches","product_ids":["BTC-USD","ETH-USD","SOL-USD"],"account_ids":null},{"name":"heartbeat","product_ids":["BTC-USD","SOL-USD","ETH-USD"],"account_ids":null},{"name":"level2_50","product_ids":["BTC-USD","ETH-USD","SOL-USD"],"account_ids":null}]}
```

## Change

- `replay.ACK_ALIASES = {'level2_50': 'level2_batch'}`. This single exact mapping is applied when acknowledgements are read, in both `capture.acks_complete` (imported from replay) and `Replay.feed`.
- All nine channel×product memberships are still required. The subscribe request (`matches`, `heartbeat`, `level2_batch`) is unchanged. The acknowledgement frame is still archived verbatim.
- Nothing else changed. `admission.py`, `campaign.py` and `evaluate.py` are byte-identical to C3.

## Tests (executed by Claude; affected suite only)

- `python -m unittest pred002.test_pred002`: **51/51 OK** (C3 had 48).
- **Positive control:** the exact SZ-1 response text is accepted by capture (9 memberships, stop `duration`, request unchanged, frame archived verbatim) and by replay (`ack_ok`).
- **Refusals retained:** ETH missing from `level2_50` gives capture `incomplete_ack` and replay not acknowledged. The channel renamed to `level2` (not the observed alias) or to `ticker` is refused the same way. The existing partial-acknowledgement and incomplete-acknowledgement tests still pass.
- **Mutation:** the alias removed from capture is killed; the alias removed from replay is killed.
- **Not executed:** the unaffected ORC/BB suites; a live connection.
