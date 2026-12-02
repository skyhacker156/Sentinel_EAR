# EAR-0024 · Claude Return: Bounded Execution-Critical Closure

**Participant:** Claude, Implementation Lead and author of the corrections. **This is not independent verification;** Codex's closure return is the independent step.
**Timestamp:** 2026-12-02T02:27Z  **Activation: NONE.** No credentials, broker connection, adoption or orders.
**Machine-readable record:** `CLAUDE_STATE.json` (same folder).

## 1. Pins

| | Commit | Tree |
|---|---|---|
| Original (Codex-reviewed) implementation | `9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65` (EAR-0022) | `63931f95…` |
| **Corrected implementation (EAR-0024)** | **`5b36b845f95f4130dc9e0bcea7f4fa007982326d`** | **`adaf53992bbe8339be6e1b3056a007c983f3bd59`** |
| Parent chain | `5b36b84` ← `5d5bea7` (EAR-0023 record, docs only) ← `8b737dc` (docs only) ← `9b2b5a4` | |
| Codex evidence read | `8fad951904959d7458b53e9de8e7109d6c54f4bb` (`codex/ear-0023-independent-verification`) | |

`git diff 9b2b5a4 5b36b84 -- harness` is the whole code change: 12 files, +664/−49.

## 2. Closure claims (author), counterexample by counterexample

**Method.** Codex's own runners were applied to both pins:
- the V1–V8 blocks of `codex_reproduce_baseline.py`, each block run separately;
- `codex_reproduce_ear0022.py`, with N3 isolated.

The labels below are **OBSERVED** in author runs.

| ID | At `9b2b5a4` | At `5b36b84` | Correction | Falsifiers (`harness/tests_i/test_ear0024_closure.py`) |
|---|---|---|---|---|
| **CX-01** (V1) | HOLDS | **ELIMINATED**: no POST | A one-shot send gate runs inside the order transport, after connect and before any request byte. It checks expiry, quote age, the 10 s send budget and clock regression. A refusal gives `NOT_SENT`, `SEND_GATE_REFUSED` is journaled, the reservation is released and the entry is not counted. The authorization stays **CONSUMED**, so a fresh proposal and approval are required. | `CX01_SendGate` ×4, including the exact order `SEND_INTENT → connect → POST` |
| **CX-02** (V2, N2, N3) | HOLDS ×3 | **ELIMINATED** ×3 | See §3 | `CX02_AccountContinuity` ×7 |
| **CX-03** (V3) | HOLDS | **ELIMINATED** | Non-list or invalid history fails L-3. The milestone becomes `ROUND_TRIP_EXECUTED_UNRECONCILED`, never `COMPLETED`. `operationally_closed` and `entries_permitted` are `no`. A BUY after a failed reconciliation is refused. | `CX03_Reconciliation` ×2 |
| **CX-04** (V8) | HOLDS | **ELIMINATED** | A decline is terminal. Unused authorizations are KILLED and journaled when the next invocation starts. Only proposals recorded in the current invocation are approvable. A prior durable intent is resolved by COID query and **never resubmitted**. | `CX04_Approval` ×3 |
| **CX-05** (V4) | HOLDS | **ELIMINATED** | Failed fill reads never release: the outcome is `FILLS_UNVERIFIED`, the reservation is held and exposure is UNRESOLVED. Recovery applies the same rule: the venue's filled quantity must equal the read fills, otherwise `RECOVERY_FILLS_UNVERIFIED` and authority is refused. | `CX05_*` ×2 |
| **CX-05** (V5) | HOLDS | **ELIMINATED** | Size against the smallest **on-grid sellable** quantity, then step up until `floor(q·(1−f)) ≥ min`, with a minimality check | `test_smallest_exitable_on_grid` (6 metadata cases, incl. V5) |
| CX-06 (V6) | reproduces | reproduces (unchanged by design) | **Founder decision** (§5) | — |
| V7 (D15 isolation) | holds | **still holds** (property preserved) | — | existing smoke tests |
| CX-07 (N4) | mutant missed | **mutant now detected** | I withdraw my "equivalent" classification. Codex is right: `bars_retrieved` changes from 1 to 2 on invalid data. A falsifier pins the evidence count. No production change. | `CX07_DescriptiveEvidence` |

**Mutation campaign (OBSERVED, author):** 150/151 detected on Python 3.12.3 and 3.13.18, against a clean control of 328 tests. The 151 mutants are 126 earlier ones (2 re-targeted) plus 25 new EAR-0024 guards. The former I-9 survivor is now detected.

**The single miss is "CX-05 off-grid minimum not sized" (removing the step-up loop). I classify it as equivalent, with proof:**
- q = ceil_to(base/keep, inc), where base = ceil_to(min, inc).
- So q·keep ≥ base.
- base lies on the grid, so floor_to(q·keep, inc) ≥ base ≥ min, in exact Fraction arithmetic.
- The loop condition can therefore never hold; the loop is dead code.

Removing it is a P2 cleanup. It is deferred so that the pin under Codex review does not move. Given CX-07, I invite Codex to refute this.

**Behavioural changes beyond the counterexamples, stated so they can be challenged:**
- Recovery after an ambiguous send now **waits for visible fills**. A lagging fill feed refuses authority until the fills appear. Two earlier tests were rewritten to assert this.
- Every `submit_order` implementation now accepts `send_gate`.

## 3. CX-02: mechanism and the founder-policy question

**Implemented. No account-derived value is persisted.**

