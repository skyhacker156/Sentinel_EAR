# SL-KNOW-001 — Consolidated institutional knowledge record (Claude)

Sentinel Labs / Subutai / SL-KNOW-001-CONTINUATION · 19 December 2026 · Documentary only.
- Sources: committed records in `Sentinel_EAR` and the Ripeness HFX-001 result commit. No experiment, rerun, acquisition, financial action or public disclosure. Founder authority unchanged. Activation NONE; HFX-001 economic STOP stands.
- **Existing classifications are reproduced verbatim and not changed.** The "index grade" column applies the SL-K E0–E4 scale (Sentinel_Labs `6798b59`, `02_KNOWLEDGE/README.md`) for indexing only; it is advisory and does not override any protocol verdict.
- Category key: **V** verified finding (passed its own gate and was re-derived or independently checked); **N** negative result; **H** hypothesis or interpretation not shown; **U** unresolved question.
- Author disclosure: Claude wrote the MINI-009 to MINI-011 code and assessments, the MARKET-011 audit and MARKET-012 protocol and runner, and the AR-MINI-001 implementation. This record is therefore an author consolidation, not independent review.

## 1. Inventory

| ID | Recorded classification (verbatim) | Primary sources (commit) | Index grade |
|---|---|---|---|
| TRX-001-MINI-009 | 4/4 preregistered predictions SUPPORTED; practical labels PRACTICAL EQUIVALENCE | exec `28c73138`; review `86180df3` | E2 |
| TRX-001-MINI-010 | **SOURCE-WEAK** (preserved; never pooled) | exec `70cf092e`; review `33535168` | E2, no mechanism class |
| TRX-001-MINI-011 | **SIGN-MISMATCH DOMINANT** (sole class, target met); sequence CLOSED, no MINI-012 | exec `45cb8f82`; review `cc2ceeb3` | E2 (author review; downgrade risk noted §3) |
| MARKET-011 | Association only; audit: "Persistence should not be interpreted from MARKET-011 alone" | audit `5bfb616` (`MARKET-011_AUDIT.md`) | E1 |
| MARKET-012 | **INCONCLUSIVE** (D1, D2); RETROSPECTIVE_EXPLORATORY; single-session line CLOSED | protocol/runner `5bfb616`; return `3ce8d3c`; closure PP-001-A | E1 |
| HFX-001 | **STOP**, adopted 2026-12-07 after independent recomputation PASS | Ripeness result `90215c84`; verifier `cc4d75d7`; adoption recorded in `FOUNDER_SITREP.md` | E2 (for the stated scope only) |
| AR-MINI-001 | Protocol `fc996b45`; implementation `885def7e`; E1 record exists but is **not in this repository** | `fc996b45`, `885def7e`, Codex `cb0faf2` | none assignable (§2.5) |

## 2. Findings by study

### 2.1 TRX-001-MINI-009 to MINI-011 (synthetic persistence transfer)
- **V** — A delayed-feedback observer response learned at persistence P120 harms at P480: about 0.2 min MAE (about 4% of baseline), replicated in MINI-009, 010 and 011 on nine fresh seeds (descriptive, not pooled).
- **V** — MINI-011 met SIGN-MISMATCH DOMINANT: reversing the learned response beats removing it (by 0.19–0.20 min, all intervals > 0); realised response scale about −2.4 to −2.9 learned units; marginal matching recovers little (6–9% of harm); refitting the four response coefficients on destination training rows recovers more than half the transfer cost (points about 0.91–0.94).
- **N** — Shrinkage (magnitude) explanation not supported (PS, PM NOT SUPPORTED); marginal/covariate-shift explanation not supported (P5′ NOT SUPPORTED).
- **N** — MINI-010 failed its forward source gate (seed 1 lower bound −0.024); SOURCE-WEAK stands.
- **H** — That the sign mismatch *causes* more than half of the harm. "Dominant" is operational (recovery share), not causal; the P8 consistency check failed in all seeds (remainder 0.04–0.08 vs baseline drift 0.23–0.32).
- **U** — Response vs baseline-drift attribution; anything beyond one generator, fold 0, paired seeds. Prior art (concept shift, local recalibration) makes the phenomenon established; the possible contribution is methodological only.

### 2.2 MARKET-011 (single IEX session, quote disturbance)
- **V (descriptive)** — Within one session, same-side outward quote moves were more frequent in the 1 s after MARKET-008's first recovery than in quiet control windows (C0 delay-0 differences 43.6 pp D1, 50.3 pp D2, as reproduced in MARKET-012).
- **N (methodological)** — The comparison could not support "persistence beyond recovery": quiet-control selection (F1) and first-recovery definition (F2) were material design defects.

### 2.3 MARKET-012 (decay and falsification)
- **V** — MARKET-011 reproduced exactly (D1 397/289/116 and 387/280/107; D2 473/372/134 and 464/366/132).
- **V (descriptive)** — Quiet-control selection inflated the instant effect (delay-0 difference D1 43.6 → 32.7 pp, D2 50.3 → 39.1 pp under C2). The excess decays within seconds (60 s: −3.0 and −4.5 pp). It is mostly one-sided oscillation back to the disturbed price; first recovery held 10 s in exactly one case per detector.
- **N** — No evidence that instability persists beyond observable recovery. Had stable pairs sufficed, the rule would have returned PERSISTENCE_NOT_SUPPORTED.
- **Formal verdict: INCONCLUSIVE**, triggered by too few stable-conditional pairs (a specification error in the stability tolerance, acknowledged, not changed after the fact).
- **U** — Any multi-session, consolidated-quote (NBBO) question; not pursued.

