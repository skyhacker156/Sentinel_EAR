# MARKET-002-B — Prospective shadow-decision ledger specification (Claude)

Sentinel Labs / Subutai / MARKET-002-B · 17 December 2026 · Specification only. Base: `claude/market-002-a` at d62f9c4. Conventions from MARKET-001-D-C1 (8c9f9db); MARKET-001-D-C2 is unresolved and its own comparisons are untouched. No implementation, simulation, acquisition, credentials, broker access or orders. No profitability assumption and no parameter optimization. MINI closed. HFX-001 STOP. Activation NONE.

## 1. Reconciling 241 with the six-alert budget

MARKET-002-A's figure of about 241 per session counted **all eligible opportunities**: 30 symbols × 78 non-overlapping 5-minute windows ÷ a design effect of 9.7. MARKET-001's observers *select* at most 6 alerts per clock hour. These are different estimands:

| # | Count | Definition | Per observer per session |
|---|---|---|---|
| 1 | Eligible opportunities | Eligible symbol-publications under C1/C2 rules | Thousands of symbol-seconds. Not samples. |
| 2 | Selected decisions | Alerts issued under budget K = 6 per clock hour | **At most 42**: 7 hour-blocks, 09:30–16:00, with the first block eligible from 10:05 |
| 3 | Resolved outcomes | Selected decisions with valid entry and exit outcomes | Planning assumption: about 85% of 42 ≈ **36** |
| 4 | Effective sample | Resolved outcomes after temporal, cross-sectional and session dependence | §6; well below 36 |

The 241 figure applies only to an *opportunity-level* diagnostic, which is unselected (§5). **Decision-level evidence, which is what the observers are judged on, is bounded by the budget.** MARKET-002-A §3 overstated the evidence available for selected decisions; this specification supersedes it on that point.

## 2. Observers

These are three independent instances on one receipt-clock stream. They are separate from MARKET-001's own A and B instances and from its comparisons. Each has its own budget, open-alert cap, cooldown and ledger stream.

| Arm | Score |
|---|---|
| REMOVE | S_A |
| RETAIN | S_A + Δρ |
| REVERSE | S_A − Δρ |

S_A, Δρ, eligibility, qualification (15 consecutive one-second samples), the top-5 rule, K = 6, the 5-slot cap and the 300-second cooldown are inherited unchanged from C1/C2.

**No direction.** The screen is unsigned (§3, CIA-001-A). A "decision" means *flag for manual inspection*. It is not a buy signal.

## 3. Outcome tiers (never merged)

Declared constants:

- horizon h = 300 s;
- primary manual latency ℓ = 30 s, with a sensitivity case ℓ_max = 60 s;
- last allowed decision: p ≤ 15:54:00.

Entry time is t₁ = p + ℓ. Exit time is t₂ = p + ℓ + h.

**O1 — observable midpoint (primary).** Requires fresh, valid quotes (2-second rule) at t₁ and t₂.

- Unsigned movement: |r| = |10000·(m(t₂)/m(t₁) − 1)| bp.
- Signed long-only movement, r, recorded as a **diagnostic only.**

**O2 — hypothetical cost-adjusted scenario. These are not executable bounds.**

| Scenario | Long-only return |
|---|---|
| Midpoint | r − f |
| IEX touch | 10000·(bid(t₂)/ask(t₁) − 1) − f |

- f = documented regulatory fees, applied as $0.01 per side on $15, about 13.3 bp per round trip, conservatively.
- These are *scenarios* referenced to IEX quotes. They are not NBBO and not guaranteed fills, and no claim is made that real fills fall between them.
- The unsigned movement-versus-cost check, |r| − (spread at t₁ + f), is also recorded.

**O3 — actual financial outcome.** Not produced. Every report must carry "O3: none".

## 4. Append-only ledger

One JSON object per line, ASCII only. Each line carries `seq`, `prev_hash` and `hash = sha256(prev_hash ‖ canonical body)`.

**Header.** Spec hash, rule-version hash, declared constants, symbol list, and the RNG seed for the control (§5).

**ALERT.**

