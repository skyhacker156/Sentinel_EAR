# EAR-0022-CX independent technical verification

**Disposition: HOLD D13. Activation: NONE.** The pinned baseline has a verified
offline paper-only boundary and a non-ordering D15 smoke path. Approval
freshness at actual send, account continuity and trustworthy settlement
evidence still block attended execution.

## Evidence and independence

Inspected detached `HEAD` at `49b9715fde2775fcf2ef51d81892c44a04d0056a` in
`/workspace/Sentinel_EAR-cx`. Only this named commit was fetched from the
repository. The review used its source, existing fixtures and historical
documentation at the pin. No EAR-0022 implementation or conclusions were
consulted. The clean working tree was verified after reproduction. No credentials,
broker connections, policy adoption, or orders. Broker-side behavior remains
unverified. All observed submissions in the reproduction were in-memory
fake-transport events.

```sh
git init -q /workspace/Sentinel_EAR-cx
git -C /workspace/Sentinel_EAR-cx fetch --no-tags --depth=1 https://github.com/skyhacker156/Sentinel_EAR.git 49b9715fde2775fcf2ef51d81892c44a04d0056a
git -C /workspace/Sentinel_EAR-cx switch --detach FETCH_HEAD
git -C /workspace/Sentinel_EAR-cx rev-parse HEAD
git -C /workspace/Sentinel_EAR-cx status --porcelain=v1
python3 -B /workspace/ear-0022-cx-review/reproduce.py /workspace/Sentinel_EAR-cx --suites
python3.13 -B /workspace/ear-0022-cx-review/reproduce.py /workspace/Sentinel_EAR-cx --suites
python3 -B /workspace/ear-0022-cx-review/reproduce.py /workspace/Sentinel_EAR-cx
```

The harness suites were executed with Python socket connection methods blocked
and the two Alpaca environment variables removed in the test process. Python
3.12.14 and Python 3.13.5 each passed **214 legacy harness tests and 280
intraday tests**. The separate socket-blocked reproduction produced V1–V8.
The runner is outside the pinned repository. [Reproduction script](./reproduce.py)

## Mode A trace

