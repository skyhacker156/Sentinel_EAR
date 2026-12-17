# MARKET-002-B-C2 — Normative closure addendum (Claude)

Sentinel Labs / Subutai / MARKET-002-B-C2 · 17 December 2026 · Targeted documentary closure.

Bases:

- MARKET-001-D-C2: 2482b8e0aea5dfa9f8acebc42a733b24aae4b363
- MARKET-002-B-C1: a4313398609b26d9c92aacf699ac0b5a6c2af894

The observer formulas, budgets, comparison arms and every empirical restriction are unchanged. Where this addendum conflicts with those bases, this addendum governs. No implementation, simulation, acquisition, credentials, broker access or execution. Activation NONE.

## 1. MARKET-001-D-C2 Example 2 — corrected Y history

**Two defects in C2.**

- At 10:05:00, Y had only 2 trades in (10:00:00, 10:05:00]. It needs at least 3 to be eligible for the 15 samples 10:05:00–10:05:14.
- Y's onset at 10:04:00 used Q60(10:04), whose window (09:29, 09:59] begins before the session opens, so the history is incomplete.

**New rule (applies to all fixtures and to live use).** A bucket (a, a + 60] may count toward onset or end only if Q60(a) has complete history (a ≥ R + 2100 s). So the earliest onset is 10:05:00.

**Corrected Y** (price $10, Q60 = 100 shares after the floor, so 3·Q60 = 300 and 1.5·Q60 = 150; fresh quote every second):

| Trade receipt | Shares | Window | Bucket |
|---|---|---|---|
| 10:01:30 | 2,000 | W1 ($20k) | (10:01, 10:02] |
| 10:03:30 | 150 | W2 | (10:03, 10:04] |
| 10:04:30 | 150 | W2 | (10:04, 10:05] |
| 10:05:05 | 300 | W2 | (10:05, 10:06] |
| 10:06:30 | 300 | post-alert | (10:06, 10:07] |
| 10:07:30 | 100 | post-alert | (10:07, 10:08] |

**Checks at p = 10:05:14.**

- **Eligibility for every sample** u in [10:05:00, 10:05:14]: the window (u − 300, u] contains 10:01:30, 10:03:30 and 10:04:30 (plus 10:05:05 from u ≥ 10:05:05). That is at least 3 trades. ✓
- **n5 = 4.**
- **V2** = (150 + 150 + 300) × $10 = **$6k**, which is at least the floor max(5, 5.5). V1 = $20k.
- **Δρ unchanged:** the raw value is ln((20/6 + 0.001)/0.101) = 3.4969, clipped to 3. S_A = 12.4095 and S_B = 15.4095, as in C1 and C2.
- **Episode:**
  - Buckets (10:05, 10:06] = 300 and (10:06, 10:07] = 300, both at least 300, so **onset is 10:05:00**, confirmed at 10:07:00.
  - (10:07, 10:08] = 100 < 150, so the **end is 10:07:00.**
  - The alert at 10:05:14 lies in [10:04:00, 10:07:00), so it is **matched and credited.**
- **Useful@30:** (10:05:14, 10:05:44] has 0 shares, so it is **not useful.**

Y remains the matched-but-not-useful case.

**Fixture scoring interval.** In every C2 fixture the interval is **[10:05:00, 10:05:15)**. Follow-up runs to 10:09:15. That covers onset confirmation at 10:07:00 + κ for every symbol. Any later alert, for example one caused by a slot freeing up, lies outside the scoring interval by construction.

**Results unchanged:** Example 1 gives U_A = 4 and U_B = 5. Example 2 gives U_A = 5 and U_B = 4. The other C2 fixtures (U, W, Z, X, H1–H4) already have onsets at 10:05:00 or later, or none, and are unchanged.

## 2. Exact recovery endpoint after an unknown-id correction

Time is on the receipt clock, in integer microseconds. Let r be the receipt time of the unknown-id correction or cancel for symbol X. The unknown trade's receipt τ satisfies τ ≤ r.

**Invalid** on the half-open interval **[r, r + 2100 s).** At every t in it, X is ineligible, and its windowed statistics are void.

**Recovered at t = r + 2100 s exactly.** Every window (t − 2100, t] = (r, r + 2100] excludes every receipt at or before r. History is complete from post-r data, provided no other reset intervened. The usual rules still apply: 15 consecutive eligible samples are needed before any alert.

**Pending intervals.** An interval (a, b] with cutoff b + 60 s is censored as CORRECTION_UNRESOLVED **iff a < r ≤ b + 60 s.**

- If a ≥ r, the unknown trade cannot lie in the interval.
- If r > b + 60 s, the correction arrives after the cutoff and is logged as a NOTE.

**Worked example.** r = 10:20:00.000000.

- X is ineligible from 10:20:00.000000 through 10:54:59.999999.
- At 10:55:00.000000 the window (10:20:00.000000, 10:55:00] is clean, so this is the first eligible sample.
- The earliest alert is **10:55:14.**

For a pending interval:

