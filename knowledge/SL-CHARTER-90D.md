# SL-CHARTER-90D — Sentinel Labs 90-Day Success Charter

Status: ADOPTED by founder instruction ("ok complete the charter info"), 2026-12-19
Window: 2026-12-19 → 2027-03-19
Authored: Claude (drafted 2026-12-19; recorded at founder's instruction)
Authority: founder. Under SL-KNOW-001-E, Git is the authoritative record; this
charter governs which work is prioritised, not how any study is run.

## Definition of success

By 2027-03-19, Sentinel Labs is **a sound company that owns its work, with one
completed real-data result and one artifact it can show.**

Success is not defined as a discovery, a trading edge or revenue.

## Goals

### G1 — Company sound (pass/fail)
- Sentinel Labs LLC annual report filed; company in good standing.
- IP assignment to Sentinel Labs LLC executed; signed copy retained.
- One folder holds formation, compliance and IP documents, ready for the
  intended future transfer of ownership.
- Founder files and signs. Claude prepares checklists and drafts only.
  Legal drafts pass the founder's legal review gate before signing.

### G2 — One study finished on real data (pass/fail)
- BRIDGE-001 goes from design review to a single preregistered run on BTS data.
- Independently verified (Codex); result committed to Git **whatever the
  verdict**, including NO ADVANTAGE.

### G3 — One showable artifact (pass/fail)
- A finished methods note on the preregistered, multi-model, provenance-checked
  research process, using MINI-008–011 or BRIDGE as the worked example.
- Read by at least one outside reader. Publication is the founder's call; the
  note must be finished either way.

### G4 — Discipline held (measured weekly)
- At most **one** active research study at a time.
- At most **three** items awaiting review.
- Git and the assignment board remain the only status sources.

## Explicit non-goals for the window
- No trading or financial execution, paper or live. Markets remain a downstream
  application domain.
- No new research lines. Q-SEIS (EDS-001) and the AR line stay parked as
  documented. Market observations go only to
  `knowledge/HYPOTHESIS_PARKING_LOT.md` (branch claude/hypothesis-parking-lot).
- No revenue target. Any paid interest arising from G3 is a bonus, not a measure.

## Checkpoints and fallbacks

| By | Checkpoint | If missed |
|----|------------|-----------|
| 2027-01-02 | G1 complete | Pause research work until it is |
| 2027-01-19 | BRIDGE-001-B-C1 verified by Codex; BTS terms of use and time zone confirmed in writing | If BTS terms are still unconfirmed 30 days after the request, switch G2's study to the Q-SEIS restricted historical sample (USGS ComCat, public domain), under preregistration |
| 2027-02-19 | BRIDGE-001 executed once | Record the partial state; no redesign |
| 2027-03-19 | Methods note finished and read by an outsider; 90-day review | — |

## Holds preserved
HFX-001 economic STOP; AR-MINI-002 HOLD; LCBench HOLD; AR line parked; MARKET
sequence closed; DSM-001 STOP. No experimental execution, external email or
acquisition without separate founder authorisation. Activation NONE.

## Change control
Changes to goals, dates or non-goals require an explicit founder instruction,
recorded as a dated amendment below. Adding a fifth goal is discouraged.

## Amendments

### A1 — 2026-12-20 (founder instruction, chat-relayed)
Founder dispatch SUBUTAI — MARKET-RADAR-001-A, confirmed by the founder at 18:43 ET
("Amend charter, proceed"), reversing the park recorded at `5d5e28e`.
- **Scope:** MARKET-RADAR-001-A only — TradingView browser reconnaissance, one Pine
  Script v6 observation indicator, reversible visual testing, and a Codex
  verification packet.
- **Lifts:** the non-goal "no new research lines" and the TV-001 STOP, for this
  scope alone.
- **Unchanged:** no trading or financial execution (paper or live), no broker
  connection, no purchases, no webhooks or notifications, no persistent
  collection, no predictive or economic claims; HFX-001 STOP and every hold above.
- **Goals:** unchanged. MARKET-RADAR-001-A does not count toward Goal 2 (it is an
  instrument, not a real-data study).
Chat-relayed founder authorization, not a cryptographic signature.

### A2 — 2026-12-20 (founder instruction, chat-relayed)
Founder chose "Amend (A2), design only" for SUBUTAI — MARKET-RADAR-001-B at 19:15 ET.
- **Scope:** MARKET-RADAR-001-B observational study **design and feasibility only**.
- **Excluded:** implementation, historical execution, data export, collection, strategies, and
  economic, selector or return-to-trade claims. Execution needs a separate founder authorization.
- **Unchanged:** HFX-001 economic STOP (this is not BTC selector research), every other hold, and all goals.
Chat-relayed founder authorization, not a cryptographic signature.

### A3 — 2026-12-20 (founder instruction, chat-relayed)
Founder dispatch SUBUTAI — MARKET-RADAR-001-B-I, 19:24 ET.
- **Scope:** implementation and source freezing of the MARKET-RADAR-001-B evaluator against the verified
  C1 + C2 specification, plus static verification.
- **Excluded:** adding the evaluator to any chart, executing against historical data, inspecting outcomes,
  parameter changes, and any economic or selector use. Execution needs a separate founder authorization.
- **Unchanged:** HFX-001 STOP, all holds and goals. The verified Radar is unchanged.
Chat-relayed founder authorization, not a cryptographic signature.

### A4 — 2026-12-20 (founder instruction, chat-relayed)
Founder dispatch SUBUTAI — MARKET-RADAR-001-B-E, 19:38 ET.
- **Scope:** one bounded historical observational evaluation with the frozen evaluator (SHA-256
  `deadae5d…1777`, candidate `2fc466d`, Codex verification `1276df4`). One execution each on
  COINBASE:BTCUSD 1D, then COINBASE:ETHUSD 1D. INFERENTIAL mode.
- **Excluded:** retries, substitutions, tuning, descriptive salvage, trading, broker, orders, alerts,
  webhooks, and economic or selector claims.
- **Unchanged:** HFX-001 STOP, all holds and goals.
Chat-relayed founder authorization, not a cryptographic signature.

### A5 — 2026-12-20 (founder instruction, chat-relayed)
Founder chose "Amend (A5), paper only" for SUBUTAI — PAPER-TRADER-001-CLAUDE at 19:54 ET.
- **Lifts:** the trading non-goal for **one paper-trading session only** (≤30 min, ≤$15 notional, one
  position, ≤3 round trips, stop at −$1, no leverage, no averaging down).
- **Unchanged:** live activation NONE; HFX-001 economic STOP (no economic or selector claim follows from a
  paper session); all other holds and goals. The non-goal resumes when the session ends.
Chat-relayed founder authorization, not a cryptographic signature.

### A6′ — 2026-12-24 (founder instruction, chat-relayed) — Revised institutional timetable
Adopted by founder instruction "adopt a6 as drafted" at 17:47 ET, given in reply to the A6′ draft and read as A6′. The parked MARKET-EDGE-001 draft "A6" remains unadopted. Adopted text: `knowledge/SL-CHARTER-90D_A6PRIME_PROPOSED.md`, commit `d66f5dc`, SHA-256 `16228a780640faa6973a85eaa935e197ab37d723beea696e670fb413959bab33`. Where it differs from the provisions above, A6′ governs; the original text and A1–A5 are preserved as history.


#### Reason
The founder's financial circumstances have materially changed the feasibility of the original institutional
timetable.

#### 1. G1 — Company sound (revised)
- G1 stays an **outstanding obligation**. Its contents are unchanged: the annual report filed, the IP assignment
  executed and a signed copy retained, and one document folder.
- Completion depends on the founder's available resources. There is no fixed charter deadline.
- The 2027-01-02 checkpoint row is withdrawn, along with its consequence "Pause research work until it is". **No
  automatic research suspension is attached to G1.**
- A G1 review becomes a standing item at the 90-day review and at each weekly cycle.

#### 2. G2 — One study finished on real data (replaced)
The original G2 named BRIDGE-001, with Q-SEIS as fallback. Both are closed. G2 is replaced by **G2′ — one study
selected on evidence**.
- **Selection.** The study is chosen by written opportunity selection. That record names the candidates, the evidence
  for each, expected compute and cost, and the reason for the choice. No domain is mandated.
- **Eligible domains.** Mathematical, scientific, computational and commercial questions are all eligible.
- **Discipline.** The study is preregistered with a frozen protocol where one applies, and run once. Independent
  verification (the Codex role) checks it, and the result is committed to Git whatever the verdict.
- **Success.** Pass or fail is judged by completion, not by a positive result. A G2′ that is selected but not finished
  by 2027-03-19 is recorded as partial, with no redesign.

#### 3. G3 — Showable artifact (retained)
- G3 is unchanged in substance. SENTINEL-METHODS-001 R4 is frozen, verified (`07f56db`) and authorized for release.
- It must be read by at least one outside reader by 2027-03-19.
- Distribution to anyone outside still needs separate founder authorization.
- The stopping rule adopted in FOUNDER-ADJUDICATION-001 stands.

#### 4. G4 — Discipline (retained)
- At most **one** active research study at a time.
- At most **three** items awaiting review.
- Independent verification is required before any result is treated as established.
- Prospective protocol freezing is required before any data or computation that bears on a result.
- Git and the assignment board remain the only status sources.

#### 5. Non-goals (revised)
- **Lifted:** the non-goal "No new research lines" is replaced by this rule. Founder-authorized research is permitted
  within existing resources, with no incremental expenditure. Each new line still needs its own founder dispatch and
  counts against G4.
- **Lifted:** "Markets remain a downstream application domain" no longer restricts selection. Domain choice falls
  under G2′.
- **Commercial exploration** is permitted as assessment and design. Any external contact, distribution, offer,
  purchase, subscription or other expenditure needs separate founder authorization.
- **Retained:** no trading or financial execution, paper or live, and no financial exposure of any kind. A5's single
  paper session is complete and is not renewed.
- **Retained:** no revenue target. Revenue is not a success measure.

#### 6. Holds and STOP dispositions
- Every existing STOP and HOLD is preserved, including HFX-001, AR-MINI-001/002, LCBench, DSM-001, BRIDGE-001-B,
  Q-SEIS, and the ANTIHYDRA and FRONTIER closures.
- A STOP reopens only by a separate founder decision citing **materially new evidence**. A change of charter alone
  does not reopen any STOP.
- MARKET-15M-001 and MARKET-COUNTERPOSITION-001-A stay on HOLD. Under A6′ they become eligible *candidates* for G2′
  selection. They are not authorized studies.

#### 7. Checkpoints (revised)

| By | Checkpoint | If missed |
|----|------------|-----------|
| Standing | G1 progress reviewed | Recorded; no research suspension |
| 2027-02-19 | G2′ study selected, protocol frozen and design verified | Record the partial state |
| 2027-03-19 | G3 read by an outsider; G2′ result committed; 90-day strategic review | — |

#### 8. What A6′ does not do
- It does not alter any statutory corporate obligation. Filing duties and deadlines under Massachusetts law apply
  whatever this charter says.
- It authorizes no expenditure, financial exposure, data acquisition, external distribution or experimental
  execution.
- It retroactively authorizes nothing. The out-of-charter exceptions recorded in FOUNDER-ADJUDICATION-001
  (`d36eb17`) remain exceptions for the 90-day review.
- It preserves the original charter, A1–A5, and all recorded exceptions and adjudications as historical records.

#### 9. Strategic review date
The strategic review date stays **2027-03-19**.
Chat-relayed founder authorization, not a cryptographic signature.
