# G2-SELECTION-001 · 3 · Frozen protocol, MARKET-COUNTERPOSITION-001-D

**Status: FROZEN CANDIDATE.** It is frozen by the SHA-256 in `SHA256SUMS`. It is not admissible for execution until
independent delta verification passes (`6_VERIFICATION_PACKET.md`). Any change after this commit requires a new
version, a new hash and re-verification. Decision rules are in `5_STOPPING_CRITERIA.md`, which is frozen with this file.
`1_G2_SELECTION_RECORD.md` and `B_TO_C_CHANGE_LEDGER.md` are the Version C files, in `g2-selection-001-c/`.

## 1. Data

- **Instrument:** SPY. Bars: one-minute, **SIP** feed, **unadjusted** (`adjustment=raw`).
- **Sample:** every NYSE regular session from **2016-01-04 to 2024-12-31** inclusive.
- **Excluded sessions:** any session with a scheduled NYSE close before 16:00 ET. The evaluator holds an explicit date
  list taken from NYSE's published calendars, which is a verification item.
- **Clock:** a bar's timestamp is its start, in UTC. Convert it to America/New_York with the IANA tz database. The
  minute index is m = minutes after 09:30 ET, so m runs 0 to 389. Bars outside that span are discarded.
- **Missing bars:** a minute with no bar is missing. Nothing is filled or interpolated.
- **Usable session:** at most 7 missing minutes out of 390, and at least one bar at m ≥ 385.

**Session universe (frozen).**

| Set | Definition | Used for |
|---|---|---|
| 𝒮 | Every session in the sample after the early-close exclusion. Fixed by the calendar **before any data** | Denominator of the 98% test; the split into halves |
| 𝒰 ⊆ 𝒮 | Usable sessions | The event scan |
| 𝒢 ⊆ 𝒰 | Sessions with at least one recorded failure (F = 1) | Trimming |

The dated list of 𝒮 is written at E1 from NYSE's published calendars, pinned by hash, and checked at E2, before any
acquisition. A full-day closure is not a session. An intraday halt leaves missing minutes and does not change 𝒮.

**Version D: |𝒮| = 2,246.** The list is the first 2,246 dates of the one already checked at E2 for Version C. Written one date per
line with LF endings, its SHA-256 is `7b3b18a8ecf99a522de94d637d62c58f29361541dcbb53d49f4e3a03c2702c76`. The first half is
2016-01-04 to 2020-07-01 and the second is 2020-07-02 to 2024-12-31, 1,123 sessions each.

Bars that fail the acquisition-integrity checks in `4_DATA_REQUIREMENTS.md` are never repaired, dropped or treated as
missing minutes. A failed check ends the study before this protocol is applied.

Notation for session s: o_m, h_m, l_m, c_m are the open, high, low and close of minute m.

## 2. Event scan, for each usable session

```
k = 30
while k <= 374:
    if any bar in k-30 .. k is missing:  k += 1; continue
    U = max(h[k-30 .. k-1]);  L = min(l[k-30 .. k-1])
    if   c[k] > U: d = +1; lvl = U        # strict inequality
    elif c[k] < L: d = -1; lvl = L
    else:          k += 1; continue
    if any bar in k+1 .. k+15 is missing: record EXCLUDED event; k += 16; continue
    record event (s, k, d, lvl);          k += 16          # no overlap
```

- Signal bars run from m = 30 (the 10:00 bar) to m = 374 (the 15:44 bar). The last exit is the close of m = 389.
- **Failure:** F = [ d·(c[k+5] − lvl) < 0 ]. A close exactly at the level counts as holding.
- **Event order (frozen):** ascending session date, then ascending k. Failures are numbered i = 1 … n_C in that order.
  Every sum, draw and table uses this order.
- **Recorded events are the population 𝓔** of `2_PROPOSITION.md`. Its membership uses bars after the entry.

## 3. Returns, in basis points, for each recorded event

Let ρ(entry, exit, sign) = sign · (exit − entry) / entry · 10⁴.

