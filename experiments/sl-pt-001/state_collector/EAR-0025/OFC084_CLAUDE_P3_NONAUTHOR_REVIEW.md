# OFC-084 — Claude non-author review of P3 offline candidate `0dc513e`

**Return: P3 OFFLINE CANDIDATE — CLAUDE-EXECUTED CHECKS PASS; ONE SPECIFIC DEFICIENCY IDENTIFIED (D-C1)** against the founder's OFC-083 separation requirement. Claude is a non-author, and these are **Claude-executed** results. They are not GPT's independent verification, which is still pending. Activation NONE.

## Exact evidence exposure

- **Inspected:** P3 `0dc513e4ab21937aec92ddec6027b7d6dc8ccc7f` (branch `codex/ofc-083-p3-offline`, tree `680b119fc4f23fafe1a5194cf6bc38683c4ad538`), a single commit on P2 `ac66815`. The full diff: `lifecycle.py` (+30), `operational.py` (+14), the new `session_authority.py` (222 lines) and `test_ofc083_session_authority.py` (138 lines), and `ofc083/P3_OFFLINE_CONTRACT.md`. Also the dispatch OFC-084 and INDEX at `12238e6`.
- **Executed (Claude, Linux, Python 3.12, cryptography 41.0.7; Codex used 50.0.0):** the suites below, the pinned P2 closure-verifier self-test, the engine-route digest rebuild, and the 66-case P2 end-to-end EXIT-timing sweep.
- **Not executed:** any operational path. P3 has no CLI entry point and is confined to `StubBroker` by type. No broker, network or credentials.

## Claude-executed results

| Check | Result |
| --- | --- |
| Targeted `test_ofc083_session_authority` | **9/9** |
| `tests_i` | **385** OK (376 P2 + 9) |
| `tests` | **214** OK |
| P2 closure-verifier self-test on P3 | **11/11**: the individual-authorization path is not regressed |
| Digest (engine route at P3) | `6e7a62045e18…da6b`, all 27 fields equal: **no Policy change** |
| P2 end-to-end EXIT timing at P3 (66 cases) | identical to P2: EXIT :05.0–:08.3, BUY :15–:18, all `ROUND_TRIP_COMPLETED` |

## Conformance confirmed by source and tests

- **The P2 path is semantically unchanged.** `approve()` delegates to `_authorize(…, typed=…)` with the identical token check. `execute()` gains only a refusal of `session:` approvers without their guard. `SEND_INTENT` gets `**{}`, and `send_gate` is unchanged when `session is None`.
- **Authentic, immutable grant.** Ed25519 over a domain-separated canonical JSON, with an exact field set, hex and amount schemas, venue and symbol fixed, and the windows confined to the same UTC day. The public key is pinned, and there is no signer in the runner.
- **Durable single use.** `SESSION_CLAIM` is journaled under the exclusive lock after a disk-equality check. A claimed ID refuses resume even if nothing was sent (tested). Allowance consumption sits in the same fsynced `SEND_INTENT` append, with no refund on NOT_SENT or ambiguity (tested). A lost acknowledgment never resends, and replay is refused (tested).
- **Runtime gates authoritative under delegation.** The session is checked at authorization, before intent, and in the transport gate. R21 and R4 still refuse with zero intent (tested). `_kill` always raises, so a session-check failure in `execute` cannot fall through to a send. Fail-closed on revocation unavailable (tested). Backwards UTC or monotonic clocks are refused.
- **One BUY and one inventory-reducing EXIT.** The EXIT requires the same session's reconciled BUY fill. `reconstruct_intents` re-derives proposal and authorization identities, the exact request, caps, windows and uniqueness from the journal and the signature.

## Specific deficiency D-C1: EXIT authority is not separated from the monotonic deadline or from revocation

OFC-083 requires: *"Separate entry expiry, inventory-reducing EXIT authority, founder revocation and incident handling."* P3 separates the **UTC** entry expiry (`entry_until_ns`) from the **UTC** EXIT expiry (`exit_until_ns`). However, `_Session.check` applies **both** of the following to the EXIT leg:
- (a) the single monotonic `max_elapsed_s` deadline, which starts at claim;
- (b) revocation, or revocation-unavailable.

Codex's own tests **assert** that both strand inventory:
- `test_revocation_blocks_exit_after_entry` gives `ROUND_TRIP_INCOMPLETE` after the BUY fill;
- `test_independent_exit_and_elapsed_deadlines` with `max_elapsed_s="60"` refuses the EXIT.

**Quantified against the P2 EXIT path that P3 reuses:**
- the hold is 120–180 s (P2 alignment), so **any `max_elapsed_s` below about 180 s strands every filled BUY**;
- the invalid-data retries are < 990 s requested, plus acquisition time (about 23–24 min worst case per OFC-082 C-2), so **any `max_elapsed_s` below about 1,400 s can strand the position on the retry path**;
- the fixture's `max_elapsed_s="300"` passes only because the fixture has no EXIT retries.

The contract states this coupling ("monotonic session time … gates both legs"; revocation "stops both future sends"). It is disclosed, but it does not meet the separation requirement. Revocation granularity overlaps GPT's G-P3-02. The monotonic coupling is additional.

**Smallest remedy (for Codex; Claude does not implement):**
- Entry is gated by the UTC entry window **and** an entry-only monotonic budget.
- The EXIT is gated by `exit_until_ns` (UTC, same day) and a **separate** EXIT monotonic budget that the grant must set at or above the P2 EXIT timeline (or omit).
- Revocation is two-tier: **entry-only** revocation (the default; EXIT authority survives) and an explicit **full stop**. A full stop is a founder choice that accepts a stranded position as an incident.
- Revocation-unavailable is fail-closed for entry. For the EXIT, the founder decides between fail-closed (stranding) and fail-open (inventory reduction only).
- Tests: pairs of grants showing an entry-budget expiry with the EXIT completing, entry-only revocation with the EXIT completing, and a full stop with `ROUND_TRIP_INCOMPLETE`.

## Non-blocking observations

- **N-P3-1 (dependency):** P3 tests import `cryptography` (≥ 40 for `public_bytes_raw`). Founder Windows validation of any P3 pin needs it installed, or the test module fails at import and changes the 385 count. P2 is unaffected (the import is lazy in `session_authority`, and P2 tests don't load it).
- **N-P3-2 (transport-gate latency):** `send_gate` consults `revoked()` and writes `SESSION_SEND_GATE` after connect and before the request bytes. An operational revocation source would add latency inside that window. R4 is re-evaluated afterwards, so that fails closed, but it could cause avoidable R4 refusals.
- **N-P3-3 (agreement with GPT):** Claude concurs with G-P3-01 (single-journal assumption: rollback and cross-root are operational blockers), G-P3-03 (`reconstruct_intents` does not reconstruct the `SESSION_SEND_GATE` conditions), G-P3-04 and G-P3-05, all as stated in OFC-084.

## Effect on Track A

None. P2 is unchanged by P3, and Track A proceeds on `ac66815` independently ([OFC-084 next action](OFC084_TRACK_A_NEXT_ACTION.md)).
