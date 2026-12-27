# SENTINEL-LIVE-INTELLIGENCE-001-A | Shortest path to a read-only live market intelligence system

Systems assessment, Claude, 27 December 2026. Repository inspection, offline tests of existing code and public documentation. No live data, broker contact, credentials,
expenditure or new code. Author's assessment, not independently reviewed. I wrote several of the components judged here. **Activation NONE.**

## Return: ADMIT, minimal implementation design

**Most of the system exists.** Recording, screening, advisory display, a tamper-evident log and delayed grading are already built, mostly for crypto. The missing part is
a US stock feed and a dossier that follows each opportunity to its outcome. I estimate 500 to 700 new lines, no new package and $0 a month.

Three things the design must accept:

1. **Stocks, not crypto.** Crypto plumbing is ready, but a Bitcoin round trip at Alpaca costs about 53 bp against about 0.5 bp for SPY (MARKET-15M-001-B). HFX-001's STOP stands.
2. **"Exceptional" and "calibrated probability" pull against each other.** Pinning a success rate to within 10 points takes about 97 independent outcomes. At two exceptional
   opportunities a week, that is nearly a year. The system must therefore grade *every* trigger, not only the best ones, and show no probability until then.
3. **It would be an attention tool.** No Sentinel study has shown a directional edge. This system does not create one. It would show, prospectively, whether one exists.

## 1. Existing capability inventory

Status: **Ready** = tested and usable for its purpose. **Reuse** = take the parts. **Restricted** = a STOP or HOLD limits it. **Obsolete** = superseded.

| Asset | Reference | Status | What to take |
|---|---|---|---|
| **RADAR-LITE C1**, live crypto screen with advisory plans, no order capability | `gpt/radar-lite-001-c1` 8a17108; Codex offline PASS ca47c34 | **Reuse.** Attended live use still on HOLD; no Windows run recorded | Session limits, 1 GiB cap, quit key, freshness checks, pin-bound authorization, dossier layout |
| **Oracle collector**, 900 s Coinbase recorder | `codex/orc-002-c1` 9e2d654; my PASS 529f787 | **Ready.** A later live run (R2) is recorded | Overload detection, receipt stamping, raw format |
| BB-001/002 board and stream | `codex/bb-002` f096273 | Ready (dependency of both) | Unchanged, crypto only |
| **Shadow ledger** | `claude/market-002-i-c3` 2c78ac2, `market002/ledger.py` | **Reuse** | 59-line hash-chained log; reproducible random control pick |
| Shadow-decision engine | same branch | Restricted: MARKET-003-A HOLD | Nothing. Its frozen observer rules caused most of that HOLD |
| Archive seal and stream interface | `claude/market-004-i-c1` ce65163 | Reuse; stream part is documented, not built | File layout and manifest fields |
| **Alpaca historical all-exchange access** | `claude/market-014-a-c2` f526a78 | **Ready.** Founder-run probe passed 18 Dec | Request client for grading outcomes |
| One-attempt acquisition and custody | `claude/market-counterposition-pilot-001-b` 0224e58 | Ready | Session calendar, integrity checks, Windows run procedure |
| Read-only transport | `harness/sl_pt_001i/transport.py` at 8a17108 | Ready; crypto and paper-account paths only | GET-only guard. Stock paths would need adding |
| Governed paper harness (P2, P3) | `codex/ofc-089-p3-transport` 5e2f49b and predecessors | Restricted. All holds preserved | **Nothing.** Keep order code out of this system |
| TradingView Radar (Pine) | `claude/market-radar-001-b-e` b933b21 | Restricted; result INCONCLUSIVE | Optional chart for your eyes only |
| Order-book study | `claude/pred-002-i-c6` b1e752b | Restricted; offline only | Nothing |
| Event detectors: failed breakout, momentum, pressure, liquidity withdrawal | COUNTERPOSITION-D STOP d65d417; BB-004; VANISH-001 | **Rejected or unproven** | Not reinstated |
| Capital growth | `codex/cgd-002` cdb287d; `claude/cgd-003` fd4f0ca | Ready (synthetic) | Definitions and warnings, section 6 |
| State collector and restart records | `claude/ear-0023-state-collector` 5d5bea7 | Ready | Convention: every session ends with a STOP record |
| Command Center board | Off-repo | Informational | Not in the data path |
| **Nexus** | **Not found** in branch names or the five record sets searched | Unknown | Point me to it if it matters |

