# OFC-162 — Offline operational integration: dependency map and **HOLD WITH SPECIFIC DEFICIENCY** (Claude)

Activation NONE. No code was changed and no candidate is published. No broker contact, credentials or tests against any network. Founder PowerShell NONE.

The base was the accepted B pin `4c31ef2` (tree `18736e8b`). The inspection was read-only. OFC-162's instruction is: "If material policy change, migration, new authority or unresolved specification ambiguity is required, STOP and return specific blocker before implementing that part." Three blockers below meet that test, and every execution seam depends on them. I am therefore stopping before implementation, instead of building parts that a decision could invalidate.

## Smallest dependency map (accepted components to reuse; nothing new)

| Need | Existing component (pin `4c31ef2`) | State |
| --- | --- | --- |
| Order-capable paper transport and adapter (GET/POST only, no DELETE, `guard()` paper host only) | `order_transport.paper_broker` → `AlpacaPaperBroker`. It is the only POST-capable construction, enforced by AST. | Reusable as is |
| Governed lifecycle: approval and expiry, pre-send broker reads, fresh quote, R-gates, durable SEND_INTENT, idempotent COID, classification, AMBIGUOUS query, reconciliation, partial fills, fail-closed | `lifecycle.Engine` | Reusable as is |
| P2.1 exact policy, sealed observations, residual/flat states (no flat claim on uncertain state), single round trip | `p21.OfflineEnvelopeEngine` → `f3_fixture.F3FixtureEngine` → `f3_operational.F3OperationalEngine` | Structurally StubBroker-only (B-1) |
| Binding to the registered root/account, authority lock, state lock, resume | `f3_operational.f3_invocation` (reuses the `mode_a.build_engine` order) | StubBroker-only (B-1) |
| Sealed F-3 asset GET per observation | `f3_transport.alpaca_asset_get`, reached by B's `d11r_f3` directly. The engine adapter `SealedAssetAdapter` is loopback-only: "Lifting this boundary is an Authority B decision". | B-1 |
| Execution-stage metadata authorization | `F3FixtureEngine._read_asset` requires `execution_fixture and renewed`. `renewed` is set only by `renew()`. | B-2 |
| Round-trip evidence and closure | `p21_closure.write_fixture_bundle` / `verify_fixture_bundle` refuse anything but a synthetic engine (`P21_SYNTHETIC_CLOSURE_V1`) | B-3 |
| CLI route | `mode_a run --p21` refuses ("FD-F3-2 offline-only"). The legacy `run` needs `--paper-orders-authorized` (D13). | Gate form open (B-1) |

**Structural StubBroker locks that integration must change:**
- `p21.py:104`: the constructor type check.
- `p21.py:278` `_p21_offline()`.
- `lifecycle.py:737`: the send refuses P2.1 unless `_p21_offline()`.
- `f3_operational.py:91`.
- `p21_closure.py:22`.
- Accepted A test A12: the importer allowlist and "no real client importable".

There is **no** state migration: the operational state directory `paper` is separate from `offline`, and the journal format is unchanged.

## Blockers (each needs a decision before I implement that part)

**B-1: new authority over the FD-A-1 / B structural invariant.**
- Integration necessarily makes `AlpacaPaperBroker` constructible inside the P2.1 F-3 engine, and lifts the engine's sealed-adapter loopback boundary, even with default refusal and no release.
- The standing OFC-137/138 instruction says: "Do not loosen the StubBroker guard in the execution engine or make a real client reachable through an execution-enabled path."
- OFC-160 and OFC-161 restate "Execution remains StubBroker-only".
- OFC-162 authorizes offline integration but does not say it supersedes that instruction.

*Smallest option:* the founder confirms that OFC-162 permits:
- one new module, `p21_paper.py`, that admits exactly `AlpacaPaperBroker` plus a non-loopback sealed adapter;
- the existing StubBroker classes, A12 and the `f3_operational` boundary kept **byte-unchanged**;
- a new module-scoped check in place of the hard type checks;
- construction refused unless a future separate D13-class release record (FD-B-2 pattern: typed SHA-256, exact clean commit, one use, consumed before credentials) is supplied.

No release would be embedded in the code.

