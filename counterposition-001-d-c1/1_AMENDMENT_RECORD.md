# MARKET-COUNTERPOSITION-001-D | Amendment record, corrected candidate D-C1

Sentinel Labs / Subutai · Claude · 25 December 2026. Records a chat-relayed founder ruling, not a cryptographic signature. Activation NONE.

**Status: FROZEN CANDIDATE D-C1, awaiting independent delta verification.** It replaces candidate `3569e1b6de5f3bb1eae7e241601a303238513ea1`, which
stays on record unchanged and received a HOLD. No code is changed. No data from the Version D sample or the ENG-001-A holdout has been
requested or seen. PILOT-001-B separately acquired ten December 2026 sessions, outside both, and calculated no returns.

## Founder ruling

> Preserve the ENG-001-A 2025–2026 sealed holdout. Authorize prospective use of the restricted 2024 SPY sessions exclusively for
> COUNTERPOSITION Version D, subject to independent design verification. Authorize bounded protocol amendment.

- **Sealed:** 2 January 2025 to 30 November 2026, for all ten ENG-001-A symbols.
- **2024:** SPY only, this study only, and only once this version passes verification. The other nine symbols keep their restriction.
- **Version D replaces C for execution.** C stays on record and must never be run. Running both would be a second run.
- **Use of the holdout is not authorized here.** If P is supported, a confirmation would need its own frozen protocol and founder
  release. If D ends in a STOP, Version C's permanence rule carries over: this rule is finished on SPY, holdout included.

## Calendar and acquisition

| Item | Version C | Version D |
|---|---|---|
| Last session | 2026-11-30 | 2024-12-31 |
| Weekdays, less full closures, less early closes | 2,846 − 103 − 22 | 2,347 − 83 − 18 |
| Required sessions, \|𝒮\| | 2,721 | **2,246** |
| First half | 1,361, to 2021-06-15 | 1,123, to 2020-07-01 |
| Second half | 1,360 | 1,123 |
| Monthly intervals | 131 | 108 |
| Request ceiling, allowing three pages a month on average | 393 | **324** |
| Usable sessions needed for the 98% test | 2,667 (at most 54 lost) | 2,202 (at most 44 lost) |
| Most sessions the trim can drop | 28 | 23 |
| Expected raw size | about 290 MB | about 240 MB |

- **Where three pages comes from:** the longest month has 23 trading days of up to 960 minutes, or 22,080 rows. That fits in three pages of
  10,000 **if the pages are filled**.
- **This is a planning allowance, not a guarantee of complete acquisition.** Partly filled pages and extra pagination could use up all 324
  requests first. A3 then applies: NO CONCLUSION, with no larger ceiling, retry or substitute feed.
- **The last request ends at 04:59 UTC on 1 January 2025.** That is 23:59 on 31 December in New York. It touches no sealed session.

## Sample adequacy

Scaled from 001-A's random-walk planning values. These are not market results.

| Measure | Version C | Version D | Limit |
|---|---|---|---|
| Expected failures | about 14,100 | about 11,700 | at least 3,000 |
| SE of mean C | 0.103 bp | 0.113 bp | at most 0.5 bp |
| Gross effect seen 80% of the time at t ≥ 2.24 | 0.32 bp | 0.35 bp | none |
| The same for failures minus holds | 0.41 bp | 0.45 bp | none |
| Gross effect needed to clear the 1.0 bp cost 80% of the time | 1.32 bp | 1.35 bp | none |

**The sample is adequate.** Failures could come in at about 25.64% of plan (3,000 ÷ 11,700) and still meet the floor. A quarter of plan, 2,925, would not. The SE could be four times larger and
still pass. What it cannot show is anything about 2025 or 2026.

The contrast row uses the ratio of SEs seen in the synthetic tests, about 1.29. It is rougher than the others.

## Earlier findings carried forward

| Finding | Carries over? |
|---|---|
| Design PASS `9d2ec441`, answers 1 to 7: population, dependence, total decisions, reproducibility, integrity, HFX-001, selection | **Yes.** The text they rest on is unchanged, apart from the lines in the ledger |
| Design PASS, answer 8: preservation of dates and ceilings | **No.** It is what this delta check replaces |
| E0 PASS `8d70f4f9`: access shown for one session, 15 December 2026 | **Yes, proposed.** That date is outside both the sample and the holdout. Verifier to confirm |
| E2 calendar check `31c41e21` | **Yes** for the first 2,246 dates. The new counts and split need checking |
| E2, C1-V and C2-V findings on scan, statistics, decisions, integrity and custody (`7a19b3ff` is the PASS) | **Yes** for modules that stay byte-identical. The code still pins C and cannot run D |
| Windows PowerShell 5.1 | Still untested |

## Sequence

1. Codex design verification. It was planned for 26 December. The founder brought it forward, and Codex returned a **HOLD** with two findings
   in chat on 25 December 2026. Codex then checks the corrections (`7_DELTA_VERIFICATION_PACKET.md`). That check has not happened yet.
2. On PASS and a founder dispatch: the code change listed in `C_TO_D_CHANGE_LEDGER.md`, with synthetic tests only.
3. Codex delta check of that code.
4. The Windows check on the final code (`WINDOWS_PROCEDURE.md`). A rehearsal on the present code can come first if authorized.
5. A separate E3 dispatch.

This file's commit is the ruling reference that E3's authorization record will need.

**Governance:** one active study, this one. Review queue 2 of 3: R4 readership and this packet. HFX-001 STOP preserved. All deadlines unchanged.
