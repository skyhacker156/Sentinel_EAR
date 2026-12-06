# OFC-238 — Claude return: RT04 targeted verification (author re-check, **not independent**) and ordering finding

Activation NONE. No implementation, session opening, credentials, broker I/O or orders.

**Scope and role.** OFC-238 assigns independent verification to Codex; Claude is in reserve. The founder relayed an
instruction to verify. Everything below is an **author** re-check of my own candidate, offline. It does not constitute
acceptance.

**Pins.** Candidate `2e4bfd1a41127ac01036950f62f0df0e8ad00d67`; tree `d84bee967a7f45fcd3dcedddffbb538b34e7f507`
(re-derived). Package `866c26e`.

## 1. Readiness versus release consumption — **GPT's finding confirmed; the OFC-237 requirement is not met as written**

**Source order** (`p21_paper.main` → `execute("start")`):
1. `check_release` (admission, exact keys).
2. `adopted_policy`.
3. **`consume_release`**: the one-use marker is created before credentials.
4. Credentials, then `paper_invocation`: read-only broker GETs (account, binding, venue order history), journal
   resume, then ENGINE_START, CONTINUITY and P21_BASELINE records.
5. `accept_renewal`, then `verify_predecessor`.
6. **Readiness.**
7. The FD-SESSION-1 `SESSION_OPEN`, then the START marker, then `P21_START_AUTHORITY`.

So the readiness runs before any *START* record, but **after the release is consumed**. The checker's `pre`/`admit` is
an external, operator-run advisory, not a runtime guarantee.

**Test gap.** The test start helpers (`ofc199`/`ofc218`/`ofc237`) call `PP.execute` directly and **never call
`consume_release`**. Consumption was never modelled. My OFC-237 evidence did not cover this ordering, and the OFC-237
return overstated it as "before START consumption".

**Reproduced with a `main`-equivalent sequence** (a real `check_release` on a written record file, then
`consume_release`, then `execute`), on the real-shape history:

| Case | Where refused | Release marker consumed | Session / START / intent / POST |
|---|---|---|---|
| N1 transition fields missing | admission | **no** | none |
| N5a entry deadline already passed | admission (FD-C-4) | **no** | none |
| N2 FD-SESSION-1 already used | runtime readiness | **yes** | none (P21_START_READINESS_REFUSED written) |
| N3 rolling 24 h 6/6 | runtime readiness | **yes** | none (same) |
| N4 R20 loss stop | runtime readiness | **yes** | none (same) |
| N5b 301 s between admission and readiness | `accept_renewal`: "Step F renewal is stale" | **yes** | none |
| P valid | — | yes | one SESSION_OPEN, marker, authority, BUY then SELL (2 POSTs) |
| R2 the same release again | `consume_release`: "already used" | — | none |
| R3 a **new** release (different digest), the same Step F renewal and RT04 identity, after an N4 refusal | runtime readiness again | **yes (second release spent)** | none |

**Conclusions:**
- **Safety holds.** No unauthorized session, START, intent or POST occurs in any negative case. R17/R19/R20 and the
  one-use transition hold, and a spent release is never reusable.
- **Ordering defect.** Every readiness refusal spends a founder release. Readiness also needs credentials and
  read-only broker I/O, although capacity is computable from the local journal alone.
- **Partial reusability.** After a readiness refusal, the RT04 identity is unmarked and the Step F renewal is unused,
  so further RT04 releases can be issued against them (R3). Each one is a new founder act and is fully re-checked. This
  is not a reusable *release*, but the founder should decide whether it is acceptable.
- **R17 shadowed.** The R17 readiness check is effectively unreachable after admission: the 300 s handoff expires
  first (N5b). R17 remains enforced at send (S2).

## 2. Minimal correction (proposal only; not implemented)

**C1. Pre-consumption readiness in `main`.** This is about 30 lines in `p21_paper.py`.
- **Where:** after `check_release` and `adopted_policy`, and **before `consume_release`**.
- **What:** for `start` only, read the registered journal read-only, verify the hash chain, and evaluate one shared
  pure function, `readiness_failures(records, policy, rec, now)`, which uses the engine's own restore rules:
  - BUY intents not closed `NOT_SENT` count, canceled ZERO IOCs included;
  - the session count runs after the latest SESSION_OPEN, or is 0 under a released FD-SESSION-1;
  - the rolling 24 h entry count;
  - the 24 h realized R20 loss;
  - any prior transition;
  - R17 against the released session end;
  - exact session-end equality.
