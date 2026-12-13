# PRED-002-I-C2-V | HOLD for one sizing trial

Reviewed 7567ae7783e67f424a502ef0800fd297e6e6dfe6. Independent offline controls only. No acquisition, broker, orders, implementation, optimization or statistical runs. Activation NONE. PRED-001A STOP and all historical holds preserved.

## One acquisition blocker

pred002/capture.py lines 74–79 check the frame ceiling after recv. Section 6 fixes 500,000 frames. With the real receive loop and a synthetic two-frame limit, ACK plus {} plus {} consumed three bodies and archived two, reporting frame_limit. With exactly two available, the loop waited for another body and stopped as duration. The archive count is bounded but the application can receive and discard frame 500,001. Check capacity before the next receive. Retest both cases for immediate frame_limit, exactly two receives and two preserved lines. Refresh digest and manifest before separate founder release.

## Checks passed

- Manifest SHA-256 20d52d11fc2c6702e2b837768bd74cfa47778748893e876aae48b2ec6b5cf283, 10/10 entries. Independently recomputed five-file digest a9ee8229a7decda916c80af0cc0299cc66f188f7f7d86e8b5542cca96660bce4. All five isolated single-file byte changes refused.
- Outside that digest, orc002/collect.py, bb002/stream.py and bb001/board.py matched ORC-002-C1 9e2d65409c2927809f4d30990ada18654cf22033 byte for byte. Use a clean exact checkout. Python 3.12.16 and websockets 17.4 import verified.
- 20/20 targeted unittest controls passed with network audit guard. Admission.test_authorization_rules, Capture, Book, Continuity, SessionYield, Causality except ratio, and Liquidity.test_classification_waits_for_next_batch. Extra probes confirmed missing ACK timeout, worsening heartbeat overload, byte counts and the ceiling defect above. Synthetic 900 s fixtures yielded 81/84/81 eligible rows at three offsets. No venue inference.
- One public socket for BTC/ETH/SOL USD, nine memberships, no reconnect. 900 s receive interval after subscription, separate connection/close overhead, cooperative timeout, queue 32, 16 MiB messages and 1 GiB less 16 MiB reserve for raw. Receipt stamps precede parse. Verbatim archived text and deterministic replay checked. Authorization binds limits and start window. Single use is founder-controlled, not enforced across different output directories. Use a single new directory, sync clock, record disk space and independently seal raw SHA-256 before replay.

## Before accepting sizing evidence or a campaign

Reject evidence with unparseable bodies. Reproduced malformed inner JSON counted while the book remained valid (replay.py 164). Verify ordinals from zero, session, line count, bytes and hash externally. Replay snapshots precede equal-time frames (line 153). A tied synthetic addition of 99.99 was absent at the cutoff despite protocol section 3 specifying inclusive time. No future leakage observed. Resolve the convention before evaluation. Compute the 95% book-valid share from 10 s snapshots separately. Summary valid_rows counts 30 s decisions, not this denominator. Sizing is excluded from evaluation. No schedule, campaign or predictive claim admitted.
