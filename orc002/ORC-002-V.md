# ORC-002-V | Independent offline PASS, venue evidence HOLD

Candidate 2ae1226abdfc73fe45686a7bd808f66298eca81b
Frozen specification 15b38844f218e0258df1c29e38f26899792dcb0b section 1
Predecessor f096273274f39e62b06619a531d8dec50f3a2bc6

GitHub comparison against predecessor shows only the three orc002 additions. BB-001 and BB-002 unchanged. Tested files matched candidate. Python 3.12.16, websockets 17.4, python -m unittest -v orc002.test_collect passed 5/5, zero skips. Synthetic inventory and messages only, including one-second local loopback.

- Verified matches, heartbeat and ticker request, full and partial acknowledgement accounting, timestamped raw ticker preservation. Board subscription remains two-channel.
- Independent CLI --check probes passed 8/8. Complete fixture returned 0. Empty input and individual omissions of product_id, time, best_bid, best_bid_size, best_ask, best_ask_size each returned 2. Presence only. Malformed records can be skipped. Quote validity belongs to evaluation.
- 900 s watch deadline after subscription send, 903 s outer guard around watch. Frame and raw ceilings 500,000 and 192 MiB including inventory bytes. Reduced-limit tests exercised duration, frame_limit and storage_limit. Capture records stop reason in finally. No full-duration or saturation run.
- Limitation reproduced in collect.watch. A-USD requested, OTHER-USD acknowledged across all channels produced requested=all_three=1 while A-USD board acknowledgement was false. Counts measure channel intersection without comparing requested identities. Duration success does not certify coverage. Compare raw acknowledgement IDs against requested IDs before interpreting coverage.

No genuine venue sample verified. Real ticker field presence, subscription coverage and sustained capacity remain unknown. Missing required ticker fields void results under section 1. No live acquisition, market connection, execution, implementation changes or activation. All holds preserved.
