# MECH-002-A — Endogenous deterioration and inversion among interacting observers (Claude)

Sentinel Labs / Subutai / MECH-002-A · 17 December 2026 · Mathematical and documentary only. No simulation, implementation, data, optimization, broker access or execution. MINI closed. HFX-001 economic STOP. Activation NONE. Literature is cited from memory and not re-checked.

## 1. Smallest tractable model

**Fixed fundamentals.** A public signal x_t predicts value with a constant coefficient: E[v_{t+1} − v_t | x_t] = β·x_t, with β > 0. **β never changes.** There is no exogenous regime.

**Observer classes.** Each class j has:

- delay d_j;
- response k_j, so its order is k_j·x_{t−d_j}, entered when |x| > θ_j;
- learning window L_j;
- for simplicity, a permanent price impact λ per unit of aggregate flow.

**Edge remaining for an observer at delay d.**

A(d) = β − λ·K_{<d}, where K_{<d} = Σ_{j: d_j < d} k_j

Faster observers' impact has already moved the price toward value before a delay-d observer trades. A delay-d observer's expected PnL per unit is k_d·A(d) − c.

**Learning.** Responses adapt to past realized edge: dk/dt = η·e(t − L), with e = β − λK.

The edge then obeys the linear delay equation

e′(t) = −a·e(t − L), with a = λη.

## 2. Answers

**1. When collective action destroys usefulness.** A(d) = 0 when λ·K_{<d} = β. Aggregate response from faster observers fully absorbs the signal. Grossman–Stiglitz: usefulness cannot persist once enough capital trades on it.

**2. When delayed observers become directionally wrong.** A(d) < 0 iff λ·K_{<d} > β. The crowd overshoots: faster observers do not scale their response to the edge that remains, because they cannot see each other's size. The slowest classes are wrong first and most, and a manual observer is the slowest class.

**3. Inversion with no external regime change.** Yes, through delayed learning alone, with β constant. For e′ = −a·e(t − L) (the classical stability result for linear delay equations):

| Condition | Behaviour of the edge |
|---|---|
| aL ≤ 1/e | Decays to 0 without changing sign. Deterioration only. |
| 1/e < aL < π/2 | Damped oscillation. The edge changes sign repeatedly: **endogenous inversion cycles.** |
| aL > π/2 | Growing oscillations: unstable crowding. |

So aggressive learning, strong price impact or a long learning delay alone produce windows in which a previously useful signal predicts the wrong direction.

**This differs from MINI-011.** There the inversion came from an *externally imposed* change in persistence (dwell P120 → P480) in the generator. Here the generator is fixed, and the sign flip is caused by the observers' own aggregate response. The two can be distinguished only by knowing whether β or K moved.

**4. Can a passive outside observer detect approaching deterioration?** Only under assumptions the public tape does not satisfy.

The leading indicator is the share of signal-correlated *signed* flow arriving at short lags, rising over time as a sign of crowding. Estimating it requires:

- (a) knowing which signal x the crowd uses;
- (b) signed flow (Coinbase has it; IEX does not);
- (c) all venues (both data sources cover one venue only);
- (d) λ, which can be estimated from price-on-flow regressions.

The deterioration itself, A(d), can be confirmed only in hindsight, after the remaining drift is realized. This matches BND-005-A part C.

**5. Can identical histories conceal opposite reliability states?** Yes. Two worlds show the same signed buying and the same drift D up to T:

| World | Source of the flow | β | λK | A(d) | What follows |
|---|---|---|---|---|---|
| I | Informed traders | Large | Small | > 0 | Drift continues |
| C | Signal-following crowd | Small | > β | < 0 | Reversal follows |

Up to T, D = β_I·(incorporated share) = λ·K_C — the same number in both worlds. This is MECH-001-A's splitting versus herding again, now as reliability: the same tape, opposite signs of future usefulness.

**6. Smallest model that separates the mechanisms.** Two classes (fast d = 0, slow d = 1) with adaptive k_f under learning delay L, plus the β, λ model above.

It separates:

- **exogenous change** (β or persistence moves, with K constant);
- **endogenous crowding** (K moves, β constant: deterioration if aL ≤ 1/e, inversion if aL > 1/e);
- **delay-specific wrongness** (A(1) < 0 < A(0)).

The model is analytic; no simulation is needed.

**7. Coverage — COVERED.**

- Minority game: crowding drives predictability to zero at a phase transition (Challet and Zhang, 1997; Challet, Marsili and Zhang, 2005).
- Santa Fe artificial market (Arthur et al., 1997).
- Adaptive heterogeneous beliefs producing endogenous cycles and chaos (Brock and Hommes, 1998; Lux and Marchesi, 1999).
- Positive-feedback trading (De Long, Shleifer, Summers and Waldmann, 1990).
- Gradual information plus momentum traders produce overshoot (Hong and Stein, 1999).
- Crowding in unanchored strategies (Stein, 2009).
- Anomaly decay after publication (McLean and Pontiff, 2016).
- The 2007 quant crowding unwind (Khandani and Lo, 2007).
- Informational efficiency (Grossman and Stiglitz, 1980; Kyle, 1985).
- Reflexivity (Soros, informal).
- Delayed-feedback stability: cobweb models and linear delay differential equations (Hayes, 1950).

## 3. Established, unresolved, novel

- **Established:** every mechanism above, including inversion without regime change.
- **Unresolved:** which signals real crowds use and their aggregate size K — neither is observable from public, single-venue, partly unsigned data. Also how to separate world I from world C before the reversal.
- **Potentially novel:** none mathematical. The link from MINI-011 (exogenous) to this model (endogenous) is a useful *diagnostic split*, not a new result.

## 4. Route to founder-accessible financial improvement

The only credible implication is **defensive**:

- a manual, single-venue observer is the slowest class;
- the slowest class is the first to have negative A(d) under crowding;
- so do not ACT at long delay on widely followed public signals.

That is an ABSTAIN rule with no admitted edge. It cannot be validated without data, and HFX-001 forbids economic claims. **No credible route to decision improvement is established.**

## Verdict

**COVERED.**

The mechanisms are established. A credible financial route — the admission requirement — is absent.
