# FOUNDER RELEASES — OFC-055 / RUN 06 D13 and PRE-START

Recorded verbatim by Claude from the founder's message, received 2026-12-03 20:40 US Eastern (2026-12-04T01:40Z, message time). These are two separate releases, given in one message.

---

FOUNDER RELEASE — OFC-055 / RUN 06 D13
Following Step F PASS at 2026-12-04T01:37:48Z, and conditional upon immediate pre-START feasibility PASS, I authorize one attended BTC/USD Alpaca Paper long-only limit IOC round-trip attempt.
Implementation:
feed27281feeb524b082d7e1fba2af626c9a34d3
Adopted digest:
6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b
D11R report SHA-256:
8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842
Profile: OFC-014-B.
Headroom: 20 bp.
Individual manual BUY and EXIT approvals required.
No automatic orders, top-up, subsequent entry or unauthorized recovery.
Stop after one round trip, refusal or unresolved incident.
Activation limited exclusively to this authorized paper attempt.
Single invocation. No rerun.
Subutai.

---

FOUNDER RELEASE — OFC-055 / RUN 06 PRE-START
I authorize one immediate authenticated read-only Alpaca Paper feasibility refresh for BTC/USD.
Implementation:
feed27281feeb524b082d7e1fba2af626c9a34d3
Adopted digest:
6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b
Profile: OFC-014-B.
Headroom: 20 bp.
GET requests only.
This release independently grants no order or recovery authority.
Subutai.

---

**Status: BOTH RELEASED — RUN 06 EXECUTABLE** with the [OFC-055 §3 block](FOUNDER_OFC055_RUN06_D13_PRESTART.md), in the restored window, before 23:00 UTC 2026-12-04. Single invocation; no rerun.

**Wording versus the draft (no effect on scope):**
- The signed D13 does not restate "existing account-bound root" or "exact flat requires no residual". The block enforces the bound root regardless (history guard, binding check, D15R-prefix check), and the closure verifier still classifies any residual as an incident.
- The signed D13 adds "Single invocation. No rerun.", which is stricter than the draft.
