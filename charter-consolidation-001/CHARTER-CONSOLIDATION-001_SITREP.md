# CHARTER-CONSOLIDATION-001 | Consolidated sitrep against SL-CHARTER-90D

Sentinel Labs / Subutai / CHARTER-CONSOLIDATION-001 · Claude · 24 December 2026

**Governing authority.** `knowledge/SL-CHARTER-90D.md`, as last amended at A5. Its latest commit is `83d9905` on
`claude/sl-charter-90d`, dated 20 December 2026. The charter window runs from 19 December 2026 to 19 March 2027.

**Scope.** This pass makes no charter amendment, opens no new research line, modifies no manuscript, acquires no data
and executes nothing. Every subsequent action requires founder authorization. Existing STOP dispositions are preserved.
Activation NONE.

**Reading this document.** Two kinds of statement appear below.
- **[F] Verified repository fact.** These are read from the branch, commit or file named, as fetched from `origin` on
  24 December 2026. A disposition marked [F] is the disposition recorded in that branch's latest record. I did not
  re-verify the underlying work.
- **[R] Strategic recommendation.** These are my judgement and carry no authority.

## 1. Research lines opened since adoption (tasks 1–2)

Classes:
- **ACTIVE:** work is authorized and in progress.
- **PARKED:** set aside, and may resume.
- **HOLD:** waiting on a named decision or verification.
- **CLOSED:** a terminal disposition is recorded.

| Line | Latest record [F] | Class |
|---|---|---|
| BRIDGE-001 / BRIDGE-001-B (G2 study) | `a469d7c` terminal closeout: STOP adopted; negative design assessment; Goal 2 unmet | CLOSED |
| Q-SEIS (EDS-001), the G2 fallback | Probe `da5773c`; Q-SEIS-LIT-001 `5197bfb` STOP | CLOSED (literature STOP); EDS parked per charter |
| DSM-001 | `7c7f1ef` STOP; adjudicated `6bff717` | CLOSED |
| SENTINEL-COMP-001-C | `6a65db3` STOP | CLOSED |
| AR-MINI-001 | `cb0faf2` Codex HOLD on E1; E1 preserved per `a7c3480` | HOLD (charter hold) |
| AR-MINI-002 (I1 series) | C3-V `5212b25` and C4-V `3aba51d` HOLD; C5 `9e3f6cd` pinned and not verified; AR-MINI-FOUNDATIONS-002 `638c1ae` STOP | HOLD (charter hold); implementation stopped |
| TV-001 | `9e4bdb6` STOP, lifted only for A1's scope | CLOSED |
| MARKET-RADAR-001-A (A1) | Verification `c73e34f` PASS | CLOSED |
| MARKET-RADAR-001-B (A2–A4) | Evaluation `b933b21` BTC and ETH INCONCLUSIVE (LOW-N); verification `348fa40` | CLOSED |
| PAPER-TRADER-001-CLAUDE (A5) | `9567e2c` 0 trades, abstained on cost | CLOSED |
| MARKET-EDGE-001 / C1 | `44e1696` design; amendment A6 drafted, **not adopted** | HOLD (founder: A6) |
| FQ-001-B, FQ-002-B | `9b2cc49` STOP and `1cefccb` STOP | CLOSED |
| FRONTIER-002-A | `b3a6c8e` none recommended | CLOSED |
| SYNTHESIS-001-A | `6fc2b8f` no new phenomenon | CLOSED |
| MARKET-15M-001 (A/B/C) | A `2dfed95` recommends no acquisition, thresholds not adopted; B `d07a69a`; C `28dbbc3` READY pending authorization | HOLD (founder: probe authorization and thresholds) |
| MARKET-COUNTERPOSITION-001-A | `cfa2bef` ADMIT one frozen historical SPY test, design only | HOLD (founder) |
| ANTIHYDRA-001 to 006 | Sequence closed: `dbacfff` → verification `94d2bc8` → `df7f143` STOP — NO INDEPENDENT LEVERAGE ESTABLISHED | CLOSED |
| FRONTIER-001-C / C1 | `daa4b10` → `89e012d` STOP — ESTABLISHED RESULTS SUFFICIENT (qualified) | CLOSED |
| SENTINEL-METHODS-001 (G3 artifact) | R4 freeze `22ed8b5`; R4-V `07f56db` **PASS** | HOLD (founder: release and reader) |

