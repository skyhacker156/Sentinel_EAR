# OFC-167 — Targeted offline corrections (Claude; **author results only**)

Activation NONE. No credentials, broker or account queries, orders or releases. Founder PowerShell NONE. These are author tests, not self-acceptance.

## Successor

| | |
| --- | --- |
| Branch | `claude/ofc-164-op` |
| Commit | **`e77af5eb34dbde823fbb0a0861f3f5b723d3cb75`** |
| Tree | **`3e26e9325f59f8eab810a792bddd026563b69c80`** |
| Parent | `0633abd` (Codex HOLD `9c02443`) |

**Delta from `0633abd`: 2 files, +417 / −86.**
- `harness/sl_pt_001i/p21_paper.py` only.
- The test file `ofc164/test_p21_paper.py`: the original 11 tests are kept (3 expectations updated), and a `Corrections` class adds 11 tests.

No other file changed: the seams, lifecycle, transports, A and B code, D2R and the accepted tests are untouched.

## X1 — fee evidence and the net sellable inventory basis

**Documented facts** (Alpaca docs, read this session):
- The crypto fee is charged on the credited asset. A BUY of BTC/USD is charged in BTC; a SELL is charged in USD.
- Fees are read through the Activities API (`CFEE` / `FEE`).
- Fees are "calculated and posted end of day"; a same-day query may return nothing.
- Tier-1 taker fee is 25 bps, which equals the adopted `f_res = 0.0025`.

**Not documented here (assumption, not relied on):**
- Whether the paper position shows the BTC fee intraday. A forum reply says the received quantity shrinks immediately, paper included; that is not documentation.
- How the venue rounds the fee.
- The CFEE quantity fields for a BTC fee. The documented example shows `id`, `activity_type`, `date`, `net_amount`, `description` and `symbol` only.

**Simulated only:** the FakeAlpaca deductions in F1 to F5.

**Correction (P21PaperEngine only):**
- The exact broker/ledger comparison is kept. There is one bounded exception: a venue **shortfall** on the credited asset of this attempt's fills, where 0 ≤ shortfall ≤ `f_res` × credited amount minus pending already recorded. That BTC shortfall must come from BUY fills, and that USD shortfall from SELL fills.
- An accepted shortfall is resynced from the **venue reading** and journaled as `OP_FEE_PENDING`: unattributed, never a guessed fee.
- Anything else fails closed as UNRESOLVED: a venue surplus, a shortfall above the bound, an open reservation or a halt.
- **The EXIT is sized only after this venue reconciliation** (`_proposal("EXIT")` reads the broker first). The sale quantity is therefore the venue-reported holding, never the gross fill.
- If the venue shows the gross amount intraday, the comparison is exact and the gross venue holding is what is sold. Either way, nothing is assumed.

**Certification needs positive per-fill evidence** (an `OP_FEE_EVIDENCE` record). Absence of an UNVERIFIED row no longer counts. Nothing collects that evidence yet, so a filled closure is `certified=no`. Certification never blocks the exit.

**Prerequisite (founder decision, before certification, not before entry):** a separately released GET-only read of `/v2/account/activities/CFEE` after the end-of-day posting. The CFEE-to-fill mapping must be confirmed from a real object first; the documented example does not show the quantity fields.

**Residual:** if the venue posts the BTC fee only at end of day, after the exit, a post-trade residual may appear. It would be reported, never claimed flat.

## Release deadline (corrected within existing authority)

- `expires_utc` is now enforced at the **final transport boundary**: `_metadata_failures`, which runs before intent, after intent and inside `send_gate`. Proposals are also refused after expiry.
- This applies to **both** entry and exit. No authority is created beyond the founder's own record, and post-expiry exit is **not** enabled.
- Exposure that outlasts the release stays open and is reported (E2).

**Options for founder decision (none implemented as a default):**
- **(a)** No code change: the founder sets `expires_utc` with exit margin. With the current Mode A timing (120 s hold, up to 10 approved exit attempts at about 30 s spacing, 900 s timeout), that is at least the planned start plus about 20 minutes.
- **(b)** Separate `entry_deadline_utc` and `exit_deadline_utc` in the D13 record. This is a schema change, adopted by the founder.
- **(c)** A post-expiry EXIT-only release, a separate authority similar to recovery.

My recommendation for the first trade is **(b)**, or **(a)** if no code change is wanted.

## X3 — renewal handoff interval (proposal; 1800 s removed)

**Now enforced (no new authority):**
- At D13 admission the renewal's oldest evidence time (quote `t`, metadata receipt) must be ≤ **15 s** old (`policy.freshness_s`).
- D13 also runs a **fresh PRE_START feasibility**: a new sealed metadata GET, a fresh quote, and `freeze` reproduction of the exact adopted policy from live cash and equity, with R7/R8/R12.
- Each proposal and send then rechecks the 15 s limit.

**Proposal: H = 300 s, replacing only the 15 s admission bound.**
- A manual handoff is: read the Step F result line, select and verify the D13 record and its SHA, then launch a new process that runs the startup reads.
- That takes minutes, so 15 s is likely infeasible in practice.
- The safety-critical freshness is re-established inside D13 by PRE_START and the per-order 15 s checks.
- The renewal's remaining role is identity, linkage and state continuity, which is enforced independently of age: ledger equality, no intervening records, one renewal per attempt.

It is **not adopted**; it would be a one-constant change after a founder decision.

## X2 — preserved

There is no refreeze. Step F, and now PRE_START at D13 start, refuse if live cash or equity no longer reproduce digest `700c4ad…` exactly. L3 tests a one-cent equity drift.

## FD-C-2 renewal linkage (corrected)

