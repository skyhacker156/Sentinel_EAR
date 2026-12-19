# AR-MINI-002-B-V | HOLD before freeze

Candidate 96655e56e7a4ffdded72fc9f5e0afe8fed927f80 · 19 December 2026

The paired estimands and equal family weights are suitable for the fixed synthetic panel. Retain the generators, grid, budgets and four primary contrasts. Amend the following before adoption.

## 1. Test the pooled mean nulls (§§3–4)

Pairing preserves covariance. It does not justify swapping labels. Checkpoints have different histories and nested promotion opportunities. Deterministic arms were never randomly assigned. Exact sign flips require joint invariance under the proposed independent swaps, for example independent differences symmetric about zero within each stratum. A zero pooled mean allows skew, masses at zero and opposing nonzero family means. None of T1–T4 supplies this invariance.

Drop the flips as confirmatory requirements. If retained, label them sensitivity diagnostics only. Keep paired stratified percentile inference as approximate. Draw independently within each fixed family, reuse each group draw across all arms, checkpoints and FE, then average the five family means equally. Specify PCG64, child zero, family order, linear quantiles and 10,000 replicates. T1/T3 require upper .9875 < 0 and T2/T4 lower .0125 > 0. Bonferroni targets nominal 5% across four tests without requiring independence. It cannot guarantee finite-sample coverage. Flag unexplained degenerate intervals as unresolved. Treat structural identities as exact, including D=B at infinity and D=C at 3.

## 2. Limit attribution (§5)

Make the D interpretation exploratory, conditional on the sealed development choice. Give infinity first precedence and label it “baseline selected on development.” At infinity M20 equals minus the late C gain, so T4 duplicates T3 and D has zero gain by construction. This currently satisfies overlapping labels and provides no evidence of information loss. At 3 there is no change. Otherwise T4 supports an advantage of this selected finite weight over C. A D lower bound ≥ −0.10 pp supports only noninferiority within that tolerance. A D upper bound < 0 implicates only that chosen rule. Report these separately because both improvement versus C and harm versus B can coexist. Failure of T4 proves neither equivalence nor degradation. Remove universal finite-weight and information-loss claims.

## 3. Decisions and risk gates (§§3–5)

After controls, retain crossover with T1+T2+T3 and the C10 gate. T1+T2 with the same gate and T3 failing means “decline confirmed, reversal unresolved.” No reversal-absence claim without a separately prespecified, multiplicity-controlled lower bound excluding negative late gain. Replace DECLINE FALSIFIED with a separate descriptive flag for the 95% lower bound of Δ_C > −0.10 pp. Small genuine declines can meet this margin. Otherwise return INCONCLUSIVE. Report any blocked FE gate explicitly.

Use the .95 quantile of paired bootstrap mean FE differences in fractions, upper ≤ .02 inclusive. This relative C10 gate qualifies the early selection claim only. Report absolute rates and separate observed breaches from uncertain bounds. Do not claim absolute protection, late safety or deployable D recovery. If claiming D20 acceptability require its corresponding gate. Keep risk bounds marginal, distinct from the four-test family. Keep other checkpoints, mechanism diagnostics, practical margin and H1 exploratory.

## 4. Controls and ties (§§2,6)

N1 must pass exact sets and zero gains in every group at all seven checkpoints before proceeding. Common clipping preserves identity. N2 shares c(30) with its future, so raw prefix and final levels are not marginally independent. Conditional on the common curve, independent prefix noise and iid continuation draws support exchangeability of future IDs before tie-breaking. Given fixed retained sets of equal size, expected gains are zero under exchangeable continuous final rankings. Clipping v50 creates endpoint ties and lowest-ID selection can bias the winner. Prefix clipping, discrete features and score ties can also bias retention toward low IDs. The 5% diagnostic is no correction. The .80 FE null needs a uniform winner conditional on retention, or equivalent justification.

Minimal control-only repair for N2: use a precommitted independent uniform random ID order solely for final validation ties, consistently for A and all restricted choices within group. Leave N1 and study arms unchanged outside N2. Require independent groups. Record final boundary ties as well as retention ties per arm, family and checkpoint. Freeze continuation, clipping and noise rules explicitly. Use separate paired group resampling for N2 gains with two-sided tails .003125 and .996875. Prefer exact two-sided binomial FE tests at .00625 per check under the repaired null. Wilson and percentile intervals are approximate. Eight-check Bonferroni tolerates dependence but cannot make approximate intervals exact. D=B implies a structural zero gain, not extra validation. INVALID_PIPELINE halts first, CONTROL_REJECTED permits descriptive reporting only, neither allows rerun.

## 5. H1 transfer (§7)

Freeze H1 draw order, independent noise, clipping, test formula and units. Define transfer of decline only after a qualified confirmation decline. For example use H1 paired two-sided 95% Δ_C bounds and its C10 one-sided FE gate. AGREES if upper < 0 and gate passes. DISAGREES if lower > 0. Otherwise UNRESOLVED, including absent reference decline or failed controls. Report FE failures separately. This assesses direction only, never replication of both checkpoint signs.

## 6. Isolation (§§1–2,9)

Keep disjoint namespaces and development-only test use. Freeze protocol, generator, scoring, calibration arithmetic and tie order before CAL. Restrict each stage to its allowed inputs. Require one irreversible CAL seal covering all seven weights, code, protocol and development manifest before any E1 seed derivation. E1 must verify the externally committed digest, reject missing or changed pins and prohibit recalibration. Reserve a durable single-use marker before generation. Per group, seal all retention lists from independent prefix copies before reading finals or tests. Freeze confirmation decisions before revealing H1. No tuning, substitutions or reruns.

Documentary review only. No implementation, seed generation, calibration, outcome inspection, external acquisition or execution. AR-MINI-001-E1 unchanged. All holds and STOP decisions preserved. Activation NONE.
