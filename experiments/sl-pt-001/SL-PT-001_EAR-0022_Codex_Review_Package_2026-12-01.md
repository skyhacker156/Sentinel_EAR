# SL-PT-001 EAR-0022: Independent Review Package for Codex

**Prepared by:** Claude (author of the code under review). **Reviewer:** Codex, independent technical verification.
**Scope:** EAR-0021 and EAR-0022, on base `49b9715` (EAR-0020). **Activation: NONE.**

Nothing in this package is verification. It points to where each property is enforced and tested, so that the review can start from the code rather than from the author's account. Please judge each property from the code itself, and report any property you could not confirm.

## 0. How to reproduce

```
git fetch origin claude/ear-0022-final-preparation
git switch --detach origin/claude/ear-0022-final-preparation
git log --format="%H %s" -4            # docs, EAR-0022 (9b2b5a4f), EAR-0021 (707f17f9), EAR-0020 (49b9715f)
git rev-parse "9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65^{tree}"   # 63931f9554fba5b333abe5e2243255cb4a932b26
cd harness
python3.12 -B -I -m unittest discover -s tests_i    # 307 OK
python3.12 -B -I -m unittest discover -s tests      # 214 OK (frozen Stage A; untouched)
python3.12 -B tests_i/mutate_i5.py "$PWD"           # clean control, then 126 mutants, about 25 min
git diff 49b9715 HEAD -- harness/sl_pt_001i         # the whole production change: 4 files
```

The author's transcripts are in `harness/tests_i/results/sandbox_EAR0022_*` and `mutation_EAR0022_*`. Treat them as claims to re-run, not evidence.

## 1. Account continuity and privacy (EAR-0022, F01)

**Rule.** No account identifier, account-derived hash or credential is persisted.

**Mechanism.**
- `lifecycle.Engine.continuity_anchors()` gives COID → venue order id, from the journal's `ORDER_ACK` records. Orders found only on recovery (`FOUND_ON_RECOVERY`) are added as COID → None.
- `resume_authority()` refuses unless every anchor appears in **this** account's order history, with the same COID and (when known) the same venue id.
- History that is unreadable or truncated (500 rows or more) is refused.
- Sentinel orders at the broker that are absent from the journal ("orphans") are refused.
- A journal with a legacy `ACCOUNT_BOUND` record is refused.
- `CONTINUITY` records hold counts only.
- `mode_a.state_dir_for(root, source)` uses the folder `sl_pt_001i_state_{paper|offline}`. It no longer reads the account.

**Falsifiers** (`test_ear0022_continuity.py`):

| Scenario | Tests |
|---|---|
| First use | `FirstUse` (3) |
| Substitution | `Substitution` (3): other account; same venue id with a different COID; same COID with a different venue id |
| History | `History` (3): inaccessible at first use, inaccessible after orders, truncated |
| Journal reset, copy, corruption | `JournalStates` (5): reset, stale copy after divergence, corrupted record, torn last line, legacy tag |
| Restart after an ambiguous submission | `AmbiguousRestart` (2): accepted but unseen becomes an anchor; never reached the venue stays refused |
| Existing state | `ExistingState` (2): a pre-existing position blocks entry; an open order is refused |
| Privacy | `Privacy` (2): the raw id and number, and their SHA-256 full, 16-hex and 12-hex prefixes, are absent from every file and folder name; offline and paper folders are distinct |

`test_i5_closure.G02_CrossInvocation.test_journal_bound_to_one_account` was rewritten to the continuity rule.

**Questions for the reviewer:**

1. Is continuity before the first acknowledged order (GENESIS) acceptably vacuous?
   - The journal then holds no venue state. Risk counters carry over conservatively.
   - The ledger is always re-synchronised from the broker.
   - Author's view: nothing account-specific can be confused. Please challenge this.
2. Do COID plus venue id identify the account's own history strongly enough? Sentinel COIDs embed 32 hex of the authorization id.
3. Is any account-derived value written elsewhere?
   - Pre-flight: `validate_account` keeps no id; EAR-0021 removes the `/v2/account` body hash.
   - Response records keep `x-request-id`. Please confirm this is not account-derived.
   - The `positions` and FILL-activity body hashes are still recorded. Whether those bodies carry an account id on paper is **UNVERIFIED**.

## 2. Approval transfer and expiration (EAR-0021)

- **Token.** `Proposal.approval_token` is `"APPROVE " + proposal_id[:12]`. The proposal id is the SHA-256 of the canonical body: side, q, L, R, reason, decision bar, created time, quote and policy digest.
- **Approval** (`Engine.approve`) requires:
  - a recorded proposal;
  - the same policy digest;
  - a matching token;
  - now ≤ created + 90 s;
  - no earlier authorization for this proposal.
- **Execution** (`Engine.execute`) requires:
  - the authorization to be recorded and unaltered (`_recorded`);
  - state ACTIVE (it becomes CONSUMED at SEND_INTENT, KILLED on any failure);
  - the same proposal id, otherwise it is killed;
  - expiry checked at pre-send and again at the final gate.
