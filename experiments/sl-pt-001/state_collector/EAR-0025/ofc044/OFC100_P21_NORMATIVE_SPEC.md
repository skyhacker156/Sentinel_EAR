# OFC-100 — Consolidated P2.1 specification and acceptance matrix

**Proposed specification only. Activation NONE. Track A HOLD.**

This supersedes the FD-098 draft and OFC-099 reconciliation where they differ.
Baseline `ac66815bfd0bbabfdb71e8e62ded82db88502a6d`, tree
`20a9b4007b95ec85dda1612abcf844608ffa4aa8`. Inputs inspected by Codex:
GPT OFC-100, the prior Codex specification, Gemini's founder-relayed OFC-099
review, Claude's C1–C9 challenge, and local pinned P2 lifecycle, ledger and
runner source. Codex computed illustrative sizing locally. No candidate or
runtime tests were run; no private source reports or broker APIs accessed.

## 1. Schema and founder decisions (C1, C6, C7, C9)

Proposed choices, each pending founder approval: a positive-only lower
predicate, upper entry envelope Q_hi, a metadata age cap T_meta, the one-grid
strict modeled EXIT margin, and separate eligibility for a single manually
approved inventory-reducing EXIT above the entry envelope. Illustrations
only: Q_hi = 0.00005 BTC, T_meta <= 15 s. Neither value is a default or
adopted. The upper value is about 2.20 times the reported 0.000022737 BTC
maximum in the limited sample. No venue formula or cadence is assumed.

Use a new versioned canonical policy payload. Replace only the raw frozen
minimum with the exact entry bound and explicit EXIT envelope behavior;
add the independently enforced metadata-age parameter and specify the
strict-grid sizing rule in this version. Preserve all other exact policy
fields and per-proposal human approval. At D11R, Step F and pre-START,
reconstruct all unchanged fields, including equity-derived fields and both
increments, and compare exactly. Any change requires full Stage D and
readoption. During the run use the existing frozen thresholds and live
cash, exposure and equity checks; never re-freeze equity after a fill.

For BUY, require valid attributable metadata and `0 < m <= Q_hi` at
proposal and pre-send, plus exact asset identity, eligibility, increments
and account binding. A smaller positive valid minimum cannot lower the
planned BUY size because sizing uses Q_hi. A lower anomaly rail could
refuse otherwise valid observations, but it does not add sizing protection
under this rule; adding it would require explicit adoption. Malformed,
nonpositive, unsupported, stale or untrusted observations stop regardless.

For EXIT, the proposed exception applies only if explicitly adopted:
valid positive fresh m, exact unchanged metadata and account fields,
reconciled available BTC, q >= m, positive exact-grid terms, the EXIT
notional floor and every existing safeguard. An EXIT above Q_hi must be
marked as an entry-envelope excursion in proposal and send evidence.
Q_hi applies to the observed minimum, not the order quantity. The
exception grants neither BUY nor a second EXIT, recovery or new exposure.
Without explicit adoption, m > Q_hi yields an incident and zero POST.

## 2. Arithmetic and sensitivity (C2, C6)

Use exact rational arithmetic and existing zero-origin grids. Let dq/dp
be the exact BTC/price increments, h = 20 bp, s = 1%, f = 0.25%, and use
the unchanged BUY and EXIT floors (each USD 10.03). At proposal, for
bid b and ask a:

    L_buy = ceil_grid(a, dp)
    L_stress = floor_grid(b*(1-h)*(1-s), dp)
    Q_strict = floor_grid(Q_hi, dq) + dq
    Q_exit = max(Q_strict, ceil_grid(F_exit/L_stress, dq))
    Q_buy = ceil_grid(max(Q_hi, F_buy/L_buy, Q_exit/(1-f)), dq)
    Q_net = floor_grid(Q_buy*(1-f), dq)
    Reservation = ceil_cent(Q_buy*L_buy*(1+f))

Refuse invalid inputs or L_stress <= 0. Check Q_net >= Q_exit and
Q_net*L_stress >= F_exit. Apply unchanged cash/R7/R8/R12/R20 and other
checks. At BUY send use the fresh bid for the 1% stress and check it
against the immutable proposal's 20 bp minimum send bid. Do not apply
the proposal headroom factor a second time to the fresh bid. Recompute
prospective EXIT feasibility from the immutable approved BUY quantity.
An eligible full fill is a model, never a guarantee of sellability or fill.

For actual EXIT use settled available inventory net of applied fees and
reservations, floored to dq. Do not debit the modeled fee again. Use the
existing bid rounded down to dp and satisfy actual quantity and notional
floors. Never increase or change approved quantity or price at send.

Illustrative only, ask A, bid A-1 USD and dq=dp=0.000000001. At the proposed
Q_hi, Q_strict is 0.000050001 BTC. Code-free sensitivity using exact grid
arithmetic:

