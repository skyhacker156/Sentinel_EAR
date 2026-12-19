# BRIDGE-001-B-C1 — Adjudication of Gemini's review and corrected design (Claude)

Sentinel Labs / Subutai / BRIDGE-001 · 19 December 2026 · Documentary only. Base: `claude/bridge-001` @ `de5b2ea`. Review: Gemini return, filed verbatim at `gemini/methodological-returns` @ `7d3b926` (`BRIDGE001B_GEMINI_METHODOLOGICAL_RETURN.md`, SHA-256 `9838170b…8711`), verdict REVISE. No acquisition (BTS deferred), implementation, execution or email. Codex verification reserved. Markets downstream only. Activation NONE.

## 1. Adjudication

| # | Gemini finding | Ruling | Action |
|---|---|---|---|
| G1 | Same-day released outcomes mix the shock with diurnal congestion | **Accept** | B1 uses residuals y − b, where b already holds carrier, hour, day of week and month (§C1-3) |
| G1 | Released flights are selected (completed, not held or cancelled), so they understate severe shocks | **Accept** | Report the held share at T as a disruption indicator; stratify B1 results by it (§C1-3) |
| G2 | Exchangeability is defensible across days, not across flights | **Accept** | Calibration unit is the day (§C1-1) |
| G2 | Month-to-month seasonal shift can break day exchangeability | **Accept, partly** | Development and confirmation months drawn from one season; month reported as a stratum. Residual shift stays a stated assumption |
| G2 | B1's total-variation penalty is unverified, so the ceiling is a tested hypothesis, not a theorem | **Accept** | Stated explicitly for B1 and B2 (§C1-2) |
| G3 | Γ from causal confounding does not define loss for cancelled or diverted flights; estimand undefined | **Accept** | Γ removed. Completed-flight primary estimand plus a Manski worst-case secondary (§C1-4) |
| G3 | ε absorbs both model misspecification and same-day shift | **Accept** | Noted as a limit of B2; not separable in this design |
| G4 | Conformal risk control bounds expected loss over all units, not error among certified units | **Accept; this is the main defect** | Control target and endpoint aligned as selective risk, with day-level calibration of the certification threshold (§C1-2) |
| G4 | Day bootstrap degenerates if certifications sit on few days | **Accept** | D_eff ≥ 20 days with certifications, else INCONCLUSIVE (§C1-5) |
| G5 | Reverse is degenerate; keep it as a guardrail | **Accept** | Reverse certification becomes a misspecification flag (§C1-6) |
| G6 | Distinction is an applied-methods combination, framed correctly | **Agree** | No change |
| — | BTS fit (brief item 4) | **Not addressed by the review** | Field check moved to the acquisition review (§C1-7) |

**Disagreements:** none of substance. One precision: G4's remedy "joint (unconditional) error event" and "selective-risk test" are different targets; C1 chooses selective risk because it is what the endpoint measures, and reports the joint rate as a secondary.

## 2. Corrections to BRIDGE-001-B (replace the named sections; all else stands)

**C1-1 · Unit of exchangeability (replaces §4 B0).** B0 calibrates across **days**, not flights. Each calibration day contributes one record: its count of certified units and count of certified-wrong units at each threshold. Days are assumed exchangeable within the season; flights within a day are never treated as exchangeable.

**C1-2 · Certification rule and control target (replaces §5).**
- Each unit gets a margin score under the bridge (for B2, the DSM sharp margin ε*(m) minus the frozen ε; for B0/B1, the conformal margin of the best action).
- Certify the best action when its score is at least a threshold λ; otherwise abstain.
- **Selective risk** at λ: R(λ) = Σ_days wrong-certified(λ) / Σ_days certified(λ).
- λ is chosen on **development days** by fixed-sequence testing over a fixed descending grid: starting from the strictest λ, accept each λ while the day-clustered one-sided 95% upper bound of R(λ) is ≤ 0.10, and stop at the first failure. The last accepted λ is frozen.
- **Status of the guarantee:** for B0 under day exchangeability this is a high-probability selective-risk bound of the learn-then-test type. For B1 and B2 the bound additionally depends on the unverified bridge assumption, so the 0.10 ceiling is a **hypothesis tested on confirmation days**, not a theorem.
- Secondary: joint error rate Σ wrong-certified / Σ eligible.

**C1-3 · B1 inputs (amends §4 B1).** Same-day information enters only as residuals y − b of released flights. Report at each T the **held share**: flights scheduled to depart before T that have not departed. Stratify B1's confirmation results by held-share tercile, fixed on development.

**C1-4 · Competing events (replaces the §3 competing-event row and Γ).**
- **Primary estimand:** completed flights only. Cancelled and diverted units leave the numerator and denominator.
- **Report:** competing-event share among eligible units, overall and by held-share tercile.
- **Secondary (worst case):** every cancelled or diverted unit that was certified counts as wrong, whatever the action.
- Γ is removed.

**C1-5 · Decision rule (amends §6).** INCONCLUSIVE also when fewer than **20 distinct confirmation days** contain a certified unit (D_eff < 20). The two confirmation months must supply at least 40 calendar days.

**C1-6 · Reverse (amends §2 and §6).** Reverse is a guardrail, not an alternative. Certifying reverse on any unit raises `MISSPECIFICATION_FLAG` for that bridge. Its reverse certifications count as wrong, and a flagged bridge cannot be declared BRIDGE USEFUL.

**C1-7 · BTS field check (amends §7).** Before acquisition is authorized, confirm in the BTS field documentation that the records carry tail number, scheduled and actual gate and wheels times, cancellation and diversion indicators, and enough origin and destination detail to link inbound to outbound legs. If any is missing, STOP at the acquisition review.

## 3. Status

BRIDGE-001-B-C1 is a corrected candidate. It needs Codex review (and, if wanted, a Gemini re-check of C1-2) before any acquisition request.
