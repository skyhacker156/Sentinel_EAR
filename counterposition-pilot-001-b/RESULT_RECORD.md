# MARKET-COUNTERPOSITION-PILOT-001-B | Result record

Sentinel Labs / Subutai · Recorded by Claude · 25 December 2026, from the founder's pasted window text. **EXPLORATORY. NOT VERSION D. NOT EVIDENCE ABOUT P.
RETURNS NOT CALCULATED.** Runner not independently verified.

**Disposition: COMPLETE, exit code 0. The single attempt is spent.**

## As reported

```
CODE_SHA256=12d5bbec0ef5b47f9e24aa5abbf732bd372a324ca5400277279d286d51dbf607
ENDED: COMPLETE | requests 10 | bytes 422498
2026-12-01  bars 390  missing   0  usable True   breakouts 13  excluded 0  failures  7  holds  6
2026-12-02  bars 390  missing   0  usable True   breakouts 10  excluded 0  failures  4  holds  6
2026-12-03  bars 390  missing   0  usable True   breakouts 11  excluded 0  failures  4  holds  7
2026-12-04  bars 390  missing   0  usable True   breakouts 11  excluded 0  failures  6  holds  5
2026-12-07  bars 390  missing   0  usable True   breakouts 12  excluded 0  failures  3  holds  9
2026-12-08  bars 390  missing   0  usable True   breakouts 11  excluded 0  failures  5  holds  6
2026-12-09  bars 390  missing   0  usable True   breakouts  9  excluded 0  failures  3  holds  6
2026-12-10  bars 390  missing   0  usable True   breakouts 12  excluded 0  failures  4  holds  8
2026-12-11  bars 390  missing   0  usable True   breakouts 11  excluded 0  failures  5  holds  6
2026-12-14  bars 390  missing   0  usable True   breakouts  8  excluded 0  failures  1  holds  7
TOTAL       bars 3900  breakouts 108  excluded 0  failures 42  holds 66  missing_minutes 0  usable_sessions 10
seconds: acquisition 5.97, processing 0.117
SUMMARY_SHA256=aeee82c90cfafc19b068d3a80915c32c2a0f341a86c06ae99bf6c7b358586926
```

## Checks

- The code identity equals the frozen one. Rows add up to the totals, and failures plus holds equal breakouts in every session.
- 18 of 18 offline tests passed twice on the founder's Windows machine.
- The summary hash is recorded as reported. I have not seen the summary file or the request log's hash, so neither is confirmed here.

## Findings

| Question | Answer | Limit |
|---|---|---|
| Does SIP access work? | Yes, on 25 December 2026, for ten December sessions | Says nothing about 2016 to 2024 |
| Are real bars complete? | 3,900 of 3,900 minutes. All ten sessions usable | Recent, ordinary sessions |
| Does the detector run on real bars? | Yes, with no data fault | Operational only |
| Breakouts a session | 10.8. Plan 13 | 95% range about 9.7 to 11.9, so below plan |
| Failures a session | 4.2. Plan 5.2 | 95% range about 3.0 to 5.4, so consistent with plan |
| Failure share | 38.9%. Plan 40% | 42 of 108 |
| Speed | 6.0 s to download, 3.6 s of it built-in pauses. 0.12 s to process | |

The ranges treat the ten sessions as independent. They come from one month that straddles the start of 23-hour trading.

**For Version D:** at 4.2 failures a session, 2,246 sessions would give about 9,400 failures against a floor of 3,000. Even the low end of the range gives
about 6,700. The planning SE would rise from 0.113 to about 0.126 bp, if moves are as large as planned. The sample stays adequate. **Nothing in Version D changes.**

## Windows findings for E3

- **The paste rehearsal earned its place.** Pasting both lines together put the second line into the key prompt: 96 characters, exactly that line's
  length. In the live run the same slip would have spent the attempt or been refused. For E3, the two rehearsal lines will be issued as separate blocks.
- The launcher, hash checks, hidden prompts and Python 3.12 worked on the founder's Windows machine. The PowerShell version was not printed.
- Still untested on Windows: the formal study's `Setup`, its `numpy` and `tzdata` packages, and its own SelfTest.

## Status

- **Concealed and kept:** the bars stay in `SentinelRuns\PILOT_001_EXPLORATORY`. Using them needs a separate authorization.
- **Not consumed:** E3 and E4. The 2025 to 2026 holdout stays sealed.
- **Pilot activation: ended.** HFX-001 STOP preserved. All other activation NONE.