| Ask USD | Stressed limit USD | BUY BTC | BUY notional USD | Reservation USD |
| --- | --- | --- | --- | --- |
| 30000 | 29639.61198 | 0.000339248 | 10.17744 | 10.21 |
| 44093 | 43563.77784 | 0.000230816 | 10.177369888 | 10.21 |
| 100000 | 98801.01198 | 0.000101773 | 10.1773 | 10.21 |

The notional branch dominates Q_strict in these scenarios and throughout
the assumed range since the highest stressed limit times Q_strict is below
USD 10.03. These stakes fit the previous fixture R7/R8 of USD 150/300.
Cash, current account state and remaining runtime checks are independent.
The range is a sensitivity assumption, with no operating authority; USD
10.21 remains a modeled outcome and is not an adopted ceiling.

## 3. Metadata and send ordering (C4a–d)

At D11R, Step F, pre-START and each proposal, require a validated new
authenticated asset observation during that stage. At proposal and send
obtain metadata first, then a fresh quote, then the existing latest
completed-bar check, so the extra metadata GET does not unnecessarily age
the quote and R21 stays as late as the pinned flow permits. None of these
reads is atomic. After approval, preserve the existing prechecks and
broker-state check. After them, before the metadata request, derive:

    remaining_auth = existing_approval_deadline_utc - utc_now
    request_stop_mono = mono_now + remaining_auth
    effective_timeout = min(remaining_auth, configured_read_timeout)

Require positive remaining budget. Enforce a total request deadline (connect,
headers and body together), not an independent timeout for each read.
Use this deadline and the original UTC deadline simultaneously; discard
any response at or after the effective monotonic request deadline or past
the original UTC approval deadline. A backward clock or unavailable
budget evidence fails closed. Metadata age starts only at complete valid
receipt: `0 <= send_mono - metadata_received_mono <= T_meta`.
The request's duration consumes the original approval budget regardless.
The P2 intent-to-wire window starts at the durable SEND_INTENT timestamp,
as before. The metadata GET occurs before intent creation and does not
restart or lengthen either existing authorization deadline. Existing
quote freshness uses R4, decision-bar identity uses R21, and headroom is
a price predicate. No changed clocks or restarts inherit freshness.

Run the combined metadata, approval, quote, bar and exact-order checks
before reserving and recording SEND_INTENT. An invalid or late result
before intent kills that authorization with evidence and zero POST.
After durable intent, check the unchanged approval deadline, metadata age,
quote age, intent-to-wire delta and existing transport safeguards again
after connection and before any request byte. An expired or invalid
post-intent gate yields NOT_SENT, preserves the consumed authorization
record and permits no resend. Record precise cause and timestamps.
An uncertain result after possible transmission uses existing ambiguous
submission reconciliation, without retry or duplicate order. A rejection
or partial fill still uses existing outcome handling. A fresh pre-send
observation cannot establish what the venue will observe later.

## 4. C3 call-site mapping (P2 line references)

| P2 origin | P2.1 behavior |
| --- | --- |
| lifecycle policy and freeze at 53/99/104; mode_a policy loading; preflight report | Use the new schema for P2.1 only. Validate m and bind its observation; do not freeze m. Preserve legacy P2 policy bytes. |
| lifecycle smallest_exitable_q 177 | Keep legacy route and fields. P2.1 first-contact uses the explicitly bounded formula. |
| lifecycle modeled_exit_minimum 188 and first_contact_quantity 194, propose_entry; preflight feasibility | Q_hi and Q_strict for prospective sizing and pre-send full-fill feasibility. No live m-driven BUY resize. |
| lifecycle resume and resync 549/564; settle 913 | Never use Q_hi to identify sellability, end a round or record P&L. Classify with attributable current EXIT metadata and quote, or record unresolved feasibility with the exact inventory. An unresolved nonzero residual cannot produce exact-flat closure; do not realize a closed round based on missing evidence. |
| lifecycle exposure_state 573–576, ledger position_state/sellable_qty; terminal 84 | Zero reconciled inventory can be flat. For nonzero exposure, separate currently eligible, below quantity, below notional, and unresolved input states. Fresh m and actual available quantity govern eligibility. Render the evidence state, with no inferred zero when data is missing. |
| lifecycle kill at 618/631 | Bind policy, proposal observation, available send observation, quote/times and refused predicate. BUY modeled-exit threshold evidence uses Q_strict with the notional floor. If net cannot clear Q_strict, report quantity infeasibility rather than a misleading implied price threshold. |
| lifecycle R10 at 654, BUY at 674/675, EXIT R9/R15 at 690/691 | R10 uses actual current m plus side-specific envelope rule; retain fixed grid. BUY flat check uses exact zero unresolved-free inventory regardless of m. EXIT uses available inventory, actual m and exact notional, never Q_hi as an actual sellability floor. |
| lifecycle closure 983–1000; reconcile and terminal render | Preserve authoritative balances and all existing reconciliation checks. No missing/stale metadata is treated as dust, flat or zero sellable quantity; represent unknown explicitly. Reports must name a current attributable observation when asserting eligibility. Preserve open inventory when missing or unsellable. |
| operational 31/79/90/94/112 and milestone classification | Startup/entry require reconciled flat. Unambiguous positive settled inventory can reach the aligned EXIT observation path without a stale dust label short-circuiting it. After hold/retry acquire fresh inputs, then decide whether to offer the sole EXIT. Failure leaves incident; no second EXIT, BUY or recovery. Non-P2.1 paths retain their behavior. |