| Quantity | Definition | Role |
|---|---|---|
| A | ρ(o[k+2], c[k+15], +d) | Descriptive: follow, entry one spare minute after the signal |
| B | −A | Descriptive: reverse everything |
| B6 | ρ(o[k+7], c[k+15], −d) | Reversal from the executable entry |
| **C** | B6 on events with F = 1 | **Primary** |
| **H** | B6 on events with F = 0 | **Primary control** |
| D | ρ(o[k+7], c[k+15], σ), with σ = ±1 drawn independently for each failure event | Random-direction control |
| I₀ | ρ(c[k], c[k+15], −d) on failures | Diagnostic only. It measures from the signal close, not an executable price |
| I₁ | From the failure-window extreme, max(h[k..k+5]) if d=+1, else min(l[k..k+5]) | Diagnostic only |
| MAE | Adverse excursion of C over bars k+7 .. k+15 against o[k+7], using highs or lows | Descriptive |

o[k+7] is the open of the bar that starts six minutes after the signal close. The decision is taken at the close of
k+5, so one minute is left spare. The holding time is nine minutes.

## 4. Statistics

### 4.1 Definitions

- **Arithmetic:** IEEE 64-bit floats. Every sum is correctly rounded (Python `math.fsum`), in event order.
- **Mean** over events. **Standard errors are clustered by session**, using the influence-function sum: for a mean,
  ψᵢ = (yᵢ − ȳ)/n. For the contrast C − H, ψᵢ = (yᵢ − ȳ_C)/n_C on failures and −(yᵢ − ȳ_H)/n_H on holds.
  SE = √(Σ_s (Σ_{i∈s} ψᵢ)²), and t = estimate / SE.
- **Random control:** 10,000 draws of σ with NumPy `default_rng(20261224)`, PCG64, drawn as one array
  `R = rng.integers(0, 2, size=(10000, n_C), dtype=np.int64)`, 0 → −1 and 1 → +1. **Column i belongs to failure i in
  event order. Row r is draw r.** σ multiplies the unsigned-direction return ρ(o[k+7], c[k+15], +1). The statistic is
  the mean of D in each row. The NumPy version is pinned at E1. Any memory-saving method must reproduce this array
  exactly.
- **Percentiles (frozen):** linear interpolation, the rule NumPy calls "linear". **The formula here governs.** For n sorted values x₍₁₎ ≤ … ≤ x₍ₙ₎ and
  probability p, let h = (n − 1)p. The percentile is x₍⌊h⌋₊₁₎ + (h − ⌊h⌋)(x₍⌊h⌋₊₂₎ − x₍⌊h⌋₊₁₎). For the 97.5th of 10,000
  draws this is x₍₉₇₅₀₎ + 0.025 (x₍₉₇₅₁₎ − x₍₉₇₅₀₎). When h is a whole number the second term is zero. The same rule gives the MAE percentiles. **C's rank** is the number of
  draws strictly below mean C, out of 10,000.
- **Halves:** the sessions of **𝒮**, ordered by date. The first half is the first ⌈|𝒮|/2⌉ sessions, so an odd middle
  session goes to the first half. The split date is therefore fixed before any data. Unusable sessions keep their place
  and contribute no events.
- **Trimmed:** the sessions of **𝒢** are ranked by the sum of their C returns, largest first. **Ties: the earlier date
  ranks first.** The first ⌈0.01 × |𝒢|⌉ sessions are dropped, with the ceiling computed in integers as
  (|𝒢| + 99) // 100, and the mean is recomputed. The same is done for net returns, ranked by the sum of net returns, once
  for each κ.
- **Net:** C_net = C − κ, with κ ∈ {0.6, 1.0, 2.0} bp per round trip. **Base κ = 1.0.**
- **Threshold:** t ≥ **2.24** throughout. This is retained from 001-A, which allowed for a second SPY test. That test
  (MARKET-EDGE-001) is parked. The threshold is conservative for one one-sided large-sample normal comparison, and only
  if §4.2 holds.

### 4.2 Dependence assumption and its limits

**Assumption.** Let S_s = Σ_{i∈s} ψᵢ be a session's contribution. The t statistics assume that S_s has negligible
covariance across sessions, that there are many contributing sessions, and that no few sessions dominate.

- **Covered:** any dependence among events **within** a session, including between failures and holds, and different
  volatility from one session to the next.
- **Not covered:** covariance **between** sessions. Nonoverlapping events do not rule it out.
- **If that covariance is positive,** the SE is too small and t too large. P could be labelled supported when it is not.
- **If it is negative,** the SE is too large. A STOP could reflect low power.
- **No correction is applied and none may be added after data are seen.** The size of any error is unknown.

