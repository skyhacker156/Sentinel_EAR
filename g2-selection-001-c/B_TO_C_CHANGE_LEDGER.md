# MARKET-COUNTERPOSITION-001 · B-to-C change ledger

B: `60ff3d4c7faca1ebcc109f6b233c6e90403c919a` · HOLD: `baf91f100d7d51792d0c9e3200b640f58bbc761c` · 24 December 2026.
No data seen, nothing executed. Full text diff: `git diff --no-index g2-selection-001 g2-selection-001-c`.

## Changes

| # | Dispatch item | File | B | C |
|---|---|---|---|---|
| 1 | 1 Population | 2 | P over "breakouts" | P over 𝓔, the recorded events. Membership stated as hindsight. Entry-time identifiability not claimed |
| 2 | 1 Glosses | 2, 5 | "No detectable reversal"; "real but uneconomic" | "Insufficient support"; "not supported at the declared cost". STOP and C1 labels reworded to match |
| 3 | 1 Benchmark | 2 | P3: "same return in a random direction" | P3: 97.5th percentile of the random-sign benchmark. Same test as rule B4 |
| 4 | 2 Dependence | 3 §4.2 | Clustered SE, assumption unstated | Assumption, both error directions and limits stated. No correction added |
| 5 | 2 Undefined values | 3 §4.3; 5 | Not handled | Defined and total. Rows B3-V, B4-V, B5-V and C0 added; B1 also catches an invalid SE |
| 6 | 3 Session universe | 3 §1, §4.1 | "Sessions" ambiguous | 𝒮, 𝒰 and 𝒢 defined. 98% test and halves use 𝒮; trimming uses 𝒢 |
| 7 | 3 Ordering | 3 §2, §4.1 | Unstated | Date, then k. Draw column i = failure i |
| 8 | 3 Ties, percentile | 3 §4.1 | Unstated | Earlier date ranks first. Linear interpolation, formula given. Rounding of sums and the draw data type fixed |
| 9 | 4 Integrity | 4; 5 A3 | One "completeness check" | Seven integrity checks, separate from tolerated missing minutes and from B1 |
| 10 | 4 Outcome classes | 5 | Implicit | STOP, SUPPORTED, NO CONCLUSION and VOID defined, with precedence |
| 11 | 5 HFX-001 | 3 §6; 1 | Author reading of the scope | Founder clarification quoted. 0.10341 disclosed. Original reference marked unresolved |
| 12 | 6 Selection evidence | 1 | Status only | Comparison with MARKET-EDGE and MARKET-15M, including that MARKET-EDGE has stronger published support |

## Consequential edits

| Edit | Reason |
|---|---|
| 403 rule: "open founder ruling" became **strict STOP, no retry** | Founder ruling in this dispatch |
| E0 gate: "V PASS recommended" became **required** | B's protocol already required it (B-V answer 14) |
| Seven PASS verdicts needed; exit code 0 is not enough | B-V disposition |
| E2 also tests the undefined-statistic rows and checks the pinned session list | Follows from changes 5 and 6 |
| "Feasible" clarified as feasible **to complete** | Avoids implying economic feasibility |
| Threshold note: "conservative" now conditional on §4.2 | B-V answer 8 |
| File 6 replaced by a delta packet | New verification target |

## Unchanged

- Instrument, feed, adjustment, sample dates, early-close exclusion, clock and usable-session rule.
- The event scan (30, 5, 1, 15, 374, stride 16), the failure definition and every return definition. The scan block and
  Protocol §3 are byte-identical to B.
- Both influence-function formulas, 10,000 draws, the seed, t ≥ 2.24 and the 1% trim.
- B1 limits (98%, 3,000, 0.5 bp), costs (0.6, 1.0, 2.0 bp) and the order of the tests.
- Ceilings of 44 and 393 requests, zero expenditure, and prices and keys kept founder-local.
- Every STOP and HOLD, and all deadlines.

**Effect on decisions.** Where every statistic is defined and the choices in changes 6 to 8 match a natural reading of B,
C gives the same decision as B. C can return NO CONCLUSION where B was undefined.
