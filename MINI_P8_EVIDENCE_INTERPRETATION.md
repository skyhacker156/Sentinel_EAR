# MINI-011 — P8 consistency failure: documentary interpretation

Claude, 2026-12-19. Founder dispatch SUBUTAI — MINI EVIDENCE INTERPRETATION
(portfolio reference `08f504c5`).

- **Scope.** Documentary reading of pinned evidence only: no recomputation, rerun,
  new hypothesis or manuscript change.
- **Authorship.** Claude designed and implemented MINI-010 and MINI-011 and wrote
  their reviews, so this is an author reading. The independent elements are
  Codex's verification (`a1b0bc72`, `527c7d9a`) and pinned execution (`70cf092e`,
  `45cb8f82`).
- Activation NONE.

## 1. Definition and purpose of P8

**Governing protocol:** MINI-010-P-C1 (`194c1706`, `trx001_mini010_p_c1/PLAN.md`
§7.1), inherited unchanged by MINI-011-P (`250d9838`).

> **P8 consistency check:** Rem ≈ baseline_shift (H_F − H_M). Two-sided,
> exploratory (δ₂ block only).

| Symbol | Definition (§4) |
|---|---|
| Rem | MAE_D − R_M: the error left after arm D (refit only the four RH coefficients on destination training rows), relative to the fully matched pipeline |
| baseline_shift | H_F − H_M: how much the observer-free baseline itself loses under transfer |

**Purpose.** If the learned response and the rest of the pipeline were
separable, the part of the transfer cost that D does not recover (Rem) should
equal the non-response drift, measured independently as baseline_shift. P8
tests whether D's recovery can be read as recovering the *response* share alone.

**Earlier version.** The pre-amendment plan (`ba38f677`) used the label P8 for a
different check, a shift in the relationship decomposition. In C1, that check
became informational prediction P6. Only the C1 definition governs.

## 2. Prospective status

- Fixed before MINI-010 and MINI-011 execution (C1 at 21:58, executions at 22:54
  and 23:28 on 15 December).
- Labelled **informational and exploratory**: "reported, never used by any
  verdict". It is not a component of any class, control or gate.
- So its failure is a **prospectively anticipated diagnostic outcome**, not a
  failed verdict condition.

## 3. Observed values and failure criterion

MINI-011 terminal record (`45cb8f82`, `trx001_mini011_e/run/terminal.json`). Values
are in minutes, with 95% intervals.

| Seed | Rem | baseline_shift | Rem − baseline_shift |
|---|---|---|---|
| 1 | 0.051 [0.018, 0.087] | 0.265 [0.207, 0.322] | −0.214 [−0.263, −0.162] |
| 2 | 0.059 [0.022, 0.097] | 0.230 [0.170, 0.287] | −0.171 [−0.216, −0.121] |
| 3 | 0.043 [0.003, 0.087] | 0.244 [0.139, 0.347] | −0.201 [−0.275, −0.124] |

- **Criterion.** "≈" means the difference should lie inside ±δ₂ (exploratory
  margin 0.10 min).
- **Result.** Every interval lies entirely below −0.10, so P8 fails in all
  seeds. The record labels the difference "PRACTICAL DETERIORATION" at the
  exploratory margin. MINI-010 failed the same way (`70cf092e`; Rem 0.04–0.08 vs
  0.25–0.32; MINI-010-R §4).
- **Diagnosis in the reviews** (MINI-010-R `33535168` §4; MINI-011-R `cc2ceeb3`
  §4.1):
  - Refitting the four RH coefficients absorbs most of the non-RH drift too,
    because RH is correlated with the baseline residual (ρ ≈ 0.31–0.35).
  - D ends 0.14–0.16 min **below** the matched observer-free baseline.
  - The recorded joint-fit coupling is −0.06 to −0.09 min.

## 4. Effect on the measured reversal advantage and on its causal interpretation

| Quantity | Type | Affected by P8? |
|---|---|---|
| Harm, 0.20–0.24 min (P0) | Directly measured, deployable | **No** |
| Gain_B (remove), 0.27–0.31; Gain_C (reverse), 0.46–0.51; reverse − remove, 0.19–0.20, all intervals > 0 (MINI-011-R §2) | Directly measured, deployable. Arms B and C change only the RH term against frozen A | **No.** The advantage is a measured MAE difference between two deployable arms |
| Gain_D, 0.57–0.63; P4a (refit recovers > half of Total) SUPPORTED; recovered share ≈ 0.91–0.94 | Directly measured *recovery* | Recovery **no**. Interpreting it as the *response's share* of the harm: **yes, invalidated** |
| SIGN-MISMATCH DOMINANT class | Operational conjunction: P1, P2, P3, P4a, P5 SUPPORTED, no other class | The label stands as defined. Its natural reading, that the sign mismatch causes most of the harm, is **not supported** |
| s\* ≈ −2.4 to −2.9 (P1) | **Retrospective** diagnostic (uses destination test labels) | Not tested by P8. But s\* is fitted to residuals that also contain baseline drift correlated with RH, so it cannot be cleanly attributed to the response |

## 5. Can learned-response inversion be distinguished from baseline drift?

