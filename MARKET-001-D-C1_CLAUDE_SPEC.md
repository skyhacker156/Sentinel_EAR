# MARKET-001-D-C1 — Comparative observer specification, corrected (Claude)

Sentinel Labs / Subutai / MARKET-001-D-C1 · 16 December 2026 · Consolidated corrected specification. Base: 94e054a `MARKET-001-D_CLAUDE_SPEC.md`. Corrections per `MARKET-001-D-C1_Claude.txt` at 5de8f0f only. The matched A/B comparison and the single unsigned response feature are unchanged. No implementation, tests, feeds, data, replay, credentials or trading. All holds remain (HFX-001 STOP, PDT/account checks, $15 BUY ceiling, $2,700 floor, one position, no leverage). Activation NONE.

**Hypothesis (unchanged).** Does adding one unsigned price-response feature (B) to a conventional baseline (A) select more sustained IEX-only activity, at the same speed and the same attention budget? The specification makes no claim about human usefulness, consolidated market activity, direction or profit.

## 1. Clock, windows and history

**Windows and ties.**

- One receipt clock. All windows are left-open and right-closed: (a, b].
- A message received exactly at b belongs to the window ending at b.
- Receipt ties are broken by arrival order, and by array order within a batched frame.

**Publications.**

- The 1-second observer publishes at every whole second p of the regular session (09:30:00–16:00:00 ET).
- The 30-second observer publishes at p = 09:30:00 + 30k seconds.

**Quote freshness.** One limit everywhere: 2 seconds.

- An as-of quote at time x is the last quote received at or before x.
- It is fresh only if x − receipt ≤ 2 s and its exchange time ≤ receipt + 2 s.
- It is valid only if 0 < bid < ask.

**History.**

- A full score needs the window (p − 2100, p]: six 300-second activity buckets in (p − 2100, p − 300], plus the current 300 seconds.
- Observations during warm-up count toward this history, but alerts are suppressed.
- **Earliest eligibility** is the reset time R + 2100 s. On a normal day, R = 09:30:00, so the earliest eligibility is 10:05:00.

**Resets** (history is discarded; R is the end of the event):

| Event | Effect |
|---|---|
| Reconnect | All symbols |
| Feed gap (no frames for 30 s) | All symbols |
| `s` halt, at its resume | That symbol only |
| LULD band update alone | Not a reset |

**Eligibility at p.** Every observer uses the same rule. A symbol is eligible only if all of these hold:

- it is past its earliest eligibility;
- it is not halted;
- no gap is open;
- it has a fresh, valid quote at p;
- it has at least 3 trades in (p − 300, p];
- it is not dirty. A correction or cancel naming an unknown trade id makes a symbol dirty until 300 s after that trade's original receipt.

**Activity baseline.** Bn is the median of the six bucket trade counts, the mean of the 3rd and 4th order statistics. It is floored at 1.

**B's volume floor.**

- Take the twelve disjoint 150-second dollar volumes in (p − 2100, p − 300], in units of $1,000.
- q20 is the nearest-rank 20th percentile: the 3rd smallest of the twelve.
- The floor is max(5, q20), in $1k.

**Outcome baseline.**

- Q60(t) is the median of the thirty 60-second IEX share volumes in (t − 2100, t − 300]: the mean of the 15th and 16th order statistics.
- It is floored at 100 shares.
- If the history is reset or incomplete at t, the outcome is censored.

## 2. Observer A and Observer B (scoring unchanged)

**Observer A.**

S_A = |m5| − s + ln(1 + n5 / Bn)

- m5 = 10000 × (m(p) / m(p − 300) − 1), using as-of midpoints at both edges; the edge at p − 300 must be fresh.
- s is the spread in bp at p.
- n5 is the trade count in (p − 300, p].

**Observer B.**

S_B = S_A + Δρ

- W1 = (p − 300, p − 150] and W2 = (p − 150, p].
- For each window, ρ_i = |10000 × (m_end / m_start − 1)| / V_i, in bp per $1k.
- Δρ = clip(ln((ρ2 + 0.001) / (ρ1 + 0.001)), −3, 3).
- If either V_i is below the floor, or an edge midpoint is stale, Δρ = 0.

**Unit conversion.** Each natural-log term contributes 1 score point per log unit, on the same scale as 1 bp of movement or spread. **Ties:** score descending, then symbol ascending.

## 3. Shared causal qualification stream and the two clocks

**Shared stream.** On the 1-second grid, q(t) = 1 when a symbol is eligible and in A's top 5 at t. A symbol is *qualified* at t when q(u) = 1 for every grid second u in [t − 14, t]. Persistence is therefore 15 seconds of elapsed time measured on the 1-second stream, for both clocks; fifteen 30-second observations are never required.

**At each publication of an observer:**

1. **Close.** An open alert closes when the symbol is not qualified at that publication.
2. **Candidates.** Symbols that are qualified, not open, and not in cooldown.
3. **Order.** Score descending, then symbol ascending.
4. **Issue.** Alerts are issued while open alerts number fewer than 5 and hourly budget remains.

**Budget and cooldown.**

- The budget is K = 6 alerts per clock hour [09:30 + 60j min, +60 min). It resets at each hour boundary.
- Cooldown is 300 s from alert time, on the receipt clock.

**Off-grid qualification** that begins and ends between two 30-second publications never produces a 30-second alert. It is counted as missed, not as a later alert.

**Boundary timeline** (symbol X):

| Time | 1-second observer | 30-second observer |
|---|---|---|
| 10:10:07 | q starts | — |
| 10:10:21 | Qualified; alert | — |
| 10:10:30 | — | Qualified; alert (9 s later) |