### 2.4 HFX-001 (economic screen, BTC/USD)
- **V** — Under Arm B (cost 52.68 bp = spread 2.675 + 50 bp assumed fees), no horizon passes; required capture 1.87 (1 h), 0.95 (4 h), 0.36 (24 h) on all windows; 0.48, 0.24, 0.101 on the ex-post top decile (pass needs ≤ 0.10). Independently recomputed (verifier `cc4d75d7`, PASS) and adopted.
- **V** — Cost, not the choice among BTC cost models, binds (Arms A and B both STOP; 0 bp passes everywhere).
- **N** — Selector and complexity research on BTC/USD at 1–24 h under this cost is stopped.
- **Limits** — Fragile margin: 24 h top decile missed by about 1% (fee ≤ 49.48 bp would have given NARROW, itself hindsight-selected); fee unverified (PR-7); one 90-day archive; longer holds, intra-window exits and other costs untested. Exposure: BTC/USD absolute-move averages 2026-09-01 to 2026-11-30 must not tune CSL-001.

### 2.5 AR-MINI-001 (synthetic early-trajectory selection)
- **V (implementation only)** — I1-C1 (`885def7e`) corrected Codex AR-MINI-001-V findings (N1 id enforcement, single-use marker, Wilson intervals, timing).
- **U** — The E1 results are not in `Sentinel_EAR`, the Command Center registry or this chat's record. I did not see them and record **no** AR-MINI-001 finding.
- **H** — The question carried into AR-MINI-002 ("does trajectory-aware ranking help early and hurt later?") is a hypothesis; the AR-MINI-002 protocol was written without sight of E1 results.
- **Action for founder** — commit the E1 aggregate (hashed) to `Sentinel_EAR` so it can be indexed; until then AR-MINI-001 findings are unindexed.

## 3. Reusable methodologies

| Method | Where proven | Reuse condition |
|---|---|---|
| Preregistration pushed before execution; one launch; no-rerun ledger | MINI-009–011; HFX-001 | Freeze by SHA-256 before seed derivation |
| Control-gated precedence: deterministic identity control (N1) first, halt on failure; statistical null control (N2) before verdict | MINI-010/011; AR-MINI-001/002 | Validator must check exact structure (count, checkpoints, arm set, ids), not just agreement |
| Deployable-arm decomposition (remove / reverse / local recalibrate) separated from retrospective diagnostics | MINI-010/011 | Keep retrospective quantities out of remedy claims |
| Reproduction gate (C0) before new comparisons | MARKET-012 | Reproduce the prior result exactly on the same input first |
| Matched controls on prior activity (C2) plus standardized-difference balance | MARKET-012 | Report unmatched cases and their features |
| Cost-before-signal screen (required capture vs cost) | HFX-001 | Run before any selector research on a cost-bound market |
| Independent pinned verification before a single launch; digest-bound seals; single-use markers | MINI-011; AR-MINI-002 | Markers are per machine; the founder no-rerun rule still binds |
| Practical-equivalence margin fixed before the study and scaled to the construct | lesson from MINI-009 | Never inherit a margin from another construct |

## 4. Documented failure mechanisms

1. **Inherited margin** — δ = 0.5 min carried from BOS delay made "practical equivalence" near-certain (MINI-009). Margin must be construct-specific.
2. **Thin source gate / second attempt** — MINI-011 obtained the class only after MINI-010 failed the source gate; the gate fails roughly one run in three on the record.
3. **Recovery mistaken for attribution** — high refit recovery absorbed non-target drift (P8 failed).
4. **Quiet-control selection bias** — selecting controls with no recent instability manufactured about a quarter of MARKET-011's instant effect.
5. **Event-definition error** — a single-update "first recovery" measured within-episode oscillation, not post-recovery behaviour.
6. **Over-strict conditioning** — MARKET-012's stability tolerance excluded nearly all pairs by 5 s, forcing INCONCLUSIVE.
7. **Cost dominance** — at short horizons, modeled cost exceeds the average move (HFX-001); the same reading recurs in REV-001 and ABS-001-A.
8. **Recurrent incomplete N1 validator** — accepted wrong structures in AR-MINI-001 (ids not enforced; Codex `cb0faf2`) and again in AR-MINI-002 I1 (missing arm accepted). The defect class recurred across two implementations.
9. **Seed-label drift** — AR-MINI-002 I1 used `N1_30` instead of the protocol's `N1-30`, which would have changed control seeds; caught at C1.
10. **Diagnostics before verdict** — AR-MINI-002 C1 builds N1 diagnostics before writing INVALID_PIPELINE; a malformed N1 can crash first (open, per the Command Center registry).
11. **Floating-point boundary** — an inclusive threshold tested on a float quantile can reject exact equality (AR-MINI-002 C1, open).
12. **Authenticity of inputs** — a manifest that hashes outputs (retention seals) does not authenticate the inputs that produced them (AR-MINI-002 C1, open).
13. **Missing inputs at preflight** — MINI-011 preflight refused on absent inherited files; safe only because the pin check ran before any seed was claimed.

## 5. Open items carried

- AR-MINI-002: HOLD; three implementation blockers (failure mechanisms 10–12) require a fixture-only correction and independent verification; CAL blocked and not authorized.
- AR-001: LCBench licence HOLD.
- AR-MINI-001: E1 aggregate not committed (§2.5).
- MINI research note: founder decision; would need a proper literature search and honest reporting of MINI-010.