**Not with the existing evidence.**

- **Against marginal or covariate shift.** P5 is SUPPORTED and P5′ NOT
  SUPPORTED: marginal matching removes only 6–9% of the harm. The informational
  decomposition (P6) assigns 0.30–0.34 min to the relationship and 0.01–0.02 to
  the marginal (MINI-011-R §4.3).
- **Against shrinkage.** PS and PM are NOT SUPPORTED.
- **Not separated.** The response-relationship change is not separated from
  other-pipeline (baseline) drift. P8's failure shows that the deployable
  decomposition entangles them through the joint fit (H1 and H2 in the protocol).
  MINI-010-R §8 rates "RH recalibration is the cause, other drift is minor" as
  **not admissible**.

## 6. Classification of claims

- **Directly measured:**
  - transfer harm;
  - the gains from removing, reversing and refitting;
  - reversal exceeding removal;
  - small recovery from marginal matching;
  - Rem much smaller than baseline_shift.
- **Mechanistic explanations supported within the design:**
  - a relationship change, not a marginal one (P5, P6);
  - a sign change, not shrinkage (PS, PM);
  - the source-world response is correct where trained (C5: s\* 0.96–1.10).
  - These are partly retrospective.
- **Unsupported interpretations:**
  - "the sign mismatch causes most of the harm";
  - "recalibrating the response repairs the response's damage";
  - any generalization beyond this generator, fold 0 and these seeds;
  - any practical significance (effects inside the 0.5 min margin).
- **Unidentified quantities:**
  - the share of transfer harm attributable to the learned response versus
    baseline drift;
  - why D outperforms the matched observer-free baseline;
  - why recovery exceeds the design's non-binding expectation (0.55–0.75).

## 7. Strongest defensible statement of what MINI-011 established

> In one synthetic generator (fold 0, three fresh paired seeds, pinned execution,
> all nine controls passing, both source directions confirmed), a frozen
> pipeline trained at persistence P120 had 0.20–0.24 min higher error at P480.
> Among deployable remedies:
> - removing the learned response reduced that cost;
> - reversing it reduced it further, by 0.19–0.20 min, with every interval
>   above zero;
> - refitting only the four response coefficients recovered more than half of
>   the total transfer cost;
> - matching the input marginal recovered little.
>
> Retrospective diagnostics show a destination relationship opposite in sign to,
> and larger than, the learned one. These recoveries **cannot be apportioned
> between the learned response and correlated baseline drift**: the
> preregistered exploratory consistency check P8 failed in every seed. The
> SIGN-MISMATCH DOMINANT label is the protocol's operational classification,
> obtained on a second attempt after MINI-010 was SOURCE-WEAK. It is not a causal
> attribution, and the phenomenon itself is a known form of concept shift.

## 8. Manuscript assertions needing qualification (frozen candidate `b192d696`; for a later revision, not applied)

1. **§1.2, the MINI-011 bullet** ("met its single target, SIGN-MISMATCH
   DOMINANT"). Add: an operational class, not causal attribution; P8 failed in
   all seeds.
2. **§10.1** ("a replicated instance of concept shift … transfers with a reversed
   relationship").
   - *Replicated* applies to the transfer harm (nine seeds), not to the
     mechanism class, which was obtained once.
   - The reversed-relationship reading rests partly on retrospective diagnostics
     and is not separated from baseline drift.
3. **Appendix B glossary, SIGN-MISMATCH DOMINANT: incorrect as written.**
   - It defines the class as "reversing the learned response's sign recovers more
     of the transfer cost than removing it". The protocol class is P1, P2, P3,
     P4a and P5 SUPPORTED, with no other class qualifying.
   - "Dominant" refers to P4a (the response refit recovers more than half of the
     total cost).
   - Reversal-beats-removal (PM) is reported but is not a class condition; it is
     used only by the MAGNITUDE class.
   - Needs correction.
4. **Claims ledger L24** ("known phenomenon (concept shift)"). Keep, adding that
   attribution between response and drift is unidentified (P8).
5. **SL-KNOW-001 consolidation §2.1** quotes "remainder 0.04–0.08 vs baseline
   drift 0.23–0.32". That merges the MINI-010 and MINI-011 ranges. The MINI-011
   values are 0.04–0.06 and 0.23–0.27. This is a minor accuracy note for that
   record, not the manuscript.

## Evidence references

- MINI-010-P-C1 `194c17066cc6991d4f6f69a8fccfecdf4d0a5121`
- MINI-011-P `250d9838561869f3cb022cf247c543d7a229a694`
- MINI-010-E `70cf092eab2b3c3cd060c6f0b9862d10c4fb006f`; MINI-010-R `33535168363a0f4f68441ff2d6bc2664f480d309`
- MINI-011-E `45cb8f82449c4b17fb0ac99e790789fb10e7f39b`; MINI-011-R `cc2ceeb3dbd8e5145161b75a7fdafcb8e2e6213b`
- Codex verification `a1b0bc72d4164ce2dc7f8fcea87e6805503ff43d`, `527c7d9afe2539805f495cd35b8880b006cbc4eb`
