# SYNTHESIS-001-A — Cross-campaign assessment (Claude)

Sentinel Labs / Subutai · 22 December 2026. Retrospective and analytical only. Activation NONE.

**Verdict: three connections survive. There is no new phenomenon.**
Each connection is an exact mathematical equivalence between results that were
recorded separately. Each is also established theory. No unresolved question came
out of any of them, so I recommend **no follow-on campaign**.

The useful output is corrections to our own record:
1. In MINI-010 and MINI-011, "scale is negative", "reversal helps" and "removal
   helps" are one finding, not three (§2).
2. The step that stopped BRIDGE-001-B was already present, harmlessly, in
   OBS-002-C (§2).
3. BND-002 already contained the condition BRIDGE's certificate lacked (§4).
4. FQ-002-B Lemma 2 is wrong as stated and is corrected here (§6).

## 1. Basis and limits
- **Read:** the priority records listed in §7. No branch audit was done.
- **Arithmetic:** `check.py` reads preserved MINI-010/011 records and evaluates
  closed forms. No rerun, seed or fit. All assertions pass.
- **Conflict of interest:** I wrote most of the source assessments, the MINI-010/011
  code and this synthesis. The propositions below are author work, unverified.
- **Literature:** three searches and one partly read paper. Sources marked
  *(memory)* were not retrieved.

| Input | Evidence class |
|---|---|
| MINI-011 contrasts, s\* and intervals | **Verified:** recomputed by Codex from the preserved rows (MINI-REP-001) |
| MINI-010 numbers | Recorded result, SOURCE-WEAK: descriptive only |
| BRIDGE false-optimality counterexample | **Verified:** found by Codex, reproduced by the author |
| BND-002 thresholds, OBS-001, OBS-002, AR-MINI, FQ-001, FQ-002 | Author derivations. I re-derived the results used here. No non-author check |
| BND-003 swap example | Claude and Gemini separately found that a hidden swap defeats the claim. Their verdicts differ (REFUTED under stated assumptions; UNRESOLVED) |
| MARKET-012 decay | Exploratory: one session, protocol verdict INCONCLUSIVE |
| AR-MINI-001 crossover | Unsupported in Git: E1 numbers were never committed |

## 2. Connection 1 — One convex curve decides retain, remove or reverse
**Joins:** TRX-MINI, OBS-001/002, BND-002, BRIDGE B2, AR-MINI.

**Exact relationship.** Let R be the baseline's residual, g the learned
correction, and s the scale applied to it. Let φ(s) = E|R − s·g| and W = E|g|. Let
q = R/g, averaged with weights |g|. For a < c, let C be the weighted mean of
q clipped to [a, c]. Then

φ(c) − φ(a) = W·[(c − a) − 2(C − a)], so **c beats a exactly when C > (a + c)/2.**

*Proof.* |r − c| − |r − a| = (c − a) − 2(clip(r, a, c) − a) for every r. Scale by |g|
and average. ∎

- φ is convex. If its minimiser s\* is at or below a, then a is at least as good as
  c, **whatever the distribution**.
- If s\* lies between a and c, s\* does not decide the order. C does.
- Under squared loss, C is replaced by the least-squares slope, and the midpoint
  rule then applies to the slope itself.

| Record | Same formula with |
|---|---|
| TRX-MINI arms A, B, C | s = 1, 0, −1 and g = the frozen response |
| OBS-001 minimal pair | q = +1 in one world, −1 in the other |
| BND-002 midpoints 55 and 65 | b = 60, g = 10, s = ±1/2 |
| BRIDGE counterexample | q = 0.4 (probability 0.51) or 1.0 (0.49): median 0.4, but C = 0.694 > 1/2 |
| AR-MINI "helps iff 0 < β < 2β\*" | Squared loss, a = 0, c = β |

**Supporting evidence.** The identity holds on the preserved MINI-011 rows to
2 × 10⁻¹⁵, and C gives the better action in all 18 comparisons, as it must. All six
recorded MAE ladders are convex.

**What the separate campaigns did not show**
- **P1, P2 and P3 are nested.** s\* < 0 always implies that removal is at least as
  good as retaining (P3). s\* ≤ −1 also implies P2, and that reversal is at least as
  good as removal. In all six seeds the s\* interval ends below −2.09, on the same
  resampled days. P2 and P3 therefore followed from P1, up to ties and percentile
  rounding. The five class conditions carry three separate facts: where the
  minimum sits, P4a (recalibration) and P5 (marginal matching).
  - The classification stands. R4 does not claim the predictions are independent,
    so I see no material defect under its stopping rule.
  - The MINI-010 plan calls its three evidence lines independent. They overlap: s\*
    appears in two of them, and it fixes arm C's sign.