**Not research lines.** The following are governance or documentary records: SL-KNOW-001 (`e4d2eb1`, `f2b1065`,
`6bff717`), SL-GOV-FOUNDATION-001 (`87a0d74`), CLAUDE-CAMPAIGN-001 (`95c5474`), the blind-first governance record
(`249ef2e`), the MINI P8 evidence record (`c85160a`), PORTFOLIO-REASSESSMENT-001 and PORTFOLIO-RECONCILIATION-001
(`08f504c`, `a7c3480`), and the SUBUTAI sync of 20 December 2026 (`f18e2a9`).

**ACTIVE research studies: none.** [F]

## 2. Compliance facts the founder should see

1. **[F] Lines opened without a recorded amendment.** The charter's non-goal "No new research lines" was lifted only
   for the scopes of A1–A5, all on 20 December 2026. No amendment is recorded on the charter branch for the following
   lines: MARKET-EDGE-001, MARKET-15M-001, MARKET-COUNTERPOSITION-001, FQ-001/002, FRONTIER-001/002, SYNTHESIS-001
   and ANTIHYDRA-001–006. All of them are documentary or analytical, and none executed against market data.
2. **[F] Change-control rule.** Under the charter's change control, a change to non-goals needs "an explicit founder
   instruction, recorded as a dated amendment". Founder dispatches exist for these lines, but none is recorded as an
   amendment.
3. **[R] Proposed remedy.** I recommend that the 90-day review record these lines as out-of-charter exceptions.
   Re-opening them without amendments would not be compliant. This sitrep amends nothing.
4. **[F] G4 discipline.** The limit of one active study holds: there is none. The limit of three items awaiting review
   does not hold. Six items currently wait on the founder: the R4 release, the outside reader, A6, MARKET-15M-001-C,
   the MARKET-15M-001-A thresholds, and COUNTERPOSITION-A. The G1 items wait as well.

## 3. Outstanding charter obligations and exact blockers (task 3)

| Goal | Status | Exact blocker | Checkpoint |
|---|---|---|---|
| **G1** Company sound | **Open.** [F] Drafts exist at `claude/sl-g1-company-sound` `65de923`: the annual report checklist and the IP assignment draft. The repository shows no record of filing or execution, and these happen outside Git. | Founder files the annual report. Founder passes the IP draft through the legal review gate, then signs and retains the signed copy. Founder assembles one document folder. | **2027-01-02.** If missed, the charter says to "pause research work until it is". |
| **G2** One real-data study | **Unmet.** [F] BRIDGE-001-B STOP is recorded as Goal 2 unmet (`a469d7c`). The charter's fallback, the Q-SEIS restricted sample, is also STOP (`5197bfb`). | The charter names BRIDGE-001 and Q-SEIS only, and both routes are closed. **Any other study needs a founder amendment**, which this pass may not make. | 2027-02-19 for execution |
| **G3** Showable artifact | **Revision closed.** [F] The R4-V verdict is PASS: "Internal revision closes. Publication requires separate founder authorization." | Founder release decision. An outside reader named and the note read (§4). | 2027-03-19 |
| **G4** Discipline | Partly held (§2) | The review queue exceeds 3 | Weekly |

## 4. Remaining publication requirements for SENTINEL-METHODS-001 R4 (task 4)

**[F] Release gates.** These are from `methods/R4_STATUS.md` and `methods/R4_READINESS.md` at `0bc1498`, with the
R4-V result applied.

| Gate | State |
|---|---|
| R4 frozen | Done. Freeze `22ed8b5`; manuscript SHA-256 `6d6eb7246ebf2b09f7893e35a782e649b476e92ad7d53519f85bd60ae79b97f9` |
| R4 delta verified (Codex) | **Done.** `07f56db` PASS on all five requirements |
| Founder decision to release | **Open** (founder) |
| Outside reader named | **Open.** The readiness record says no outside party has read the note (founder) |

**[F] Additional requirements**
- Charter G3 requires that the note be "read by at least one outside reader". Publication itself is the founder's
  call, but the note "must be finished either way". It is now finished.
- The proposed stopping rule awaits founder adoption: after this check, only a factual error reopens the text. R4-V
  records the rule as adopted ("The adopted stopping rule supersedes the proposal"), but I found no separate founder
  adoption record. **[R]** The founder should confirm the rule explicitly.

**[R] Nothing else is required.** In particular, no further verification and no manuscript edits are needed.

## 5. Does MARKET-COUNTERPOSITION-001-A satisfy Goal 2's scientific purpose? (task 5)

**[F] Goal 2's stated content.** The study goes "from design review to a single preregistered run" on real data. It
is independently verified by Codex, and the result is committed "whatever the verdict, including NO ADVANTAGE". Its
purpose is therefore to complete one study end to end on real data under preregistration and independent
verification. The expected outcome is explicitly irrelevant.

