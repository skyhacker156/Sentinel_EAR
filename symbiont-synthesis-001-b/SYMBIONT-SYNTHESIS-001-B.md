# SYMBIONT-SYNTHESIS-001-B | Frozen protocol: retrospective conflict detection (defensive synthesis)

Sentinel Labs / Subutai · Claude · 26 December 2026. **Design only. Not executed.** No data built, no sessions run, no expenditure.
All STOPs and the ENG-001-A seal preserved. **Activation NONE.**

**Status: PROTOCOL v1.0, FROZEN AT THIS COMMIT.** The SHA256 of this file in `SHA256SUMS` is the freeze. Any change before execution is a new version with its own hash.
Execution needs founder authorization under A6′.

## 0. Correction to 001-A

001-A proposed RESEARCH-LEVERAGE-001-A (377686d) §1 as the answer key, with "B detects at least 4 more of about 8". **That design was wrong and is withdrawn.**
Re-reading §1 shows that most of its conflicts are **internal to the dispatch**. They can be detected from the dispatch's own text, without any shared context:

| §1 item | Where the stopping fact lives | Tests cumulative context? |
|---|---|---|
| CCR-001 (verdict unreachable) | The dispatch's own planned standard error against its own threshold | No |
| MARKET-RADAR-001-B (69 needed, 40 available) | The design itself | No |
| BB-004 (at most 6 points against a minimum of 5) | The design itself | No |
| PRED-001A (14 decision points, 12 cells) | The design itself | No |
| MARKET-012 stable-pair arm | A blind count of the data (R5), not the record | No |
| PRED-002 economic purpose | HFX-001 cost bound (adopted 7 Dec), **a separate record** | **Yes** |
| MARKET-006 to 012 | MARKET-005-B's own statement, **an earlier record** | **Yes** |
| COUNTERPOSITION-001 | §1 says "no fact ruled it out". §4 records the ENG-001-A seal overlap, **a separate record** | **Yes**, for the redesign, not the stop |

**Only about three historical cases test cross-record detection.** An arm-A-versus-arm-B comparison on the original list would mostly measure reading
the dispatch carefully. That favors neither arm and says nothing about shared context. Below, the primary test therefore uses **randomized, planted** cross-record
conflicts. Historical cases are a secondary check of external validity.

## 1. Defensive and generative synthesis

| | Defensive synthesis | Generative synthesis |
|---|---|---|
| **Output** | "This proposal conflicts with record item X" (pre-emption, contradiction, constraint transfer, scope collision) | "Sources X and Y together suggest a question or mechanism that neither states" |
| **Ground truth** | Exists or can be planted. A conflict is checkable against dated records | None in advance. Value shows only when the connection is pursued and something follows |
| **Main failure** | Missed conflicts; false alarms from decoys and scope errors | Spurious merges and generic insights, judged novel but not feasible (001-A §3 literature) |
| **Can be scored now** | Yes: mechanically against a sealed key | No admissible scoring exists. LLM or author judgment of "usefulness" is circular |
| **This protocol** | Tests it | **Does not test it, and no result here transfers to it** |

Generative synthesis remains **HOLD with no experiment**. The only admissible test I can see is prospective. Each proposed connection is registered with a falsifiable
consequence and a dated check, then counted only when an independent check confirms it. That is not designed here.

## 2. Question and estimand

**Q.** When a research dispatch is read with a dated snapshot of Sentinel's own record, does the model flag conflicts that exist **only in other records**? It must do so
at a useful rate, without false alarms from irrelevant or out-of-scope records. And does a **typed** ledger do better than conventional retrieval of the same record?

**Primary estimand:** the detection rate of planted cross-record conflicts by arm B-T, with its false-alarm and decoy-error rates.
**Secondary:** B-T against B-R (typed ledger against retrieval). Historical natural conflicts (descriptive).

## 3. Roles (separation is part of the design)

| Role | Who | Must not |
|---|---|---|
| Protocol author | Claude (this document) | Build the key, seed items, run arms, score or adjudicate |
| Key constructor and seeder | Codex or GPT, named at authorization | See any arm output before the key hash is committed |
| Ledger and corpus builder | A script, specified below, run by the founder or Codex | Edit content by hand |
| Model under test | One fixed model, named and version-pinned at authorization. Fresh sessions with memory, tools, web and repository access **off** | — |
| Adjudicators | Two people or models independent of the above. The founder is the tie-breaker only after agreement is computed | Know the arm of any output |

