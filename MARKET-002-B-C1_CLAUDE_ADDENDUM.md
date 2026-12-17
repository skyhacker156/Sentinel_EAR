# MARKET-002-B-C1 — Targeted addendum (Claude)

Sentinel Labs / Subutai / MARKET-002-B-C1 · 17 December 2026 · Addendum to `MARKET-002-B_CLAUDE_SPEC.md` (d13b57a). The REMOVE, RETAIN and REVERSE formulas, budgets, caps, cooldowns and the frozen MARKET-001 comparisons are unchanged. Sections not named here stand as written. No implementation, simulation, acquisition, credentials, broker access or trading. MINI closed. HFX-001 STOP. Activation NONE.

## 1. Binding

This specification is bound to:

- **MARKET-001-D-C1** at 8c9f9db96b93e0f69638124e55f29fc23a8fe4b7;
- **MARKET-001-D-C2** at 2482b8e0aea5dfa9f8acebc42a733b24aae4b363 (`MARKET-001-D-C2_CLAUDE_ADDENDUM.md`, SHA-256 `dc03f0de…f6ab`).

The following C2 rules apply to all three arms:

- qualification by 15 consecutive one-second samples;
- fresh midpoints at p and p − 300 as an eligibility condition;
- a missing middle edge disables only Δρ;
- local 2100-second invalidation and recovery after an unknown-id correction;
- the uniform correction cutoff κ = 60 s;
- the censoring and empty-set rules.

MARKET-002-B §9's dependency is resolved.

## 2. Observer disagreement and matching (deterministic)

**Decisions.** A decision is a tuple (arm, p, symbol). The arm order is REMOVE < RETAIN < REVERSE.

**Pairwise matching** for arm pairs (X, Y) in {(RETAIN, REMOVE), (REVERSE, REMOVE), (RETAIN, REVERSE)}:

1. Candidate pairs have the same symbol and |p_X − p_Y| ≤ 15 s.
2. Sort the candidates by:
   1. |p_X − p_Y|, ascending;
   2. min(p_X, p_Y), ascending;
   3. symbol, ascending;
   4. p_X, ascending.
3. Accept each candidate pair in order if neither decision is already matched *for this arm pair*.

**Classes.**

- **Concordant pairs:** the matched pairs. Each records the timing difference Δp = p_X − p_Y.
- **Discordant (arm-exclusive) decisions:** the unmatched decisions.

**Decomposition.** For arm pair (X, Y), let T_X be the session total of an outcome over X's decisions.

T_X − T_Y = (Σ X-exclusive − Σ Y-exclusive) + Σ_concordant (o_X − o_Y)

- The first term is the **selection effect.**
- The second is the **timing effect**, non-zero only when Δp ≠ 0 (C2.4).

Both are reported separately, and their sum is the primary paired difference. Each decision's outcome uses its own p, so concordant pairs are never collapsed into one decision.

## 3. Detectability, corrected for clustering

MARKET-002-B §6 gave a half-width of about 0.19σ. That treated the 220 discordant decisions as independent. **The figure is withdrawn.**

Inference clusters by session (S sessions, about m discordant decisions per session per pair). With an intra-session correlation ρ_s, the design effect is DE = 1 + (m − 1)ρ_s, and the critical value comes from t with S − 1 degrees of freedom.

**Planning values:** S = 20, m = 11, unconditional SE ≈ σ·√(2/220) = 0.095σ, t₁₉ = 2.093.

| ρ_s | DE | SE | 95% half-width |
|---|---|---|---|
| 0.1 | 2.0 | 0.135σ | **0.28σ** |
| 0.3 | 4.0 | 0.191σ | **0.40σ** |

Cross-sectional time clusters within a session (concurrent decisions sharing the market move) increase DE further. Twenty clusters also make the cluster-robust SE itself imprecise.

So the design can at best detect or exclude effects of roughly **0.3–0.4σ or more** per decision. Smaller effects are out of reach.

## 4. Planning estimates versus established evidence capacity

**Planning estimates** — for example, 42 selected decisions, 85% resolved, 30% discordant, ρ = 0.3, ρ_s, σ, and the table in §3 — are **assumptions.** They are used only to set the minimum requirements in MARKET-002-B §7. They are never reported as capacity.

**Established capacity** is reported only *after* an authorized evaluation, from realized values:

- the realized resolved and discordant counts per session;
- the estimated within-session and within-time-cluster correlations;
- the realized cluster-robust half-width.

A result is credible only if its realized half-width is reported alongside it. The §7 count thresholds (at least 20 sessions, at least 200 discordant decisions per pair, missing outcomes below 20%) are necessary, not sufficient.

## 5. Outcome tiers, restated

| Role | Outcome | Notes |
|---|---|---|
| **Primary — attention outcome** | Unsigned movement \|r\| on (t₁, t₂], plus the C2 useful@h activity criterion measured at t₁ = p + ℓ | Unsigned, consistent with the unsigned screen |
| Diagnostic only | Signed long-only displacement r | Never used to rank arms or claim direction |
| Diagnostic only | O2 hypothetical cost-adjusted scenarios: midpoint and IEX-touch, net of assumed fees | Reported in a separate table, never combined with O1. Not executable bounds; no fill claim. |
| — | O3 actual financial outcomes | None |

## 6. Fees are assumptions

The regulatory fee granularity and rate are **unverified** (MARKET-001-A). O2 is reported under three **declared** fee assumptions per side on $15: **$0.00, $0.01 and $0.02.** This is a sensitivity display, not a choice, and no assumption is selected after outcomes are seen. No fee-dependent claim is made.

## 7. Cutoffs, serialization, placebo

**Correction cutoff.** κ = 60 s, as in C2.3. An interval ending at b uses corrections received by b + 60 s. The OUTCOME line is written at t₂ + 60 s. Later corrections become NOTE lines with no effect. An unknown-id correction on the symbol with r ≤ t₂ + 60 s sets the status CORRECTION_UNRESOLVED (C2.2).

**Ledger serialization.**

- Each line is a JSON object encoded in ASCII. Non-ASCII is escaped as \uXXXX.
- Keys are sorted. Separators are `,` and `:`, with no whitespace. Lines end with LF.
- **Integers:** sequence numbers, counts and times. Time is integer microseconds since the Unix epoch, UTC, plus an `et_date` string `YYYY-MM-DD`.
- **Decimals are strings** with fixed places: prices 4 dp, bp 4 dp, scores 6 dp, shares as integers. No floats.
- `hash = sha256_hex(prev_hash + "\n" + body)`, where `body` is the canonical object without the `hash` field. The genesis `prev_hash` is 64 zeros. Hex is lowercase.
- The header is line 0. It records the spec commit, the C1 and C2 commits, the declared constants (h, ℓ, ℓ_max, κ, fee set), the symbol list and `header_seed` (64 hex characters, written before the session opens).

**Placebo selection** at an ALERT with ledger sequence number s:

1. **Eligible set:** symbols eligible at p under C2, excluding every symbol alerted by any arm at p. Sort them by symbol ascending to get a list L of length n.
2. **Digest:** d = sha256(et_date + "|" + header_seed + "|" + decimal(s)), with UTF-8 bytes joined by "|".
3. **Index:** i = (first 8 bytes of d, big-endian unsigned) mod n. The placebo is L[i].
4. If n = 0, the placebo is NONE.

The placebo receives the same outcome treatment as the alert and is logged in the same ALERT line.

## Verdict

**ADMIT** for synthetic implementation review.

All dependencies are resolved by C2 at 2482b8e. Open items affect live use only: IEX Basic message coverage, the symbol limit, fee verification, and acquisition authorization.
