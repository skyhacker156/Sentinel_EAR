# TRX-001-MINI-010-P-C1 — Delta against ba38f677d975d28e090185463bdaa2727e3db912

Design amendment only. No implementation, no execution. Full amended protocol: `PLAN.md` in this directory. HFX-001 STOP preserved. Activation NONE.

## Adopted as instructed
| Item | Where |
|---|---|
| Primary practical margin 0.5 min (decisive for practical labels) | §4 |
| Secondary margin 0.10 min, **exploratory**: separate `exploratory` block, never enters a prediction, control, gate or verdict (it was formerly used in P5, P8 and the share guard, all removed) | §4, §7 |
| Three fresh seeds, P120 and P480 only | §2 |
| s\* and Q as isolated retrospective diagnostics | §3.1, §3.2 |

## Resolutions
1. **Control failures override everything.** Nine mandatory controls (C1 to C9, no tiers, forward and reverse alike). Fixed precedence: EVIDENCE-HOLD, then CONTROL-FAILED, then SOURCE-WEAK or SOURCE-UNCONFIRMED, then PREMISE-NOT-REPLICATED, and only then a mechanism class. A failure at any step means nothing positive is issued, even when the predictions would support a class (§2.1, §7.2). Fixture F5 injects each control failure into a planted sign-reversal and requires CONTROL-FAILED (§8).
2. **Prediction rules reconciled with inherited verdicts.** Every prediction is an oriented quantity decided by the inherited MINI-009 rule only: SUPPORTED (all seeds, lower bound > 0), NOT SUPPORTED (any seed, upper bound < 0), MIXED/UNRESOLVED (anything else). The earlier "falsified if the interval includes 0", point-estimate and "in any seed" rules were removed. Share and fraction thresholds became linear forms (for example, Share > 0.5 is Gain_D − Rem > 0), so they use the shared bootstrap. Mechanism classes are conjunctions of those outcomes with an exhaustive rule: one class, none (UNRESOLVED-MECHANISM, with subtypes LAYER-DISAGREEMENT, REJECTIONS-PRESENT, UNDERPOWERED) or several (COMPOSITE; the only possible overlap is MAGNITUDE with OTHER-PIPELINE). An interval that merely includes 0 is never a rejection. A truth-table test of the classifier is required before execution (§7, §8).
3. **Source confirmation preserved.** MINI-009's `source_pattern` verbatim: benefit lower bound > 0 and negative raw Spearman in all 3 seeds (forward), with the mirror for the reverse direction (benefit lower bound > 0, positive Spearman). WEAK and UNCONFIRMED both stop classification, with their labels recorded (§2.2). **Risk disclosed:** MINI-009's forward lower bounds were only +0.008, +0.010 and +0.023 min, so there is roughly a one-in-three chance (rough calculation, assumptions in §2.2) that a fresh seed returns WEAK and voids the run. That outcome is informative, costs about 9 minutes, and any follow-up needs separate authorization.
4. **Retrospective diagnostics separated from deployable interventions.** Three classes (DEPLOYABLE A to D; NULL CONTROL Z; RETROSPECTIVE s\*, ladder, Q) with stated information sets. One-way data flow, three separate evidence sections, an isolation challenge (control C8: arms byte-identical when diagnostics are deleted or perturbed), and no remedy claims from diagnostics. Predictions carry layer tags. A class resting only on a retrospective prediction (MARGINAL-SHIFT) is labelled RETROSPECTIVE-ONLY, and disagreement between layers is classified UNRESOLVED-MECHANISM (§3, §7).

## Other changes
- The former P9 (source-world arm behaviour) is now control C5, failing only on a clear contradiction. The MAE ordering C < B < A is descriptive, not a prediction.
- Fixtures extended from F1–F4 to F1–F7 (F1 and F4 now return PREMISE-NOT-REPLICATED or an INFORMATION-SHIFTED gate; added control override, source override and power cases).
- Compute estimate and ceilings unchanged (about 530 s, 1,200 s budget): no new fits.

## Not changed
Arm definitions A to E, Z and the retrospective s\* and Q, the hypotheses, seeds' labelling scheme, leakage design, the generator and pipeline, and all MINI-009 holds.
