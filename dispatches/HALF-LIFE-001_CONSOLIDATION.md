# HALF-LIFE-001: Persistence of executable opportunities against Oracle R2

Recorded by Claude at founder direction on 2026-12-11. This is a coordination record only. It involves no implementation, no acquisition and no execution.

## Evidence status
- Every figure below was computed by GPT. Claude has not reproduced any of them.
- The founder reports that the Oracle R2 raw hash was verified.
- As of about 23:07 ET, none of the following are in the repository: the R2 recording, the HALF-LIFE code, its outputs, or the frozen Oracle R2 results.
- The frozen Oracle R2 results remain unchanged. HALF-LIFE-001 is exploratory. It ran under the definitions proposed in VANISH-001 (1b49356), which were never frozen as a protocol.

## Coverage and missingness

| Stage | Count | Note |
|---|---|---|
| Decision boundaries | 7 | |
| Eligible instrument observations | 233 | |
| Clean 60 s windows | 188 | 45 were not clean, due to continuity, freshness or run-end. These are **missing, not failures.** |
| Usable hindsight comparisons | 95 | The other 93 clean windows lacked a usable comparison, so they are also **missing**, not evidence of no opportunity. |

Size-gate failures are **failures, meaning infeasible**, not missing. They are reported separately below.

## GPT-reported results

**Opportunities by fee level**

| Fee per side | Positive entries | Episodes | Excluding 00-USD |
|---|---|---|---|
| 0 bp | 10 | 9 | not reported |
| 10, 25 or 50 bp | 2 | 1 (00-USD) | **0** |

**The one fee-surviving episode (00-USD)**
- Six profitable exit snapshots spanned 1.019 s.
- The first size failure came 2.619 s after onset.

**Delayed entry at 25 bp per side**, using hindsight exit, on a $100 position:

| Entry delay | Outcome |
|---|---|
| 0 s | +$3.2132 |
| 5 s | +$3.2129 |
| 10 s | failed the size gate |
| 20 s | +$0.6895 |
| 30 s | failed the size gate |

**Delayed exit:** there was no profitable full-quantity exit at 5, 10, 20 or 30 s after exit onset.

## Required distinctions
1. **Sampled liquidity is not continuous availability.**
   - Displayed sizes come from `ticker` frames, which arrive only when a trade happens.
   - "Six profitable snapshots across 1.019 s" means six samples showed it. It does not show that the opportunity existed continuously for 1.019 s, or that it ended at 2.619 s.
   - The book between samples is unobserved.
   - The non-monotonic delayed-entry pattern (10 s fails, 20 s passes, 30 s fails) fits sparse sampling of displayed size better than any underlying structure.
2. **Hindsight entry is not causal recognition of the exit.**
   - The delayed-entry gains assume a perfect exit chosen with hindsight.
   - To exit at a real profit, a trader must first recognize that the profitable moment has come and then act.
   - The delayed-exit result says that, for every human-scale delay tested (5 to 30 s), a full-quantity profitable exit was gone by the time of action.
   - The $3.21 figures are therefore upper bounds that a human cannot reach. They are not achievable results.
3. **Missing is not failure.**
   - Of 233 eligible observations, only 95 support a hindsight comparison.
   - The missing 138 neither support nor refute the existence of opportunities.
   - Size failures are genuine infeasibility at $100.

## Claude assessment
- **Realistic fees leave no opportunity outside 00-USD.** At fees of 10 bp per side or more, R2 contains one opportunity episode, and it is 00-USD. That is consistent with ORC-001 and VANISH-001.
- **The one episode closes too fast for a human.** Its observed exit window was about 1 to 2.6 s. No profitable full-quantity exit survived even a 5 s delay.
- **Under the VANISH-001 rule this would mean manual capture is infeasible.** That rule says manual capture is infeasible if persistence is shorter than human delay. This one episode is roughly an order of magnitude below a 10 s delay. The rule was not frozen and there is only one episode, so this reading is exploratory, not a protocol result.
- **No predictive, anticipatory or economic advantage has been shown** across BB-001 through HALF-LIFE-001.

## Limitations
- One recording, seven decision boundaries and one surviving episode.
- Top-of-book data only, updated only when a trade happens. Book changes between trades and cancellations are unobserved.
- Fees are hypothetical.
- Hindsight entry and exit.
- Analysis definitions were not frozen.
- Not reproduced by Claude.
- All earlier BB and ORC limitations carry forward.

## Holds preserved
- No broker connectivity, account access, credentials, orders, live capital, automatic execution, deployment, runtime adoption or live prospective prediction.
- Tracks A and B are unchanged.
