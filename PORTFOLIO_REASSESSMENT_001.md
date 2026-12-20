# PORTFOLIO-REASSESSMENT-001 — Bounded strategic reassessment

Claude, 2026-12-19. Founder dispatch SUBUTAI — PORTFOLIO REASSESSMENT. Documentary
only. No new line, acquisition, implementation or execution. No STOP is reopened
and no manuscript is modified. All holds preserved. Activation NONE.

**Sources.** Consolidation, closeouts and the methods evidence index were used;
no branch-by-branch reconstruction:
- SL-KNOW-001 consolidation (`claude/sl-know-001-continuation` @ `e4d2eb15`);
- BRIDGE-001-B closeout (`a469d7cb`);
- methods-note evidence index (`b192d696`);
- SL-GOV-FOUNDATION-001 (`87a0d74f`).

**Author disclosure.** Claude authored much of the work assessed here, so this is
an author assessment.

**Grades** are advisory SL-K E-grades (E0–E4). Nothing in the portfolio exceeds
E2.

## 1. Strongest established findings

Only two of the five rest on executed studies with a gate passed. They are listed
honestly, not padded.

| # | Finding | Basis | Grade | Main limit |
|---|---|---|---|---|
| 1 | **HFX-001:** at 52.68 bp round-trip cost, no BTC/USD 1–24 h selector passes the required-capture screen. Cost, not the choice of cost model, binds | Real data, one 90-day archive; independently recomputed (verifier `cc4d75d7`, PASS) | E2, stated scope only | Fee assumption unverified; one archive; fragile 24 h margin (about 1%) |
| 2 | **MINI-009–011:** a response learned at one persistence harms under another (about 0.2 min); reversal beats removal (SIGN-MISMATCH DOMINANT, MINI-011) | Synthetic; preregistered; nine fresh seeds; independent pinned execution | E2 | One generator; known phenomenon (concept shift); "dominant" is operational, not causal (P8 failed) |
| 3 | **MARKET-012:** quiet-control selection inflated MARKET-011's instant effect by about a quarter, and the excess decays within seconds | One IEX session; exact reproduction gate passed | E1 | Single session; formal verdict INCONCLUSIVE because of a specification error |
| 4 | **BRIDGE-001-B (design-level, negative):** a median-in-cell rule does not certify expected-loss optimality for a discrete action menu. With the declared definitions, the population was empty, and any genuine lower bound makes retain/remove near-forced | Algebra plus counterexamples (Codex Stage 1; author assessment `a5616a62`) | — (mathematical, not empirical) | Author derivation; Codex Stage 2 unopened |
| 5 | **Methods (process-level):** preregistration order, verifier holds closed before execution, weak results preserved, terminal closure. All shown in the record | Methods-note claims ledger L1–L5 | — (descriptive) | Not third-party checked; no comparative evidence |

## 2. Most consequential unresolved questions

1. **Response versus baseline-drift attribution** in the MINI transfer effect. P8
   failed in every seed. Closed as a line; scientifically open.
2. **Whether quote-disturbance excess persists beyond recovery** across many
   sessions and consolidated quotes (NBBO). MARKET-011/012 could not answer it
   from one session.
3. **The actual AR-MINI-001 E1 result.** It exists only on the founder's machine
   and is unindexed.
4. **Error correlation among the participating models in Sentinel's own review
   process.** Unknown, not merely unquantified (methods L16). COMP-001 is STOP,
   and the literature covers the general case.
5. **Calibration of first-posted against reviewed earthquake magnitudes**
   (Q-SEIS). Step 0 passed. The probe showed first-posted values are not reliably
   retained in ComCat history.

## 3. Artifacts available for legitimate secondary analysis

| Artifact | Location | Status for reuse |
|---|---|---|
| MINI-008–011 run outputs (aggregates, ledgers, some arrays) | Committed in Sentinel_EAR | Exploratory reuse only; already examined |
| HFX-001 BTC/USD 90-day archive | Founder-local; Ripeness result `90215c84` | **Exposure-restricted**: must not tune CSL-001. Any reuse is exploratory, and selector research on it is stopped |
| OP01 BTC/ETH/SOL displayed-liquidity archive | Founder-local; reuse grant for PROP-001 | Exploratory only; PRED-001A STOP |
| IEX single session (MARKET-011/012) | Founder-local | Exhausted for the question asked |
| USGS ComCat | Public, live API | The only source that allows **genuinely prospective** confirmation without new paid data |
| BTS on-time data | Public, not acquired; terms unconfirmed | BRIDGE STOP; no current use |

