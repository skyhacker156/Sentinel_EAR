# MARKET-001-D — Comparative observer specification (Claude, proposed)

Sentinel Labs / Subutai / MARKET-001-D · 16 December 2026 · Specification for review only. No code, tests, data, feeds, broker access, orders or automation. Windows PowerShell 5.1 / Python 3.12 target. Manual paper workflow only. All holds remain (HFX-001 STOP, PDT/account checks, $15 BUY ceiling, $2,700 floor, one position, no leverage). Activation NONE.

Inputs:

- `MARKET-001-D_Claude.txt` at 0a3a694.
- `MARKET-001-C-C_CLAUDE_REVIEW.md`, inherited from 7bbbfcd.
- `MRS-001B.md` at 9ce701f.
- Alpaca real-time stock data documentation. The trade payload has no aggressor side. IEX is a single venue.

## 0. Common frame

**Clock.** One receipt clock drives everything. Publications occur at every whole second p during the regular session. Each publication uses only messages received at or before p.

**Universe and warm-up.**

- A fixed list of at most 30 symbols, frozen before any data is seen.
- Warm-up runs 30 minutes from the session open, or from a reconnect or halt resume. Every observer is ineligible during warm-up.

**Eligibility at p.** Identical for every observer. A symbol is eligible only if:

- it is not halted (a `s` status message). LULD (`l`) band updates alone are not halts;
- no feed gap is open;
- it has a quote received in [p − 2 s, p] with 0 < bid < ask, and the exchange time is no later than receipt + 2 s;
- there are at least 3 trades in (p − 300, p];
- it is not dirty from an unknown-id correction or cancel.

**Prices and units.**

- Midpoint m = (bid + ask) / 2, from the last eligible quote received strictly before an edge.
- Values in basis points (bp) are unrounded.
- Dollar volume V is the sum of price × size over trades received in the window, after the corrections and cancels received by p. Units are $1,000.

**Point-in-time outputs.** Each publication is appended to a log whose entries are chained by hash. Corrections received later never rewrite a publication or its score.

## 1. Observer A (baseline)

**Score.**

S_A = |m5| − s + ln(1 + n5 / max(Bn, 1))

where:

- m5 = 10000 × (m(p) / m(p − 300) − 1). The sign is discarded, so there is no forecast of direction. Using the midpoint rather than the last trade limits exposure to thin prints.
- s = 10000 × (ask − bid) / m at p.
- n5 is the number of trades received in (p − 300, p].
- Bn is the median of the six disjoint 5-minute trade counts in (p − 1800, p − 300]. If any of those six windows touches warm-up, a gap or a halt, the symbol is ineligible. A zero median is floored to 1.

Ties are broken by symbol, ascending.

**Alert rule (no grid).**

- An alert fires when an eligible symbol is in the observer's top 5 for 15 consecutive publications.
- At most 5 alerts may be open at once.
- A symbol cannot alert again for 300 s after its previous alert.
- The budget is K = 6 alerts per session-hour per observer; alerts beyond the cap are dropped.

The earlier threshold of 25 is retired. Its scale is not comparable between A and B, so rank plus budget replaces it.

## 2. Observer B (one added feature)

B is A plus one term:

S_B = S_A + Δρ

**The feature.** An unsigned price-response proxy, Amihud-style. It takes two consecutive disjoint past windows: W1 = (p − 300, p − 150] and W2 = (p − 150, p].

- For each window, ρ_i = |10000 × (m_end / m_start − 1)| / V_i, in bp per $1k.
- Δρ = clip(ln((ρ2 + ε) / (ρ1 + ε)), −3, 3), with ε = 0.001 bp/$1k.

**Undefined and low-volume cases.**

- If either window has V_i below max($5k, the past-only 20th percentile of 150-second V), or an edge midpoint is missing, then Δρ = 0. This keeps eligibility identical to A's.
- If both displacements are zero, Δρ = 0.

**Direction.** B ranks higher a symbol whose price moves more per dollar traded than it did 150 s earlier.

**Repackaging check.** |m(W2)| is partly contained in |m5|, and V partly duplicates n5. Report as diagnostics:

- the Spearman correlation of Δρ with |m5| and with ln(1 + n5 / Bn);
- the overlap between A's and B's alert sets.

**Thin-market risk.** Δρ rises when volume falls, so B can reward thin markets; Example 2 below shows this. The volume floor reduces the risk but does not remove it.

**Signed pressure** is not required for this question. MRS-001B signed turnover by Coinbase maker side; IEX supplies no such field. No aggressor labels or tick tests. That is deferred.

