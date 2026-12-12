# RADAR-001-C3-V continuation | authority assessment for a bounded multi-instrument session

B1 status: PASS at 26363549fb2260264aa638bbcb7cca2a6064a84c. Evidence is in RADAR-001-C3-V_CLAUDE_RETURN.md and was not re-run.

## Finding: existing authority and code do not support dynamic selection inside one session

1. No standing order authority. Every order needs a one-use FD-TRIP release (D13T_MANUAL_TRIP). All holds stand.
2. The pair is bound before any order. The D11R, Step F and FD-TRIP records must carry the same symbol and asset_id (`paper_pair.released`). The policy digest is specific to the pair (grid, minimum, maximum). A pair key is refused outside stepf and trip, so the START/session scope cannot carry one.
3. Track B (P3 bounded session execution) is offline only, not adopted and BTC-scoped.

A "select inside the session" model would need a new release type (declared candidate set, digest per candidate) plus implementation and verification. That is outside this dispatch.

## Shortest path with no implementation: compress the existing chain into one sitting after selection

Authority you issue | Action | Window
---|---|---
FD-RADAR-RO-1 | Read-only readiness plus snapshot | same day
FD-ORC002-R2 | 900 s recording, then offline RADAR screen; you select the pair | ~20 min
FD-B-2 for the pair | D11R GET-only | then immediately
D2R adoption | Type the D11R policy digest | -
FD-STEP-F for the pair | Step F GET-only | handoff 300 s
FD-TRIP for the pair | Trip: typed BUY token, then S plus typed SELL token | entry 300 s, exit 1200 s

## Essential safety controls (keep)

Paper-only host and credentials; symbol and asset_id bound at send; fresh quote plus marketability check; typed BUY and SELL confirmations; one entry and one SELL; flat, no open orders and cash = equity at start; a BREACH blocks further orders; $15 BUY reservation cap; R20 daily loss stop; no automatic exit or protective orders; one-use releases (no replay).

## Inherited governance (built for autonomous or unattended execution; could be relaxed later by founder decision plus implementation)

A separate D11R and digest adoption for each pair; the D11R -> Step F -> 300 s handoff chain repeated for each pair; predecessor-closure chaining; exact match between RADAR terms and the release; the 1200 s exit cutoff, which overrides founder exit authority when it expires (the most consequential for a first trip); one trip per release.