- p, arm, symbol, rank;
- S_A, Δρ, |m5|, spread, n5, Bn;
- quote bid, ask and receipt time;
- budget remaining, open count.

Every input is as received at or before p.

**CLOSE / CENSOR.** References the alert seq, with a cause: halt, gap, reconnect, close, stale quote, or unknown-id correction.

**OUTCOME.** Appended at t₂ + the correction cutoff. It records:

- quotes and their ages at t₁ and t₂;
- the O1 and O2 values;
- the as-of time for corrections;
- a status: RESOLVED, MISSING_ENTRY, MISSING_EXIT, HALT, GAP, CLOSE or CORRECTION_UNRESOLVED.

**Rules.**

- Published lines are never altered. A correction received after the cutoff is logged as a note line and has no effect.
- A decision's outcome is never computed from data received after t₂ plus the cutoff.

## 5. Selection-bias control (diagnostic)

At each ALERT, the ledger also records one **placebo symbol**, drawn uniformly from the symbols eligible at p. The seed is sha256(session date ‖ header seed), declared in advance. The placebo gets the same O1 and O2 treatment.

This separates "the observer picks movers" from "any eligible symbol at that time moves". The opportunity-level diagnostic (count 1) is reported separately and is labelled unselected.

## 6. Effective sample size and dependence

| Dependence | How it is handled |
|---|---|
| Temporal | A 300-second cooldown with h = 300 s prevents same-arm overlap on one symbol. Overlap across symbols is clustered: decisions whose (t₁, t₂] windows overlap form a time cluster. |
| Cross-sectional | Design effect DE = 1 + (m̄ − 1)ρ̂, where m̄ is the mean cluster size and ρ̂ is estimated from evaluation data. **Planning assumption only:** ρ = 0.3. |
| Session / regime | **Primary inference clusters by session.** Report per-session arm differences and how consistent their sign is. |
| Arm comparisons | Only **discordant** decisions — one arm flags a symbol the other does not — inform RETAIN−REMOVE and REVERSE−REMOVE. Report n_disc for each pair. |

**Planning arithmetic (assumptions).**

- About 36 resolved per arm per session.
- About 30% discordant gives about 11 per pair per session.
- Over 20 sessions, n_disc ≈ 220. With per-decision noise σ, the paired standard error is about σ·√(2/220) ≈ 0.095σ, so the 95% half-width is about 0.19σ.

**What can credibly be shown:** that effects larger than about 0.2σ per decision can be ruled out or detected. Small effects cannot be detected at this scale. That is stated in advance, not discovered.

## 7. Smallest credible evidence requirement

All three are required before any arm comparison is reported:

- at least **20 sessions**, because cluster-robust inference with fewer clusters is unreliable;
- at least **200 resolved discordant decisions** per compared pair;
- a missing-outcome rate below **20%** per arm.

Below these, report "insufficient", with counts only.

## 8. STOP conditions

- Any O1 or O2 result presented as a financial outcome, or as an executable bound.
- Any rule, constant, horizon, latency or fee changed after outcomes are seen; any parameter search.
- Any change to MARKET-001 comparisons, or arms sharing budget or state.
- Arm missing-outcome rates differing by more than 5 percentage points, unless explained by a logged cause.
- Placebo-adjusted results inconsistent in sign across a majority of sessions, while a pooled effect is claimed.
- Any directional (buy/sell) interpretation of an unsigned arm.
- Acquisition beginning without separate authorization.

## 9. Dependency on MARKET-001-D-C2

Two unresolved C2 items are needed by this ledger:

- **C2 item 2:** the freshness rule for the p and p − 300 midpoints across arms; the middle-edge rule that disables only Δρ; and deterministic invalidation and recovery for unknown-id corrections, including pending outcomes. The REVERSE and RETAIN scores, and the CORRECTION_UNRESOLVED status, depend on these.
- **C2 item 1**, the timing used by the earliest-eligibility worked example. It is inherited.

Items 3 and 4 (episode credit and the E1/E2 inference) are not used here.

## Verdict

**HOLD** for synthetic implementation review, **pending MARKET-001-D-C2.**

Everything else is specified. Once C2 resolves item 2, this specification can move to ADMIT without further design.
