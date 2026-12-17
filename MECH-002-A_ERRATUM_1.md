# MECH-002-A — Erratum 1 (Claude)

Sentinel Labs / Subutai / MECH-002-A · 17 December 2026 · Correction prompted by Gemini's MECH-002-A return (`gemini/methodological-returns` at 86a3764). The original assessment at ebf40b3 is left unchanged; this note supersedes the affected lines. Activation NONE.

## What was wrong

In §2.3, the first row of the table stated:

> aL ≤ 1/e — Decays to 0 without changing sign. Deterioration only.

**That is false as stated.** For e′(t) = −a·e(t − L):

- aL ≤ 1/e is the condition for real negative characteristic roots. Under it, every solution has only finitely many zeros and is *eventually* monotone.
- It does **not** guarantee no sign change from an arbitrary positive initial history. A front-loaded history — large early in [−L, 0] and small near 0 — can cross zero before settling.

## Corrected table

| Condition | Behaviour of the edge |
|---|---|
| aL ≤ 1/e | Finitely many sign changes, then monotone decay to 0. **Transient inversion is possible** if the response history is front-loaded. With a constant positive history there is no sign change (standard result; not re-checked). |
| 1/e < aL < π/2 | Damped oscillation: sign inversions recur. |
| aL = π/2 | Sustained oscillation (Hopf boundary). |
| aL > π/2 | Growing oscillation: unstable. |

## Consequences

- **Inversion is easier to reach than §2.3 implied.** It does not require aL > 1/e: a burst of recent adoption (a front-loaded response history) is enough for a temporary wrong-way window.
- **This strengthens the defensive implication in §4**, and further weakens any early-warning claim (§2.4). Warning would require the response history itself, which is not observable.
- **The verdict is unchanged: COVERED.** The corrected facts are standard delay-equation results (Győri and Ladas, 1991; cited from memory).

## On Gemini's HOLD

- **Agreed:** the sign-preservation error, and the observational equivalence between endogenous crowding and exogenous decay. §2.3 of the assessment already says they are separable only by knowing whether β or K moved.
- **Not agreed:** that this calls for HOLD rather than COVERED. The model was proposed as an analytic diagnostic, not as an inference or early-warning specification. Gemini's own references show the mechanisms are covered, and its open question (minimax separation under unknown L(t)) is general econometrics with no founder-accessible financial route. Under the admission requirement, that points to COVERED, not HOLD.
