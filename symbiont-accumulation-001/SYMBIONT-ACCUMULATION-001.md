# SYMBIONT-ACCUMULATION-001 | Minimal architecture for cumulative cross-source interpretation

Sentinel Labs / Subutai · Claude · 26 December 2026. Design only. No execution, expenditure or reopened STOP. ENG-001-A sealed data excluded.
**Activation NONE.**

**Parked:** SYMBIONT-SYNTHESIS-001-B protocol v1.0 (84cca44), without execution. Park note at 7d1bf9c on its branch.

## Return

**One recommendation (Section 6): build a read-only v0 with three sources, one append-only ledger, and a link gate with four categories.** The ledger
records every link with its provenance and one category. Its output is a *perspective diff*: what changed in the answer to a founder question when a source
was added. The founder rates it. There is no benchmark.

This is a product prototype, not a test of emergence. Its value is judged by whether the founder finds diffs he would otherwise have missed.

## 1. Architecture

```
 [Wikipedia adapter]  [Sentinel record adapter]  [Third-source adapter]      read-only, each with its own exclusion filter
          \                    |                      /
           +-------> Claim cards (one per atomic statement) <-------+
                         id · text · exact quote span · locator · retrieved_at · source
                                    |
                        Longitudinal context ledger (append-only JSONL in the repo)
                          Questions   founder-stated, versioned
                          Record      Sentinel items with status (STOP/HOLD/PARKED/verified…)
                          Claims      cards from all sources
                          Links       claim↔claim / claim↔record, one CATEGORY each
                          Perspectives  per question, versioned; each cites its links
                                    |
                    Interpreter (LLM) proposes links → Gate (deterministic) admits, recategorises or rejects
                                    |
                    Perspective diff per question: before/after source N  →  founder rating
```

**How accumulation happens.** When a new source item is read, the interpreter is given the **current ledger entries for the open questions**, not just the item.
The same Wikipedia paragraph is therefore read differently once the record or a third source has contributed. Earlier links are never edited. A new link
can supersede an old one by reference, so the history of each perspective stays visible.

### Adapters (read-only)

| Source | Access | Locator | Exclusion filter |
|---|---|---|---|
| Wikipedia | The existing MediaWiki prototype adapter (api.php, `action=parse` / `query`) | Page title and **revision id** | None |
| Sentinel record | Local git checkout. Verdict and answer sections only | Commit, path and line range | Drop all data files. Drop any path, symbol or date range inside the ENG-001-A seal. Items may *mention* that a seal exists, never its values |
| Third source: OpenAlex works API (public, no key) | Works by title, DOI or concept. Abstract and metadata | DOI and OpenAlex id | Literature only. No market feeds |

OpenAlex is chosen as the third source because it is independent of both others. It is also the source type that, earlier in this record, changed verdicts:
Breiman–Freedman on INFERENTIAL-ADVANTAGE, and Miller and later citing work on AKR-10.

### The gate: four categories, decided by rule first, model second

| Category | Admission rule (all must hold) | What it may do |
|---|---|---|
| **Factual connection** | Both endpoints carry a quote span that string-matches the fetched text, and the link says only what both spans state | Enter perspectives as fact |
| **Existing knowledge** | An external established source (third source, or Wikipedia with citation) states the claim or result | Mark a Sentinel question or proposition as already answered (pre-emption). Lowers novelty, never raises it |
| **Speculative analogy** | A structural similarity asserted by the interpreter, with no shared evidential span | Shown in a separate "analogies" block, labelled as such. **Never promoted automatically**, never cited as support |
| **New research proposition** | Precise statement with assumptions and domain; a third-source search for it returns nothing equivalent; it touches no STOP item except to note it; **founder accepts it** | Added to the record as `open` (author-only). Only a founder action creates one |

**Default when unsure:** speculative analogy. When a link touches a STOP item, the gate attaches "STOP preserved, not reopened" and blocks it from becoming a new
proposition. Any span matching the seal filter is dropped before the interpreter sees it.

## 2. Conceptual demonstration with three sources

Both questions come from this record. Every statement below is either already established in Sentinel returns or labelled as illustration.

**Question 1: what is the open frontier of the evasiveness (Aanderaa–Karp–Rosenberg) conjecture, and is Sentinel's route to it live?**

| Step | Source added | Perspective after this step | Link categories produced |
|---|---|---|---|
| 1 | Wikipedia, "Aanderaa–Karp–Rosenberg conjecture" | The conjecture is open in general. Proved for prime-power vertex counts (Kahn–Saks–Sturtevant, topological fixed-point method) | Factual |
| 2 | Sentinel record: AKR-10-LIT-004 (HOLD), FRONTIER-INVENTORY-001-A | Sentinel's candidate is a type exclusion for graphs on 2p vertices (types I₂, I₄, I₅, I₆, I₈ open per the 2016 preprint). Blocked on the unread journal version | Factual (record matches Wikipedia's "open"). Existing knowledge: the Oliver/Smith fixed-point machinery is standard |
| 3 | OpenAlex: works citing the Angel–Borja paper | Later work exists (e.g. a 2026 *J. Symb. Logic* paper; a 2026 preprint stating the general conjecture still open). **The perspective shifts** from "unread paper blocks us" to "check whether the citing works already settle any of the five types before acquiring the paper" | Factual (citation links). Possibly existing knowledge, if a citing work settles a type, which would pre-empt part of the proposition |