**B-2: execution authorization depends on renewal through the synthetic Tier 2 export (unresolved mandatory export prerequisite).**
- The engine authorizes execution-stage reads only after `renew()`. That method runs D11R feasibility inside the engine, exports with `p21_stage_d.export_stage_d` (kind `P21_D11_TIER2_F3_FIXTURE_V1`) and records a D11 receipt.
- OFC-160 says verbatim that the "synthetic Tier 2 export/reader [is] not claimed PASS for operational data, no general replacement or silent waiver of mandatory operational export prerequisites".
- The D2R decision also requires "fresh conditions".
- Using the synthetic exporter on real data would silently waive the prerequisite. Using the accepted D11R report (`988d235f`) as the only basis would drop the fresh renewal.

*Decision needed — which of these is the operational renewal basis:*
- **(a)** A new, separately reviewable operational Tier 2 export kind, `P21_D11_TIER2_F3_OPERATIONAL_V1`. It would have the same fields as the synthetic kind plus the real S-11 public projection, and would be exported from the real journal with no fabricated records. GPT/Codex specify the mandatory fields. This is my recommendation.
- **(b)** A fresh released `d11r_f3` run, immediately before START, that serves as the renewal.
- **(c)** Another basis the founder specifies.

Note that renewal at START is in effect a Step F / pre-START feasibility (`check_feasibility` supports `STEP_F`/`PRE_START`). OFC-162 says Step F remains separately gated and is not invoked, so the integration cannot reach send without crossing that gate.

**B-3: the operational round-trip evidence export is unspecified.**
- Closure evidence exists only for synthetic engines.
- The mission requires "sealed evidence" and "reconciled exposure".
- No operational closure export (kind, required fields, fee evidence from real fills, residual derivation, manifest) has been specified or accepted.

*Decision needed:* adopt a smallest operational closure kind, `P21_F3_OPERATIONAL_CLOSURE_V1`. It would reuse `verify_fixture_bundle`'s independent residual derivation unchanged, take its inputs from the real journal and the private provenance, and treat the real fill fee fields as required evidence. GPT/Codex would name the mandatory fields.

**Not blocked, but to be fixed in the specification of the decision:**
- **D15R non-submitting route.** It can be made structurally non-submitting by constructing the engine with the GET-only `mode_a.readonly_broker`, which has no POST object, through the same P2.1 path, and declining every proposal. This depends only on B-1 (real reads in the engine).

## What I will implement once B-1 to B-3 are decided (estimate, not a commitment)

**About 250 to 400 lines in one new module, plus focused tests:**
- the admission of `AlpacaPaperBroker` behind the default-refusing release check;
- the non-loopback sealed adapter, reusing `f3_transport` byte-unchanged;
- composition through `f3_invocation`'s order;
- the renewal basis chosen under B-2;
- the operational closure export chosen under B-3;
- the gated `mode_a run --p21` dispatch;
- the D15R non-submitting route.

**Tests:** injected deterministic transports only, no keys, network guard on. The invariant-to-test map covers:
- refusal without a release;
- one use of each release;
- paper host and BTC/USD only;
- no shorting or leverage;
- one entry, with a second entry refused;
- per-proposal approval and expiry;
- binding re-checked before every observation and send;
- SEND_INTENT durable before submit;
- an AMBIGUOUS order is queried and never retried automatically;
- partial fills, a residual is never called flat, and an uncertain state is UNRESOLVED;
- D15R has no POST object;
- recovery still refused.

**Regression afterwards:** the mandated final-pin suite (intraday, legacy, N-1/N-3, N-2, parity, G, GPT probe, A, B).

## Concise runbook outline (for after acceptance; NOT RELEASED)

1. Separate release for D15R smoke (non-submitting).
2. Step F / pre-START renewal under the B-2 basis.
3. Separate D13 release for exactly one entry plus exit, with every proposal typed-approved within 90 s.
4. Reconcile, then run the operational closure export (B-3).
5. Independent verification and founder acceptance.

Step F, D13 and D15R remain distinct gates. No automatic transition.

## Return

**HOLD WITH SPECIFIC DEFICIENCY:** decisions B-1 (new authority over the StubBroker invariant), B-2 (operational renewal and Tier 2 export basis) and B-3 (operational closure export specification).

Codex stays in reserve: there is no candidate to verify. Next: GPT presents B-1 to B-3 to the founder, and I implement in one bounded cycle after the decisions.