- **On refusal:** print and exit non-zero. **Nothing is consumed, nothing is written, there is no credential prompt and
  no broker I/O.**
- **Engine-side check:** keep the existing readiness as defence in depth, calling the same function. Between the two
  checks the journal has no other writer. Time only shrinks the 24 h windows, and the handoff and FD-C-4 bound the rest.
- **Tests to add:**
  - a `main`-level test that does consume (N2/N3/N4): the marker is absent, the journal is byte-identical, and no
    prompt appears;
  - an equivalence test showing the pure function equals the engine's restored state on the real-shape fixture;
  - the positive path, unchanged.
- **Unchanged:** policy, limits, the transition, binding and the package logic. The checker's `admit` stays as an early
  advisory.

**C2. Runbook errata.** The OFC-237 runbook example says "at RT03 quotes L would be 43737.02 on a cent grid". That is
wrong in two ways:
- 43737.02 is the **RT02 fixture** value;
- the actual RT03 widened limit was **44314.794324**, which shows the adopted price grid is ≤ 1e-6, not cents.

The corrected text: L ≈ ask × 1.0005 on the adopted grid, e.g. 44314.794324 at RT03.

## 3. Other targeted items (author re-check, all at `2e4bfd1`)

| Item | Result |
|---|---|
| Real-shape three-intent exhaustion | Reproduced. History: SESSION_OPEN without end; a legacy BUY sent and canceled (also in venue history); RT01 sent and canceled; RT02 sent and canceled. RT03 (no readiness) ends AUTHORIZATION_KILLED `session entry cap (R19)` with nothing sent; NO_ENTRY. |
| Bounded one-use transition | One SESSION_OPEN, immediately before the marker. Its end equals the released `session_end_utc` (entry deadline + 1800 s). It is bound to the release, RT04 and RT03. A second transition is refused. |
| R17 / R19 / R20 unchanged | Policy is 3/session, 6 per rolling 24 h, cutoff 1800 s, D2R `700c4ad4…`. Readiness refuses at 6/6 and at the loss stop. R17 fires at send under the new session (S2). |
| Exact RT03 continuity | The constants are `82c23a83…` / `3e583c71…` / D13S. Exactly two prior STARTs are allowed, RT03 last. RT02 as predecessor and RT05 after RT04 are both refused. |
| Identity / cap / headroom | Admission requires exactly RT04, cap ≤ 15.00, headroom `"5"`, and the FD-SESSION-1 fields; anything else is refused. |
| Synthetic BUY/EXIT | BUY at ceil(43715.16 × 1.0005) against send ask 43717.82, then EXIT at floor(bid) 43706.7. `ROUND_TRIP_COMPLETED_FLAT`, `certified=no`. |
| OFC-237 suite at the candidate | 11/11 |
| Package | The checker at `866c26e` hashes to `353943f7…`. Its pins equal the candidate, tree, policy, D11R, RT04 and RT03. The OFC-237 rehearsal results stand (pre 24, stepf-post 27, admit 27, post 32; the daily-cap negative FAILs before any START release). |

## 4. Founder decisions

1. **Adopt C1** (pre-consumption readiness), or accept post-consumption refusal as is. If C1 is adopted, the result is a
   new candidate and a re-pinned package, and Codex re-verifies the delta.
2. **What a pre-consumption refusal leaves behind.**
   - Recommended: the release stays **unconsumed**. It is bounded by its own `expires_utc` (issued + 1500 s), and every
     check re-runs.
   - Alternative: burn it on refusal.
3. **RT04 re-issue.** Is RT04 re-issue after a refusal acceptable, with each attempt requiring a new release? Or should
   RT04 identity be retired after any refused attempt?
4. **Session end timing.** Entry deadline + 1800 s, still unconfirmed.
5. P-A renewal, independent acceptance and separate releases. All remain outstanding.

## 5. Limits

The `main`-equivalent sequence replaces only credential entry and broker construction with fixtures. Native Windows,
the private journal and the real venue were not exercised. `ofc132` was not run. This is an author re-check, not
independent verification.