**What the third source changed.** It altered the next action and the novelty status, not the mathematics. That is the expected and most valuable effect.

**Speculative analogy the interpreter might offer:** the fixed-point obstruction resembles RESEARCH-LEVERAGE's "unreachable verdict" check, in that both rule out
an outcome before work. The gate files it as an analogy. It has no shared evidence and stays out of the perspective.

**Question 2: when does direct functional estimation beat full-state plug-in?**

| Step | Source | Perspective | Categories |
|---|---|---|---|
| 1 | Wikipedia, "Kalman filter" / "Minimum mean square error" | Linear MMSE of a linear functional equals the functional of the state MMSE under the same model | Factual |
| 2 | Sentinel INFERENTIAL-ADVANTAGE-001-B (STOP) | Sentinel derived a crossover, b²/σ² > (p−q)/(N−p−1), and stopped as resolved by theory | Factual. The STOP is attached and not reopened |
| 3 | OpenAlex: Breiman–Freedman 1983, Toro-Vizcarrondo–Wallace 1968 | The crossover is a corollary of known subset-regression results | **Existing knowledge**: it confirms the STOP and pre-empts any "new proposition". The system must show this, not suggest reopening |

**Lesson for the design.** The most useful effect of a third source is to **reclassify** what the first two produced, usually from "possibly new" to "already known".
A system that only adds information would miss this. The gate's existing-knowledge category is the mechanism for it.

## 3. Keeping the categories separate in practice

- **Rule before model.** Factual status needs string-matched spans. Existing knowledge needs an external citation. These checks are mechanical, so the LLM cannot
  promote its own guesses.
- **One category per link.** If the interpreter's proposed category fails its rule, the gate downgrades it, ultimately to speculative analogy. It never upgrades.
- **Perspectives cite links, and links cite spans.** Every sentence in a perspective traces to a ledger entry, and every entry to a revision, commit or DOI.
- **New propositions are a founder act.** Accumulation can *nominate* one only after an empty prior-art search. This guards against the risks noted in
  SYMBIONT-SYNTHESIS-001: hallucinated merges, and novelty without feasibility.

## 4. Founder evaluation (no benchmark)

**For each perspective diff,** the founder rates each new or changed link with one of four options:
- **useful, not already known to me**
- useful, already known
- wrong category
- wrong or irrelevant

**Per session:** 3 questions; sources added in order (Wikipedia, then record, then third source); one diff per addition. About 10 minutes per question.

**Logged:** ratings, with the time spent, in the ledger.

## 5. Risks and exclusions

- **Self-confirmation.** The Sentinel record is mostly my own writing. Its claims enter as `author-only` unless verified, and cannot by themselves make a factual link
  across sources.
- **Seal exposure.** The record adapter filters by path, symbol and date before anything reaches the interpreter. No TradingView or market source is used in v0.
- **STOPs.** They are read-only context. The gate cannot produce a proposition that contradicts one.
- **Wikipedia drift.** Pinning to revision id keeps old perspectives reproducible.
- **No claim of emergence.** Founder ratings measure usefulness to one person. They are not evidence of general value.

## 6. Recommendation (one, bounded)

**SYMBIONT-ACCUMULATION-001-B: build v0, read-only, as specified in Sections 1 to 4, subject to separate authorization.**

| Item | Bound |
|---|---|
| Sources | Wikipedia (existing adapter), Sentinel record (verdict sections, seal-filtered), OpenAlex. Nothing else |
| Scale | 3 founder-chosen questions; at most 30 claim cards per source per question |
| Form | One Python script and one JSONL ledger in a new repo folder; perspectives as markdown diffs. No UI beyond that |
| Model use | One model, fixed. Token use logged; a cost cap set at authorization (this return spends nothing) |
| Access | Public read-only APIs. No authentication, no host changes, no market data |
| Duration | One build session plus one founder rating session |
| **Continue** if | For at least 2 of 3 questions, the founder marks at least one link "useful, not already known to me", **and** "wrong category" is at most 20% of rated links |
| **Stop** if | Either fails, or any seal-filter or STOP-guard breach occurs |

Not recommended now: more sources, a UI, TradingView, generative-proposition mining, or reviving the parked 001-B protocol.

## Sources

Repository: SYMBIONT-001-A (3d3f39b), SYMBIONT-SYNTHESIS-001 (cce4c3a), SYMBIONT-SYNTHESIS-001-B (84cca44, parked), AKR-10-LIT-004 (a376358),
FRONTIER-INVENTORY-001-A (476c895), INFERENTIAL-ADVANTAGE-001-B (bc97734), RESEARCH-LEVERAGE-001-A (377686d). The third-source examples are works already
identified in those returns. They were not re-fetched for this design.

Author's design, not independently reviewed. **Activation NONE.**