**Distinction.** Every founder-local archive above has been examined, so reuse
can only be exploratory. Prospective confirmation needs data collected after a
frozen design, and among existing sources only ComCat offers that cheaply.

## 4. Questions abandoned because of limitations

| Line | Limitation | Kind |
|---|---|---|
| MARKET-012 | Stability-tolerance specification error, so INCONCLUSIVE | Methodological |
| CCR-001/002-A | Asymmetry confounded with drift timing; no unexposed data; a prospective test would take 2–8 years | Methodological and resource |
| AR-001 | LCBench licence HOLD | Resource / legal |
| AR-MINI-002 | Three implementation blockers; line parked | Implementation |
| BRIDGE-001-B | False central proposition; empty population | Methodological (foundational) |
| PRED-001A | Not admitted for prospective validation | Methodological |
| ECC C2 / MER-001-B / C4 | Contrary literature; parked; BEA reconstruction burden | Evidence and resource |
| DSM-001 | No distinct mathematical problem survived; derivations unverified | Methodological |

## 5. Findings that may warrant independent replication

- **HFX-001.** Already independently recomputed. Re-screening other periods would
  edge toward the stopped line. **Not recommended.**
- **MINI-011.** A second, independent implementation would test the record, not
  the science: the phenomenon is known. Useful only as methods-note evidence. A
  new run would also reopen a closed sequence. **Not recommended now.**
- **MARKET-012 reproduction gate.** Already met.

## 6. Candidate directions, screened with SL-GOV-FOUNDATION-001

### Candidate A — Complete charter Goal 3 (methods note) through the existing queue

This is not a new research direction.

| Check | Assessment |
|---|---|
| F1–F5 | Not applicable: documentary. Existing evidence is sufficient for an author draft. The required factual checks are listed (V1, V3–V5, V7, V13) |
| Compute | Minimal: Codex queue item 3 and one outside reader |
| Significance | The only portfolio artifact likely to carry credibility outside the operation |
| Charter | Directly Goal 3 |
| **Strongest argument against** | It describes process, not science. Its main example's finding is a known phenomenon, and its secondary example ended in a design STOP. A reader may judge it a careful account of a portfolio that has produced no new empirical knowledge. That judgment would be fair |

### Candidate B — Q-SEIS, prospective only, conditional

| Check | Assessment |
|---|---|
| F1 validity | Valid as a descriptive calibration (the distribution of reviewed minus first-posted magnitude, by magnitude band). No method claim |
| F2 population | **Historical: likely empty or selected.** The probe found first-posted values not reliably retained, so a "restricted historical sample" would select events whose early versions survived. **Prospective: non-empty**, since events are posted daily |
| F3 non-triviality | **Unverified.** Magnitude revision behaviour may already be characterized in seismological literature. A literature check is required before anything else |
| F4 information relevance | Direct |
| F5 comparator | None needed for a descriptive calibration. A comparison with published revision statistics, if they exist |
| Evidence sufficiency | Step 0 and probe only |
| Compute | Low, but needs weeks of periodic read-only polling of a public API |
| Significance | Low to modest. Outside Sentinel's domain; mainly a "first completed real-data study" value |
| Charter | Q-SEIS is the documented Goal 2 fallback, but the founder has deferred it. It needs an amendment |
| **Strongest argument against** | If the literature already reports first-posted versus reviewed magnitude revisions, the study adds nothing. If it does not, the only clean design is weeks of prospective collection in an unfamiliar domain, for a modest result. And the historical shortcut is biased by survivorship of early versions |

### Candidate C — none qualifies

No third direction passes the foundation checks within the charter.

- **Multi-session NBBO quote persistence** (question 2): needs new data
  acquisition and is a market line, a charter non-goal.
- **MINI drift attribution** (question 1) needs a new synthetic design on a
  closed sequence, and its likely result is a refinement of a known phenomenon.
- **Inter-model correlation** (question 4) is STOP under COMP-001.

## 7. Recommendation

1. **Prioritize Candidate A.** It is the only direction with clear charter value
   and near-zero cost.
2. **Treat Candidate B as conditional.** Before any decision to activate it, a
   bounded literature check on magnitude-revision calibration (F3) is required.
   Activation is a separate founder decision under a charter amendment.
3. **Housekeeping, not a direction.** Commit the AR-MINI-001 E1 aggregate with
   its `.sha256`, so that unresolved question 3 becomes indexable.

**Overall reading.** The portfolio holds one scoped real-data finding (HFX-001,
cost binds) and one synthetic replication of a known phenomenon. The rest are
negative, inconclusive, parked or design-level results. That is a coherent
record, but a thin one. More directions will not change it. A completed study
under the new foundation rules would.
