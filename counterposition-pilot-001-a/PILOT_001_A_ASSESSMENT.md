# MARKET-COUNTERPOSITION-PILOT-001-A | Feasibility of a bounded real-data snapshot

Sentinel Labs / Subutai · Claude · 25 December 2026. Assessment only. Nothing built, acquired or run. HFX-001 STOP preserved. Activation NONE.

**Verdict: FEASIBLE today without Codex, as an exploratory check of access, data shape and event counts.** It cannot test the
hypothesis. **I recommend holding back the returns until Version D's evaluator is frozen**, because Version D's void rule might cover them.

## 1. Sessions

**Ten full sessions: 1, 2, 3, 4, 7, 8, 9, 10, 11 and 14 December 2026.** The rule is the unbroken run from the first session after the
ENG-001-A holdout to the last before the first date this project has already opened.

| Period | Status |
|---|---|
| 2016 to 2024 | Version D. Excluded |
| 2 January 2025 to 30 November 2026 | ENG-001-A sealed. Excluded |
| **1 to 14 December 2026** | **Proposed.** No earlier project use of SPY found |
| 15 December | MARKET-014-A probe: SPY and QQQ SIP bars on your machine |
| 16 December | Clean, but would break the run |
| 17 December | IEX tape, studied repeatedly in MARKET-004 to 012. That line is closed |
| 18 to 23 December | Clean. Spare |
| 24 December | Early close |

- **Reservation.** ENG-001-A lists 1 December onward as "Exposed ... never used". Only the 15th and 17th were actually opened. The rule
  binds ENG-001-A's own studies, but you should waive it by name for these ten dates.
- **Exposure.** I searched every repository branch. I cannot know what you saw of the market in December.
- **Not typical.** Several exchanges began 23-hour trading on the evening of 6 December
  ([Stock Analysis](https://stockanalysis.com/news/nasdaq-nyse-arca-start-23-hour-trading/)), so the block straddles a change in market structure.

## 2. Existing local data

The only suitable local SIP data is SPY on **15 December**: one session, about 13 events. It is good for a dry run with no request, but too
little for 5 to 10 sessions. The 17 December tape is the wrong feed. **A small acquisition is needed.**

## 3. What ten sessions can show

| | Pilot | Version D |
|---|---|---|
| Expected breakouts and failures | about 130 and 52 | about 29,200 and 11,700 |
| Planning SE of the mean | **1.7 bp** | 0.113 bp |
| Smallest effect seen 80% of the time | 5.2 bp | 0.35 bp |

**With no effect at all, the pilot would still show a gain above 1 bp about 28% of the time, and above 2 bp about 12%.** Its returns
carry almost no information, whichever way they point.

It can show whether the key and SIP access work now, whether real bars parse, how many minutes are missing, and whether events arrive
at about 13 and 5.2 a session as planned. Checking the key first is worth having, because E3 allows only one attempt.

## 4. The Version D conflict

Stopping rule A4 voids the study if "outcome data [is] seen before the evaluator was frozen". Version D's evaluator is not frozen, and its
design is not yet verified. The pilot's dates are outside Version D's sample, so I read A4 as not covering them. But it applies the exact
rule to SPY, the text does not say, and **results cannot be unseen**.

| Option | Today | Risk to Version D |
|---|---|---|
| **1. Split (recommended)** | Access, data quality, event counts and timing. Returns are not calculated | None that I can see |
| **2. Full** | Everything in the dispatch, including returns | Rests on your reading of A4. If Codex disagrees, Version D could be void before it starts |

Under option 1, the same frozen pilot code calculates the returns later from the bars already on disk. That takes no new request and about
two minutes of your time. Codex can be asked about A4 in a one-line note with tomorrow's packet.

## 5. Safe without Codex today?

**Yes, at exploratory grade.** The parts that matter are already verified and would be byte-identical copies: the download function, strict
JSON and timestamp checks, the event scan, and the return calculations. I ran the scan and checks on synthetic bars with `numpy` and
`tzdata` blocked. **They need neither, so nothing is installed.**

The new part is a small runner. It would be tested by me and not independently checked. Its limits:

- Fixed list of ten dates. Any other date is refused before a request leaves.
- One request per session for 09:30 to 15:59 New York time. **At most 10 requests.** No retry. Any response but 200 ends the pilot.
- Regular hours only, because all-day windows would now include overnight bars.
- Own identity `PILOT-001`, own folder `SentinelRuns\PILOT_001_EXPLORATORY` and own single-use lock.
- It never reads, writes or creates anything in `MARKET_COUNTERPOSITION_001`. It has no E3 or E4 record, so it cannot spend either.
- Every output is headed `EXPLORATORY. NOT VERSION D. NOT EVIDENCE ABOUT P.`
- Prices and the event-by-event table stay on your machine. Only counts and averages are shared.

**No feedback.** Version D is already frozen by hash. No pilot result may change its thresholds, hypotheses, costs, dates or stopping rules,
or be pooled with it or cited as support. A data fault that would break Version D's code is reported as a fault, without returns.

## 6. Report

| Stage | Content |
|---|---|
| **A. Today** | Requests, bars, missing minutes, usable sessions, breakouts, excluded events, failures and holds, per session and in time order |
| **B. Later (or today under option 2)** | Mean return of failures and holds, gross and after 0.6, 1.0 and 2.0 bp; share above zero; a time-ordered event table, kept local. No t-test, no pass or fail |

## 7. Time

| Step | Who | Estimate |
|---|---|---|
| Build and synthetic tests | Claude | about 10 minutes |
| Read, paste blocks, enter the key | Founder | 10 to 15 minutes |
| Acquisition | Your machine | under a minute: 10 small requests |
| Calculation | Your machine | about a second (0.04 s measured here for ten synthetic sessions) |
| Stage B later | Founder | about 2 minutes |

It needs Python 3.12, which the earlier probe setup also used. Tomorrow's absence does not matter: nothing runs unattended.

## 8. Shortest procedure

1. You send the dispatch below.
2. I build the runner, test it on synthetic data and publish it with hashes and paste-ready blocks.
3. You run one download-and-check block, one paste rehearsal and one live block.
4. You return the shared summary. I record it. STOP.

## 9. Authorization needed

> SUBUTAI: MARKET-COUNTERPOSITION-PILOT-001-B. I authorize the PILOT-001 runner, with synthetic tests, and **one** founder-local
> exploratory acquisition of SPY one-minute SIP bars for 1 to 4, 7 to 11 and 14 December 2026: at most 10 requests, no retry, stop on
> any failure. ENG-001-A's "never used" rule is waived for these dates only. The 2025 to 2026 holdout stays sealed. This is not E0, E3 or
> E4 and spends none of them. Any 403 ends the pilot only. It is not a Version D result, and E3 stays closed until it is
> explained. No Codex check today. Results are exploratory and may not change Version D.
> **Option 1:** counts only today; returns after Version D's evaluator is frozen.
> No trading or expenditure. HFX-001 STOP preserved. All other activation NONE.

For option 2, replace that line with: "**Option 2:** report returns today. I rule that outcomes outside Version D's sample are not
'outcome data' under A4, and I accept the risk that independent review disagrees."

**Note for Codex, with tomorrow's packet:** "Does A4's 'outcome data' include outcomes from sessions outside 𝒮?"