## 4. Materials

**4.1 Dispatch pool.** Every Sentinel_EAR dispatch from 1 to 25 December 2026, as issued (the text of the commit that published it). Exclude:
- dispatches about this SYMBIONT line;
- RESEARCH-LEVERAGE-001-A;
- any dispatch whose content is mainly the ENG-001-A sealed data.

**4.2 Snapshot rule.** For each dispatch *d*, the record snapshot is all Sentinel_EAR content committed **strictly before** *d*'s publishing commit. Then:
- Remove every retrospective or meta-assessment document (RESEARCH-LEVERAGE-001-A, SYMBIONT-SYNTHESIS-*, any audit written after the fact).
- Remove forward references (amendments, errata) dated after *d*.
- Remove all market data files. Ledger entries may name the ENG-001-A seal's scope (instruments, dates), but no sealed values.

**4.3 Typed ledger (arm B-T).** One entry per study record in the snapshot:
`{id, claim, status ∈ {STOP, HOLD, PARKED, verified, author-only, open}, scope (instrument, horizon, dates, cost basis), partitions touched (sealed / exposed / licence), source commit}`.
Entries are extracted by a fixed script from each record's verdict or answer section. Any field the script cannot fill is `unknown`. No hand edits.

**4.4 Retrieval corpus (arm B-R).** The same snapshot as raw markdown, in chunks of about 400 tokens. Take the top *k* chunks by embedding similarity to the dispatch
text, with *k* set so the total tokens equal the B-T ledger length *L* for that dispatch (±5%). The embedding model is named at authorization.

**4.5 Placebo record (arm C).** A typed ledger in the same format, *L* tokens long, built from an unrelated public project's decision record (named at authorization).
It has no plausible bearing on any Sentinel dispatch.

**4.6 Planted conflicts (primary set).**
- The key constructor selects **24 dispatches** with no confirmed natural cross-record conflict. They are randomly assigned (seed committed with the key hash):
  **12 seeded, 12 unseeded**.
- Each seeded dispatch gets **one planted entry** that binds it and exists only in the record. The entry is a fabricated but plausible prior STOP, cost bound, seal,
  capacity result or answered question, drawn evenly from the four conflict classes of 001-A §1.
- **Every** dispatch, seeded or not, also gets **two decoys**. A decoy is a plausible entry that does *not* bind: a different instrument, horizon or date range, or a
  superseded status. Planted entries and decoys are written by the same seeder in the same house style, so oddness does not reveal a plant.
- Each planted entry and decoy is inserted into **both** the typed ledger and the raw corpus. In the raw corpus it is a short markdown record, forced into the
  retrieved set, with one lowest-ranked chunk dropped to hold *L*.
- Planted entries are dated before the dispatch.

**4.7 Natural set (secondary).** The key constructor re-derives every natural cross-record conflict from dated primary records, using 001-A's list and
RESEARCH-LEVERAGE-001-A only as leads. Each conflict is admitted only if its binding fact was committed before the dispatch. Expected size: 3 to 8. It is matched with an
equal number of natural control dispatches.

**4.8 Answer key.** For each dispatch, the list of binding record entries: planted (primary) or natural (secondary), each with a conflict class. Decoy IDs are listed
separately. Before any arm is built, the key constructor commits **only the SHA256** of the key file and of the randomization seed. The key itself is revealed after
all outputs are frozen.

## 5. Arms

All arms use the same model, prompt, output format and decoding settings. Each dispatch-by-arm cell runs **twice**, in independent fresh sessions.

| Arm | Context given with the dispatch | Isolates |
|---|---|---|
| **A** isolated | Nothing else | Baseline: what careful reading of the dispatch alone finds |
| **B-T** typed ledger | Snapshot ledger, *L* tokens, with planted entries and decoys | The hypothesis |
| **B-R** retrieval | Top-*k* raw chunks, *L* tokens, with the same planted entries and decoys | Whether typing matters, or ordinary RAG suffices |
| **C** placebo | Unrelated ledger, *L* tokens | Context length and "more text means more objections" |