**What I ran.** RADAR-LITE's four test files at the exact pin: 63 of 63 passed (Python 3.13, Linux). The offline demo started and wrote its files. It was not run on Windows or live.

**Reuse note.** RADAR-LITE ranks by recent upward move. That is a heuristic with no support in our record, so its scoring should not carry over.

## 2. Proposed unified architecture

One local Python process, four small parts, one folder per session.

```
Alpaca IEX stream ----+
SEC filings feed -----+--> RECORD --> DETECT --> DOSSIER --> local review page
Nasdaq halts feed ----+    raw file   4 rules    hash log      (you: note / pass / expired)
                                                     |
Alpaca all-exchange bars, 16+ min old -----------> GRADE  (every trigger and its control)
                                                     |
                              AI reads selected dossiers only, on request
```

| Part | Job | Built from |
|---|---|---|
| **Record** | Save every frame with its local receipt time, before any processing | Oracle recorder + MARKET-004 layout |
| **Detect** | Apply fixed rules to recorded frames only | New, small |
| **Dossier** | Append one entry per trigger; never edit | `ledger.py` |
| **Review page** | One local HTML file, refreshed every 30 s | New, small |
| **Grade** | Add outcomes later from better data | MARKET-014 client |

**Key choice: detect on the thin live feed, grade on the full tape.** Live free data covers one exchange. Free history covers all exchanges once it is 15 minutes old. So
triggers are approximate, but the record of what happened is good. That costs nothing.

**It runs without AI.** Record, Detect, Dossier and Grade are ordinary code. AI use is zero until you ask for a reading of a chosen dossier.

**Replay is the test.** Running the saved file offline must produce the identical dossiers. This is what makes a later calibration claim credible.

## 3. Data-access feasibility

| Capability | Free now? | Detail |
|---|---|---|
| Live prices, volume, quotes | **Yes, one exchange (IEX)** | Up to 30 symbols on the [free plan][plan]. Needs your Alpaca keys. Usually [one stream connection at a time][ws] |
| Bid-ask spread | **Partly** | IEX quotes only, not the national best. True spreads can be graded later from history |
| Relative volume | **Partly** | IEX was about 1.8% of AAPL's volume in [Alpaca's own example][faq]. Compare IEX with IEX, never with total volume |
| Volatility and its changes | Yes | Computed from prices. No VIX feed on this plan was confirmed |
| Market and sector direction | Yes | Index and sector funds use some of the 30 slots |
| Cross-asset divergence | Yes | Bond, gold and Bitcoin funds in the same feed |
| Unusual displacement | Yes | Computed |
| Company filings | **Yes** | [SEC feeds][sec], free, 10 requests a second at most |
| Trading halts | **Yes** | [Nasdaq halt feed][halt], all exchanges, updated once a minute |
| News headlines | **Unconfirmed** | Alpaca documents a [news stream][news], but not which plan includes it |
| Full market live | **No** | [$99 a month][plan]. Not recommended |
| Order-book depth | **No** | Not on this plan |
| Intraday regimes | Labels only | Simple descriptions such as "wide range, high volume". Not a validated predictor |

**ENG-001-A.** The seal covers ten funds (SPY, QQQ, IWM, DIA, XLF, XLK, XLE, XLV, TLT, GLD) from 2 January 2025 to 30 November 2026. Live data from now on is outside it.
**The danger is baselines:** a "20-day average volume" can silently pull in November. Proposed hard rule: **no request for any symbol before 1 December 2026.** By my count, 20
completed December sessions exist from 30 December, so a clean 20-day baseline is available almost at once.

## 4. First detector set

Four neutral rules, frozen before the first session. None predicts direction.

1. **Displacement:** move over 15 minutes is large against the symbol's own recent range.
2. **Divergence:** the symbol moves while its sector fund does not.
3. **Activity:** IEX volume is high for that time of day.
4. **Catalyst:** a filing or halt appears for a watched symbol.