**The reader now takes `journal`, `provenance` and `expected`.** D13 supplies all three.
- Every referenced sequence number must exist in the **local** journal, in order, with matching values. The checked records are the Step F marker (scope, experiment, release, candidate, policy), the metadata (digest, raw, timing, S-11 projection), the feasibility (q/L/R, quote, bar, created, cash, equity), a reconcile that is ok and flat, and the head hash.
- The private provenance record is **mandatory**, and `verify_pair` must pass.
- Candidate commit, policy, D11R basis and experiment must equal the expected values.

**One renewal, one attempt:** D13 refuses if any attempt, trading or feasibility record follows the renewal head (L2).

**Attempt ranges:** each attempt keeps its own `attempt_seq`. Closures use that, never the first historical marker. The single-entry rule still spans every D13 attempt.

## FD-C-3 closure (corrected)

- **Export:** only this attempt's contiguous, hash-anchored record range (`attempt_records.jsonl`) is written, and only from allowlisted record types; an unlisted type refuses the export. The full journal stays local, and a pre-anchor canary is not exported (C2).
- **Reader checks:**
  - the chain from `anchor_prev`, plus the anchor and head;
  - that the range is contiguous and holds no mixed attempts;
  - that the anchor binds experiment, release, candidate, policy and renewal;
  - **exact** recomputation of orders (requests, authorizations, proposals, terminals, fills) and events;
  - that the outcome re-derives from the records;
  - with the local `journal`, equality to the local chain.
- **Outcome:** venue-net held (pending fee shortfall excluded), the pending fee shortfall amounts, and the classes NO_ENTRY / UNRESOLVED / RESIDUAL / ROUND_TRIP_COMPLETED_FLAT. Certification requires positive fee evidence.

## Author evidence (Linux, CPython 3.12.3, `env -i`, no network; injected transports only)

**New tests** (FakeAlpaca reports the gross fill; the venue deducts afterwards, on its own grid):

| Test | Scenario | Result |
| --- | --- | --- |
| F1 | full fee (25 bps BTC on the buy, 25 bps USD on the sell) | sell quantity < buy quantity; venue flat; FLAT; `certified=no`; pending fee shortfall recorded |
| F2 | partial fee (10 bps) | FLAT |
| F3 | 1 % shortfall | unattributable: one buy, no sell, UNRESOLVED |
| F4 | venue surplus | UNRESOLVED |
| F5 | sub-minimum partial fill | RESIDUAL 0.000001, no exit |
| E1 | approval arrives after expiry | no POST, OP_DEADLINE, NO_ENTRY |
| E2 | expiry falls during the hold | no exit, exposure reported, refusal in events |
| L1 | sequence/head tampering; missing provenance | tampering refused against the local journal; missing provenance refused before any POST |
| L2 | renewal reused | refused |
| L3 | equity drift | refused at PRE_START |
| C2 | canary, plus orders / policy / fills / certified tampering | canary not exported; each tampering refused |

Existing tests T1, T2, T3, S1, S2, B1, B2, D1, R1, R2 and C1 still pass with the three updated expectations.

**Mutations.** Each was detected, then restored byte-identical:

| Mutation | Detected by |
| --- | --- |
| N1: deadline removed from the send-boundary check | E1 |
| N2: shortfall acceptance removed | F1, F2 |
| N3: bound removed | F3 |
| N4: surplus admitted | F4 |
| N5: exit sizing without venue reconciliation | F1, F2 |
| N6: journal linkage removed | L1 |
| N7: one-renewal check removed | L2 |
| N8: PRE_START removed | L3 |
| N9: coverage check removed | C2 |
| N10: outcome re-derivation removed | C2 |
| N11: positive-fee requirement removed | C2, F1, T1 |

**Final required run.** Run once, from a clean worktree of `e77af5e`; the tree was clean afterwards.

| Stage | Result | Log SHA-256 |
| --- | --- | --- |
| intraday | 415 OK | `021e078824f8deae9f598007d524c41aa4ef6c456b1d3f58a5a1691443a22064` |
| legacy | 214 OK | `c26c89ab78b197736b2504f4c9506ca2518ed832df1f660913625a5685b64650` |
| N-1/N-3 | 7 OK | `f1cebebf1e239f3684342233cbf3e209ae56891b7c129813a2e690a18982daa8` |
| N-2 | 3 OK | `49393bac861a907d7325a0f9fe114401846e0caa7cfaf007eec9b71fb80310db` |
| parity | 16 + 12 OK | `fc7d56e7236bb8ece52c77d96c24047d16696395f96729b6192b7982bb1fd379` |
| G | 6 OK | `24eea5f7d609b458cf713d0d0093f8a07afeb8fbaa3b045d228dfa2a256153fc` |
| GPT probe | 3 OK | `e042979ec32afba7578803fa24203de3f164a157eb48c60c93a8adf98d4870f8` |
| A | 21 OK | `50565f4e5a9edf20fed65c0506cae243665cbbda36ce85f203914b557e061296` |
| B | 17 OK | `d31ad2c077ee167441b4841ebdf274d56cbc08f4cbc69522fb09cf137b939f81` |
| **C** | **22 OK** | `948a48479296c94979240b904c2d4561a29e2298bff81f521ae0c66aebef75b1` |

## Residual decisions (founder) and next

1. **Deadline / exit authority:** option (a), (b) or (c).
2. **Handoff interval:** adopt H = 300 s with in-D13 PRE_START, or keep 15 s. At 15 s the first trade is impractical.
3. **Fee certification:** a GET-only CFEE read release after end of day, and confirmation of the CFEE mapping.
4. **X2 pre-check:** live balances must reproduce `700c4ad…`.

**Next:** Codex reviews only the OFC-167 delta, its negative controls and X1 to X3. D15R, Step F and D13 remain HOLD.
