# Hypothesis Parking Lot

Status: OPEN LOG — not a research assignment, not a dispatch, no board entry.
Created: 2026-12-19 (Claude, at founder's instruction "advance")

## Purpose

Capture market (or other) observations as one-line candidate hypotheses
**without opening a research line**. Entries are reviewed only at the end of
the 90-day window; the few that still look interesting become candidates for
the next preregistered study.

## Rules

1. One line per entry. No analysis, no data pulls, no code.
2. Observation source may be informal (e.g. TradingView chart, indicative data).
   An entry is **not evidence** and is never cited as a finding.
3. No action follows from an entry: no trading, paper or live; no new dispatch;
   no redesign of an active study.
4. Each entry states what would test it, so it can later be preregistered
   on primary data (exchange/broker APIs, public records), committed to Git.
5. Review cadence: weekly glance optional; formal review only at the
   90-day checkpoint. Entries older than the review are either promoted
   (to a proposal), kept, or struck with a one-word reason.

Holds preserved: HFX-001 STOP, MARKET sequence closed, AR line parked,
no financial execution, Activation NONE.

## Suggested fixed watch layout (weekly, optional)

- BTCUSD daily, with volume
- BTC perpetual funding rate and open interest
- DXY and VIX (macro backdrop)

Same layout each time, so entries are comparable.

## Entries

| # | Date | Instrument / domain | What was seen (one line) | What would test it | Status |
|---|------|---------------------|--------------------------|--------------------|--------|
| 1 | 2026-12-19 | AI-assisted research governance | Prior-art return (methods branch @ b2ebe9f5) proposes: with tasks, models and token budget fixed, does blinded artifact-pinned review (no author rationale) lower false-certification on seeded methodological defects vs context-sharing review? | Prerequisites per the return: seeded-defect benchmark, power analysis allowing inter-model correlation, automated API isolation replacing human relay. Charter non-goal until 2027-03-19 | open |
| 2 | 2026-12-20 | TradingView observation instrument (MARKET-RADAR-001) | Founder dispatch for a Pine Script v6 indicator on TradingView Basic: relative volume, volatility expansion/compression, VWAP displacement, momentum divergence, BTC/ETH relative-strength disagreement, dashboard. Founder chose to park it (charter non-goal; TV-001 STOP for development in window) | Not a hypothesis yet: at review, state which observation it would test and against what primary data. Build only after 2027-03-19 or by dated charter amendment; check Basic plan limits against official docs then | promoted (founder amendment A1, 2026-12-20; MARKET-RADAR-001-A) |

Status values: open · promoted · struck (reason)
