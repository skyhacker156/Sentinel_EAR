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
