# MARKET-001-D-C2 — Normative addendum to C1 (Claude)

Sentinel Labs / Subutai / MARKET-001-D-C2 · 17 December 2026 · Targeted addendum. Base: 8c9f9db `MARKET-001-D-C1_CLAUDE_SPEC.md`. Dispatch: `MARKET-001-D-C2_Claude.txt` at 2a4476a. The A/B formulas, budget, single feature and hypothesis are unchanged. Sections not named here stand as written in C1. No code, data, feeds, broker access or orders. Activation NONE.

## C2.2 — Qualification, midpoints, corrections

**Qualification.** A symbol qualifies at t when q(u) = 1 for each of the **15 consecutive one-second samples** u = t − 14, …, t. That is 14 s elapsed between endpoints. C1 §3's phrase "15 seconds of elapsed time" is replaced by this. The earliest alert remains **10:05:14**, using samples 10:05:00 through 10:05:14.

**Midpoints at p and p − 300** must be fresh (receipt age ≤ 2 s) and valid (0 < bid < ask). This is part of **eligibility for all arms**; otherwise the symbol is ineligible at p.

**Middle edge p − 150.** If it is missing or invalid, **only** Δρ is set to 0. Eligibility and S_A are unaffected.

**Unknown-id correction or cancel** received at r for symbol X:

- The original receipt time is not invented, and no window shorter than the full 2100 s history is assumed to clear it.
- **Local invalidation:** X alone is ineligible on [r, r + 2100 s]. Its Bn, B-floor, Q60 and episode labels are void for every edge t with (t − 2100, t] containing any time before r — that is, every t < r + 2100.
- **Recovery:** at r + 2100 s every window starts after r, so any trade received before r is excluded. History is rebuilt from receipts after r.
- **Pending outcomes on X** (useful@h windows, episode buckets) whose measurement cutoff (C2.3) is at or after r become **CENSORED: correction-unresolved**. They are reported, excluded from U, and not counted as failures.
- Other symbols are unaffected.

## C2.3 — Scoring definitions

**Q60 edge.** Q60(a) for an episode bucket (a, a + 60] is the median of the thirty 60-second buckets in (a − 2100, a − 300]: the mean of the 15th and 16th order statistics, floored at 100 shares. For useful@h, use Q60(p).

**Correction cutoff κ = 60 s, uniformly.** A measured interval (bucket or horizon) ending at b uses the corrections and cancels received by b + 60 s. Later ones are logged and ignored. **This replaces C1's "received by p + h".** For example, useful@30 is final at p + 90.

**Scoring interval and follow-up.** Alerts with p in [S₀, S₁) are scored. Follow-up runs to S₁ + 180 s plus κ. That covers onset confirmation up to p + 60 + 120.

**Incomplete follow-up and censoring.**

- If close, gap, halt or reconnect for the symbol occurs before its onset is confirmed (that is, before the right edge of the second qualifying bucket), any alert whose match depends on it is **CENSORED: incomplete**.
- If onset is confirmed and the episode is cut by close, gap, halt or reconnect at time x, its end is set to x (censored end). Alerts with p < x still match.
- A useful@h horizon intersecting a halt, gap, reconnect or 16:00 makes the alert **CENSORED** for usefulness.
- **Failure** means resolved and either not useful or unmatched. Censoring is never failure.

**One-to-one credit.** Only **uncensored** alerts with p in [onset − 60, end) can match. For each observer and episode, credit goes to the earliest such alert by p. Later uncensored matches are matched-repeat. A censored alert cannot consume credit, so a later uncensored alert may take it.

**U** counts alerts that are uncensored, credited and useful at 30.

**Empty sets.**

- Overlap with a union of 0: "NA". E1 is not evaluated.
- No B-exclusive alerts: the E3 fraction is "NA". E3 does not fire.
- ΣE = 0: no decision (as in C1).

## C2.1 — Worked fixtures

**Common to both fixtures.**

- Scoring interval [10:05:00, 10:10:00); follow-up to 10:13:00 plus κ.
- **Quotes:** every symbol receives a valid quote every whole second, so the 2-second freshness test passes at every edge used (p, p − 150, p − 300, horizon ends). Midpoints move only as stated in each path.
- **H1–H4:** identical in both arms. Each alerts at 10:05:14 and has Q60 = 1,000. Buckets (10:05, 10:06] and (10:06, 10:07] are 5,000 each, so onset is 10:05:00 and the end comes after 10:10. Each has 2,500 in (p, p + 30], and in (p + 20, p + 30] it has 800 shares from 4 trades, with a fresh quote at 10:05:44.
- So each H is credited and useful in both arms. Four common alerts consume 4 of the 6 units in the hour block [09:30, 10:30); the fifth candidate uses the fifth unit. **The 5-slot cap is then full**, and every open alert stays qualified through 10:10:00, so the sixth unit is never used and there are no additional alerts. The H terms **cancel** in U_B − U_A. No symbol had earlier credit.
- **Rolling Q60.** Each candidate's pre-history from 09:30 to 10:00 is constant, so for every edge up to 10:10 the median of thirty buckets is unchanged. At most 5 elevated buckets from (10:00, 10:05] can enter, which cannot move a median of 30. Pre-alert buckets are kept below 3 × Q60 unless stated otherwise.

