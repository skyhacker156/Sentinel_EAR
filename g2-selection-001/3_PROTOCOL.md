# G2-SELECTION-001 · 3 · Frozen protocol, MARKET-COUNTERPOSITION-001-B

**Status: FROZEN CANDIDATE.** It is frozen by the SHA-256 in `SHA256SUMS`. It is not admissible for execution until
independent design verification passes (`6_VERIFICATION_PACKET.md`). Any change after this commit requires a new
version, a new hash and re-verification. Decision rules are in `5_STOPPING_CRITERIA.md`, which is frozen with this file.

## 1. Data

- **Instrument:** SPY. Bars: one-minute, **SIP** feed, **unadjusted** (`adjustment=raw`).
- **Sample:** every NYSE regular session from **2016-01-04 to 2026-11-30** inclusive.
- **Excluded sessions:** any session with a scheduled NYSE close before 16:00 ET. The evaluator holds an explicit date
  list taken from NYSE's published calendars, which is a verification item.
- **Clock:** a bar's timestamp is its start, in UTC. Convert it to America/New_York with the IANA tz database. The
  minute index is m = minutes after 09:30 ET, so m runs 0 to 389. Bars outside that span are discarded.
- **Missing bars:** a minute with no bar is missing. Nothing is filled or interpolated.
- **Usable session:** at most 7 missing minutes out of 390, and at least one bar at m ≥ 385.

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

- **Mean** over events. **Standard errors are clustered by session**, using the influence-function sum: for a mean,
  ψᵢ = (yᵢ − ȳ)/n. For the contrast C − H, ψᵢ = (yᵢ − ȳ_C)/n_C on failures and −(yᵢ − ȳ_H)/n_H on holds.
  SE = √(Σ_s (Σ_{i∈s} ψᵢ)²), and t = estimate / SE.
- **Random control:** 10,000 draws of σ with NumPy `default_rng(20261224)`, PCG64, drawn as one array of shape
  (10000, n_C) from `integers(0, 2)` and mapped to ±1. The statistic is the mean of D in each draw.
- **Halves:** sessions are ordered by date and split at the median session. If the count is odd, the middle session
  goes to the first half.
- **Trimmed:** sessions are ranked by the sum of their C returns. The top ⌈0.01 × sessions with any C event⌉ are
  dropped, then the mean is recomputed. The same is done for net returns.
- **Net:** C_net = C − κ, with κ ∈ {0.6, 1.0, 2.0} bp per round trip. **Base κ = 1.0.**
- **Threshold:** t ≥ **2.24** throughout. This is retained from 001-A, which allowed for a second SPY test. That test
  (MARKET-EDGE-001) is parked, so the threshold is conservative.

## 5. Report, whatever the outcome

Counts: sessions, usable sessions, signals, excluded events, failures, holds. Failure rate. Per arm: the mean, the
clustered SE, t, accuracy (share above 0), the mean win and the mean loss. Also the C − H contrast; the 97.5th
percentile of D with C's rank; the halves and the trimmed mean, gross and net; net C at all three costs; the long-only
subset (d = −1, a failed downside break, reversal long), descriptive only; MAE at the median, 95th and 99th
percentiles; I₀ and I₁ next to C; and the cost ratio κ / mean |C|, descriptive only (see §6).

## 6. Fixed rulings embedded in this protocol

- **HFX-001.** The binding scope is BTC/USD at 1, 4 and 24 hours (Ripeness `90215c84`). Its one-tenth cost-capture
  limit is **not** a gate here. The ratio is reported only. A contrary founder ruling requires version C and
  re-verification.
- **Short side.** Both directions are in the primary test. No position is taken, so the shorting question does not
  arise. The long-only subset is reported.
- **Out of scope:** QQQ, quotes, live or forward data, other parameter values, the look-alike pullback check in 001-A,
  and any stop-loss.

## 7. Changes from 001-A, all made before any data

1. P and Q are separated: the four gross tests decide the scientific question, and net cost is evaluated after them.
   001-A applied the net test first. The change follows the authorization's scope, a scientific investigation that
   includes declared costs. It cannot turn a net failure into a pass.
2. The HFX-001 gate is removed, under §6.
3. QQQ, the quote stage and the look-alike check are removed, to keep the authorization to one investigation.
4. Missing bars, excluded sessions, the clock, the clustered SE for the contrast (001-A used the Pythagorean sum of
   two SEs) and the random seed are now fully specified.