- **OBS-002-C and BRIDGE B2 made the same false step.** Both judged an action by
  where a *median* falls relative to a midpoint. OBS-001's ±1/2 rule assumes
  symmetric errors. OBS-002-C applied it to s\*, which is a weighted median, without
  that assumption. Its conclusion survives because s\* lies far below −1. BRIDGE had
  no such slack, and B2 failed.
  - On real rows the two rules differ once in 18, in a near-tie (reverse direction,
    seed 1: s\* −0.499, C −0.502). The defect matters in principle, not in MINI-011.

**Closest established theory.** Convex risk and weighted-median regression.
[Song and Ding (2026)](https://arxiv.org/abs/2611.04116) give the squared-loss
version, with separate signed and shrinkage-only scaling. The part I read covers
squared loss only.

**Possible unresolved distinction.** None mathematical. How a protocol should
count nested predictions is a known multiple-testing issue *(memory)*.

**Counterexamples to stretching it**
- **AR-MINI's real scorer is outside it.** That scorer ranks and keeps the top k.
  `check.py` part D gives three configurations where a trend weight lowers squared
  error and still drops the winner.
- **Harm does not need a sign reversal.** Under squared loss, retaining is worse than
  removing once the slope falls below 1/2. "Sign reversal" and "crossover" are different events.

**Strongest reason to reject.** It is a two-line identity about the loss, not a
shared mechanism. It does not say *why* the optimum moved. In TRX the cause is feedback
lag against state dwell time. In BRIDGE nothing moved at all.

## 3. Connection 2 — Identical evidence forces a fixed average loss
**Joins:** OBS-001, BND-002 §1, BND-003, AR-MINI prefixes, FQ-001 §6, FQ-002
Lemma 2 (corrected).

**Exact relationship.** Take n worlds whose observable data have laws P₁…P_n, any
reference law P₀, and losses L_i in [0, B]. For every rule δ, randomized or not,

average of E_i[L_i(δ)] ≥ min_a (average of L_i(a)) − B·(average TV(P_i, P₀)).

*Proof.* Moving from P_i to P₀ changes an expectation by at most B·TV. Under P₀ the
data are the same in every world, so no rule beats the best fixed action. ∎

| Record | Loss | Result when the worlds look identical |
|---|---|---|
| OBS-001 | Units of \|z\|, worlds A and B | Average is 1 for every action, so worst case ≥ 1 |
| BND-003 | Abstain if safe, or certify if early | Certification rate is the same in both worlds |
| AR-MINI | Winner not among the k kept, n worlds | Success ≤ k/n + average TV |
| FQ-002 Lemma 2 | Wrong answer under f or f′ | The two success rates sum to at most 1 |

**Supporting evidence.** The original derivations, re-derived here. BND-003's
swap ambiguity has the strongest support, because Gemini also found it.

**Closest established theory.** Le Cam's two-point method and Fano's method.
[These lecture notes](https://web.stanford.edu/class/ee378c/lecture7_annotated.pdf)
present them as reductions to testing two, or more than two, hypotheses. For
undetermined optima: partial identification (Manski, *memory*).

**Possible unresolved distinction.** How quickly TV grows as outcomes are released,
which is OBS-002's open question. That is a sample-size calculation for one
generator, not a new problem.

**Counterexamples to stretching it**
- **BRIDGE B2 failed with the law fully known.** Missing information was not the cause.
- **MINI-011's harm was largely recoverable.** Refitting on destination training rows
  recovered about 91% to 93% of the transfer cost (point values). The information existed.

**Strongest reason to reject.** It is a textbook bound. Listing instances of it is
classification, not discovery.

## 4. Connection 3 — Probably right is not the same as lower expected loss
**Joins:** BND-002's fallible link, BRIDGE's certificate, FQ-001 Proposition 4.

**Exact relationship.** Let d be the rival's loss minus the chosen action's loss.
Suppose d ≥ μ ≥ 0 with probability at least 1 − δ, and d ≥ −R always. Then

E[d] ≥ (1 − δ)μ − δR, which is positive when **δ < μ/(μ + R).**

*Proof.* Split the expectation. A two-point law attains the bound, so the threshold
is sharp whenever such a law is allowed. ∎

| Record | μ and R | What follows |
|---|---|---|
| BND-002 against 60, 10 ≤ K < 15 | μ = 30 − 2K, R = 10 | (15 − K)/(20 − K), its published threshold |
| BND-002 against 50, 10 ≤ K < 15 | μ = 40 − 2K, R = 20 | (2L − 120)/(2L − 100), its published threshold |
| FQ-001 Proposition 4 | μ = 0 | Expected regret ≤ δR, and nothing about optimality |
| BRIDGE counterexample | μ = 2, R = 10, δ = 0.49 | Threshold 0.167 is exceeded. E[d] = −3.88, exactly the bound |

**What the separate campaigns did not show.** BRIDGE's B0/B1 rule certifies "this
action wins the realized outcome". That bounds average regret. It does not show the
action has the lowest expected loss, because μ falls to 0 at the cell edge. BND-002
had derived the missing condition three days earlier. At a 10% error rate the
interval would have to sit more than z/18 inside the cell, with 10% holding
**conditionally** on what the rule sees. Conformal coverage is only marginal. This
does not reopen BRIDGE: its empty population and near-forced decision remain.

**Supporting evidence.** `check.py` part C reproduces BND-002's thresholds and Codex's
BRIDGE figures.

**Closest established theory.** Robust Bayes with ε-contamination classes
([Berger and Berliner 1986](https://projecteuclid.org/euclid.aos/1176349933)), and
Γ-minimax.

**Possible unresolved distinction.** None mathematical. Whether δ can be bounded from
real data is empirical, and is the same question DSM-001 ended on.

**Counterexamples to stretching it**
- **The converse fails.** With Y = ±100 at 0.45 each and Y = 0 at 0.10, removal has the
  lowest expected loss and wins only 10% of the time (BRIDGE STOP assessment §1).
- **It is not DSM-001's margin.** Take R = 10. If d is always 2, both thresholds are
  1/6. If d is 2 or 10 with equal probability, this one stays 1/6 while DSM-001's
  radius is 0.30.

**Strongest reason to reject.** It is a one-line worst-case average, and BND-002
already had it. The new part is only noticing that BRIDGE needed it.

## 5. Unifications tested and rejected
| Proposed link | Why it fails |
|---|---|
| **MARKET-012 decay = TRX persistence effect** | Different quantities. MARKET measures how often a quote moves outward, compared with matched controls. TRX's sign follows a correlation at a fixed lag. MARKET has no action, loss or threshold to cross. At 60 s only one of six control comparisons excludes zero on the negative side, and it uses the quiet controls already found to bias MARKET-011. OBS-002 showed that the sign depends on dwell shape, which MARKET never measured |
| **AR-MINI crossover = TRX sign reversal** | A crossover needs the best coefficient to fall below half the weight used. It does not need a reversal. No crossover is confirmed in Git |
| **FQ-002 single-reasoner simulation = Connection 2** | The simulation argument is about computing cost with full information. Connection 2 is about missing information |
| **All three connections are one** | Each asks whether E[d] > 0: under one law, under several laws with the same data, or under a contaminated law. That common frame is robust decision theory, which DSM-001 examined and stopped |

**MARKET therefore joins no connection.**

## 6. Corrections to earlier returns (originals unchanged)
1. **FQ-002-B Lemma 2 is false as stated.** It said the aggregator "errs or abstains
   on every x in E". An aggregator that flips unanimous answers can be right on E.
   *Correct statement:* it cannot be reliably right on E under both f and f′, because
   the two success probabilities sum to at most 1. **The FQ-002 STOP is unaffected.**
2. **FQ-002-B Lemma 3:** delete "and ≤ s if the checker is perfectly sound". Perfect
   soundness means s = 0 and no false acceptance. The k·s bound stands.
3. **OBS-002-C §4:** its use of ±1/2 for s\* needs symmetric errors. The conclusion
   stands for a different reason (§2).

## 7. Sources
| Record | Commit |
|---|---|
| MINI-010-E, MINI-011-E, MINI-REP-001 | `70cf092e`, `45cb8f82`, `e12af8f9` |
| MINI-010 and MINI-011 protocols and code | `3f2cb4cd` |
| MINI-010-R, MINI-011-R | `33535168`, `cc2ceeb3` |
| OBS-001, 002, 003 | `claude/obs-001-c`, `claude/obs-002-c`, `claude/obs-003-c` |
| BND-002 to 005 and closeout; Gemini BND-003-A | `claude/bnd-002-c`, `claude/bnd-003-a-c`, `claude/bnd-004-c`, `claude/bnd-005-a`, `dispatch/app-001-c`; `gemini/methodological-returns` |
| BRIDGE Stage 1, STOP, closeout | `70d9df69`, `a5616a62`, `a469d7cb` |
| DSM-001-A and C1 | `5905478e`, `7c7f1ef5` |
| MARKET-012-E | `3ce8d3c1` |
| AR-MINI-FOUNDATIONS-002, FQ-001-B, FQ-002-B | `638c1ae2`, `9b2cc497`, `1cefccb6` |
| Methods note R4 and Codex R4-V PASS | `4668a9e1`, `07f56db4` |

## 8. Recommended disposition (founder decision)
- **Record the three connections as internal theory notes.** Claim no novelty.
- **Open nothing new.** All STOP conditions are preserved.
- **Do not reopen R4 for §2.** If it is ever reopened for a material defect, one
  sentence could say that P2 and P3 follow from the observed P1.