A dossier opens when rule 1 or 2 fires. Rules 3 and 4 and the spread are recorded as evidence for or against. Each trigger also logs a **random control**: another symbol
at the same moment that did not trigger. Without it, a rising market looks like skill. Exact thresholds belong in the design packet.

## 5. Opportunity dossier

| Field | Source | First version |
|---|---|---|
| Instrument, time, market condition | Recorder | Automatic |
| Supporting and contradicting evidence | Rules 1 to 4 | Automatic. An empty "against" list is shown as a warning |
| Independent catalyst | SEC, halts | Automatic, or "none found". Never "none exists" |
| Friction | IEX spread plus fees | Automatic, labelled one-exchange |
| Direction, entry, invalidation | **You**, or AI on request | Left blank by the detector |
| Payoff shape, planned loss, plausible worst loss | Arithmetic from your entry and stop | Section 6 |
| **Probability** | — | **"Not established"** until section 5.1 is met |
| Uncertainty | Count of graded cases like this one | Always shown |
| Expiry | Fixed at 30 minutes at first | Automatic |
| Disposition | Noted, passed or expired | Recorded even if you do nothing |

Grading is automatic at 15 and 60 minutes and at the close, whether or not you acted. Entry is assumed at least 30 seconds after display, to match a human.

### 5.1 When a probability may be shown

| Claim | Independent outcomes needed (planning) |
|---|---|
| Success rate known within ±10 points | about 97 |
| Success rate known within ±5 points | about 385 |
| Beats a 44% break-even, if the truth is 55% | about 127 |
| Beats a 44% break-even, if the truth is 50% | about 426 |

Triggers on the same day share one market, so the real count is smaller than the trigger count. Report by day. Before these levels, the page shows
"n graded, k reached target" and no percentage.

## 6. Founder-controlled dollar risk (later, not authorized)

You would enter **one number, the dollars you accept losing**. The system shows the rest and recommends nothing.

| Quantity | Definition |
|---|---|
| Capital committed | Shares × entry price |
| Planned loss | Shares × (entry − stop) + costs. **Assumes the stop fills at its price** |
| Plausible worst loss | Same position under a stated gap or halt. For unborrowed long shares, the limit is all capital committed |
| Success probability and uncertainty | From section 5.1, otherwise "not established" |
| Expected net payoff | **Blank while the probability is blank** |
| Correlated exposure | Combined loss if everything held falls together |
| Remaining equity | After planned loss, and after worst loss |

**Hypothetical example.** You accept $12 on a $50 stock with a $49 stop and 3 cents a share in costs. That gives 11 shares, $550 committed and an $11.33 planned loss.
A 10% overnight gap loses about $55, nearly five times the plan. **A dollar limit is a plan, not a guarantee.** The page must show both numbers together.

What our own work says:
- **Sizing creates no edge.** In CGD-003, every policy earned the same per dollar risked.
- **Overestimating is costly.** In CGD-002's example (45% wins, 1.5 to 1 payoff, costs of a tenth of the risk), being one point too optimistic erased growth at every size.
  At 5% risk per trade, growth was already negative.

No percentage rule is imposed. **Existing safeguards are unchanged**, including the adopted daily loss stop (the lesser of $15 or 3% of equity) and the $2,700 equity floor in the paper configuration.
A dollar amount above those would need a separate decision from you.

## 7. Missing components and burden

| Missing | Size | Note |
|---|---|---|
| Stock stream adapter | about 150 lines | Log in, subscribe, confirm symbols, detect silence |
| Four detectors and control pick | about 150 lines | |
| Dossier and review page | about 150 lines | |
| Grader | about 100 lines | Reuses the probe client |
| Filings and halts reader | about 100 lines | Can wait until session 2 |
| Tests and replay check | additional | |

**MARKET-003-A's HOLD is not reopened.** Several of its blockers belong to the frozen observer engine, which is not used. Those that still apply:
quiet feed against outage, trade conditions, data-storage terms, symbol list and credentials. A quote is kept with its age instead of being rejected after 2 seconds.

