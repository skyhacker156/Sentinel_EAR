# CGD-003 policy and scenario freeze (committed before execution)

Synthetic only. Every value below is fixed before any run. No parameter is tuned on results.

## Accounting (common to all policies)

- **Starting allocation:** $100 trading equity E, $0 withdrawn cash X.
- **No replenishment, borrowing or leverage.** Withdrawn cash X earns 0 and is **never redeposited**.
- **Total wealth:** T = E + X.
- **Trade outcome.** Dollar risk D is set by the policy.
  - Win: E += (b − c)·D.
  - Loss: E −= (1 + c)·D.
  - b = 1.5 throughout; c is the cost in R units.
- **Feasibility cap:** D ≤ E / (1 + c), so a single loss can never push E below 0.
- **Exhaustion:** if E < $10 before a trade, trading halts permanently. Remaining E stays in T. This is the "account exhaustion" event.
- **Horizon:** n = 250 trades. A halted path keeps its state.

## Policies (f = base risk fraction)

| Id | Dollar risk D_t | Withdrawals |
|---|---|---|
| A | f·E | none |
| B | f·E | after any trade leaving E ≥ 125: X += E − 100, E = 100 |
| C | f·E | the first time E ≥ 200: X += 100, E −= 100 (once only) |
| D | f·E, halved (0.5·f·E) while E < 0.90 × running peak of E | none |
| E | f·100 + 2f·max(E − 100, 0) (gains risked at twice the base rate) | none |
| F | f·100 (constant dollars) | none |

All policies use the feasibility cap. For C, the running peak and the policies' state use E after the withdrawal.

## Scenarios (full factorial; none dropped)

| Factor | Levels |
|---|---|
| Accuracy p | 0.35 (negative), 0.40 (zero gross expectancy at b = 1.5), 0.45, 0.50 (positive) |
| Cost c | 0, 0.1R |
| Outcome dependence ρ | 0, 0.2 (lag-1 Markov; stationary p; first outcome Bernoulli(p)) |
| Accuracy uncertainty | none (p_true = p), or p_true ~ Beta(100p, 100(1 − p)) drawn once per path |
| Base fraction f | 2%, 5% (both reported; neither is selected) |

That gives 64 scenarios × 6 policies.

## Common random numbers

- In each scenario, every policy sees the **same** per-path p_true and the **same** uniform draws U[path, t].
- Outcome at t is a win iff U < P(win | previous outcome, p_true).
- Paths: 40,000 per scenario.
- Seed: 20261213 + scenario index (scenarios enumerated in the order p, c, ρ, uncertainty, f).

**One stated limitation.** A halted path stops consuming draws, but its draws are not reassigned, so the pairing is preserved.

## Metrics per policy × scenario

- **Mean and median T at n;** paired mean difference T_policy − T_A, with paired SE.
- **Recovery:** P(T_n ≥ 100). **Impairment:** P(T_n < 75).
- **Exhaustion:** P(halted).
- **Floor touch:** P(T ever ≤ 75).
- **Drawdown:** median and 95th-percentile maximum drawdown of T (peak-to-trough, as a fraction).
- **Exposure:** mean cumulative dollar risk ΣD.
- **Efficiency:** (mean T − 100) / mean ΣD, i.e. profit per dollar risked. This separates real gains from changes in exposure.
- **Withdrawals:** mean X, and the mean trade index at the first withdrawal.