## 5. Hashes and C8 verification migration

H_policy is SHA-256 of versioned canonical UTF-8 policy fields. H_obs is
SHA-256 of the versioned canonical observation envelope with source,
instrument, exact sanitized fields, receipt UTC and original response
SHA-256. Keep raw bytes and provenance private. Bind proposal H_obs and
H_policy to the exact request terms approved by the founder, then retain
both proposal and send H_obs, quote/bar and time evidence in send intent
and refusal records. For missing observations, preserve explicit absence
and the failed stage. A digest alone does not authenticate venue behavior.

- **ofc018_run03_evidence.py:** add explicit P2.1 schema dispatch, policy and
  observation digest verification, exact frozen fields, side rules and
  bounded quote-dependent feasible sizing. Keep legacy inputs and output
  format readable through their existing schema.
- **reconstruct_run06_stage_d.py:** add an explicit P2.1 arithmetic route
  without engine imports. Rebuild both hashes, verify published manifest
  and old/new distinction, reconstruct Q_strict, both floors, reservation
  and prior-tick boundary from authorized inputs.
- **Claude's engine-route Stage D tool:** replace raw min equality only for
  P2.1; feed approved envelope and separate actual observation to the
  engine path. Verify it independently of the standalone arithmetic route.
- **ofc041_run06_closure_verifier.py and companion self-test:** version the
  evidence reader to replay policy/observation binding, case ordering,
  approval immutability, precise zero-POST/refusal/NOT_SENT distinctions,
  and residual/unknown feasibility. Retain prior historical inputs and
  original verifier result provenance. Test new and legacy fixtures and
  independently execute the pinned companion. Do not infer standalone
  execution from agreement or from other regression suites.

## 6. Acceptance matrix

| Fixture | Required result |
| --- | --- |
| Two different in-envelope observations; same quote | H_policy identical, H_obs distinct, same BUY terms. Change any other exact field and STOP. |
| Positive tiny valid m, zero, negative, malformed, m=Q_hi, m>Q_hi | Positive-only anomaly predicate and inclusive upper edge; failures zero POST. |
| BUY q=0.000230, fresh m=0.000060, illustrative Q_hi=0.000050, fixture venue would accept | Founder entry rule refuses before intent, zero POST. |
| EXIT m>Q_hi, q>=m and legal notional | Separate approved exception OFF gives incident; ON and manually approved passes checks once with excursion evidence. Missing approval, stale input or any failed guard gives zero POST. |
| Off-grid touch, both sides of Q_strict, fee and cent boundaries | Exact arithmetic, no binary float or auto scale. One-grid-lower fails where boundary binds. Existing caps and headroom stay binding. |
| Slow/failed GET, late response or malformed asset before intent | Revoked proposal authorization, no SEND_INTENT, zero POST. Receipt age and request duration verified independently. |
| Fresh quote with stale metadata, fresh metadata with stale quote, superseded bar | Each fails under its own predicate. No deadline extension or substitute data. |
| Connect delay ages metadata or quote after intent, or crosses intent-to-wire delta | NOT_SENT, spent authorization and zero POST. No second attempt. |
| Partial BUY or EXIT, subminimum, below-notional, unknown metadata, nonzero residual below Q_hi but above current m | Preserve exact inventory and correct eligibility evidence. No new BUY or false flatness. Actual fee is not applied twice. |
| Tampered or absent hashes, replay, venue rejection and ambiguous send | Independent verifier distinguishes refusal, NOT_SENT and uncertainty; no fabricated success, retry or duplicate. |
| Existing P2 and changed P2.1 pin | Separate schema and standalone fixture runs; legacy source/evidence unchanged. Full Stage D and fresh operational renewal after independent verification and separate releases. |

## Disposition

Ready for Claude's C1–C9 review and GPT reconciliation. Founder still has
to select the positive-only predicate, numerical Q_hi and T_meta, strict
margin, exact EXIT excursion rule and implementation authorization.
No code, broker access, automatic execution, recovery, adoption or release.
Track B remains independent and has no new assignment under OFC-100.