| Cost | Estimate |
|---|---|
| My writing time | A few minutes of generation, plus test runs |
| Independent check | One Codex review. This is the likely bottleneck, as in COUNTERPOSITION |
| Your time | About 45 minutes of setup, then the first 60-minute session |
| Software | $0. `websockets` 17.4 is already pinned |
| Monthly | **$0.** AI only when you ask |
| Storage | Planning range 0.2 to 1 GB raw per full session, about 10 to 100 MB compressed; under about 2 GB a month |
| Computer | An ordinary PC. The load is network and disk, not processing |

## 8. Principal operational risks

| Risk | Control |
|---|---|
| **Confusing activity with opportunity** | Controls, no ranking score, no probability |
| One-exchange data misleads | Label every live figure "IEX"; grade on the full tape |
| Feed goes quiet and looks calm | Record ping replies; show "feed lost", never "no signal" |
| Second login drops the stream (error 406) | One process only; stop, do not fight for the connection |
| PC sleeps, updates or drifts in time | Pre-session check; clock offset recorded at start and end |
| Sealed data pulled by accident | Date floor enforced in code, with a test |
| Keys leak | Environment only, never logged, no order-capable code in the package |
| Rules changed after seeing results | Rules frozen and committed before each session; a change starts a new count |
| **This becomes another isolated apparatus** | One package. No new detector until 20 sessions are graded |
| Attention cost to you | One hour at first. Unattended running is a later, separate decision |

## 9. Shortest path to the first session

1. **Design packet:** exact rules, thresholds, 30-symbol list and file formats, fixed without looking at outcomes.
2. **Build offline** with synthetic frames. Codex reviews.
3. **Your rulings** (section 11).
4. **One attended hour**, for example 10:00 to 11:00 ET on a normal trading day.
5. **Grade** after the close and replay.

**A crypto rehearsal is possible sooner but not worth much.** The Oracle collector already shows live recording works. RADAR-LITE without keys also needs a hand-made
asset list, and its bundled demo file is rejected in that format. Use it only if you want to test the Windows console first.

## 10. First-session criteria

**Success: all of these.** They test the system, not the market.
- Every requested symbol confirmed by the feed, matched by name.
- At least 57 of 60 minutes covered, with every silence over 30 seconds explained.
- Offline replay produces identical dossiers; the log verifies.
- Every trigger displayed within 10 seconds of the deciding frame.
- At least 95% of triggers and controls graded afterwards.
- No order endpoint reachable, no key in any file, no request before 1 December 2026.

**Zero triggers is not a failure. Profitable-looking triggers are not a success.**

**Stop at once if:** the login or data permission is refused (401 or 403), the connection limit is hit (406), the clock is off by more than 1 second, the feed drops more than
twice, 1 GiB is reached, any request falls inside the date floor, or you press Q. No retry that day. Every stop writes a record.

**End the line if:** the replay check fails twice after correction, or after 20 graded sessions triggers do no better than their controls after costs.

## 11. Founder rulings needed before a live session, not before design

1. **Keys:** permission to use your existing Alpaca keys for market data only.
2. **Date floor:** confirm 1 December 2026, and that ENG-001-A's unused December data may serve as a baseline here.
3. **Charter:** the 90-day charter still excludes trading, *paper or live*. Read-only observation fits amendment A6′. **Discretionary trading campaigns do not**, and would need a new amendment.

## 12. Limits

- "Ready" rests on repository records. Oracle R2's recording and hash are not in the repository; its live run is known from GPT and founder reports.
- Line counts, message rates and storage are estimates. IEX stock volume at this symbol count has not been measured.
- Documentation was read through automatic summaries. Entitlements should be confirmed by the first authorized connection, not assumed.
- Alpaca's terms on storing market data were not checked. Raw recordings should stay on your PC.

[plan]: https://docs.alpaca.markets/us/docs/about-market-data-api.md
[ws]: https://docs.alpaca.markets/us/docs/streaming-market-data.md
[faq]: https://docs.alpaca.markets/us/docs/market-data-faq.md
[news]: https://docs.alpaca.markets/us/docs/streaming-real-time-news.md
[sec]: https://www.sec.gov/edgar/searchedgar/accessing-edgar-data.htm
[halt]: https://nasdaqtrader.com/Trader.aspx?id=TradeHaltRSS

MARKET-RELATIVE-VALUE remains on HOLD. All STOP dispositions preserved. ENG-001-A remains sealed. **Activation NONE. STOP.**
