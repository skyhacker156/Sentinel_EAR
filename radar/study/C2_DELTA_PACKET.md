# MARKET-RADAR-001-B-C2 — Delta verification packet (Codex, documentary)

Candidate: `radar/study/MARKET-RADAR-001-B_DESIGN_C2.md` (SHA-256 in `C2.sha256`). Base: C1 `66a55e9`,
verified `eb3fdbe`. Check only the seven items. PASS / FAIL / CANNOT CHECK, one line each, to
`codex/market-radar-001-b-c2-v`.

1. Are invalid OHLC data and calendar gaps separated from valid zero-range days (C2-1)?
2. Are group, stratum, quarter and denominator frozen at t, with later exclusion on data validity only
   (C2-2)?
3. Are valid zero-range days retained in cumulative TR (C2-3)?
4. Do zero S and nonpositive ATR have a defined treatment, with no silent exclusion of valid outcomes
   (C2-4)?
5. Is the denominator frozen at t, with Y resolved once at t+5 (C2-5)?
6. Is the replication matrix complete, covering directional, equivalent, inconclusive, insufficient,
   invalid and not-assessed cases (C2-6)?
7. Does INVALID RUN take precedence, is the mode fixed at freeze, and is there no salvage from an aborted
   run (C2-7)?
8. Is no parameter, hypothesis or unaffected C1 clause changed? Check with
   `git diff 66a55e9 -- radar/study/MARKET-RADAR-001-B_DESIGN_C1.md` (expect empty).
