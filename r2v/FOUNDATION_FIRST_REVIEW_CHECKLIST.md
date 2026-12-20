# Proposed foundation-first review checklist (for future consideration; not adopted)

Complements SL-GOV-FOUNDATION-001, which sets what the **author** must supply.
This checklist sets what a **reviewer** does first, before any scoped or
inference-level question. It is a proposal, not validated, and based on one case.

Reviewer steps, in order (about 15–30 minutes for a design document):

1. **Restate the central proposition** in one formal sentence: "if X, then the
   method's decision is correct or optimal because Y". If it cannot be restated,
   that is a blocker.
2. **Attempt a counterexample.** Construct the simplest case designed to break
   it: boundary values, discrete or bimodal distributions, ties, zero or empty
   inputs. Record the attempt even if it fails.
3. **Check symbol closure.** List every symbol used in an eligibility rule,
   score or estimand, and confirm each has an explicit formula or data source.
   Undefined means blocker.
4. **Substitute literally.** Plug the literal definitions into the eligibility
   rules and confirm the admissible set is non-empty. Construct one admissible
   unit.
5. **Ask what would make it trivial.** Write down the constraints the population
   imposes on the outcome (physics, definitions, accounting identities). Is the
   decision still uncertain?
6. **Trace the information.** Follow the information the method claims to use
   into the score formula. Flag information that defines the population but is
   unused.
7. **Check comparator headroom.** State the comparator's attainable value in each
   state. Can the method exceed it?
8. **Check the inheritance ledger.** For each imported result, record its
   verification status. Treat unverified results as unverified premises.
9. **Write a coverage statement.** List what the review **did not** examine. A
   scoped review must say so explicitly, so that apparent coverage is not read as
   actual coverage.

**Proportionality.** Steps 1, 3, 4 and 9 for any proposal with a decision or
estimand. All nine for proposals with certification rules, comparator claims or
data acquisition. None for documentary work.

**Known limits.**
- It cannot catch blind spots shared by author and reviewer that the
  counterexample step does not reach.
- It adds overhead whose value is unmeasured.
- Item 9 depends on the reviewer's honesty.
