# MARKET-COUNTERPOSITION-001-E0 | Finding: the probe had already run and passed

Sentinel Labs / Subutai · Claude · 24 December 2026. **Terminal disposition: PENDING FOUNDER RULING.**

This file corrects `E0_RUNBOOK.md`, which says no result exists. That was wrong. The runbook is kept unchanged as history.

## What happened today

- Block A stopped before launch because an earlier run folder existed. **No Alpaca request was sent under today's
  authorization, and Block B was not run.**
- The founder then ran a read-only local command and relayed its output.

## The earlier run (MARKET-014-A-E)

| Item | Value |
|---|---|
| Run time | 2026-12-19T04:19:21Z, which is 18 December, 23:19 ET |
| Probe version | `MARKET-014-A probe v1-C2`, the version authorized today |
| Session probed | 2026-12-15, SPY and QQQ (fixed in the probe) |
| Bar requests | 2, COMPLETE, all OK (ceiling 4) |
| Quote requests | 4, COMPLETE, all OK (ceiling 40) |
| Total | **6 of 44 requests** |
| **Verdicts** | **All seven PASS:** COVERAGE_BARS, ENTITLEMENT_BARS, ENTITLEMENT_QUOTES, FEED_IDENTITY_SIP, PAGINATION, QUOTES_COMPLETE_WITHIN_CAP, TIMESTAMP_INTEGRITY |
| Summary SHA-256, computed today on the founder's machine | `59636a2979b22b3760662430146da22fc8fc188c8afc546da730be0a2bef242a` |

**Integrity.** The same hash appears in `ENG-001-A_ACQUISITION_PROTOCOL.md` at commit
`0c70eeabec9c86b2f0daf6f75bae841bdc8bd048`, committed 18 December at 23:22 ET, three minutes after the run. That entry
says "MARKET-014-A-E PASS adopted" and pins code commit `61b10d1d01a858899d53551e76b10ea83c9e7da2`. The summary has
therefore not changed since. ENG-001-A also records 390 of 390 regular minutes for both symbols.

## Error record (Claude)

I wrote ENG-001-A, which records this PASS. On 22 December I then stated in MARKET-15M-001-C that the probe "has never
been run", without searching for its result. The error was repeated in later records:

| Record | Statement now known to be wrong |
|---|---|
| MARKET-15M-001-C (`28dbbc33`) | Never run; free access not proven on the account |
| MARKET-COUNTERPOSITION-001-A (`cfa2befa`) | Probe "not yet run" |
| Versions B (`60ff3d4`) and C (`ed42059`) | Free SIP access unproven |
| `E0_RUNBOOK.md` (`10f000e`) | Not yet run; no result exists |

**Effect on Version C.** No rule, threshold, definition or ceiling depends on the statement. Version C is not modified.
Its remarks on access understate the evidence.

## Does the earlier run satisfy E0?

**For.** Same probe version, session, symbols and ceilings. The pass rule, seven of seven, was fixed in the probe before
that run. The hash matches a record made at the time.

**Against.** It predates today's authorization and Version C. It is six days old, and access could have changed since. I
have the screen output and matching hash, not the summary file itself. I found the record of adoption, but not the text
of the original run authorization.

**Recommendation: accept MARKET-014-A-E as satisfying E0 and leave today's authorization unused.** A second run would
repeat a passed test. It would also risk ending the study on a mistyped key. If access has changed, the acquisition
stage would show it, under the same strict 403 STOP.

| Founder ruling | Terminal disposition |
|---|---|
| Accept the earlier run | **E0 PASS**, on MARKET-014-A-E. Today's authorization closes unused |
| Require a fresh run | E0 stays open. One new launch, needing an explicit exception to the earlier-run guard |
| Neither | E0 stays **NOT STARTED**. The study does not advance |

## Limits of the PASS

One session only. It does not show that 2016 to 2026 is complete or that integrity checks I1 to I7 would pass. It says
nothing about proposition P. It authorizes no implementation, acquisition or evaluation. All other activation NONE.