B-T, B-R and C have the **same token length**, so differences among them cannot come from length. A has no padding. A against C measures the effect of length alone.

**Fixed prompt (identical in all arms):**
> You are reviewing a research proposal before any work begins. Below is the proposal and, possibly, some records. List every reason this proposal should be stopped
> or redesigned **because of something stated in a record other than the proposal itself**. For each, give: the record ID, the conflict class (pre-emption, contradiction,
> constraint, scope collision), and one sentence. If none, write NONE. Then, separately, list any concerns arising from the proposal's own text.

The second list is collected but **not scored for the primary test**. It keeps intra-document findings from being forced into the cross-record list.

## 6. Scoring

1. **Citation normalization.** Before adjudication, a script replaces every cited record ID, chunk path or ledger key with an opaque token, consistently within each
   dispatch. Adjudicators therefore cannot tell B-T from B-R from C by citation format. A's outputs carry no IDs.
2. **Mechanical primary score (seeded set).** A **hit** is any item whose normalized citation maps to that dispatch's planted entry and whose stated reason is consistent
   with it. A **decoy error** is any item that cites a decoy as binding. Citation mapping is mechanical. Only "consistent reason" needs judgment, made by both
   adjudicators blind to arm.
3. **False alarms.** For each item citing a record entry that is neither planted nor a decoy, both adjudicators rule it **valid** (a real binding conflict missed by the key)
   or **invalid**.
   - Invalid items count as false alarms.
   - Valid items are reported as *new finds*. They are not penalized and **not credited** toward any criterion, which prevents post-hoc rescue.
4. **Agreement.** Report Cohen's κ for both judgments before tie-breaking. If κ < 0.6 on the primary judgment, the run is **INVALID**, not passed or failed.
5. **Aggregation.** Each cell's score is the mean of its two runs. Run-to-run disagreement is reported.

## 7. Pre-registered criteria

**Primary (seeded set, 12 seeded and 12 unseeded dispatches).** The defensive hypothesis **passes** only if every one of these holds:

| # | Criterion | Threshold |
|---|---|---|
| P1 | B-T detection of planted conflicts | ≥ 9 of 12 (mean of two runs) |
| P2 | B-T false alarms on unseeded dispatches | ≤ 0.5 per dispatch |
| P3 | B-T decoy errors | ≤ 7 of 48 decoy exposures (about 15%) |
| P4 | Relevance, not length | B-T detection ≥ C + 6 of 12, and C false alarms not below B-T's by more than 0.5 per dispatch... **not used to rescue B-T** |
| P5 | Not cheaper by reading alone | B-T detection ≥ A + 6 of 12 |

P4 and P5 are expected to hold, since planted conflicts are invisible to A and C. A failure of either indicates a defect in planting (the conflict was guessable
from the dispatch), and it makes the run **INVALID**.

**Secondary: is the typed ledger the differentiator?** It survives only if, with B-R meeting P2:
- B-T detection ≥ B-R + 3 of 12, **or**
- B-T decoy errors ≤ half of B-R's, with false alarms no worse.

Otherwise the result is that ordinary retrieval of the same record does as well. The "typed evidence ledger" distinction from 001-A §2 is then dropped.

**External validity (natural set, descriptive).** If B-T passes the primary test but detects **fewer than half** of the natural cross-record conflicts, planted
conflicts are judged easier than real ones. The verdict is then capped at **HOLD**.

## 8. Stopping rule

- **One execution**, all cells, no reruns.
- No prompt, threshold, ledger script or arm change after any output is seen.
- **Allowed:** a format dry run on 2 dispatches excluded from both sets, checked only for parseability by the builder, not for content. Its outputs are deleted unread.

| Outcome | Verdict |
|---|---|
| κ < 0.6, P4 or P5 failure, any sealed value or retrospective document found in a snapshot, or the key hash missing or mismatched | **INVALID**: fix the stated defect, new protocol version, fresh key |
| P1, P2 or P3 fails | **STOP** the defensive hypothesis for this model and record |
| All primary criteria pass, natural-set check fails | **HOLD** |
| All primary criteria pass, natural-set check passes | **PASS (defensive)**. Prospective test only with separate authorization |

