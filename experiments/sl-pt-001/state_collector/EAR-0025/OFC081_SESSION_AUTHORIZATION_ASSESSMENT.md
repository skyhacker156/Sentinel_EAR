# OFC-081 — Operational architecture: individual approval versus founder-authorized session (Claude)

**ARCHITECTURAL OPTIONS ASSESSED — READY FOR FOUNDER DECISION** (Claude's operational part; Codex's A/B/C engineering comparison, Gemini's challenge and GPT's reconciliation are separate). Strategic assessment only: no implementation, connectivity or release. P2 evidence and implementation are preserved.

## 0. State carried in (verified from the repository, 2026-12-05T02:20Z)

- **The OFC-077 latency probe** (founder run; Codex reconciliation `1f01aab`) found the expected bar on the **first +3 s GET at 8 of 8 observed boundaries**: median 3.12 s, maximum 5.10 s, 7 of 8 before +5 s. 4 boundaries were unobserved, with no target-missing response. Codex and GPT retain the :05 EXIT alignment **provisionally** for the bounded experiment.
- **Open GPT and Codex acceptance item:** P2 caps *requested* sleep below 990 s but has **no monotonic elapsed-time ceiling**.
- **Pathway A expired** at 23:00 UTC on 2026-12-04. D11R `8824b5cb…`, R-2 and R-3 are historical. Any P2 run needs a fresh D11R (Pathway B).

## 1. Where the human actually sits (pinned P2 source)

| Touchpoint | Mechanism | Time-sensitive? |
| --- | --- | --- |
| Per-attempt written releases | D11R, Stage D disclosure, D2R, D15R, Step F, D13, pre-START. **About 7–9 founder records per attempt**; Run 06 and Run 07 took roughly 4 hours of serial A-Team turnarounds | No, but they dominate total founder time |
| Typed confirmations + START | `RUN0x RELEASED`, `PRE-START RELEASED`; `START` within **15 s** of pre-START observation | Yes (15 s) |
| BUY approval | `approve(p)` callback → typed token; must finish **in-minute** (R21) | **Yes**: the Run 04 and Run 06 failures |
| EXIT approval | Same callback; R21 in-minute; one attempt in first-contact mode; a decline is an incident | **Yes**: the OFC-063 coupling; P2 aligns it |

**Key code fact:** approval is an **injected callable**, `run_mode_a(engine, market, approve, …)`. `Engine.approve(p, typed, approver="founder")` already records an **approver identity** in each `Authorization` (it enters `auth_id` and the journal body). Every gate (proposal recorded this invocation, decline-terminal, digest match, token match, 90 s deadline, single authorization, then `execute` with R21, R4, headroom, the cost floors, freshness, reservation, single use, reconciliation) sits **inside the engine, downstream of the callback**.

## 2. Minimum change: a session approver, not a new engine

**Design:** the founder signs one **session authorization** artifact. A small `SessionApprover` replaces the interactive callback. For each proposal it either returns `p.approval_token` (approve) or `""` (decline). It approves only if **every** session constraint holds; otherwise it declines. The engine then applies all existing gates exactly as today.

The session authorization is an immutable JSON file. Its SHA-256 is journaled at start (`SESSION_AUTHORIZED`) and used as the approver identity `session:<sha256>`. It contains:
- pin, tree, adopted digest, D11R report SHA-256, instrument BTC/USD, mode first-contact;
- `max_buy = 1`, `max_exit = 1`, `max_reservation_usd` (≤ R7; for example $11), `max_q_btc`;
- `not_before` / `not_after` (UTC, for example a 30-minute window);
- `exit_policy = "approve-if-gates-pass"`, since the EXIT reduces exposure.

| Component | Change | Scope |
| --- | --- | --- |
| `operational.py` | Pass an `approver` identity through to `engine.approve(…, approver=…)`; check the session deadline before each proposal | A few lines |
| New `session_authority.py` | Load, verify and hash the artifact; constraint checks; decision record (`SESSION_DECISION`, with the reason for every auto-decline) | Small module + tests |
| `mode_a.py` | `run --session-authorization <file>`, mutually exclusive with interactive approval; journal `SESSION_AUTHORIZED` | CLI + record |
| `terminal.py` | Render-only (the attended observer view; no input) | Small |
| `lifecycle.py` (Policy, sizing, `approve`, `execute`, `_rule_failures`) | **Unchanged** | The digest stays `6e7a6204…` (it is Policy-only) |
| Closure verifier | Add checks: every `AUTHORIZATION.approver == "session:<sha>"`; artifact hash equals the journaled hash; counts and caps honoured; all within `not_after`. **Claude can extend its own verifier**; the existing checks are unchanged | Small |

