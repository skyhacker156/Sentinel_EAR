# OFC-170 — FD-C-4/5/6 targeted corrections (Claude; **author results only**)

Activation NONE. No credentials, broker or account queries, orders or releases. Founder PowerShell NONE. These are author tests, not self-acceptance.

## Successor

| | |
| --- | --- |
| Branch | `claude/ofc-164-op` |
| Commit | **`f08bc400a229f3b386060375ccc414a5e97eb853`** |
| Tree | **`0503636059c5917dae1a3a8329a529af0c417b81`** |
| Parent | `e77af5e` (Codex OFC-168 HOLD `8cb18ff`) |

**Delta from `e77af5e`: 2 files, +383 / −122** — `harness/sl_pt_001i/p21_paper.py` and `ofc164/test_p21_paper.py`.

No shared code changed: `operational.py`, lifecycle, transports, A and B code, D2R and the accepted tests are all untouched.

## FD-C-4 — separate deadlines (implemented as adopted)

**The D13 record now must have** `entry_deadline_utc` = `issued_utc` + 300 s, and `exit_deadline_utc` = entry deadline + 1200 s = `expires_utc`. All are absolute UTC, and anything else is refused. Smoke and Step F records are unchanged.

**Enforcement:**
- Each side's deadline is checked when proposing, before intent, after intent and **inside the transport send gate**.
- There is no new entry after the entry deadline, and no EXIT submission after the exit deadline.
- After the exit deadline, the run stops and reports the residual for separate founder disposition. There is no extension.

**Unresolved orders block new proposals.** No BUY or EXIT is proposed while any order of the attempt lacks a terminal, not-sent or rejected record, or is AMBIGUOUS (U4).

**A further exit after a terminal refusal.** The shared Mode A loop (`operational.py`, unchanged) stops after one first-contact exit. A small `manual_exits` step follows it. Each further EXIT is a **new** proposal sized on freshly reconciled venue inventory, with its own typed approval, a new COID, and the existing limit of 10 exit attempts. It never resubmits.

## FD-C-5 — 300 s handoff (implemented as adopted)

- **Admission bound:** `HANDOFF_S = 300`, measured from the renewal's older quote or metadata time.
- **Fresh PRE_START** at D13 start: a sealed metadata GET, a fresh quote, exact `freeze` reproduction of the adopted policy from live cash and equity, and R7/R8/R12. The resume and reconcile also check eligibility, binding, exposure and open orders.
- **Unchanged:** the per-proposal and per-send 15 s checks, and Step F as a separate release.
- **The renewal context is pinned:** commit **and tree**, policy, D11R basis, experiment, stage and side (`expected_context`). The Step F marker carries the tree.

## FD-C-6 — inventory, flat claims and evidence

**Sellable quantity.**
- There is no independent intraday venue source for net BTC holdings. Order `filled_qty` and the FILL activity are gross, and the documented CFEE fee records post at end of day with no fill or order identifier in the documented example.
- The engine therefore sells **only the venue-reported holding**. The venue itself refuses an oversell, which U3 shows.
- A shortfall is never called a fee. It is recorded as `OP_FEE_PENDING`, bounded by `f_res` (0.25 %) of the credited amount, or else UNRESOLVED.

**No false flat (OFC-168 attack U1).** While any BTC shortfall is unattributed, the outcome is **`EXITED_PENDING_ATTRIBUTION`**, with `possible_unseen_residual_btc_max` equal to that shortfall. In U1 the fixture really still holds 0.0000001 BTC, and the closure reports it as possible, never flat. `ROUND_TRIP_COMPLETED_FLAT` now needs zero unattributed shortfall.

**Delayed deduction at the SELL (attack U3).** The first SELL is refused with 403 (terminal). A fresh reconciliation records the new shortfall. A **second, manually approved** SELL for the venue net amount then fills, and the venue ends flat. The outcome is `EXITED_PENDING_ATTRIBUTION`, with no resubmission or top-up.

**Repeated unrelated debits (U2)** are absorbed only up to the bound, then refused. They are never flat and never certified.

**Closure** (the OFC-168 prefix and canary attacks):
- A `P21_ATTEMPT_END` record is appended when the attempt ends; this is the genuine terminal anchor.
- `verify_closure` now **requires the local journal**. It locates the attempt independently, from its marker to its own single END, with no other marker inside. The authentic marker-only prefix is refused ("terminal anchor").
- The export is a **field-level allowlisted projection** only: order fields, approval and proposal subsets, terminals, fills, and events as `{seq, type}`. Raw record bodies and the hash chain stay local. A field canary inside RECONCILE is not exported (C2).
- Every projected field and the outcome re-derive from the local records. Tampering with orders, policy, fills, certification or tree is each refused.

**Fee certification** requires a positive `OP_FEE_EVIDENCE` record for **every** fill, with:
- `amount`;
- denomination matching the credited asset;
- `source == ALPACA_CFEE_GET`;
- an activity digest;
- `mapping == VENUE_LINKED`;
- per-asset totals exactly equal to the unattributed shortfalls.

Fill-id membership alone fails (V1). **No writer exists**, so nothing can be certified in this candidate.