- (10:18:44, 10:19:14] with cutoff 10:20:14 ≥ r is **censored.**
- (10:20:00, 10:20:30] has a = r, which is not less than r, so it is **not censored.**
- (10:17:00, 10:18:00] with cutoff 10:19:00 < r is **unaffected.** The correction is logged as a NOTE.

## 3. Primary MARKET-002 outcome (exact)

**Constants.** ℓ = 30 s (sensitivity 60 s); h = 300 s; t₁ = p + ℓ; t₂ = t₁ + h. A decision is admissible only if t₂ ≤ 16:00:00, so the last p is 15:54:30 (15:54:00 at ℓ = 60). Outcome cutoff: t₂ + 60 s.

**PRIMARY — unsigned movement M** (attention outcome):

M = |10000 · (m(t₂)/m(t₁) − 1)| bp

using fresh, valid as-of midpoints at t₁ and t₂ (2-second rule).

**SECONDARY — sustained activity SA**, binary, reported separately and **never combined with M.** SA = 1 iff all of the following hold, with Q60 taken at p:

- (a) IEX share volume in (t₁, t₂] is at least 3·Q60·h/60 = 15·Q60;
- (b) (t₂ − 60, t₂] has at least 1 trade and volume at least 3·Q60;
- (c) a fresh, valid quote exists at t₂;
- (d) there is no halt, gap or reconnect in (t₁, t₂].

**Missing outcomes.** M is missing if a midpoint is stale or invalid at t₁ or t₂, or if a halt, gap, reconnect or CORRECTION_UNRESOLVED occurs on (t₁, t₂]. SA is missing under (d) or CORRECTION_UNRESOLVED. Missing outcomes are never imputed.

**Matching.** The MARKET-002-B-C1 §2 deterministic pairwise matching applies (same symbol, |Δp| ≤ 15 s, fixed tie order).

- **Concordant pair:** if either member's outcome is missing, the **whole pair is excluded** from that outcome's statistic (paired exclusion), and counted as missing-paired.
- **Exclusive decision:** if missing, it is excluded and counted.

**Aggregation.** For arm pair (X, Y) and session s:

D_s = mean of M over X's included decisions − mean of M over Y's included decisions

"Included" means concordant pairs that survived paired exclusion, plus non-missing exclusive decisions.

- A session where either arm has no included decision is excluded for that pair, and counted.
- **Primary estimate:** D = (1/S′) Σ D_s over the S′ included sessions, with a t interval on S′ − 1 degrees of freedom.
- The MARKET-002-B-C1 selection/timing decomposition is reported on totals as a **diagnostic.**
- The same aggregation, applied to SA, gives the secondary outcome.

**Credit.** MARKET-002 uses **no episode credit**; MARKET-001's one-to-one rules do not apply. Each resolved decision contributes once. The 300-second cooldown, which equals h, prevents an arm's windows on the same symbol from overlapping.

**Directional and O2 diagnostics** (signed long-only displacement; O2 fee scenarios) are unchanged in MARKET-002-B-C1 §§5–6.

**Boundary example.** For p = 15:54:30: t₁ = 15:55:00 and t₂ = 16:00:00, so the decision is admissible. For p = 15:54:31, t₂ = 16:00:01, so it is not admissible and no decision is recorded.

## 4. Confidence half-width is not detection power

MARKET-002-B-C1 §3's half-widths (0.28σ and 0.40σ) are planning **interval precision.** They are not guaranteed detection.

- If the true effect equals the half-width, a two-sided test at 5% detects it only about **50%** of the time.
- For about 80% power at t₁₉, the effect must be about (2.093 + 0.861)·SE:
  - **about 0.40σ** at SE = 0.135σ;
  - **about 0.56σ** at SE = 0.191σ.

Both are planning values under the assumed DE. They are not established power. Realized power is not claimed; only the realized interval is reported.

## 5. Deterministic ordering of ledger events at one timestamp

At each receipt time t, in microseconds, processing and ledger order is:

1. Input messages received at t, in arrival order, then array order within a frame. These update state; they are not ledger lines.
2. **CLOSE / CENSOR** lines from the post-input state, by arm (REMOVE < RETAIN < REVERSE), then symbol.
3. **ALERT** lines, by arm, then rank order within that arm's issuance. Each line carries its placebo.
4. **OUTCOME** lines whose write time (t₂ + 60 s) equals t, ordered by the referenced ALERT's seq.
5. **NOTE** lines (late corrections), in input arrival order.

The seq number is assigned in exactly this order. Ties within a step are broken by the keys listed; no other key exists. Each arm's issuance uses only its own state, so an arm's order within step 3 cannot change another arm's output.

**Boundary example.** At t = 10:11:44:

- a cancel arrives;
- RETAIN's open alert on X closes because X is no longer qualified;
- REMOVE issues an alert on Y;
- the OUTCOME for an alert made at 10:05:14 comes due (t₂ = 10:10:44, plus 60 s).

The ledger order is: CLOSE(RETAIN, X) → ALERT(REMOVE, Y) → OUTCOME(10:05:14 alert).

## Verdict

**Closure complete. MARKET-002-B, with C1 and this C2 addendum, remains ADMIT for synthetic implementation review.**