If instead q stops at 10:10:25, the 1-second alert closes at 10:10:25 and the 30-second observer never alerts.

Observer B uses the same stream construction with S_B in place of S_A. The plain mover list uses |m5| alone. Every observer runs on the 1-second clock except A at 30 s.

## 4. Fixtures: realizable midpoint paths

Fixtures are realizable midpoint and trade paths, not abstract scores. m5 compounds over the two half-windows: 1 + m5/1e4 = (1 + d1/1e4)(1 + d2/1e4), with d1 and d2 in the same direction.

**Common background.** Four symbols, H1–H4, have flat response (ρ1 = ρ2, so Δρ = 0) and S_A = S_B of 30, 29, 28 and 27. All are eligible and keep their ranks from 10:05:00. They take four slots and four budget units at 10:05:14. The candidates compete for slot 5, one budget unit and five open places.

**Example 1 — B helps.**

| Symbol | Path | S_A | S_B |
|---|---|---|---|
| W | d1 = d2 = 7.9968 bp, V1 = V2 = $200k, m5 = 16.0000; s 2, n5 50, Bn 25 | 15.0986 | 15.0986 |
| U | d1 = 3, d2 = 12 bp, V1 = V2 = $300k, m5 = 15.0036; s 2, n5 60, Bn 30 | 14.1022 | 14.1022 + ln(0.041/0.011) = 14.1022 + 1.3157 = 15.4179 |

Both orderings hold for at least 15 s. Slot 5: A takes W and B takes U. Scripted outcome: W has no trades after publication; U keeps at least 3 × Q60 through the final 10 s. Expected: U_B − U_A = +1.

**Example 2 — B fails (thin market).**

| Symbol | Path | S_A | S_B |
|---|---|---|---|
| Y | d1 = 2 bp at $20k, d2 = 20 bp at $6k, m5 = 22.0040; s 10, n5 4, Bn 8; floor met by history giving q20 = $5.5k | 12.4095 | raw Δρ = ln(3.3343/0.101) = 3.4969, clipped to 3 → 15.4095 |
| Z | d1 = d2 = 5.9982 bp, flat ρ, m5 = 12.0000; s 1, n5 120, Bn 20 | 12.9459 | 12.9459 |

Slot 5: A takes Z and B takes Y. Scripted outcome: Y has no trades; Z stays active. Expected: −1.

The fixture outcomes are **scripted, hypothetical counts that test the code's arithmetic.** They are not measured effects.

## 5. Outcome

**Useful at horizon h** (h = 30 primary; 15 and 60 diagnostic). An alert published at p is useful at h if all of the following hold:

- (a) Cumulative: IEX share volume in (p, p + h] is at least 3 × Q60(p) × h/60.
- (b) Recency: there is at least 1 trade, and volume of at least 3 × Q60(p) × 10/60, in (p + h − 10, p + h].
- (c) A fresh, valid quote exists at p + h.
- (d) There is no halt, gap or reconnect in (p, p + h].

An opening burst followed by silence fails (b). The cumulative-only measure (a + c + d) is reported separately, as a diagnostic.

**Corrections and cancels.** A trade counts in the bucket of its original receipt time. Corrections and cancels received by the as-of time p + h apply; later ones are ignored.

**Censoring.** An alert is censored if p + h is after 16:00:00, or if the history behind Q60 is incomplete. Censored alerts are reported by cause.

**Episodes** are independent of every observer.

- Buckets are 60 seconds, (09:30:00 + 60k, +60].
- Onset is the left edge of the first of two consecutive buckets with volume at least 3 × Q60(edge).
- The end is the left edge of the first later bucket below 1.5 × Q60.

**Matching and categories.**

- An alert matches an episode if p is in [onset − 60 s, end).
- Credit is one-to-one: the earliest matching alert per observer per episode.
- Alerts are classed as matched-credited, matched-repeat (no credit, not false), unmatched-useful, or false (unmatched and not useful at 30 s).
- Episodes are classed as caught by both observers, caught by one, or uncaught.

The claim covers IEX-only activity persistence. It does not cover human benefit or the consolidated market.

## 6. Decisions

**Exposure.** E is the total seconds when both compared observers could alert: past earliest eligibility, no gap, and at least one eligible symbol. It is common to both, so missing periods and time with no eligible symbol are excluded from E.

**Rate difference.** Over all sessions:

D30 = (ΣU_B − ΣU_A) / (ΣE / 3600)

where U counts uncensored, credited and useful alerts. Unused budget counts as zero, so abstaining cannot win. If ΣE = 0, there is no decision. If no session differs, then D30 = 0.

**Overlap.** Alerts by the two observers match when they name the same symbol within 15 s of each other.

overlap = matched / union of uncensored alerts

**Low-volume quartile.** At the alert's p, rank the eligible symbols by dollar volume over (p − 300, p]. The quartile is the bottom ⌈0.25·n⌉ by nearest rank.

**Synthetic correctness (for implementation review):**

- the fixtures reproduce the values above to 1e-4;
- the output hash is deterministic;
- published outputs stay unchanged under late corrections.

**Empirical STOP rules** apply only after a separately authorized evaluation:

- **E1:** overlap ≥ 0.9.
- **E2:** D30 < +1 per hour. This threshold is **provisional**: an assumption, not a validated benefit.
- **E3:** more than half of B-exclusive alerts fall in the low-volume quartile.

E1 nearly implies E2. With K = 6 per observer, the union is at most 12 per hour, so B-exclusive alerts are at most 1.2 per hour. This does not strictly imply E2, so both are kept. E3 is independent.

There is no parameter sweep and no added feature.

## Verdict

**ADMIT FOR SYNTHETIC IMPLEMENTATION REVIEW.**