## Author evidence (Linux, CPython 3.12.3, `env -i`, sockets refused; injected transports only)

**C suite: 28/28.** It includes the earlier 22, updated for deadlines and handoff, plus these new tests:

| Test | Result |
| --- | --- |
| U1 | understated positions → EXITED_PENDING_ATTRIBUTION, real residual disclosed |
| U2 | repeated debits bounded, never flat |
| U3 | delayed deduction → refused SELL, then a new approved SELL; flat venue, pending attribution |
| U4 | no proposal while an order is unresolved |
| P1 | tree, experiment and basis pinned |
| V1 | membership-only, wrong source, incomplete or mismatched fee evidence refused |
| R1 (extended) | FD-C-4 deadline schema enforced |
| C2 (extended) | prefix attack and field canary |

**Mutations.** Each was detected, then restored byte-identical:

| Mutation | Detected by |
| --- | --- |
| Ma: flat despite unattributed shortfall | F1, F2, U1, U3 |
| Mb: terminal-anchor check removed | C2 |
| Mc: tree pin removed | P1 |
| Md: manual exit step removed | U3 |
| Me: unresolved-order gate removed | U4 (added after Me first survived) |
| Mf: entry deadline checked against the exit deadline | E1 |
| Mg: deadline schema removed | R1 |
| Mh: membership-only fee evidence | V1 |
| Mi: raw records exported | C2, T1 |

**Final required run.** Run once, from a clean worktree of `f08bc40`; the tree was clean afterwards.

| Stage | Result | Log SHA-256 |
| --- | --- | --- |
| intraday | 415 OK | `b50f97c15c3ed854dbb45cb8fcd91b61c4ee3a9c24a9e6c8875477ba11af23e8` |
| legacy | 214 OK | `69aa2737c68e0c11f33020bec6095beadf413d3d254a6485ed13a81d831bec11` |
| N-1/N-3 | 7 OK | `0203feade1c2afcf81acf17c90a2ac869b0e9dc9c9f81f880ccd3e41f6b32c77` |
| N-2 | 3 OK | `49393bac861a907d7325a0f9fe114401846e0caa7cfaf007eec9b71fb80310db` |
| parity | 16 + 12 OK | `c019128367859ca1e9a1d39d8056dbdf4f164f18aaf75bb6f7abddff62859dc7` |
| G | 6 OK | `db3062ca34333827484952082a5316943cb0df9b36c5baf45abdd7e2a8ace09e` |
| GPT probe | 3 OK | `c70a1db0da573f26c1298994fed47e7953bc2618d198689f0a2d3bb9f93e1e2a` |
| A | 21 OK | `5bf87e18e0ddb5488a64008802d219466dbba2ce45097db64faa42c495952b2d` |
| B | 17 OK | `bd46032a396316ca635cc2dea575d99602e506f32a78ef705a3fdcf4fcfe78d2` |
| **C** | **28 OK** | `c103770b4212e64681ced0004f4f002fdfc8a3d71e051a53aa8afed862a1aac0` |

## Remaining direct blockers

**Entry — one disclosure for founder acknowledgement (no code gap found).**
- Sellable inventory cannot be corroborated from a second intraday source. The design relies on the venue refusing oversells, and reports any unattributed shortfall.
- The expected first-trade outcome, if Alpaca deducts the BTC fee intraday, is therefore **`EXITED_PENDING_ATTRIBUTION`**, not certified flat. The possible unseen residual is ≤ 0.25 % of the BTC bought (about 2.8e-7 BTC at the current size).
- If the venue instead posts the BTC fee only at end of day, after the exit, a later residual could appear that is undetectable intraday. Only the future CFEE read can establish that.
- **X2:** the live balances must still reproduce `700c4ad…`. This is checked at Step F and again at PRE_START.

**Evidence (certification, not entry).** Certification needs a separately released GET-only CFEE read after posting, plus a **venue-supported fill linkage**. The documented CFEE fields (`id`, date, symbol, quantity, price) carry no fill or order id. No `OP_FEE_EVIDENCE` writer exists, so FD-C-3 full certification stays unattainable and is not waived.

## Runbook outline (NOT RELEASED)

1. **D15R** `smoke`: one proposal, declined, no order.
2. **Step F** `stepf`: returns `STEP_F_RENEWAL_EXPORTED` and the renewal SHA.
3. **D13 record**, with `issued_utc` set at the planned launch moment, entry deadline +5 min, and exit deadline +20 min after that.
   - Run `run --renewal <stepf folder>` within 300 s of Step F, and before the entry deadline.
   - Type `APPROVE <id12>` for the BUY and for each EXIT; typing anything else declines.
   - Expect `EXITED_PENDING_ATTRIBUTION` or `ROUND_TRIP_COMPLETED_FLAT` with `certified=no`.
   - Any other classification goes to separate founder disposition.
4. Return the closure folder (projection only). The journal stays local for verification.
5. **Later:** a separate CFEE GET release for certification.

Every step stops on `refused:`. Each release is used once, and nothing is retried automatically.

## Next

Codex reviews only this delta, reruns its OFC-168 attacks against `f08bc40`, and then the mandated final-pin set. D15R, Step F and D13 remain HOLD.
