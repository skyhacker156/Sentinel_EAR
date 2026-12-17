# BND-004-C — Earliest guaranteed decision under delayed observation (Claude)

Sentinel Labs / Subutai / BND-004 · 16 December 2026 · Independent mathematical audit; theory only. No experiments, implementation, data collection or publication. MINI closed. HFX-001 STOP. Activation NONE.

Dispatch: `BND-004_Claude.txt` on `dispatch/bnd-004-c` at 5e7e309598a6168c625f5775fd5c4be6a20d6761. Audited: `BND-003-A-C_CLAUDE_REVIEW.md` on the same branch.

## 1. Conditions

Notation:

- W_t is the set of complete worlds compatible with H_t. Every message is kept, including corrections.
- O_t is the set of terminal outcomes reached by worlds in W_t.
- Op ⊆ W_t is the set of worlds in which the flight operates.

**Exclusion of E = {gate-out X < D} at receipt time t.** This holds if and only if all three are true:

- **(i) W_t ≠ ∅.** An empty set means the model is contradicted. That is an inconsistency to report, not a vacuous guarantee.
- **(ii) Op ≠ ∅.** If every remaining world is a cancellation, record a cancellation, not an exclusion.
- **(iii) X(w) ≥ D for every w in Op.**

Departure exactly at D satisfies (iii). Condition (iii) is a statement about the infimum, so it holds whether or not the infimum is attained.

**Common optimal action under a fixed loss L(a, o).** Action a* is weakly optimal across W_t if and only if L(a*, o) ≤ L(a, o) for every o in O_t and every action a. It is uniquely optimal if the inequality is strict for every a ≠ a*. Equivalently, O_t lies inside a*'s closed cell (weak) or open cell (unique). Because the quantifier runs over worlds, not over probability laws, this is dominance realization by realization. An empty W_t gives no action, and ties give a set of actions.

**First decision time τ\* = inf{t : condition holds}.**

- **Silence uninformative:** H_t changes only at receipts, so the condition switches at a receipt time. The infimum is attained at that receipt.
- **Silence informative:** this applies under an explicit reporting rule, for example zero latency, so that "no gate-in yet" carries information. Then O_t contracts continuously. For example, "no gate-in by t" gives X ≥ t + τ_min, so τ\* = D − τ_min.
  - For the claim X ≥ D, this time is attained.
  - For a strict claim X > D, the set of decision times is open and τ\* is not attained.

**Persistence.** A guarantee persists if and only if W_{t′} ⊆ W_t for t′ > t. With every message kept, the evidence only grows, so persistence holds. It requires that W_t already included the worlds in which a display is later corrected. If W_t assumed displays were truthful, a later correction empties W and shows the earlier "guarantee" was unsound.

**Terminal outcomes versus current states.** O_t only contracts. The set of possible current states, projected forward, can grow — for example, when a substitute may become ready. Guarantees must be stated on O_t, never extrapolated from the current state.

## 2. Minimal example

Two worlds:

- **w_A:** A is fresh-airborne at 09:55 with a hard 20-minute floor. X ≥ 10:15.
- **w_S:** an eligible substitute S is ready at 10:00. X = 10:00.

Under the floor, only aircraft with gate-in before 09:55 can push back before 10:15, so every candidate substitute must already be on the ground at T.

- **"No spare now"** does not eliminate w_S. Any eligible aircraft on the ground, including one mid-turn for another flight, can be swapped onto F; "spare" is the wrong category.
- **"No eligible aircraft on the ground at 09:55 and none with gate-in before D − τ_min"** excludes every substitute through D. A no-spare report at t is enough in general only when D − t ≤ τ_min and the report reaches through t.
- **Decision time:** τ\* is the receipt time of the last eliminating message. A message about 09:55 received at 09:58 decides at 09:58, not at 09:55. Receipt at or after D is worthless.

**Can favorable observations still leave a hidden intervention?**

- Not if every early-departure mechanism — swap, below-floor turn, status error — has been excluded by the admissible rules or by observation.
- Yes if any such mechanism is excluded only by assumption, or its only trace arrives after D. A passive observer can never rule out an intervention whose evidence comes too late.

## 3. Audit of BND-003-A-C

Three corrections:

1. **Joint minimum.** BND-003-A-C wrote ρ_A = t_obs + d_min + τ_min. A sum of separate minima is only a lower bound: ρ_A ≥ t_obs + d_min + τ_min. Equality needs the minima to be attainable together, for example a minimum turn available at the earliest gate-in. So "aircraft-level holds iff" should read **"if"**. A forecast or published estimated departure certifies nothing.
2. **Overstatement.** BND-003-A-C said that at zero slack, "any uncertainty in the inputs refutes the claim". That is wrong. Stale status and an unverified floor only defeat certification, making the result inconclusive. Refutation needs a demonstrated feasible early departure.
3. **"Substitute-free station at T" is ambiguous.** It must mean no eligible aircraft, spare or otherwise, ready before D, together with the D − t ≤ τ_min condition from §2.

**Result unchanged:** REFUTED UNDER STATED ASSUMPTIONS still rests on c₂, but only if the admissible rules allow an eligible substitute that has not been observed. BND-004 grants exactly that. If the rules limit aircraft to those observed, the verdict becomes inconclusive.

## 4. Closest prior result

Cited from memory and not re-checked:

- **Run-based knowledge** (Fagin, Halpern, Moses and Vardi, *Reasoning About Knowledge*, 1995): an agent knows ¬E at a point if and only if ¬E holds in every run consistent with its local state. Task 1 is exactly this, with local state = H_t, and τ\* is the first time the agent knows.
- **Discrete-event systems:** predictability and prognosis (Genc and Lafortune, 2009) and timed diagnosability (Tripakis, 2002) give conditions and algorithms for finite or timed models. Computing the observer state is a solved, decidable problem for timed automata.
- **Robust decision theory** (Wald) gives the dominance condition in task 2 directly.

**What remains** is a missing input: the admissible rules, the substitute inventory, the reporting latency, and a hard turn floor. It is not a distinct theorem. A negative result is part of this: a passive observer cannot exclude interventions whose evidence arrives after D.

## Strongest counterexample

At 09:55, A is displayed and airborne, and "no spare" is reported. Aircraft B, which turned for another flight, is swapped onto F after T and pushes back at 10:00. Every message is honest, and the flight still departs early.

**Classification: COVERED.** The aviation instance is application only, and it is blocked by missing inputs.