**Authority is not given up.** The founder still decides the scope, window, pin, digest and caps, and still types `START`. The attended run can be ended at any time; the existing interrupt and AMBIGUOUS handling covers that. What is removed is the **founder's participation in each order**, not the founder's authority.

## 3. Controls made redundant, and controls that become more important

**Redundant under session approval (they can stay; most are harmless):**
- the BUY minute-alignment launch and guard (OFC-058): approval latency drops from 14–51 s to milliseconds, so the R21 risk from approval timing essentially disappears;
- the P2 EXIT :05 alignment *for inspection purposes* (it stays harmless; keeping P2 avoids a revert cycle);
- token copy and paste, the "decline if under 20 s to the boundary" rule, and the operator choreography;
- the D-1 headroom line as a *decision* aid (it stays as evidence).

**Unchanged and still essential:** R21, R4, the 20 bp headroom (still covers proposal-to-send movement, now near zero), the cost floors, R7, R8, R12, R20, single-use authorizations, reconciliation, the journal chain, incident classification, and no recovery without a release.

**More important, or new:**
1. **The artifact's integrity and scope.** It is immutable, hash-bound and journaled; the engine has no path to create or modify it. This is the "no self-modification" constraint.
2. **Auto-EXIT semantics.** The EXIT is approved whenever the gates pass. That removes the OFC-063 incident path where a human declines the EXIT. A gate refusal is still an incident, unchanged.
3. **Elapsed-time ceiling.** `not_after` gives a monotonic deadline for *proposals*. Unresolved exposure after a refusal still persists, because there is no auto-recovery by constraint. This **partly closes** the open GPT and Codex item, not fully.
4. **Attendance.** "No unrestricted autonomous execution" holds: one session, bounded counts and caps, a short window, founder present, START typed.

## 4. The larger bottleneck is the release chain, not the click

Session approval fixes the *time-sensitive* failure mode (R21 from approval latency). It does **not** reduce the 7–9 written records per attempt, which consumed most of the founder's time over two nights. A defensible consolidation that loses no evidence:
- **Daily policy gates, once per UTC day:** D11R → Stage D-lite (with independent sizing verification) → D2R, scoped to the **day**, not to a run.
- **Session gates, per session:** one founder **session authorization**, which combines D13, pre-START and the scope. The pre-START feasibility check *is* the fresh check, and it can absorb Step F, with one fresh preflight at START instead of two. The D15R smoke becomes a session dry-run, needed only after a pin change; it remains the verifier prefix.

The result is about **3 daily records plus 1 session record**, against 7–9 per attempt today. It needs no new trust assumption, only fewer, broader signatures. Whether Step F may merge into pre-START is a founder and GPT decision. It is the one consolidation that removes a separate observation.

## 5. Shortest defensible pathway to one governed paper round trip

| Path | Engineering | Gates to first round trip | Assessment |
| --- | --- | --- | --- |
| **A: P2 as-is** | None | Fresh D11R → Stage D-lite + sizing → D2R → D15R → Step F → D13 + pre-START → run | **Shortest to the first round trip.** P2 is verified by Codex, Claude, GPT and the founder on Windows. :05 is supported by the probe. Inspection windows are about 40 s (BUY) and about 50 s (EXIT). Residual risk: human approval within the minute |
| **B: native session (§2)** | One small pin P3 (no Policy or lifecycle change) | Verification cycle (Codex, Claude, GPT, founder Windows), then the A chain with the session authorization in place of D13 | About one extra engineering and verification cycle (roughly 1–2 hours on recent evidence). **Best for repeatable research** |
| C: LEAN + Alpaca | Large | New stack: journal, gates and evidence reproduced or bridged | Not on the shortest path; Codex assesses |

**Recommendation (parallel, per the Subutai directive):**
1. Complete the **first governed round trip on P2 (path A)** at the next practical UTC day. It is the shortest, and it gives the **individual-authorization baseline** that Gemini's comparison needs (human time, approval latency, authorization failures).
2. In parallel, Codex specifies and builds **B as P3**. The approval callback, the approver identity and the CLI are the whole change, and the engine core is untouched, so the verification scope is small and the digest carries forward.
3. Run the **second round trip under B** on the same daily policy gates where eligible. That gives a like-for-like comparison of A and B on the same pin family, digest and instrument.

Claude does **not** recommend skipping A to wait for B. A needs no engineering, and its main failure mode (approval timing) has now been measured and mitigated, which makes the comparison with B meaningful.
