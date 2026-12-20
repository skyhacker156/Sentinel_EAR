# SL-GOV-FOUNDATION-001 — Foundation challenge before inference review

Adopted by founder dispatch SUBUTAI — SL-GOV-FOUNDATION-001, 2026-12-19. Recorded by
Claude. Motivated by the BRIDGE-001-B terminal closeout (`claude/bridge-001-b-closeout`
@ `a469d7cb6cde7c880af3e620c40abec255bc81ff`, §4). It applies alongside SL-KNOW-001-E
and SL-GOV-BLIND-FIRST-001. Activation NONE.

## 1. Requirement

Before any review of a new research proposal's inference, test, decision table or
acquisition, the proposal must include a **Foundation Challenge** section
covering the five items below.

| # | Item | What must be shown | Minimum evidence |
|---|---|---|---|
| F1 | **Validity of the central proposition** | The claim the method rests on (e.g. "condition X implies action m is optimal") is true as stated | A short derivation or citation of a verified result, **one worked example** with numbers, and a stated **counterexample attempt** (the case most likely to break it) |
| F2 | **Non-empty admissible population** | The eligibility rules, applied together, admit some units | An algebraic check using the declared definitions, plus one constructed unit that satisfies every eligibility condition at once |
| F3 | **Non-triviality** | The question is not settled in advance by definitions, physics or constraints, and no constant or default rule already answers it | The constraints the population imposes on the outcome are written out, and the outcome is shown still to be uncertain within them. A worked example where the decision could go either way |
| F4 | **Relevance of the information used** | The information the method claims to exploit actually enters its scores or decisions | A trace from the information source (e.g. a censoring bound, a pending event) to the score formula. Information that defines the population but is unused by the method is flagged |
| F5 | **Viability of improvement over the comparator** | Improvement over the declared comparator is mathematically possible, i.e. not capped or undefined | The comparator's attainable value in each of its states, and a case in which the method could exceed it |

**Inherited results.** Every result imported from earlier work (a margin, a
bound, a lemma) is listed with its verification status. An unverified inherited
result is treated as an open F1 item, not as settled.

## 2. Proportionality

| Proposal type | Foundation Challenge required |
|---|---|
| Documentary or literature-only work, governance, or a reproduction of an existing pinned result | None, or one line stating why not applicable |
| Synthetic exploratory study with no decision claims | F1, F2 and F3, briefly (a paragraph each) |
| Any study with a decision or certification rule, a comparator claim, or real-data acquisition | All five, with worked examples |

The worked examples need only be as long as necessary to exercise the rule.

## 3. Procedure

1. The author writes the Foundation Challenge in the proposal before requesting
   any review.
2. The first independent review (blind-first, where applicable) checks the
   Foundation Challenge **before** it reviews inference or procedure. A failed F
   item is a material blocker.
3. Later correction rounds re-run any F item that the correction touches.
   Sections inherited unchanged are not exempt from the first check.

## 4. Status of this safeguard

This is a **proposed procedural safeguard**, adopted prospectively. It is
**not** an empirically validated methodological improvement.

- It is motivated by one case. In BRIDGE-001-B, two fatal defects were present
  from the first design and were found only at the fifth review round. A false
  central proposition and an empty population would each have been caught by F1
  and F2 respectively, as reconstructed retrospectively.
- Whether the requirement reduces late-detected defects, and at what cost in
  overhead, has not been measured.
- It cannot detect defects that the author and reviewers share as blind spots
  (methods note §8).

## 5. Codex queue (supersedes CODEX-HANDOFF-001 ordering)

BRIDGE-001-B is removed (closed STOP; no further Codex verification). The
remaining items keep their order:

| New # | Item | Board | Pins (unchanged) |
|---|---|---|---|
| 1 | SL-KNOW-001-C knowledge consolidation, with the audit folded in | `SL-D-B9F9F6B0D683` | `claude/sl-know-001-c` @ `d6410a85ba4c24d0c57f715e747b40631ad0a0d8`; `claude/sl-know-001-continuation` @ `e4d2eb156f22a029bbf07bcf1196ffa58579aba5` |
| 2 | SL-K-0002 MINI-009 evidence record | `SL-D-BEA8CF297E1F` | `claude/sl-k-0002` @ `955bacdf838a5184dd194e72d68c6b47721fb992` |
| 3 | SENTINEL-METHODS-001 factual checks (priority items V1, V3–V5, V7, V13; V11 cleared) | — | candidate `b192d696eaeecf4f3b5b3286161edb1791d36534`, freeze `9bb945a11f2321d56dfc4181bbf1fe84f8905a24` |

No Codex work is dispatched by this record.

Item 3's manuscript still presents BRIDGE as an open secondary example. A later
revision must note that BRIDGE closed with a design STOP. The manuscript is not
modified here.