**[R] Assessment, independent of the expected outcome.**

| Element of Goal 2 | COUNTERPOSITION-001-A |
|---|---|
| Real data | Yes in design: SPY historical bars. Acquisition requires the MARKET-014-A probe and a separate authorization. [F] `28dbbc3` |
| A single run, preregistered | Admitted as "one frozen historical test" [F] `cfa2bef`. No frozen protocol has a Codex verification yet. |
| Independent verification | None yet. There is no Codex branch for COUNTERPOSITION-A or MARKET-15M-001-C. [F] |
| Result committed whatever the verdict | The design expects STOP, with under 10% survival, and is worth running for a clear no. This fits Goal 2's indifference to outcome. |
| A well-posed, falsifiable question | Yes, as designed: a failed breakout, a 15-minute direction, and the cost hurdle |

**Conflicts with the charter as written.**
- **[F]** Goal 2 names BRIDGE-001, and the non-goals keep "Markets … a downstream application domain".
- **[F]** COUNTERPOSITION's question is whether the effect "beats costs". That is an economic claim, which sits next
  to the scope of the preserved HFX-001 economic STOP.

**Conclusion.** **[R]** In scientific form, COUNTERPOSITION-001-A can serve Goal 2's purpose. It is a real-data,
single-run, preregistered, outcome-agnostic test. Before it can count, four things would have to happen:
1. a founder amendment that substitutes the G2 study and admits markets as the G2 domain;
2. an explicit founder ruling that HFX-001 does not cover a historical cost-hurdle test;
3. a frozen protocol, verified by Codex before any data is touched;
4. separate authorizations for the probe and for the acquisition.

Until then it does not satisfy Goal 2.

## 6. ANTIHYDRA correction sequence, preserved as a candidate example (task 6)

**[F] Pins**

| Stage | Commit | File SHA-256 |
|---|---|---|
| Candidate, `claude/antihydra-006-a` | `dbacfff037ef337af79dd4b36c62de969a83063f` | `ANTIHYDRA-006-A.md` `0d4e9f47…0d43` |
| Codex verification (REVISE, preserve STOP), `codex/antihydra-006-a-v` | `94d2bc8e4692224f7d904826d82ebc8abdef33ab` | `ANTIHYDRA-006-A-V.md` `b9c8768c…9043` |
| Author corrections and closure, `claude/antihydra-006-a-c1` | `df7f1432c3ce248e179a7438a7dc960fc5896f95` | `ANTIHYDRA-006-A-C1.md` `ae41e088…be1b`; `CLOSURE.md` `384077de…4793` |

**Why it is a candidate.** **[R]** The sequence illustrates the framework's verification claim. A non-author check
found scope overclaims, and the author withdrew them in a ledgered derivative without altering any frozen artifact.

**Status.** It is a **candidate supplementary worked example only**. It is not added to R4, because adding it would be
a manuscript change and would reopen a frozen, verified text. **[R]** If it is wanted, it belongs in a later
supplement or revision, under founder authorization.

## 7. Shortest compliant sequence to charter completion (task 7) [R]

Each step needs founder authorization.

1. **G1, by 2 January 2027.** File the annual report. Run the IP assignment through the legal gate, then sign it.
   Assemble the folder. This comes first: missing it pauses research under the charter. Claude can only prepare.
2. **G3, now, in parallel.** Decide on release, confirm the stopping rule, and name one outside reader. Send them the
   frozen R4 (`22ed8b5`) and record that it was read. No text changes.
3. **G4, now.** Bring the review queue to 3 or fewer by recording founder dispositions for A6, MARKET-15M-001-A and C,
   and COUNTERPOSITION-A. Parking them is a disposition.
4. **G2: one founder decision, then either branch.**
   - **(a) Accept G2 as unmet** and record it at the 90-day review. This needs no further work.
   - **(b) Amend the charter** to substitute COUNTERPOSITION-001-A, with the HFX-001 ruling. Then run, in order:
     1. freeze the protocol;
     2. Codex verifies the design;
     3. authorize the MARKET-014-A probe;
     4. authorize the acquisition;
     5. one run;
     6. Codex verifies the result;
     7. commit whatever the verdict.

     The charter's 2027-02-19 execution checkpoint is the target.
5. **No new lines until G1 and G3 are closed.**

Option (b) is the only compliant path to a G2 pass inside the window. Option (a) is the shortest path to charter
closure. The choice is the founder's.
