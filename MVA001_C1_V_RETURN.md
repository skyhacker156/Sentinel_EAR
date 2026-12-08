# MVA-001-C1-V independent runtime return

**C1 deadline correction PASS. WP-04 HOLD on disposition loss accounting.**

Hub a6822a56ccb9d3b08741d31ddd59ffac49e12ddd. Candidate 07d8f0746b1c0637b28049f44529aad4fb2fa4dd, tree 282a76abcc1c94283839cb328d8c50a0d3c38db6, author return 9d2c353e58545e4612491d36da083fabe9bcaade. Clean tracked checkout. Python 3.12.16, synthetic venue and sockets refused. No production changes.

Both changed file digests matched: p21_paper.py 001eaa0d00d5c8b7e2e50b22b44401dbade0033ab3f0ac591ae7be45ccb1a088 and bedrock/test_mva001.py 036691f920c626054f68aa813bac381c01f6148258b70f18a2aed32e46d96021. Rehashed reality.py, lifecycle.py and ofc164/test_p21_paper.py against the predecessor return. All three matched.

## Deadline controls

Seven tests passed: three unchanged independent WP-04 controls and four candidate C1 tests. Cash-only and BTC-only SELL lag each resolved after three 10-second waits. The original 65-second oversleep produced UNRESOLVED, one pending, one breach and exactly one BUY and SELL. Wake at 59 seconds passed, at 60 failed closed. Read completion at 58 seconds passed, at 62 failed closed. An earlier EXIT cutoff at 28 seconds prevailed. Negative candidate controls checked Step F refusal for persisted breach and unchanged POST count. The deadline is exclusive, starts at first detected mismatch and assumes a forward-running clock. See c1_delta.log.

## Blocking independent counterexample

Two matched cases used the same disposed, flat synthetic predecessor. Cash fell from 2999.47 to 2984.47. With uninterrupted reconciliation, a fresh disposition booked -15. With one incomplete order-history response at the final reconciliation, disposition correctly refused and journaled RECONCILE with ok=no and cash 2984.47. After restoring full order history, a fresh disposition succeeded. Its cash_before and cash_now were both 2984.47 and its additional ROUND_CLOSED.pnl was 0. Neither path added a POST. The refused invocation did not write a TRIP_DISPOSITION. The retry omitted the full $15 debit from R20. Subsequent BUY admission was not exercised.

In dispose(), the fallback cash basis when no round is open reads the latest RECONCILE ledger, including a failed reconciliation. Preserve a durable cash basis for losses already accounted for, across failed attempts and retries. Require the debit to count exactly once, preserve the full-history refusal, and verify the rolling loss gate before accepting a subsequent BUY. This is a correction requirement, not authority to implement.

## Reproduce

At the exact candidate, use the PYTHONPATH in the previous WP04_RETURN.md with wp04_controls.py and c1_loss.py in the external controls directory. From harness/ run:

```bash
python -m unittest -v wp04_controls test_mva001.MVA.test_C1_one_balance_late_after_sell_in_time test_mva001.MVA.test_C1_overslept test_mva001.MVA.test_C1_read_finishes_late test_mva001.MVA.test_C1_exit_deadline_is_the_earlier
python -m unittest -v c1_loss
```

Independent loss controls: one positive passed, one retry assertion failed. See verification/wp04/c1 for source and logs. No repeat of the unaffected 31-case suite. Stopped on first new material blocker under the hub. Genuine CLI/manual approvals, remaining disposition/restart edges and three mutation-survivor checks remain open. Operational decisions on the equity floor, session-per-trip and disposition remain with the founder. FP-01 mandatory from Dec 8 19:00 ET. No hand-sale or RT05 authorization. Activation NONE. Track A HOLD.
