# EAR-0024 founder decisions

Activation **NONE**. D13 **HOLD**. This record consolidates the decisions for the first Mode A paper round trip. Proposed text requires an explicit founder record before it becomes governing. Conditional decisions depend on the evidence in the last column.

| Decision | Status | Decision and required evidence |
| --- | --- | --- |
| F03, Mode A scope | **ADOPTED** | Option A per the founder decision recorded in EAR-0023. Display `SIGNAL: NONE — OPERATIONAL TEST`, use the smallest exitable size, and wait 120 seconds before offering an exit. The founder separately approves the entry and each exit proposal. |
| R20, with D2 | **PROPOSED** | Select uncapped 3% of verified equity or the proposed cap of min($15, 3% of verified equity). Record the formula before the accepted D11 run. A cap requires a newly pinned implementation and test verification before collecting the adoptable digest. |
| D9, source-access supersession | **PROPOSED** | Record disposition of the filed FD v5 offer before relying on the supersession for the execution-review scope. Preserve each reviewer’s actual exposure. |
| CX-02, privacy and continuity | **CONDITIONAL** | If the corrected candidate persists a private account-binding token, explicitly authorize the narrow exception below. A candidate that proves same-account binding within the existing persistence rule needs no amendment. Equal cash and BTC balance plus separate operator attestations failed to prove continuity in the reviewed pin. |
| D11, paper read-only preflight | **CONDITIONAL / HOLD** | Separately authorize the exact accepted pin and paper account. Require a fresh live read-only PASS and a privately verified original artifact manifest. |
| D16, marketable limits | **PROPOSED** | Accept BUY rounded up from ask and EXIT rounded down from bid to the verified price increment, subject to the governing guardrails. Record with D2. |
| D18 and D8, state and closure | **PROPOSED** | Accept one account-bound journal, positive venue evidence to resolve ambiguous orders, and exact flatness for a further entry. Residual dust remains separately classified. The earlier D17 `release_absent` proposal was superseded in the later author package. |
| D2, operating-policy adoption | **CONDITIONAL / HOLD** | After D11 and the R20 decision, require exact private digest agreement with an independent derivation. Sign the accepted pin, exact private report/digest, applicable D16/D18/D8 decisions and freeze basis. The signed record is separate from typing the digest into a CLI. |
| D15, smoke test | **CONDITIONAL / HOLD** | Separately authorize after independent closure, fresh D11, and D2. Use the same account and paper state root intended for D13. Require deliberate decline, zero new intents and zero order POSTs. |
| D13, attended Mode A | **CONDITIONAL / HOLD** | Separately authorize the accepted execution pin, account, state root, one attended round-trip scope, and incident procedure after D15 review. One approval per proposal. Explicitly cover how to reconcile a lost acknowledgment, unresolved position or partial exit within the approved incident scope. |
| FD-I9, independent L4 reconstruction | **PROPOSED** | Select the reconstructor, permitted private evidence access and exact approved public fields. Complete after the attempt before claiming independent reconciliation. The Stage A exposure question remains separate. |
| Evidence publication | **CONDITIONAL** | Approve the exact whitelist before publishing. The private originals, raw reports, journals and derived identity material stay in private custody. |

Sources at the reviewed pins include the [EAR-0023 decision record](https://github.com/skyhacker156/Sentinel_EAR/blob/5d5bea7099a0a7f3c713b3823011c7d8a896876b/experiments/sl-pt-001/state_collector/EAR-0023/CLAUDE_RETURN.md#6-daily-loss-stop-r20-founder-decision), [D9 source-access proposal](https://github.com/skyhacker156/Sentinel_EAR/blob/9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65/experiments/sl-pt-001/SL-PT-001_FD-v5_Source-Access_Supersession_PROPOSED_2026-11-28.txt), [D18 decision record](https://github.com/skyhacker156/Sentinel_EAR/blob/9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65/experiments/sl-pt-001/SL-PT-001_Strike_I-5_Return_Claude_2026-11-28.md#L173-L182), and [FD-I9](https://github.com/skyhacker156/Sentinel_EAR/blob/9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65/experiments/sl-pt-001/SL-PT-001_Intraday_Supersession_Plan_Claude_2026-11-28.md#L154-L166).

## R20 alternatives

| Verified equity at policy freeze | Uncapped 3% | Capped at min($15, 3%) |
| ---: | ---: | ---: |
| $250 | $7.50 | $7.50 |
| $500 | $15.00 | $15.00 |
| $750 | $22.50 | $15.00 |
| $3,000 | $90.00 | $15.00 |

At the reviewed pin, policy freeze uses the uncapped formula. The separate $15 dataclass default does not govern that freeze path. The examples are exact calculations and use hypothetical equity. D11 provides the verified account equity for the policy basis. The research reference capital is a separate input.

R20 refuses a new BUY when the sum of recorded provisional realized round cash deltas in the rolling 24-hour window reaches or falls below the negative threshold. The ceiling limits this **entry-stop threshold**. Actual loss, open exposure, pending fee settlement, and risk mitigation for an already open position remain separate. The cap gives the same threshold through $500 and an earlier stop above $500. The uncapped formula keeps the threshold proportional to frozen equity. Either selection changes the governing decision record and its verification. Use the accepted code, verified D11 inputs and exact digest for D2. [Policy freeze and R20 entry check](https://github.com/skyhacker156/Sentinel_EAR/blob/5b36b845f95f4130dc9e0bcea7f4fa007982326d/harness/sl_pt_001i/lifecycle.py#L63-L83) · [R20 entry gate](https://github.com/skyhacker156/Sentinel_EAR/blob/5b36b845f95f4130dc9e0bcea7f4fa007982326d/harness/sl_pt_001i/lifecycle.py#L511-L528)

## Conditional minimum privacy amendment

Current review guidance bars persistence of account identifiers and account-derived hashes. The visible implementation compares the operator’s account attestation in memory and persists a root path and attestation status. Its equal-balance counterexample leaves the D11-to-GENESIS binding open. A path registry on its own also failed to enforce one active root when re-registration was requested.

Proposed text if a reviewed correction needs persistence. Permit one versioned, keyed account-binding token in a private local Windows user-protected store, solely to compare the authenticated paper account across D11, GENESIS, each invocation and recovery and to enforce the one-root rule. Keep the key in OS protection separately from the token. Bind the token to the accepted private D11 report and registered paper root through a private receipt. Preserve raw account identifiers only in memory. Limit access to the founder's authorized Windows identity and a specifically approved private review procedure. Refuse authority on missing, unreadable, inconsistent or mismatched binding. A migration or reset requires separate authorization, an exclusive lock, confirmed flatness and no unresolved broker activity, plus an auditable handover. Keep tokens, keys, raw account data and derived identifiers outside reports, journals, console captures and repository exports. Record custody and retirement of the private token when the experiment ends.

This is proposed language. Founder adoption depends on the final correction and independent verification. Any alternative that achieves authenticated continuity within the existing rule avoids this policy decision. [Existing privacy rule](https://github.com/skyhacker156/Sentinel_EAR/blob/9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65/experiments/sl-pt-001/SL-PT-001_EAR-0022_Codex_Review_Package_2026-12-01.md#L24-L32) · [Reviewed startup](https://github.com/skyhacker156/Sentinel_EAR/blob/5b36b845f95f4130dc9e0bcea7f4fa007982326d/harness/sl_pt_001i/mode_a.py#L175-L203)