**What a t test here supports:** a statement about the average within 𝓔, conditional on this assumption. It does not
extend to other periods, instruments or rules, or to a decision made at entry. The history also overlaps published work,
so it is not unseen data. The stability screens in P4 are not significance tests.

### 4.3 Undefined quantities

A statistic is **defined** only if every denominator is nonzero and every input and result is finite.

| Case | Rule |
|---|---|
| Mean of an empty set, or a ratio with a zero denominator | Undefined |
| SE that is nonfinite, or ≤ 10⁻¹² bp (treated as zero) | SE invalid. **t is undefined, never ±∞** |
| One contributing session | The formula gives SE = 0, so t is undefined |
| Contrast with n_C = 0 or n_H = 0 | Undefined |
| Random control with n_C = 0, or any nonfinite draw mean | Undefined |
| A half with no failures, or no failures left after trimming | That mean is undefined |

- An undefined value is written `UNDEFINED` with its cause. It is never replaced by zero, and no comparison is made with
  it.
- `5_STOPPING_CRITERIA.md` says which decision each undefined value stops. **An undefined descriptive value never changes
  a label.**

## 5. Report, whatever the outcome

Undefined entries follow §4.3. Counts: sessions, usable sessions, signals, excluded events, failures, holds. Failure rate. Per arm: the mean, the
clustered SE, t, accuracy (share above 0), the mean win and the mean loss. Also the C − H contrast; the 97.5th
percentile of D with C's rank; the halves and the trimmed mean, gross and net; net C at all three costs; the long-only
subset (d = −1, a failed downside break, reversal long), descriptive only; MAE at the median, 95th and 99th
percentiles; I₀ and I₁ next to C; and the cost ratio κ / mean |C|, descriptive only (see §6). The report restates that 𝓔 is
retrospective and that every t rests on §4.2.

## 6. Fixed rulings embedded in this protocol

- **HFX-001. Founder scope clarification, 24 December 2026** (MARKET-COUNTERPOSITION-001-C dispatch, chat-relayed):
  "HFX-001 STOP remains preserved; its 10% threshold is not adopted as a gate for this separate SPY investigation."
  - **Planning ratio, disclosed:** 1.0 bp ÷ 9.67 bp = **0.10341**. That is above 0.10, so this design would have missed
    that threshold at base cost on planning values. The ratio comes from a random walk with assumed volatility, not from
    market data. **It does not imply economic feasibility.** It is unrelated to the planning SE (0.103 bp in Version C, 0.113 bp here).
  - The realized ratio is reported and decides nothing.
  - **Unresolved original reference.** `90215c84` is not a commit in Sentinel_EAR. See `1_G2_SELECTION_RECORD.md`, "HFX-001
    record".
- **ENG-001-A. Founder ruling, 25 December 2026** (MARKET-COUNTERPOSITION-001-D dispatch, chat-relayed): "Preserve the
  ENG-001-A 2025–2026 sealed holdout. Authorize prospective use of the restricted 2024 SPY sessions exclusively for
  COUNTERPOSITION Version D, subject to independent design verification." The end date was set by this ruling, before
  this study had acquired any data.
- **Short side.** Both directions are in the primary test. No position is taken, so the shorting question does not
  arise. The long-only subset is reported.
- **Out of scope:** QQQ, quotes, live or forward data, other parameter values, the look-alike pullback check in 001-A,
  and any stop-loss.

## 7. Changes from 001-A, all made before any data (as recorded in B)

1. P and Q are separated: the four gross tests decide the scientific question, and net cost is evaluated after them.
   001-A applied the net test first. The change follows the authorization's scope, a scientific investigation that
   includes declared costs. It cannot turn a net failure into a pass.
2. The HFX-001 gate is removed, under §6.
3. QQQ, the quote stage and the look-alike check are removed, to keep the authorization to one investigation.
4. Missing bars, excluded sessions, the clock, the clustered SE for the contrast (001-A used the Pythagorean sum of
   two SEs) and the random seed are now fully specified.

Changes from B to C are in `B_TO_C_CHANGE_LEDGER.md`. Changes from C to D are in `C_TO_D_CHANGE_LEDGER.md`.