- **Tests:** `test_broker_lifecycle.G04_*`; `test_ear0021_display_and_transfer.AuthorizationTransfer` (changed proposal killed and nothing sent; the old token cannot approve the change; no extension).

## 3. Paper-only endpoint enforcement

- `transport.readonly_guard`: GET only, HTTPS on port 443 with no user info, and only `paper-api.alpaca.markets` and `data.alpaca.markets` on allowlisted paths. `api.alpaca.markets` is refused before a connection object exists.
- `broker.guard`: the order-capable equivalent, also refusing the live host.
- Credentials are attached only for the paper host.
- **Tests:**
  - `test_transport_preflight.test_get_only`;
  - `test_live_and_others_refused`;
  - `test_i4_execution.StructuralSeparation` (3), including `order_transport cannot cancel or reach live`.

## 4. Duplicate-order prevention

**Mechanisms:**
- The COID is `SL1I-` plus the authorization id, so it is single use.
- Each proposal can have only one authorization.
- SEND_INTENT is fsynced before the request is sent.
- Pre-send refuses any open broker order (R11), any unresolved AMBIGUOUS order (R16), any unreleased reservation, and any entry when the account is not exactly flat.
- A by-COID read that returns a different COID or instrument is refused.
- A duplicate-COID response from the venue is AMBIGUOUS, never released.
- Only one invocation per state folder is allowed (`state.lock`).

**Tests:**
- `test_broker_lifecycle.G04_*`;
- `G07.test_duplicate_coid_response_is_ambiguous`;
- `G05.test_resume_refused_with_open_broker_order`;
- `test_i5_closure.Step9_TargetedVerification.test_concurrent_invocation_refused`.

## 5. Manual authorization of entry and exit

- `operational.run_mode_a.attempt` reaches `engine.approve` only when the typed text equals the token. Anything else is DECLINED and nothing is sent.
- The 120 s hold only delays the **offer** of an exit. Each exit is a new proposal that needs its own token.
- `mode_a run` refuses without `--live --paper-orders-authorized` (D13).
- **Tests:**
  - `test_broker_lifecycle.ModeA.test_every_exit_attempt_needs_approval_and_exposure_not_abandoned`;
  - `test_terminal.test_decline_keeps_exposure_visible`;
  - `test_ear0022_continuity.OperationalTestStatement.test_hold_never_authorizes_exit` (BUY approved, every EXIT declined: no sell request leaves the process).

## 6. Recovery after ambiguous broker responses

- **Transport outcomes:** a failure before sending is NOT_SENT. Anything uncertain (timeout after send, 5xx, malformed, unrecognised 4xx) is AMBIGUOUS, and its reservation is held.
- **Resolution** is only by a positive venue report. `release_absent` no longer exists (I4-G01).
- **On a new invocation,** `_recover_unresolved` queries each intent by COID:
  - a positive terminal report is recorded as FOUND_ON_RECOVERY, and the order is then an EAR-0022 anchor;
  - anything else refuses authority.
- **Tests:**
  - `test_i4_execution.test_lost_response_contained_then_found`;
  - `ClosureReview`;
  - `AbsenceNeverReleases` (3);
  - `test_i3_corrections.test_unresolved_intent_restores_as_ambiguous_and_blocks_authority`;
  - `test_ear0022_continuity.AmbiguousRestart` (2).

## 7. No order capability in the D15 smoke path

- `mode_a smoke --live` builds `readonly_broker(ReadOnlyTransport(cred))`. Any non-GET raises `TransportNotSent` before I/O, and `ReadOnlyTransport` can only emit GET.
- `paper_broker` (order-capable) is imported only inside the `run` branch.
- `smoke()` always declines.
- **Tests:**
  - `test_i4_execution.test_smoke_declines_and_never_builds_order_client`;
  - `test_readonly_broker_cannot_send`;
  - `test_order_capable_construction_is_only_in_mode_a_run_branch` (AST);
  - `test_transport_preflight.test_no_order_capable_object_used_by_any_command`.
- **Note:** smoke now writes `CONTINUITY` in place of `ACCOUNT_BOUND`.

## 8. The remaining I-9 mutation (confirm the classification only)

**Mutant:** "I8R window filter removed" in `preflight.retro_volatility`.

**Author's classification: equivalent, P2.**
- `AQ.completeness` counts every bar outside `[start, end)` or off the minute grid as `off` and returns INVALID.
- The I9-G05 refusal returns before the filter whenever completeness is INVALID.
- So every bar that reaches the filter is inside the window, and removing the filter cannot change any output.
- The function is descriptive only: nothing reads it for execution.

Please confirm or refute from `acquisition.completeness` and `preflight.retro_volatility`. No other research question is reopened.

## 9. Not covered by this package

- Live paper behaviour: IOC terminal statuses, FILL fields and lag, fee posting, whether paper charges fees. Each is designed to refuse or halt; it is observed only at D13.
- The D2 digest. Recompute it from the Founder's live pre-flight report once it exists (return, §5 E).
