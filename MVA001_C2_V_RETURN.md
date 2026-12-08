# Independent C2 verification

**C2 accounting delta PASS on the executed controls. WP-04 partial/HOLD.** Independent Python 3.12 offline execution on candidate 547fe3394df21fb812af53ad06461b14af7726aa, tree 424f71245cbaa291963fed258e75f3feef74d72c. Command Hub d4ce2ba36d0688799ecf8b7c87020f4a765533ac, author return afab3490cb873215aa824f6aa9cb5580c0dd8dbe. Computed SHA-256 matched p21_paper.py 4cd8d8c260c1b02c3ac81e45210b968af0cbb0a3eee338aa6ebf928b563271b5 and test_mva001.py e572590273f783fb12213c3a3580a7d75d74a3c076626c1457eb3002e5d14f0e. Independent rehash matched predecessor reality.py, lifecycle.py and ofc164/test_p21_paper.py.

| Executed controls | Result |
|---|---|
| Original matched debit controls from C1 | 2/2. Both booked the $15 synthetic debit once, including after failed order history and fresh disposition. Zero additional POSTs. |
| Candidate C2 methods and affected gain test | 5/5. Repeated history failures, crashes before each accounting/reconciliation/disposition append, repeats, open-round and closed-trip drift, missing basis, gains and next synthetic BUY blocked by R20. |
| Independent accounting edges | 2/2. A further $8 debit during reconciliation after an initial $7 debit triggered refusal. Only $7 was then booked, with no disposition marker added. Step F refused for the persisted breach. Fresh successful disposition brought the total debit to $15 without a POST. In the opposite direction a $7 rebound retained the original conservative $7 charge. Invalid and null basis values raised exceptions in the calculation helper. |
| Superseded RT04-X predecessor | 1/1. After a declined synthetic trip produced NO_ENTRY, readiness accepted its native closure and refused the old linked closure before consumption, with zero new POSTs. |

CLI admission was exercised through production main(argv), code identity, synthetic D11R policy, release hashing, Step F, renewal binding and trip admission, using a socket-denied simulated venue, market and clocks. The process reached the genuine stdin BUY prompt; founder input is pending. No positive human approval, subsequent synthetic BUY or SELL, or completed CLI round trip is claimed here. Separate outstanding evidence: Claude's original pinned return gives 20/23 mutation detections but does not identify the three surviving edits. Their exact patch hunks or a pinned manifest are needed for targeted independent review. No broad mutation rerun.

Source and logs: verification/wp04/c2. To reproduce use the harness directory and PYTHONPATH in WP04_RETURN.md, adding this evidence directory and verification/wp04/c1 for the independent test modules. Run c1_loss, the four test_C2_* methods in test_mva001.MVA and test_D3_gain_never_offsets, followed by c2_edges and c2_link, using python -m unittest -v. The c2_cli.py driver accepts real stdin only for the target trip. No operational connectivity or release. New production implementation: none.

FP-01 remains mandatory from Dec 8 19:00 ET. Equity floor, session-per-trip, FD-DISPOSE and hand-sale authority remain founder decisions before operational use. Activation NONE. Track A HOLD. RT05 unauthorized.