1. **Startup.** CLI selects `smoke` or `run`, rebuilds the policy from
   preflight account totals and asset metadata, checks the supplied digest,
   then chooses a read-only or order-capable broker. The interactive run
   checks the D13 flag and the live mode flag. The journal is opened under
   a per-account-directory lock. Restart rebuilds authorization states,
   resolves prior intents and checks open orders, positions and history.
   [Startup and command gate](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/mode_a.py#L143-L184)
   · [Authority recovery](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L285-L360)
2. **Proposal and approval.** Mode A proposes a minimum-exitable,
   marketable BTC/USD IOC limit, using a quote and the latest completed
   bar. The terminal shows quantity, price, estimated fee, reservation,
   remaining approval time and `APPROVE <12 hex>`. The journal records
   the proposal and an immutable authorization on matching input. The
   90-second deadline starts at proposal creation. A proposal gets one
   authorization per journal. [Proposal and sizing](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L96-L162)
   · [Approval record](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L371-L412)
   · [Terminal](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/terminal.py#L89-L119)
3. **Send.** The engine checks the journaled authorization, consumed state,
   authority, broker balances/open orders, refreshed quote, bar identity,
   reservation and risk rules. It reserves cash or BTC and fsyncs the exact
   request and deterministic COID in `SEND_INTENT` before submitting.
   From an ambiguous submission, it queries by COID and holds reservations
   until positive evidence. Absence alone and founder acknowledgment do
   not release them. [Execution](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L414-L517)
   · [Durable append](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/journal.py#L31-L47)
   · [Ambiguity handling](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L531-L588)
4. **Fill, hold, exit.** The broker adapter maps order ID to COID. Settlement
   applies fills by activity ID and compares cumulative quantity before
   releasing the reservation. After a positive entry the loop waits 120
   seconds, then proposes a floored sellable quantity. Every exit attempt
   needs approval. Ten exit attempts are permitted; a 15-minute target is
   not a guarantee. Closure distinguishes flat, dust, sellable and
   unresolved exposure. Broker checks and artifact generation follow the
   loop. [Fill adapter](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/order_transport.py#L144-L163)
   · [Settlement and closure](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L592-L677)
   · [Attended loop](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/operational.py#L38-L94)

## Findings and bounded corrections

| Priority | Finding and evidence | Smallest defensible correction |
| --- | --- | --- |
| **P0** | **Send-time authorization can expire inside connection setup.** V1 approved a fake order, began execution with one second left, delayed the fake connect by three seconds and observed a synthetic POST two seconds after expiry. The 90-second deadline, quote freshness and 10-second intent-to-send checks all precede the blocking connect. Local tests for expiry during broker read calls cover an earlier boundary. | Pass a one-shot pre-send gate through to the order transport. Recheck approval deadline, quote age and send budget after TLS connect and immediately before request bytes. Return `NOT_SENT` if stale and require a fresh proposal and approval. Bind elapsed-time checks to a monotonic clock and reject wall-clock regression for UTC freshness. [Engine timing](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L483-L506) · [Actual send boundary](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/order_transport.py#L66-L77) · [Existing test](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/tests_i/test_broker_lifecycle.py#L208-L217) |
| **P0** | **The preflight does not bind the executing account.** V2 gave the loader a synthetic report with valid self-consistent policy fields, then obtained active authority on a different fake account. The report's account-binding Boolean is a presence indicator. State selection uses a truncated unkeyed hash of the current account ID, with an empty-string fallback for a missing field. Per-send checks compare cash and BTC, and V2 confirmed that an unusable account ID does not cause refusal. In recovery, the account comparison also follows unresolved-order lookups. | Use one private keyed binding from the read-only preflight through smoke and D13. Verify it before choosing or mutating a journal, before any recovery, and again from the account used in the pre-send checks. Reject missing/malformed identity, binding mismatch, replaced state root, or stale preflight. See continuity design below. [Report loading and state routing](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/mode_a.py#L32-L83) · [Preflight readiness](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/preflight.py#L172-L189) · [Current pre-send and recovery](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L266-L335) |
| **P0** | **L-3 evidence can disappear without blocking closure.** V3 replaced the order-history read after startup with an inconclusive response. The fake round trip still returned `operationally_closed = yes` and `ROUND_TRIP_COMPLETED`. Reconcile only flags a truncated list. Even a nonempty reconciliation failure can be ignored by milestone selection, which uses the exposure state and fill flags. | Treat any non-list, invalid or incomplete L-3 response as an unresolved reconciliation. Require that reconciliation actually pass before reporting an operationally completed milestone or allowing another entry. Display exposure and reconciliation independently. [L-3 and closure](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L633-L675) · [Milestone selection](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/operational.py#L78-L90) |
| **P1** | **Approval is single-use in the current durable journal, with limited transfer protection.** The token is public text derived from the proposal hash. It is neither an identity proof nor scoped to an invocation. The journal restores unused authorizations as ACTIVE. Consumed or killed authorizations are blocked and broker-side COID uniqueness is an additional check; a same-account lock protects a single selected state root. `decline` is only a journal event. V8 approved a previously declined synthetic proposal and restored that unused authorization as ACTIVE. | Bind the approval challenge to a fresh nonce, account binding, current invocation and immutable proposal. Make decline and restart invalidation terminal for unused approvals. Keep consumed COID recovery separate, forbid a second state root for the same local binding, and retain one-use tests through a simulated process restart. [Token](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L109-L121) · [Restore and approval](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L217-L244) · [Replay tests](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/tests_i/test_broker_lifecycle.py#L177-L206) |
| **P1** | **Fill verification has unresolved cases.** In V4, the fill feed repeatedly failed, but a terminal cumulative zero matched locally reconstructed zero, released the reservation and returned ZERO. Recovery also writes terminal evidence and resyncs from broker balances without the regular fill-activity check. The fill adapter supplies zero fees pending a later posting check. Order/COID and quantity consistency alone do not establish price-limit, side or fee correctness. | Preserve unresolved state on missing fill evidence, including terminal zero unless the governing design explicitly permits terminal zero to be sufficient. Validate order body fields and fill side/price before applying fills, and use the same reconciliation rule on recovery. Keep fees pending until verified. [Terminal and fill handling](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L592-L629) · [Recovery path](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L285-L345) · [Ledger fill checks](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/ledger.py#L126-L161) |
| **P1** | **Smallest-exitable sizing can fail for a nonaligned minimum.** V5 used a synthetic 0.0015 BTC minimum and 0.001 increment. Gross size 0.002 becomes 0.001995 after the assumed entry fee. Flooring yields 0.001 BTC, which cannot meet the minimum. No assertion about current venue increments follows from this test. | Size against the smallest *on-grid sellable* quantity, `ceil_to(minimum, increment)`, before grossing up for the fee. Test this invariant against the exact accepted asset metadata and under partial fill, dust and delayed fee posting. [Entry sizing](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L138-L162) · [Ledger sellable quantity](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/ledger.py#L49-L60) |
| **P1** | **R20 uses provisional cash-delta evidence.** Round close books cash difference once an EXIT leaves no sellable BTC, even if BTC dust remains. Deferred fees and cash activity can affect the cash figures, and restart can resync drift while retaining prior round totals. R20 does not price intra-round loss or guarantee a fill. | Make pending fees and unexplained balance drift explicit and block new BUYs when their impact on R20 cannot be established. Persist round close and loss evidence together or make recovery repair an incomplete round before permitting new entries. Maintain the EXIT path under an entry lock. [Round loss bookkeeping](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L618-L629) · [Resync and drift](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L337-L360) |
| **P2** | **D15 reporting can separate its own changes from history.** Smoke's output inventories the shared journal, so prior orders can appear alongside a zero-send smoke. It creates a mutable local journal and can open a new session. The attended CLI opens sessions with no end time; the planned R17 cutoff only works when a session end exists. | Report events scoped to the invocation and describe the read-only transport separately from local state changes. Keep unattended session rollover outside the smoke path and document the approved session end if the first-run scope requires R17. [Session creation and smoke record](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/mode_a.py#L110-L140) · [R17 check](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L438-L446) |

## Paper-only and D15 controls verified offline

The default paper client builds only the fixed HTTPS paper host. The
order-capable transport permits GET/POST, refuses the live host, disallowed
port or userinfo before connection, does not follow redirects, and refuses
cancel methods. The current path matcher allows some prefixes wider than the
exact endpoints used by the client. Tightening these is a P2 transport
hardening improvement. [Client guard](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/broker.py#L92-L144)
· [Transport guard](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/order_transport.py#L49-L87)

D15 does not instantiate the order transport. Its adapter rejects any
non-GET before touching the read transport, and smoke always declines
regardless of the typed text. V7 reproduced adapter refusal before I/O.
The existing smoke test verifies no order-capable constructor and no
`SEND_INTENT` in a fresh fixture journal. The read-only claim is scoped
to the stock smoke command. [Smoke and adapter](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/mode_a.py#L54-L69)
· [Runtime smoke test](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/tests_i/test_i4_execution.py#L311-L335)

**P1 runbook discrepancy.** The older I-4 runbook mentions
`release_absent` for a founder disposition. The pinned engine has only
`record_incident_disposition`, which explicitly keeps reservations held and
the order unresolved. Update the attended instructions to match the code
before D13. [Historical text](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/experiments/sl-pt-001/SL-PT-001_Strike_I-4_Part2_Return_Claude_2026-11-28.md#L151-L170)
· [Pinned incident disposition](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L577-L589)

## Governing R20 calculation

`Policy()` stores a draft default of **$15**. The attended CLI instead
rebuilds the adopted policy from the recorded preflight equity. The
formula is **3% of verified paper equity at freeze**. The $3,000 research
reference is an independent field. Thus $500 verified equity yields $15,
and $3,000 verified equity yields $90. Only the authenticated preflight
equity basis and adopted digest can tell which value governs a particular
execution. No such account was examined here. V6 showed a realized $15
loss stopped a new BUY at the $500-equity policy, passed R20 at the
$3,000-equity policy, and a realized $90 loss stopped at that higher basis.
The comparison is inclusive at the threshold. It sums recorded realized
deltas in a rolling 24-hour window and applies to BUYs. Founder review
should pin the exact equity, basis, cutoff value and digest together.
[Default and formula](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L36-L82)
· [Attended policy loading](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/mode_a.py#L32-L51)
· [Rolling R20 check](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L430-L446)

## Privacy-preserving continuity proposal

Use an OS-protected local random HMAC key. Compute a domain-separated HMAC
over the validated broker account UUID and the paper environment in memory.
Store it in a protected local registry against a randomly assigned state
directory ID, never in exported logs or directory names. Create a
short-lived locally authenticated preflight receipt binding the private
account commitment, report digest, policy digest, and the asset metadata
hash. Smoke and execution should require exact receipt and account matches.
Obtain current account identity before state selection, resync or COID
recovery, then compare again at pre-send. Any missing key, malformed UUID,
unverifiable receipt, mismatch, stale report, unavailable read, missing
registry, or divergent journal tip stops authority. Restore only from an
approved local recovery record, keeping old journal lineage. Export a
random run ID and pass/fail reason, without raw IDs, keys, deterministic
account hashes or private tags. Review the existing unsalted account tag
in both path and `ACCOUNT_BOUND` before exporting an evidence bundle.
[State name and journal export](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/mode_a.py#L72-L83)
· [Existing account tag](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/lifecycle.py#L282-L283)
· [Journal snapshot export](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/harness/sl_pt_001i/mode_a.py#L197-L205)

## Minimum technical gates before D13

1. Close the three P0s and verify the chosen narrowly scoped approval and
   settlement cases on an isolated candidate, including slow TLS, narrow
   expiry, stale quote, unknown account, changed account, ambiguity, partial
   fill, fill-read failure, and unavailable history. Confirm matched body,
   one durable intent, one send, and restart-safe reconciliation.
2. Obtain separately authorized D11 paper-only preflight evidence for
   the verified current account and BTC/USD asset. Confirm a clean initial
   account for the exercise, fresh data, no resting or unresolved orders,
   untruncated history, and actual on-grid minimum and exit feasibility
   under the selected fee treatment. Pin the derived R20 and full policy
   under D2. Select conservative fee and dust treatment or record unresolved
   exposure without claiming economic closure.
3. Obtain D15 on the same account-bound setup and show at least one
   proposal declined with zero new intents or sends. Agree on the attended
   session scope, return artifacts, and manual escalation if exit remains
   sellable or ambiguous after the bounded attempts. Use the source's
   current absence rule: no release on absence alone.
4. Only a separate founder D13 release enables the first attended run.
   The CLI flag conveys an operator declaration. It does not itself evidence
   founder authorization. This verification supplies no release.
   [Historical gate sequence](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/experiments/sl-pt-001/SL-PT-001_Strike_I-4_Part2_Return_Claude_2026-11-28.md#L159-L182)
