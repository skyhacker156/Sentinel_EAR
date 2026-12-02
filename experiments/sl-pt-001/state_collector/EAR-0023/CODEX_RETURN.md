# EAR-0023 | Codex independent technical verification

**Disposition: HOLD D13. Activation: NONE.** The returned EAR-0022 code improves
privacy and post-acknowledgment continuity. Three first-run blockers remain:
account identity is unproven at GENESIS, final approval timing can expire
during connection setup, and unavailable order history can pass closure.

## Pins and evidence

- EAR-0020 `49b9715fde2775fcf2ef51d81892c44a04d0056a` was the sole source for
  the original examination. Its audit and eight observations were published at
  `4a71e9a111f4ff4cd1ccd2c8c3383b373ae889ed` before accessing the later
  code or conclusions. [Preserved baseline audit](CODEX_BASELINE_AUDIT.md)
- EAR-0021 `707f17f98abd2147011f9724cc56f81324f8e97f` and EAR-0022
  `9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65` were reviewed after that publication.
  The remote EAR-0022 branch head `8b737dc0c681ccde59062c5d08e1c6ce324f1d03`
  adds two documents to the implementation pin. Its author claims were read
  separately. [Claude return](https://github.com/skyhacker156/Sentinel_EAR/blob/8b737dc0c681ccde59062c5d08e1c6ce324f1d03/experiments/sl-pt-001/SL-PT-001_EAR-0022_Final_Preparation_Return_Claude_2026-12-01.md)

**COMPUTED, independently executed with fixture transport.** Python 3.12.14
and Python 3.13.5 each passed the following. All Python test runners blocked
socket connections. The general suite runner also cleared Alpaca key variables
within the test process.

| Exact implementation | Legacy harness | Intraday harness |
| --- | ---: | ---: |
| EAR-0020 | 214/214 | 280/280 |
| EAR-0021 | 214/214 | 285/285 |
| EAR-0022 | 214/214 | 307/307 |

Reproduce from repository root, supplying detached or archive-exported
checkouts for each implementation. See the baseline audit for the original
commands. V1–V8 were also rerun on EAR-0022. The targeted EAR-0022 checks N1–N4
provide separate evidence for changes and disagreements.

```sh
suite=experiments/sl-pt-001/state_collector/EAR-0023/codex_reproduce_baseline.py
targeted=experiments/sl-pt-001/state_collector/EAR-0023/codex_reproduce_ear0022.py
python3 -B "$suite" /path/to/pinned-implementation --suites
python3.13 -B "$suite" /path/to/pinned-implementation --suites
python3 -B "$suite" /path/to/EAR-0022
python3 -B "$targeted" /path/to/EAR-0022
```

No broker-side behavior, credentials, founder policy adoption, or paper
order was exercised. The full mutation campaign was not rerun. N4 exercised
only the disputed mutation and changes no tracked implementation.

## Findings and smallest corrections

| ID | Priority and disposition | Evidence and correction |
| --- | --- | --- |
| CX-01 | **P0 HOLD** · expiry at first byte | V1 still records a fake POST two seconds after authorization expiry. The engine checks its rules before calling the broker, then the transport connects and sends. Carry a one-shot, no-I/O timing gate into the order transport after connection setup and before request bytes. Abort as `NOT_SENT` when expired, and require fresh approval. [Engine final gate](https://github.com/skyhacker156/Sentinel_EAR/blob/9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65/harness/sl_pt_001i/lifecycle.py#L499-L521) · [Transport send](https://github.com/skyhacker156/Sentinel_EAR/blob/9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65/harness/sl_pt_001i/order_transport.py#L66-L77) |
| CX-02 | **P0 HOLD** · F01 privacy improvement, continuity unclosed | EAR-0021 removes the account response-body hash. EAR-0022 removes the account-derived state path and journal tag. N1 independently confirms that a normal ACK anchor rejects a different synthetic account on restart. V2 still grants authority across preflight/execution without account proof. N2 shows a same-invocation positive `FOUND` can settle without producing any anchor, then another account resumes as GENESIS. N3 shows two independent roots can claim GENESIS and obtain separate locks for the same account. Recovery can also write a terminal finding before validating existing anchors. Require a private, locally authenticated preflight/account binding before selecting state, recovering intents, or sending. Supplement this with validated COID plus venue-ID anchors on *all* positive paths, a single registered state root, and fail-closed handling for missing identity or incomplete history. [Account hash omission](https://github.com/skyhacker156/Sentinel_EAR/blob/707f17f98abd2147011f9724cc56f81324f8e97f/harness/sl_pt_001i/preflight.py#L102-L107) · [Anchor construction and recovery](https://github.com/skyhacker156/Sentinel_EAR/blob/9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65/harness/sl_pt_001i/lifecycle.py#L282-L352) · [Same-session FOUND](https://github.com/skyhacker156/Sentinel_EAR/blob/9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65/harness/sl_pt_001i/lifecycle.py#L548-L561) · [Root scope](https://github.com/skyhacker156/Sentinel_EAR/blob/9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65/harness/sl_pt_001i/mode_a.py#L75-L105) |
| CX-03 | **P0 HOLD** · end-of-run reconciliation | V3 still returns a completed and operationally closed round trip after a non-list L-3 response. Reject unavailable, invalid or truncated history and require successful reconciliation for completed classification. [Reconciliation](https://github.com/skyhacker156/Sentinel_EAR/blob/9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65/harness/sl_pt_001i/lifecycle.py#L650-L668) · [Milestone](https://github.com/skyhacker156/Sentinel_EAR/blob/9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65/harness/sl_pt_001i/operational.py#L78-L90) |
| CX-04 | **P1 OPEN** · approval transfer and duplicate prevention | EAR-0021 tests confirm a token does not authorize a changed proposal. The terminal displays proposal identity, policy and expiration. A typed token is public and the caller labels the approver. V8 still approves a previously declined proposal through the engine and restores an unused approval as ACTIVE. The durable fsynced intent, one-use state and COID protect normal retries in one journal. Invalidate declined and unused prior-invocation authorizations, bind new challenges to the invocation and account, and resolve a prior durable intent without a second submission. [Approval/restart](CODEX_BASELINE_AUDIT.md#findings-and-bounded-corrections) |
| CX-05 | **P1 OPEN** · fill evidence and exit feasibility | V4 and V5 still reproduce. A zero terminal quantity can release after repeated failed fill reads. A venue minimum off the quantity grid can defeat the assumed smallest-exitable size. Require positive terminal evidence to meet the adopted fill-reconciliation rule and size against the smallest on-grid *sellable* quantity. Keep pending fees and residual BTC explicit. [Baseline details and source pins](CODEX_BASELINE_AUDIT.md#findings-and-bounded-corrections) |
| CX-06 | **P1 HOLD D2** · R20 basis and realized-loss evidence | Reproduced inclusive BUY stop at $15 for $500 frozen equity and $90 for $3,000 under the present 3% function. The $3,000 research reference does not set the stop. An absolute $15 at $3,000 would be 0.5% and requires a separate choice and candidate. Cash-delta records, delayed fees and resync remain unresolved for later entries. Pin the exact adopted input and verify the derived digest after separately authorized preflight. [R20 calculation](https://github.com/skyhacker156/Sentinel_EAR/blob/9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65/harness/sl_pt_001i/lifecycle.py#L36-L82) · [Runtime gate](https://github.com/skyhacker156/Sentinel_EAR/blob/9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65/harness/sl_pt_001i/lifecycle.py#L454-L459) |
| CX-07 | **P2 OPEN** · mutation classification | N4 reproduces a difference in published `bars_retrieved` from 1 to 2 on invalid data when the descriptive window filter is removed. Both versions return `RETRIEVAL_INVALID`. I disagree with the author's whole-output equivalence classification. Add an invalid-response count assertion if evidentiary completeness is desired. This is not a D13 blocker. [Report construction](https://github.com/skyhacker156/Sentinel_EAR/blob/9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65/harness/sl_pt_001i/preflight.py#L452-L460) |

**F01 disagreement.** A first run has an account-specific preflight, policy,
operator intent and state root before any accepted order exists. GENESIS
therefore cannot establish the required identity. A private HMAC local
binding can preserve public privacy if its key and tags stay outside
exported evidence. Broker request IDs and optional response metadata have
unverified live semantics. Neither author nor offline verifier can confirm
the venue's live privacy and accounting behavior from fixtures.

**F03 source PASS, bounded scope.** The production candidate presents
`SIGNAL: NONE — OPERATIONAL TEST`. The entry and each exit proposal need
separate manual approval, and waiting alone cannot send an exit. The
targeted test passed. This closes the operational-test trigger property
within the reviewed code and fixtures, while CX-01 still blocks D13.
[Terminal marker](https://github.com/skyhacker156/Sentinel_EAR/blob/9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65/harness/sl_pt_001i/terminal.py#L104-L118)
· [Hold and approval loop](https://github.com/skyhacker156/Sentinel_EAR/blob/9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65/harness/sl_pt_001i/operational.py#L38-L77)

**Paper-only and D15 isolation reproduced.** The stock transport rejects
live host and disallowed methods before I/O. The D15 command always declines
the proposal and its adapter rejects non-GET before the read transport.
D15 still writes local journal evidence and requires a same-account setup
and separate authorization. Duplicate or uncertain submit results stay held
under the reviewed handled paths; only positive venue evidence can resolve
an ambiguous intent. A founder disposition on absence alone cannot release
it. The independent fault fixtures do not establish live acceptance, fee
posting, fill matching, or liquidity.

**Next action.** Founder can synchronize and run the offline PowerShell
preflight. Reconcile the P0s and decide the R20 basis. D11, D2, D15 and D13
remain separate gates with no live dispatch from this review.
[Founder commands](CODEX_FOUNDER_COMMANDS.md)
