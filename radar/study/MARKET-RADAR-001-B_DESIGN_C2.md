# MARKET-RADAR-001-B-C2 — Final targeted corrections (Claude)

Founder dispatch SUBUTAI — MARKET-RADAR-001-B-C2, 2026-12-20, after Codex verification `eb3fdbe` (7/8 PASS)
of C1 (`66a55e9`). Documentary only, A2 scope. No redesign, no new hypothesis, no parameter changes.
HFX-001 STOP preserved. Activation NONE.

This **amends `MARKET-RADAR-001-B_DESIGN_C1.md` in the clauses named below only**. Everything else in C1,
and Codex's PASS findings on it, carries forward unchanged.

## C2-1. Invalid data vs zero-range days (replaces C1 §3 "Missing bars")
- A bar is **INVALID** if any of these hold:
  - open, high, low or close is na;
  - high < low;
  - open or close lies outside [low, high];
  - its time is more than 1 day after the previous bar's (a calendar gap).
- A bar with high = low that passes these checks is a **valid zero-range day**. It is never treated as
  missing.
- C1 §3(b) and §3(d) read "gap-free" as "no INVALID bar".

## C2-2. Classification frozen at t (adds to C1 §3)
At the close of bar t, using only bars ≤ t, the evaluator records and never revises:
- group: event, baseline or neither;
- stratum (ATR-percentile quintile);
- quarter of t;
- denominator A_t = 5 × ATR14(t).

Inclusion can afterwards fail only on **data validity** of bars t+1…t+5: INVALID, absent or unconfirmed.
It never fails on the **value** of the outcome. Exclusions are counted per group.

## C2-3 and C2-4. Endpoint arithmetic (replaces the endpoint formula in C1 §3)
- TR(i) = max(high_i − low_i, |high_i − close_{i−1}|, |low_i − close_{i−1}|) for i = t+1…t+5.
- Valid zero-range days are included with their TR. That may be > 0 from the gap to the prior close, or
  exactly 0.
- S = Σ TR over t+1…t+5. **Y = ln( max(S / A_t, 0.01) )**.
- **S = 0** gives Y = ln(0.01). The outcome is kept, not excluded, and the count of floored outcomes is
  reported per group. The floor is a fixed numeric guard for ln(0), not a tuned parameter.
- **A_t ≤ 0 or na:** bar t is **ineligible at t**, recorded as "nonpositive ATR". It is never classified,
  so no outcome is ever dropped for this reason.

## C2-5. Resolution timing (adds to C1 §3)
- A_t is frozen at t (C2-2).
- Y is computed **once, at the confirmed close of t+5**, from TR(t+1…t+5) and the frozen A_t.
- No partial or interim Y enters any accumulator.

## C2-6. Replication classification (replaces the ETH paragraph in C1 §5)
A replication judgement is made only if BTC is POSITIVE, NEGATIVE or NO MATERIAL EFFECT. Otherwise ETH is
reported with its own class and the replication is **NOT ASSESSED**.

| BTC \ ETH | POSITIVE | NEGATIVE | NO MATERIAL EFFECT | INCONCLUSIVE | INSUFFICIENT | INVALID RUN |
|---|---|---|---|---|---|---|
| POSITIVE | Consistent | Contradicted | Not replicated | Uninformative | Uninformative | Replication invalid |
| NEGATIVE | Contradicted | Consistent | Not replicated | Uninformative | Uninformative | Replication invalid |
| NO MATERIAL EFFECT | Not replicated | Not replicated | Consistent | Uninformative | Uninformative | Replication invalid |

- **Contradicted:** the replication is significant in the opposite direction.
- **Not replicated:** the replication rules out the primary's conclusion, either directional vs equivalent
  or equivalent vs directional.
- **Uninformative:** the replication lacked the evidence to judge.

## C2-7. INVALID RUN vs DESCRIPTIVE-ONLY (replaces C1 §7 and C1 §5 row 1)
- **The mode is fixed at freeze, before first use.** The evaluator's frozen source declares either
  INFERENTIAL (the full C1 §4 method) or DESCRIPTIVE. The mode is never chosen after a run.
- **INVALID RUN** is classified first, ahead of all other rows. It applies if:
  - the script errors, aborts, times out or hits any platform limit;
  - or it does not finish with a **complete** final table: every specified cell populated, and the end-of-
    history marker shown on the bar after the cut-off has been processed;
  - or an integrity count shows a classification rule was violated.
- An INVALID RUN yields **no result of any kind**. No partial table and no descriptive salvage.
- **Recovery:** to recover from an INVALID INFERENTIAL run, the founder must separately authorize a
  **new** frozen DESCRIPTIVE evaluator, with its own SHA-256 and a run once per symbol.
  - Its output is labelled "DESCRIPTIVE (after inferential INVALID RUN)";
  - it carries no classification beyond descriptive and no interval.
  - The INVALID RUN stays on record.
- **A DESCRIPTIVE run that completes** reports the C1 §7 quantities only.