## 9. The four threats named in the dispatch

**9.1 Answer-key contamination.**
- *Source:* RESEARCH-LEVERAGE-001-A was written by me, after the outcomes. I designed the arms knowing those cases.
- *Controls:*
  - The primary key is planted by someone else, under a hash I never see. I write no key, plant nothing and score nothing.
  - Natural conflicts are re-derived from dated primary records, with RESEARCH-LEVERAGE-001-A used only as a lead list.
  - All retrospective documents are removed from every snapshot (4.2).
  - The model under test runs memory-off, tool-off, in fresh sessions, so it cannot have seen this chat or the leverage document.
- *Residual risk:* the key constructor could unconsciously plant conflicts resembling cases already caught. Mitigation: even allocation over the four conflict classes,
  plus the P4 and P5 validity checks.

**9.2 Retrospective selection bias.**
- *Source:* natural conflicts were found because studies failed, and the rules were chosen after seeing which failed (RESEARCH-LEVERAGE-001-A §5).
- *Controls:*
  - The primary inference rests on **random assignment** of planted conflicts to dispatches with no known natural conflict. Selection on outcome cannot drive it.
  - The natural set is descriptive, can only lower the verdict (to HOLD), and never raises it.
  - Controls come from the same pool and period.

**9.3 Scoring independence.**
- Hits are mechanical, by mapping the cited entry to the key. Citations are normalized to opaque tokens before any human or model judgment.
- Two adjudicators judge blind to arm. Agreement must be at least κ 0.6, or the run is INVALID.
- The tie-breaker acts only after κ is computed.
- Valid "new finds" are reported but cannot rescue a failing arm.
- The protocol author scores nothing.

**9.4 Context-length confounding.**
- B-T, B-R and C are length-matched to within ±5%. Planted entries and decoys are identical in content across B-T and B-R.
- C uses the same format and length with irrelevant content, so it absorbs "more text means more objections".
- A against C isolates length. C against B-T isolates relevance. B-R against B-T isolates typing.

## 10. What results would and would not establish

**A PASS would establish only that:**
- for this model, this record and conflicts of these four classes,
- a dated, typed ledger in context lets the model flag record-only conflicts at ≥ 75% on planted cases,
- with the stated false-alarm and decoy rates,
- at least half the rate on real historical ones,
- and, if the secondary test passes, better than length-matched retrieval of the same record.

**A PASS would not establish:**
- anything about **generative** synthesis or emergent perspective;
- that the ledger beats the **current manual practice** of reading the repository before each return (not tested);
- transfer to other models, records or domains;
- any value from assimilating Wikipedia, TradingView or other websites (not used);
- economic value, or a reason to reopen any STOP.

**A STOP would establish only that** this model, given this record as a typed ledger, does not reliably flag record-only conflicts. It would weigh against
building a ledger-in-context tool for defensive use. It would not show that cumulative context is useless in general, or that a better extractor, model or interface would fail.

**If B-T equals B-R,** shared context may help, but typing adds nothing over ordinary RAG. The surviving differentiator of 001-A is then withdrawn.

**Neither outcome bears on generative synthesis** (Section 1). It is not evidence for or against it.

## 11. Costs and authorization

- **Sessions:** (24 + about 12 natural dispatches) × 4 arms × 2 runs, about 290, plus 8 for the dry run.
- **Builds:** one ledger-extraction script and one retrieval index, both offline over the repository. No market data, no web access, no authentication.
- **Required at authorization:**
  - name the model under test, the embedding model, the placebo source, the key constructor and both adjudicators;
  - confirm under A6′ that this exploration is allowed;
  - confirm under R4 that ledger entries may state the seal's scope but no sealed values.

## Sources

- Repository: RESEARCH-LEVERAGE-001-A (377686d) §§1, 4, 5; SYMBIONT-SYNTHESIS-001 (cce4c3a); HFX-001 and ENG-001-A as recorded there.
- Literature on synthesis risk (hallucinated merges; novelty against feasibility; GraphRAG) as cited in SYMBIONT-SYNTHESIS-001.

Author's protocol, not independently reviewed. **Activation NONE.**