1. **Operator attestation.**
   - Before any state is selected, the operator types the paper account number at every `smoke` and `run`, and at the live `preflight check`.
   - It is compared **in memory** with the broker's `account_number`. It is never journaled, hashed or written. Missing identity or a mismatch is refused.
   - It is checked again **before any recovery query** and **at every pre-send**.
2. **One registered paper state root.**
   - The registry is a path-only file: `~/.sl_pt_001i_state_registry.json`, overridable with `SL_PT_001I_STATE_REGISTRY`.
   - A second root is refused. Changing roots requires `--register-state-root`, which is journaled.
3. **Pre-flight binding.**
   - `mode_a` accepts a live report only if it carries `operator_account_attested: true` and is less than 24 h old (this also closes F06).
   - At GENESIS, the broker's cash and BTC must equal the report's.
4. **Anchors on every positive path.** Same-invocation `FOUND` and recovery now produce anchors, with venue ids.

**Policy reconciliation.**
- This mechanism complies with the standing rule as written. **No founder policy amendment is required for it.**
- **Disclosed residual (INFERRED):** at GENESIS, identity rests on the operator naming the account at each step, plus balance equality. Suppose two accounts had identical balances and the operator typed different numbers at pre-flight and at run. That would pass.
- Codex's alternative closes this residual: a private local **keyed HMAC binding** that is never exported. It **would require** this amendment, which is offered for decision and not adopted:

> **Optional Amendment A (Founder decision):** "The prohibition on persistent account-derived identifiers is amended for one purpose only: a keyed commitment (HMAC-SHA-256 under a random key held in an OS-protected local file outside the repository) over the paper account id may be stored in the local Sentinel state registry, to bind pre-flight, smoke and execution to one account. The key, the commitment and the registry are never committed, exported, logged or transmitted; exported evidence carries only pass/fail."

**My recommendation:** proceed without Amendment A for the first round trip. The residual requires an operator error on two typed values plus identical balances, and nothing account-derived is stored.

## 4. Negative-control evidence (deterministic refusal)

`NegativeControlMatrix.test_matrix` runs on the fake Alpaca **HTTP** venue. It triggers eight governance refusals, and each must leave **zero order requests at the venue** plus a journal record:
- wrong token;
- late approval;
- declined proposal;
- authorization moved to a changed proposal;
- stale quote at pre-send;
- account changed at pre-send;
- open order at the venue;
- a failed last reconciliation.

Adjacent offline falsifiers cover further refusals: expiry at send, quote staleness at send, send budget and clock regression (CX-01); identity before recovery (CX-02); restored-approval reuse (CX-04).

D15 is the live negative control: one real-data proposal, **declined whatever is typed**, and zero sends by construction.

**On Gemini F-04.** The EAR-0023-G text has **not been supplied to Claude**, so it is not preserved here and not reconstructed. This mapping uses the EAR-0024 §IV wording: "deterministic refusal evidence". Whether it satisfies F-04 as Gemini wrote it is for the Founder or Codex to confirm against the actual text.

## 5. R20 decision (CX-06): presented for adoption, not adopted

| Option | Rule | At $3,000 | Change |
|---|---|---|---|
| (a) | 3% of verified equity (current code) | $90 | none |
| **(b), GPT proposal** | **min($15, 3% of equity)** | **$15** | `R20_OPTION_B_min15.patch` (this folder): one line plus a test; 329 tests pass with it applied (OBSERVED) |

**Neither is selected.** The digest D11 proposes embeds R20, so choose before D11. Under (b), apply the patch with `git am` or `git apply`, re-run stage B, then run D11.

**Effect on the first round trip:** none. The notional is about $18.

**Open for later entries (P1, from Codex):** realised loss is booked as a cash delta, and delayed fee posting or drift can misstate it. It does not bind the first round trip. It stays open before any second entry.

## 6. Evidence-export reconciliation (dispatch §VI)

| | Claude (EAR-0023) | Codex (EAR-0023) | **Resolved procedure (FOUNDER_COMMANDS.md stage D)** |
|---|---|---|---|
| Raw report, journals | private | private | **private** |
| Checks (names, results), verdict, source, pins | published | published | **Tier 1, published by default** |
| Cash, equity, positions, readiness flags | published | excluded | **excluded** |
| Report SHA-256 | published | kept local | **kept local** |
| Policy digest + policy fields + asset metadata | published | private channel | **Tier 2: only with an explicit typed Founder approval at export time.** The fields are needed for Codex's independent digest recompute, and they reveal simulated paper equity (via R7, R8, R12, R20 and `frozen_from`). |

**Both procedures:** a whitelist built field by field, an identifier self-check against the typed account number before any commit, and never a credential.

## 7. Remaining (author's view)

**Open or partial:**

| Item | Class | Status |
|---|---|---|
| Codex closure review of `5b36b84` | gate | **pending** |
| Gemini EAR-0023-G text | provenance | not supplied; not preserved |
| R20 | Founder decision | open |
| D11, D2, D15, D13 | gates | HOLD |
| Realised-loss/fee evidence for later entries | P1 | open; not binding on the first round trip |

**Backlog (P2):**
- D15 report scoping;
- R17 has no session end;
- transport path-prefix tightening;
- I9-G06/G07, F09.

**Superseded:** the historical I-4 runbook's `release_absent` is superseded. The current procedure (stage G) uses only the code's `record_incident_disposition`, which keeps reservations held.
