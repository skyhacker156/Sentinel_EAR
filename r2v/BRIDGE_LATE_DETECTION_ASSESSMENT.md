# How did two foundational BRIDGE defects survive multiple verification rounds?

Author assessment (Claude), 2026-12-19. I authored every BRIDGE design version,
the inherited DSM margin, and most of the review questions. This is therefore an
assessment by the party most implicated, not an independent one.

Each statement is marked **[D]** (documentary: shown by a cited artifact) or
**[S]** (speculation or interpretation). One case. No general claim.

## The two defects

- **D1. False central proposition.** "A median in m's cell implies m is optimal"
  is false for a discrete action menu. B2's TV radius inherits the error.
- **D2. Vacuous population.** With literal definitions, z ≡ 0 for every eligible
  record, while eligibility requires z > 0. In the earlier text, z was
  implicitly ≡ 0 on the eligible set.

## 1. Earliest point each was discoverable

- **D1.** The design (`de5b2ead`) §5 said only "certify action m if it is optimal
  for every conditional law the bridge admits … for B2 when the DSM-001-A sharp
  margin satisfies ε\*(m) > ε" **[D]**.
  - The margin came from DSM-001-A (`5905478e`, `7c7f1ef5`), also my work. Its
    derivations were never independently verified, and DSM closed as STOP **[D]**.
  - D1 was discoverable at `de5b2ead` **in principle**: one would have had to
    open DSM-001-A and test the margin against a discrete menu. In the BRIDGE
    text, the false proposition was first written **explicitly** in C3-3
    (`52b241a6`): "Action m is optimal … exactly when the law's median lies in
    m's cell" **[D]**.
- **D2.** The design §2 defined z = max(0, ℓ_T − s), with ℓ_T a "known lower
  bound" and s "scheduled turn slack", and no formulas for either **[D]**.
  - Discoverable at `de5b2ead` by substituting the obvious definitions. That
    takes two lines of algebra **[D for the algebra; S that the obvious reading
    was the intended one]**.
  - C3-1 (`52b241a6`) added "z > 0" to eligibility, which made the vacuity
    decisive **[D]**.

## 2. Inherited assumptions

- B2 imported the DSM margin as settled. No BRIDGE document records its
  verification status **[D]**: the design cites "DSM-001-A sharp margin" without
  qualification.
- Each correction (C1, C2, C3, C3.1) was framed as "replaces the named sections;
  all else stands" **[D]**. That formula makes inherited text the default and
  never re-opens it.

## 3. Review scope, and apparent versus actual coverage

| Round | What it was asked or scoped to examine | Touched D1? | Touched D2? |
|---|---|---|---|
| Gemini REVISE (`7d3b926d`) | Whole design, open review | Not raised [D] | Not raised [D] |
| Gemini C1 HOLD (`db647ce1`) | "Priority audit — C1-2" [D] | No | No |
| Gemini C2 PASS (`eb1c935a`) | C2-2 correction | No | No |
| Codex C2-V Stage 1 (`5fdfb7b9`) | Nine author-written neutral questions on C2-2 scope, equivalence, multiplicity, verdicts, freeze, strength, acquisition | Near miss: Q5 noted "best-action margin construction … not fully locked" [D] | Near miss: Q1 noted §6 counts and unit-cutoff ambiguity, and blocker 3 asked for ties "especially z=0" [D] |
| Gemini C3 REVISE (`0c6c404d`, non-blinded) | 14 neutral questions, including Q8 "is the interval-inside-cell rule a valid certification criterion" | **Missed**: called the cells "explicit and reproducible" [D] | Not raised [D] |
| Codex C3.1-V Stage 1 (`70d9df69`) | 10 questions, including Q5 "Is the ε\* definition correct for absolute loss" and Q1 "identify any … undefined term" | **Found**, with a counterexample [D] | **Found**, by algebra [D] |

**Apparent coverage was high:** five review rounds, two independent model
families, blind-first in the later rounds. **Actual coverage** of the two defects
was concentrated in the last round, the first whose questions directly targeted
them **[D for the questions; S that question targeting was causal]**.

## 4. Correction-specific tunnel vision

- Every dispatch after the first scoped review to "material blockers",
  "targeted" checks, or the corrected rule **[D]**.
- Each round fixed real inference-level defects, and those fixes were
  verifiable **[D]**.
- **[S]** Fixing visible defects created a sense of progress that kept attention
  on the inference layer.

## 5. Shared blind spots

- **[D]** In the same design state (C3/C3.1), the false optimality sentence was
  explicit. One reviewer (Gemini C3, non-blinded) reviewed it and did not flag
  it. Another (Codex C3.1 Stage 1) flagged it when asked about ε\*.
- **[S]** The author and both reviewers share the habit of treating a median as
  the absolute-loss optimum. That habit is correct for unrestricted actions and
  wrong for a discrete menu. The reviewer that caught it worked a numerical
  example. The other did not.
- This cannot be confirmed from one case.

## 6. Underspecification as protection

- **[D]** D2 lived in undefined terms (ℓ_T, s) from the first design until C3.1
  Stage 1 asked about undefined terms.
- **[D]** D1 lived in an abstract citation ("DSM sharp margin") until C3-3 and
  C3.1-2 wrote it out as a formula.
- **[S]** Reviews of abstract text verify the abstraction. Defects in unstated
  details become reviewable only once they are written down. Each repair round
  made the specification more concrete, and the defects became visible only when
  it was concrete enough.

## 7. Would inexpensive foundational checks have caught them earlier?

- **D2: very likely [S, strong].** Writing ℓ_T and s literally and substituting
  is a two-line exercise that shows z ≤ 0 on the eligible set.
- **D1: plausibly [S, moderate].** A single worked example would not necessarily
  break the rule. It would need a counterexample *attempt*, i.e. a deliberately
  bimodal discrete law. A check list that demands a counterexample attempt for
  the central proposition (SL-GOV-FOUNDATION-001 F1) would likely have reached
  it. An unverified-inheritance flag would have pointed to DSM.
- **Hindsight caveat:** knowing the defects, these checks look obvious. Before,
  the author did not think to perform them.

## 8. Strongest competing explanation

**Ordinary prioritization under explicit scope limits, not a blind spot.** The
defects survived because every dispatch told reviewers to examine only the
corrected sections, at minimum compute.

- When a reviewer was finally asked about the right objects (ε\* correctness,
  undefined terms), it found both defects in one pass.
- On this reading, the process failed by **instruction design**: the author
  wrote the questions and the founder relayed the scope. No reviewer limitation
  is implied.
- Evidence for this reading: the near misses in Codex C2-V **[D]**, and the
  immediate finding once targeted **[D]**.
- Evidence against it: Gemini C3 was asked Q8 directly about the
  interval-in-cell rule, and still missed the optimality error **[D]**.
- **Assessment [S]:** the record supports both. Instruction design is the better
  supported explanation for D2. A combination of scope and a shared habit is the
  better supported explanation for D1.

## 9. What can and cannot be concluded

- **Can [D]:** in this case, apparent verification coverage (rounds, reviewers,
  blinding) exceeded actual coverage of the foundations. The two defects were
  detectable in principle from the first design, and were found when reviewers
  were asked about them.
- **Cannot:** that this is a general property of multi-model review; that
  blind-first or any specific change caused the eventual detection; or that the
  foundation checklist would reliably prevent recurrence.