### Example 1 (A → W, B → U; scores as in C1 §4)

**U** (Q60 = 1,000; 3 × Q60 = 3,000):

| Interval | Volume |
|---|---|
| Bucket (10:05, 10:06] | 4,000 = 1,000 before the alert + 2,000 in (10:05:14, 10:05:44] + 1,000 after |
| Bucket (10:06, 10:07] | 4,000 → onset 10:05:00, confirmed at 10:07:00 |
| Bucket (10:07, 10:08] | 2,000 (≥ 1,500) |
| Bucket (10:08, 10:09] | 1,000 → end 10:08:00 |

**Useful@30 for U:**

- (a) 2,000 ≥ 1,500.
- (b) (10:05:34, 10:05:44] has 3 trades and 700 shares, ≥ 500.
- (c) Quote received at 10:05:43.5, bid < ask.
- (d) No events.

U is credited and useful for B.

**W:** no trades after 10:05:14. Bucket (10:05, 10:06] = 2,500 (pre-alert only, below 3,000) and (10:06, 10:07] = 0, so there is no onset. W is unmatched and not useful: **false** for A.

**Result:** U_A = 4, U_B = 5, so **U_B − U_A = +1.**

### Example 2 (A → Z, B → Y)

**Z:** the same timeline as U. Credited and useful for A.

**Y** (price $10, consistent with C1's d and V; Y's pre-history median is 50 shares, floored to Q60 = 100, so 3 × Q60 = 300):

| Interval | Trades |
|---|---|
| W1 | 1 trade, 2,000 shares at 10:01:30 ($20k). Its bucket is alone: (10:02, 10:03] = 0, so no onset there. |
| Bucket (10:04, 10:05] | 1 trade, 300 shares |
| (10:05:00, 10:05:14] | 2 trades, 300 shares |
| Bucket (10:06, 10:07] | 0 |

- V2 = 600 shares × $10 = $6k ≥ floor max(5, q20 = 5.5). n5 = 4.
- **Onset 10:04:00** (300 ≥ 300 in both buckets), confirmed at 10:06:00. **End 10:06:00** (0 < 150).
- The alert at 10:05:14 lies in [10:03:00, 10:06:00), so it is **matched and credited.**
- There are no post-alert trades, so it is **not useful.**

**Result:** U_A = 5, U_B = 4, so **U_B − U_A = −1.** Y shows the "matched but not useful" case.

### Counterexample — passes the 30-second checks, earns no credit

X (Q60 = 1,000), alert at 10:05:14:

- (10:05:14, 10:05:44] has 2,000 shares; the final 10 s has 2 trades and 700 shares; the quote is fresh.
- So **useful@30 holds.**
- But bucket (10:05, 10:06] = 2,500 and (10:06, 10:07] = 500, so there is no onset and no episode.
- X is **unmatched-useful, not in U.**

## C2.4 — E1 does not imply E2 (inference removed)

C1 §6's statement "E1 nearly implies E2" is **withdrawn.**

**Timing counterexample.**

- A alerts X at 10:05:14. B alerts X at 10:05:28: within 15 s, so they overlap. Both match one episode.
- X trades only in (10:05:48, 10:05:58]: 2,000 shares from 3 trades.
- A's window (10:05:14, 10:05:44] has none, so it is **not useful.**
- B's window (10:05:28, 10:05:58] has 2,000 shares, with the final 10 s all of it, so it is **useful.**

So **100% overlap still allows U_B − U_A = +1 per pair**, up to the budget.

**Exposure.** E counts only common eligible seconds and can be much shorter than the budget clock. For example, 6 alerts each in an hour block with E = 0.5 h gives up to 12 per E-hour. No bound such as 1.2/h follows.

E1, E2 and E3 remain separate empirical screens, untuned and evaluated only after an authorized evaluation. They are distinct from synthetic correctness.

## Blockers

**None for synthetic implementation.**

**Open for live use only (unchanged):**

- whether IEX Basic delivers `c`, `x`, `s` and `l` messages;
- the Basic plan's symbol limit;
- whether correction messages carry original timestamps. The C2.2 rule does not need them.

**Status: C1 + C2 ready for synthetic implementation review.**
