# HLX-001: consolidation of Sentinel Labs financial research

Claude, 2026-12-06 (ET). Hub `30eb529b1d94f1a80ef828763e6c7ca66055fa57`. Activation NONE, Track A HOLD.
Reading and synthesis only: no experiment, data, broker or archive access, and no code. All pending verification boundaries are preserved.

## Conclusion

1. **No trading edge has been found.** Every completed economic test was negative, insufficient, or only relative.
2. **The control side works, but its value is unmeasured.** One governed round trip finished flat. The same safety logic also refused a legitimate exit eleven times, leaving the position held until a separate tool was built.
3. **Next, measure the control layer before building more of it.** Hold BD-003 until a small offline comparison shows Bedrock beats a simple, capped script.

Evidence labels used below:

| Label | Meaning |
|---|---|
| **Independent** | A party other than the author ran it or recomputed it |
| **Founder-run** | Founder observed it; models saw the output |
| **Author** | Tested only by whoever built it |
| **Documentary** | Taken from a document or record, not executed |

Model agreement is not evidence and is not counted.

## 1. Knowledge register

| # | Finding | Maturity | Reference | Limits |
|---|---|---|---|---|
| K1 | A governed paper round trip completed flat: $3,000.00 to $3,000.04 | Founder-run; closure bytes and arithmetic Independent (GPT) | EAR `7153c6a`; hub | certified=no. One trade, no signal. Private journal not independently inspected |
| K2 | Zero-tolerance accounting refused valid exits: 11 refusals, then a separate exit tool | Founder-run; rule confirmed by Codex source review | EAR `217f52e`, `99d3894` | One incident |
| K3 | Bedrock exits flat on a synthetic venue | Independent (Codex) on superseded candidate `114d9bf`, overall HOLD | EAR `28b50a4` | Ran the author's tests plus its own cases. Correction `076ad7e` is **Author only** |
| K4 | One slow balance reading after a perfect trip leaves Bedrock UNRESOLVED and blocks restart | Author, synthetic | EAR `422be1f` | Real venue delay never measured |
| K5 | 5–30 minute altcoin selection did not pay modeled cost | Author; exposed | Ripeness `97b03da`, F01, E07–E17 | Few episodes; assumed fee |
| K6 | Beating peers is not profit: E22 beat random selection yet lost $13.80 | Author | Ripeness `97b03da` | Insufficient coverage |
| K7 | BTC at 1–24 hours: modeled cost fails the 10% screen (STOP) | Founder-run; **not adopted** | Ripeness `90215c8` | Recomputation pending. Label was 1% from NARROW; 90 days, assumed fee |
| K8 | RT04's buy lost 25.0–25.1 bp of its BTC | Founder-run balances; Author arithmetic | EAR `9daeb78` | Not attributed to a fee |
| K9 | BTC depth supports about $25–50 per order, not $100 | Author; one artifact matched independently by GPT | Agora `86428ae` | Displayed depth only |
| K10 | Tests that share the code's assumption miss the error. SITF's mocks and code both misread a timestamp; only real data exposed it | Founder-run check, 0 of 10 matched | SITF `2606c92` | Method lesson, not a market finding |

**SITF has no market findings.** It has methodology, templates and a filing-census script.

## 2. Elimination register

| Path | Status | Reason |
|---|---|---|
| Altcoin selection, 5–30 min; E16/E17 capacity | **Exhausted** | K5; E17 source package missing |
| RP-001; E20–E22; XMP-001 | **Failed or insufficient** | NO-GO; criteria not met; insufficient evidence |
| E23–E30-R | **Exposed, closed** | Reused data. E30-R outcome not recorded in the repository |
| Constant versus BTC-specific cost | **Rejected for HFX-001's decision** | Both gave STOP; pending adoption. My hypothesis in CSL-001-PRE |
| CSL-001 range filter | **Suspended** | BTC, at most 24-hour hold: inside HFX-001's STOP scope. If STOP is adopted, it should close as specified |
| SITF SL-MI-001 | **Failed as a test** | One event chosen after the outcome; no data acquired |
| SITF SL-MI-002 | **Suspended** | Original design needed about 200 events; target withdrawn; no confirmed census or data |
| Agora Run 2 | **Redundant** unless CSL-001 resumes | Serves only CSL-001 |
| General recovery engine, gross cap, multi-asset | **Redundant** | Rejected in BD-003-PRE |

## 3. Capability register

| Component | Demonstrated use | Not demonstrated |
|---|---|---|
| Exact-digest, one-use releases with typed approval | Governed one entry, one read and one exit | Value compared with a simpler control |
| RT04-X exit tool | Closed a real stranded paper position | Any other trade; it is hard-coded |
| Read-only reconciliation reader | Found the exact balance differences | Reuse; its release is spent |
| `reality.py` (Bedrock kernel) | Synthetic exits; reproduced defects caught | Real venue; final verification |
| Agora sealed archive | Intact after HFX-001 | Canonical acceptance; unexposed volatility (now exposed) |
| HFX-001 pattern: fixed rules, sealed input, one run, aggregate output | Produced an unwelcome answer without tuning | Independent recomputation |
| Paired-arm and baseline designs (Ripeness, Agora, SITF) | Exposed relative-versus-absolute confusion | A positive result |