## 3. Comparisons

All comparisons use the same stream, eligibility, warm-up, clock, universe, budget and suppression.

- **Primary:** A versus B, both at 1 s.
- **Diagnostic 1:** A at 1 s versus A at 30 s, with publications anchored to the session open plus 30·k.
- **Diagnostic 2:** A versus a plain top-5 by |m5|, at 1 s.

B receives no clock advantage.

## 4. Outcomes and measures

**Baseline.** Let Q60 be the past-only median IEX share volume per 60 s over the prior 30 minutes.

**Useful inspection opportunity at horizon h.** An alert published at p counts as useful at h if all of the following hold:

- IEX share volume over (p, p + h] — post-publication receipts only, never window carry-over — is at least 3 × Q60 × h/60;
- at least 2 trades fall in (p, p + h];
- a fresh, uncrossed quote exists at p + h;
- no halt or gap occurs in (p, p + h].

If a halt, gap or session end intersects (p, p + h], the alert is censored. It is reported, and excluded from both the numerator and the denominator.

**Primary measure.** D30 = U_B(30) − U_A(30), where U is the count of useful alerts, summed per session. Unused budget counts as zero, so a silent observer cannot win by abstaining. Diagnostics at h = 15 and 60.

**Episodes** are defined independently of the observers:

- start: 60-second share volume is at least 3 × Q60 for two consecutive buckets;
- end: the first bucket below 1.5 × Q60.

An alert matches an episode if p falls in [start, end).

**Report:**

- episodes caught by both observers, and those caught by only one;
- episodes no observer caught;
- false alerts: no match and not useful at 30 s;
- alerts per hour;
- alerts suppressed by stale quotes;
- censoring by cause;
- intervals with no alert.

**Smallest useful advantage.** D30 ≥ +1 useful alert per session-hour, given equal K. This is an **assumption** about what a manual operator would value. It is not demonstrated, and persistence in the market is not evidence of human benefit.

## 5. Hand-worked examples (top 1 shown, Δρ added to S_A)

**Example 1 — B helps.**

| Symbol | Inputs | S_A | S_B |
|---|---|---|---|
| W | \|m5\| 16, s 2, n5 50, Bn 25; ρ1 = ρ2 | 15.099 | 15.099 |
| U | \|m5\| 15, s 2, n5 60, Bn 30; ρ1 0.01, ρ2 0.04, both V $300k | 14.099 | 14.099 + ln 4 = 15.485 |

A picks W and B picks U. Outcome: W's move was carry-over and it shows no new volume, so it is not useful. U keeps 3× volume and is useful. Expected decision: D30 = +1.

**Example 2 — B fails (thin market).**

| Symbol | Inputs | S_A | S_B |
|---|---|---|---|
| Y | \|m5\| 22, s 10, n5 4, Bn 8; d1 2 bp at V $20k, d2 20 bp at V $6k (above floor) | 12.405 | ln(3.33/0.1) = 3.507, clipped to 3 → 15.405 |
| Z | \|m5\| 12, s 1, n5 120, Bn 20; ρ flat | 12.946 | 12.946 |

A picks Z and B picks Y. Outcome: Y shows no trades in 30 s, so it is not useful. Z is useful. Expected decision: D30 = −1. **Falsifier pattern:** if more than half of B's exclusive alerts fall in the bottom quartile of the universe by dollar volume, B is rewarding thin markets.

## 6. Minimal synthetic tests

- both examples, with exact expected scores and choices;
- ties;
- Bn = 0;
- V below the floor;
- a missing edge quote;
- an LULD-only message (not a halt), compared with an `s` halt and its resume;
- a correction or cancel arriving after publication (the published output is unchanged; the outcome counts it only if it arrives inside the horizon);
- a batched frame;
- clock skew;
- a reconnect (warm-up resets);
- budget exhaustion;
- a silent observer (scores zero);
- censoring at the session end;
- A at 30 s, where the cadence lag equals the phase.

## 7. Decision rules

**STOP B if any of these hold:**

- outputs cannot be made deterministic and point-in-time on the fixtures;
- A and B alert sets overlap by at least 90%;
- after a separately authorized evaluation, D30 is below +1 per session-hour;
- the thin-market falsifier fires.

**Outside review question** — the only one that could change the verdict: *Is IEX-only share volume, for this universe, a stable enough proxy for consolidated activity that "useful at h" is not dominated by venue-routing noise?*

## Verdict

**ADMIT FOR SYNTHETIC IMPLEMENTATION REVIEW**, as a specification only.
