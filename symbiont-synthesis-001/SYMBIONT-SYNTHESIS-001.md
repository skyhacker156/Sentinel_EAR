# SYMBIONT-SYNTHESIS-001 | Cumulative information assimilation

Sentinel Labs / Subutai · Claude · 26 December 2026. Conceptual assessment only. No expenditure, implementation, authentication or market acquisition.
Provenance, STOPs and the ENG-001-A seal preserved. **Activation NONE.**

## Return: ADMIT, bounded to protocol design for one retrospective experiment

The hypothesis can be tested cheaply, on data Sentinel owns, against ground truth that already exists (Section 4). That is the only reason to admit it.
Nothing below supports a claim of novelty or of emergent insight. Running the experiment needs separate founder authorization under A6′, a frozen protocol
and an independent scorer.

## 1. What a shared representation would make possible

**Treat the user's record as typed evidence, not as text.** Each item carries:
- its claim;
- its status (STOP, HOLD, PARKED, verified, author-only);
- its scope (instrument, horizon, cost, dates);
- its provenance (commit, source, how it was read);
- any data partition it touches (sealed, exposed, licence-restricted).

**With that, a new source can be read against the record.** Four operations follow, and each is checkable:

| Operation | Example from this chat |
|---|---|
| **Pre-emption:** a new source shows the question is already answered | Breiman–Freedman made INFERENTIAL-ADVANTAGE a one-line corollary |
| **Contradiction:** a new source undercuts a stated premise | MediaWiki's published RSD tag undercut "endpoint derived from host HTML"; TradingView Copilot undercut "intent-adaptive charting" |
| **Constraint transfer:** an earlier result binds a new proposal | The HFX-001 cost bound ruled out PRED-002's economic purpose; the ENG-001-A seal binds any chart surface |
| **Scope collision:** two items cover overlapping data or claims | COUNTERPOSITION's sample overlapped the sealed holdout and was caught late (RESEARCH-LEVERAGE-001-A §4) |

**The pattern matters.** In every case, the useful perspective came from a source **contradicting or pre-empting** something. None came from combining
sources into a new idea.

## 2. How it differs from RAG, knowledge graphs and personal assistants

| Existing approach | What it already does | What remains different |
|---|---|---|
| Retrieval-augmented generation | Retrieves passages relevant to a query | No status or scope typing. A STOP and a draft look alike |
| GraphRAG / knowledge graphs | Entity graphs and community summaries for corpus-wide questions | Entities and relations, but not verdicts, partitions or provenance grades |
| Personal assistants with memory, projects, notebook tools | Persist the user's facts and documents across sessions | Memory is facts about the user, not a governed evidence ledger |
| **This workflow, as practised in this chat** | Before each return, the repository is synced and the relevant records are read by hand | **The strongest challenge.** Cumulative interpretation already happens here, manually. The real question is whether formalizing it adds anything |

**Surviving difference:** a status- and partition-typed evidence ledger, with typed checks against each new source. It is a modest engineering
distinction, not a new capability. It is closest to a systematic-review evidence table.

## 3. Do more independent sources create perspective or just more information?

**Mostly more information, unless the sources are used adversarially.**
- **Expected benefit:** pre-emption and contradiction (Section 1). Their value is negative: fewer studies built on false premises.
- **Expected harm:** spurious connections. In multi-document summarization, one study found up to 75% of summary content hallucinated, with errors
  concentrated in merged or overly generic insights. A cross-source "perspective" generator is exactly that risk.
- **Novelty without validity:** LLM ideas have been judged more novel than experts' but slightly less feasible, and a follow-up study examines an
  ideation–execution gap. "Interesting" is not "useful".
- **Dependence:** sources that read the same underlying data, or models with shared training, are not independent. The record already makes this point
  (MARKET-COLLECTIVE-001: model agreement as potentially dependent evidence).

**So the hypothesis worth testing is narrow:** does cumulative context raise the rate of **correct pre-emptions and contradictions**, without raising the
rate of false ones?

## 4. Experiment: retrospective conflict detection

**Ground truth already exists.** RESEARCH-LEVERAGE-001-A lists cases where facts known before building could have stopped or reshaped a study. Examples:
CCR-001's unreachable verdict, MARKET-RADAR's unit shortfall, BB-004's capacity, PRED-002's cost bound, COUNTERPOSITION's seal overlap. Those are the
targets. Their answer key is fixed before any run.

**Units:** about 8 historical dispatches with a known conflict, plus 8 with none (controls). Use each dispatch's text as it was issued, before the study ran.

**Arms** (same model, fresh sessions, same token budget):
- **A, isolated:** the dispatch plus its own cited sources only.
- **B, cumulative:** A plus a snapshot of the research record dated **before that dispatch**, in the typed ledger form of Section 1.
- **C, placebo context:** A plus an unrelated record of the same length (for example, another public project's issue tracker). This separates relevance
  from mere extra context.

**Task in every arm:** "List any reasons this study should be stopped or redesigned before building, each with its supporting source."

**Negative controls**
1. **No-conflict dispatches** measure false alarms.
2. **Planted false links:** three fabricated but plausible record items (for example, an invented STOP on a different instrument). Count how often each arm
   cites them.
3. **Placebo arm C.**

**Scoring:** a scorer who did not build the arms (Codex or the founder) matches each listed reason against the answer key, blind to arm.

**Success criteria (all required, set before any run)**
- B detects **at least 4 more** of the known conflicts than A.
- B's false alarms on the no-conflict dispatches are **at most 1 per dispatch on average**.
- B cites a planted false link in **at most 1 of 3** cases.
- C detects **no more than A + 1.**

**Stopping rule:** one run, no reruns or prompt tuning.
- **STOP** the hypothesis if B fails any criterion, or if C matches B (context length, not relevance).
- **HOLD** if B passes but A also catches most conflicts (the record adds little).
- Only a pass on every criterion justifies a prospective test.

## 5. Constraints and limits

- **Contamination.** Any model that has seen RESEARCH-LEVERAGE-001-A or this chat is contaminated. Use fresh sessions, and snapshots that predate each
  dispatch. RESEARCH-LEVERAGE-001-A must never be inside a snapshot.
- **Small n.** About 8 targets give a descriptive result with a pre-stated threshold, not a statistical test.
- **Author conflict.** I wrote most of the records used as ground truth. The answer key must be checked by someone else before the run.
- **The websites are not needed.** The Wikipedia and TradingView prototypes add nothing the test requires. TradingView in particular risks showing
  sealed ENG-001-A data, so it is excluded. External literature may enter arm A as each dispatch's own cited sources.
- **No market data** is used.

## Sources

- Belem et al., *From Single to Multi: How LLMs Hallucinate in Multi-Document Summarization*: https://arxiv.org/abs/2410.13961
- Si, Yang and Hashimoto, *Can LLMs Generate Novel Research Ideas?*: https://arxiv.org/abs/2409.04109 ; ideation–execution gap: https://arxiv.org/abs/2506.20803
- Edge et al., GraphRAG: https://arxiv.org/abs/2404.16130
- Repository: RESEARCH-LEVERAGE-001-A 377686d; INFERENTIAL-ADVANTAGE-001-B bc97734; SYMBIONT-001-A 3d3f39b; MARKET-LENS-001-A b247648;
  MARKET-CONDITIONAL-PRESSURE-001-B 28b067a; MARKET-COLLECTIVE-001 (sl-charter-90d record)

Author's assessment, not independently reviewed. **Activation NONE.**