## 4. Assumption register

| Assumption | Used by | Ancestry | Resolved by |
|---|---|---|---|
| 25 bp fee per side | Nearly every economic result, Bedrock bounds, HFX-001 | **One Alpaca documentation line, copied** | FP-01, for this paper account at most |
| Fees explain RT04's differences | Bedrock's bounds | One trade; also the only check on the fee | FP-01 |
| 2.68 bp BTC spread | HFX-001, CSL-001 | **One archive, one collector's code** | Independent recomputation |
| Nine-decimal BTC, cent cash | Bedrock | One account, two readings | More readings, only if trading resumes |
| Venue reflects trades promptly | BD-002C2 | None; untested | Measurement, or BD-003A |
| 10% capture limit | HFX-001 verdict | Founder policy | Not an empirical question |
| Paper behaves like live | Any live inference | None | Out of scope |

**Two shared weaknesses.** Most code and analysis has **one author, Claude**, and other models often reviewed reports rather than running anything. And the same few sources (one fee line, one archive, one trade) sit under many conclusions, so those conclusions can fail together.

## 5. Intersection matrix

| From | To | What it changes |
|---|---|---|
| First Contact | Bedrock | Real differences replaced the zero-tolerance rule |
| First Contact | PR-7 | Only observed check on the assumed fee |
| Ripeness | HFX-001 | Judge absolute cost first, relative gain second |
| HFX-001 | CSL-001 | Puts its planned scope under STOP, if adopted |
| PR-7 | HFX-001 | **Nothing retroactive.** Future cost models only |
| Agora | Bedrock | $25–50 depth caps how many dollars control can protect per trip |
| SITF | All testing | The author must not be the only source of test cases |
| HFX-001 | Bedrock | With no known edge, more trading machinery needs its own justification |

## 6. Convergence assessment

Sentinel's complexity makes two different claims:

- **Prediction:** it picks better trades. The ready test, CSL-001, falls under STOP. Longer holds are untested, but would need new data and a long wait. **No small test is justified now.**
- **Control:** it loses less when things go wrong. Testable offline, today's components suffice, and the answer could remove work.

**Smallest candidate: does Bedrock beat a simple, capped script?** Not designed, named or authorized here.

| Element | Outline |
|---|---|
| Arm 0 | Cash: no trade |
| Arm 1 | Simple script: $15 cap, one buy, one sell of the available BTC. A fair baseline, not a strawman |
| Arm 2 | Bedrock, as independently accepted |
| Trial | About 12 synthetic venue cases: normal, rounding, slow balances, part-fill, lost reply, restart, wrong balance |
| Who picks cases | Someone other than Claude, fixed before any run (K10) |
| Measure | Dollars wrongly exposed: unauthorized or duplicate orders, plus BTC left unsold when the venue would have sold it |
| Cost | The same modeled cost for Arms 1 and 2; results also shown against cash |

| Result | Meaning |
|---|---|
| **NO VALUE** | Bedrock improves no case: freeze it and prefer the simple script |
| **VALUE** | Bedrock improves at least one case and worsens none |
| **TRADE-OFF** | Some better, some worse: report how often faults must occur for Bedrock to pay; founder decides |

**I expect TRADE-OFF:** Bedrock should block wrong orders but strand positions when balances are slow (K4).

**Limits.** This measures avoided loss in invented faults, not profit. Real fault rates are unknown. At a $15 cap the dollars are small, so any economic value appears only at larger size.

## 7. Closure conditions

Before the next Helix revolution:

| # | Condition | Owner |
|---|---|---|
| 1 | BD-002C2 (`076ad7e`) independently checked; size variance accepted or declined | Codex when capacity is confirmed; then founder |
| 2 | HFX-001 independently recomputed, then adopted or rejected | Separately scoped; not Claude |
| 3 | FP-01 performed once and assessed (authorized; earliest 2026-12-09T00:00Z) | Founder |
| 4 | CSL-001 closed or kept, after condition 2 | Founder |
| 5 | Decide: control comparison before BD-003, or BD-003 first | Founder |

Each condition closes on a recorded answer, including a negative or inconclusive one. Until then, build nothing. Not required: Agora Run 2, SITF, E30-R paperwork, RT04 certification.

**Recommendation on 5: comparison first.** If the simple script does as well, about 330 estimated lines of BD-003 never need to be written. **The risk:** Bedrock's known delay defect stays unfixed during the test. That is acceptable, because nothing may trade on it.
