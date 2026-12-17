# OBS-004-C — Individual pending ages and the next decision (Claude)

Sentinel Labs / Subutai / OBS-004 · 16 December 2026 · Independent mathematical audit; returned in chat and archived here at founder request. No code, experiments or simulations. Activation NONE.

Dispatch: `OBS-004_Claude.txt` at 12f2b0e87278fa6264ff731a79e86ad58fbe5662. Source read: `trx001_mini008/mini008.py` at cc2ceeb3dbd8e5145161b75a7fdafcb8e2e6213b (lines 56–219). The MINI plans were not read, so anything inherited from them is unverified.

## What the source confirms

- The issue time T is the prediction minute t. B counts events with s < T ≤ g, and line 211 asserts B equals the pending-age count on all 79,640 rows.
- H and K use the same window. `g < t−60` and `g ≤ t−61` are the same for integers. The view starts at T−480, which covers every event K uses, since Y ≤ 120. The only difference is the decay constant: 120 for H, 180 for K. H and K are not treated as equal.
- Background durations come from a separate random stream and do not depend on u. The hidden state u resets independently each day.
- Dwell times are `max(1, round(P·gamma4/4))` minutes. The first change is at minute 301 or later.

## 1. Bounds from S

Let c₀ = 7 + min(85, 3B) + ⌊(46−R)/4⌋. Its maximum is 103.

- **Conservative:** I ∈ [0, 20], so Y ∈ [c₀−7, min(120, c₀+27)].
- **Tighter, using H** (reported separately): K/H = e^((T−g)/360) for each term, and T−g runs from 61 to 360. So K ∈ [e^(61/360)·H, e·H], roughly [1.185H, 2.718H].
  - I_lo = min(20, ⌊0.5·1.185H/100⌋)
  - I_hi = min(20, ⌊1.5·e·H/100⌋)
  - Y ∈ [c₀−7+I_lo, min(120, c₀+7+I_hi)] =: [L, U]
  - These endpoints are sharp only as suprema. They need all the K weight at T−g = 61 or at 360.
- **Saturation:** the cap at 120 binds only when c₀+7+I ≥ 120, i.e. I ≥ 10. The floor at 0 never binds.
- **Sign of z:** a negative z swaps the +1 and −1 actions, so take ζ = |z|. The predictions are b−ζ, b, b+ζ, with midpoints b ± ζ/2.
- **Can each action minimize under some law with support [L, U]?**
  - The high prediction can iff U ≥ b+ζ/2. It wins uniquely when the inequality is strict; at equality it can only tie.
  - The low prediction can iff L ≤ b−ζ/2.
  - The middle prediction can unless the whole support lies strictly beyond one midpoint.
  - This is exact, because expected absolute error is convex in the prediction.
- **Can an action win for every realization?** Only if [L, U] lies entirely inside that action's half-band. The width is at least 14 from ε alone, or at least 4 under saturation. So for the middle action this needs roughly ζ ≥ U−L.
- The enclosure has no actual b or z values, so the midpoint comparison cannot be made numerically.

## 2. Does P eliminate anything S admits?

- **Support-constrained laws: equivalent.** The ages matter only through u_T, because Y depends on (B, R, K, u_T, ε). To rule out a value of u_T at support level, two things must both hold:
  - (a) An age a pins the past state: a > c′+7+I′(0.5) means u(t′) = 1.5. This requires c′ and K′, which come from history, not from the ages.
  - (b) No switch can happen between t′ and T. Because the minimum dwell is 1 minute, a switch is always possible unless T ≤ 300, before the first possible change. But turns start at minute 300 or later, so a pending turn needs T ≥ 301. The two conditions can never hold together.
  - So the support of u_T is always {0.5, 1.5}, Y's support is the same under S and P, and so are the admissible sets and the every-realization winners.
- **Full generator law, with completion history and event identities given to both sides: equivalent.**
  - The forecast log gives each pending turn's start, so the turn ages are already reconstructed. B and A then give the count and sum of background ages.
  - The remaining background ages are independent of u and ε, given history.
  - Any apparent gain is the value of the history, not of the ages.
- **Full generator law, frozen features only: open.**
  - Long pending turns are more likely when u(t′) = 1.5, and gamma-4 dwells link u(t′) to u_T. So P shifts the posterior probability that u_T = 1.5.
  - The gap Δ = I(1.5) − I(0.5) is positive only when K ≥ 67. It peaks at 14, for K between 1334 and 1399.
  - If b+ζ/2 lies strictly between c₀+I(0.5) and c₀+I(1.5), the conditional median crosses that midpoint at some posterior threshold. If the ages push the posterior past it with positive probability, P eliminates an action that S admits.

## 3. Symbolic vs reachable

- The case above is symbolically feasible.
- Reachability at the first nonzero correction is unknown. It needs:
  - a midpoint inside the Δ window;
  - K ≥ 67;
  - informative pending turns;
  - RH feedback active.
- RH availability and z's first activation were not traced, and with no simulations allowed this cannot be settled.

## Strongest counterargument

Both equivalence results depend on taking the simulator's structure as true. If real-world background events share the hidden state, background ages carry information about u, and the history-equivalence fails. Also, the support framing makes S and P look equivalent mainly because both admissible sets are wide.

## Classification

- **Excluded:** under support-constrained laws (MINI-008 hidden-state P-worlds).
- **Excluded:** under the full law when both sides get completion history and identities.
- **Unresolved:** under the full law against frozen summaries alone. The symbolic flip is feasible but its reachability is unknown, and any gain there is history value showing up through the ages.

**Tighter bounds (reported separately):** K ∈ [e^(61/360)·H, e·H]; Δ = I(1.5) − I(0.5) ≤ 14, attained for K ∈ [1334, 1399].

**Unverified:** consistency with the MINI plans; how RH and z behave at first activation; that the 79,640-row assertion carries over to other seeds or worlds.
