# OFC-085 — Claude returns: P3 `0cf2618` non-author review; Track A operator-wording clarification

Activation NONE. **Claude-executed**, non-author. **GPT has not executed either P3 candidate**, and nothing here claims that it has.

## 1. P3 revised candidate `0cf2618ef7cb72e1cb01763beb6c1d1c0047c31d` (tree `237b1a29587e76366062dc51f2dd53d5bb507360`)

**Evidence exposure:** the diff from `0dc513e` (`lifecycle.py`, `session_authority.py` +65, tests +33, `ofc083/OFC084_CODEX_RETURN.md`). Executed on Linux with Python 3.12 and cryptography 41.0.7. No broker, network or credentials; P3 is still confined to `StubBroker`.

| Check (Claude-executed) | Result |
| --- | --- |
| Targeted `test_ofc083_session_authority` | **12/12** |
| `tests_i` / `tests` | **388** / **214** OK |
| P2 closure-verifier self-test (standalone package, run from the extracted zip) | **11/11**: the P2 path is not regressed |
| Digest (engine route) | `6e7a62045e18…da6b`, all fields equal |
| `reconstruct_transport` tamper probe (Claude script, chain check bypassed to test independence) | See below |

### Status of findings

| Item | Status at `0cf2618` (Claude) |
| --- | --- |
| **D-C1** (EXIT authority versus monotonic deadline) | **OPEN, unchanged.** `_Session.check` still applies the one `max_elapsed_s` to both legs. GPT says the same in OFC-085. The remedy is unchanged: an entry budget plus a separate bounded inventory-reducing EXIT budget, with an explicit expiry origin and no extension |
| **G-P3-02** (revocation granularity) | **Addressed in source (provisionally).** The latch is `NONE` / `ENTRY` / `ALL`. `ENTRY` refuses only a BUY, so EXIT authority survives (new test). `True` and *unavailable* latch `ALL`, which is fail-closed and stops both legs. Fail-open for an inventory-reducing EXIT when revocation is unavailable remains a **founder decision**, not implemented. That matches OFC-085 |
| **G-P3-04** (independent clocks) | **Improved.** The new tests move UTC and monotonic time independently. Backwards motion of either clock is refused |
| **G-P3-03** (transport reconstruction) | **Partial.** Details follow |
| **G-P3-01 / G-P3-05** | Operational blockers; out of offline scope, as OFC-085 says |

### G-P3-03: what the new `reconstruct_transport` does and does not establish

**It does:**
- recompute the four transport predicates (clock-backwards, auth deadline, quote freshness, `delta_send`) from the recorded `gate_utc_ns` and `quote_ns`, the intent's `t_intent_ns` and the authorization deadline;
- check the session predicates (leg window, monotonic bound, revocation level per leg) when no session failure was observed;
- refuse duplicate or unbound records;
- report a missing record as `NOT_OBSERVED`.

The Claude tamper probe, run against a completed fixture session, gave:
- gate time shifted before intent → **refused**;
- stale quote time → **refused**;
- EXIT gate showing revocation `ALL` with no failures → **refused**;
- duplicate record → **refused**.

**It does not yet establish (specific gaps; they matter for independence, not for runtime safety):**

- **T-1: no consistency between the gate result and the outcome records.** A recorded `REFUSED` gate, with injected `session_failures`, was **accepted as REFUSED although the same coid has an ORDER_ACK and a filled TERMINAL**. Conversely, `PASSED` is never checked against the presence of submission evidence. Required check: REFUSED implies `SEND_GATE_REFUSED` plus `NOT_SENT` and **no** ACK, TERMINAL or AMBIGUOUS-submit for that coid; PASSED implies a submission outcome.
- **T-2: `NOT_OBSERVED` is not escalated.** When the record is missing but the coid has a submission outcome (ACK or TERMINAL), the reconstruction should report an **evidence gap** (submitted without transport evidence), not a neutral status.
- **T-3: exact-quote binding.** `quote_ns` exists only in the transport record. `SEND_INTENT` does not record the quote timestamp used at intent, so "bind the final samples to the exact intent and quote" (OFC-085) cannot be cross-checked.
- **T-4: ordering.** `SESSION_TRANSPORT_CHECK` is now appended in a `finally`, after the transport returns. On the NOT_SENT and AMBIGUOUS paths it lands **after** the outcome record. The reconstruction does not check the record's journal position relative to `SEND_INTENT` and the outcome. Durable allowance consumption is still written **before** transmission (`SEND_INTENT`), which is unchanged and correct. Only the gate *evidence* moved after send. That also removes the in-window journal write, which partly addresses Claude's N-P3-2.

Each gap is a few lines plus negative tests (forged REFUSED with a fill; missing record with a fill; quote binding; out-of-order record).

**Return:** P3 OFFLINE CANDIDATE `0cf2618`: **Claude-executed checks PASS; specific deficiencies remain: D-C1 (open), T-1 to T-4 (G-P3-03 partial).** Not independently verified by GPT.

## 2. Track A: S6 operator wording clarified (OFC-085)

GPT found two contradictions in the runbook S6 operator paragraph:
- "no approval-timing rule" next to "decline if less than 20 s remain";
- "never decline the EXIT" next to declining invalid proposals.

The paragraph is **replaced** in [`OFC082_TRACK_A_P2_PATHWAY_B_RUNBOOK.md`](OFC082_TRACK_A_P2_PATHWAY_B_RUNBOOK.md). **No code, gate, release or P2 change.** The principles now are:
1. **No proposal is ever approved faster than full inspection allows, and no invalid proposal is ever approved.**
2. **BUY:** there is no deadline other than the engine's (90 s window; R21 minute). Decline if the proposal is invalid **or** if inspection cannot finish before the minute boundary. The "about 20 s left" cue is only a practical indicator of that. It is not an approval deadline.
3. **EXIT:** do not decline a *valid* EXIT, because that is an incident. **Do** decline an *invalid* EXIT (wrong side, a quantity above holdings, a wrong digest, missing lines, any defect). The open position is then an incident under a separate recovery release, which is preferable to approving an invalid order.

Unchanged: Step F retained; the 25 minutes is reporting only; S0 is the founder's next action (`8412934`); R-B1 only after S0 PASS. P2 does not depend on P3.
