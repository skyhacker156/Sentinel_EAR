# MARKET-EDGE-001-C1 — Corrected falsification design (SPY/QQQ late-day momentum)

Responds to the Codex documentary review of 795856e. **Design only.** No data acquired, nothing implemented,
nothing executed. A6 is unadopted, the HFX-001 STOP is preserved, and Activation is NONE. This document
supersedes §2③, §5 and §6 of MARKET-EDGE-001_ASSESSMENT.md. Turn-of-month testing is **removed**, and
crypto (§2②) **remains excluded**.

## 1. Hypothesis (sole candidate)
H: In SPY, the return from the previous close to 10:00 ET predicts the sign of the return over the last
half hour (Gao, Han, Li & Zhou, *JFE* 2018). A simple rule built on that signal earns a positive return net
of realistic costs that a $3,000 participant can actually capture, and it beats simply holding the last
half hour every day.

## 2. Data and windows (corrects item 1, item 2)
- **Source.** Alpaca historical stock bars at 1-minute resolution, `feed=sip`, `adjustment=all`. Alpaca's
  documentation lists historical coverage **"since 2016"** on both plans. The free plan restricts only the
  latest 15 minutes, which is irrelevant for history.
- **Acquisition window:** 2016-01-04 to 2026-11-30. The first session actually returned is recorded. The
  earlier 2014 start is withdrawn.
- **Two kinds of "out of sample".** Gao et al.'s sample ends 2013-12-31. A working paper circulated in 2014.
  The journal version appeared in *JFE* 129(2), August 2018.
  - **Post-original-sample and post-circulation:** every Alpaca observation qualifies.
  - **Post-journal-publication (DECISION WINDOW):** 2018-09-04 to 2026-11-30, roughly 2,070 sessions.
  - **2016-01-04 to 2018-08-31:** reported descriptively only. No classification weight.
- **Instruments.** **SPY is primary** and decides the classification. **QQQ is the replication** and can
  only downgrade a result (§7).

## 3. Timestamps and price conventions (item 4)
All times are America/New_York, from bar start labels converted out of UTC. Sessions follow the NYSE
(XNYS) calendar, using `exchange_calendars`, frozen at a version recorded at freeze.

| Quantity | Definition |
|---|---|
| Prior close C(t−1) | close of the last regular-session bar of the previous XNYS session (15:59 bar; 12:59 on early-close days) |
| Signal price S(t) | close of the 09:59 bar (≈10:00:00) |
| Signal r1(t) | S(t)/C(t−1) − 1 (overnight plus first half hour, as in Gao et al.) |
| Entry E(t) | **open of the 15:30 bar** (a marketable order sent at 15:30:00; the signal has been known since 10:00, so no look-ahead) |
| Exit X(t) | close of the 15:59 bar, as a proxy for the closing-auction price (MOC order) |
| Target return r13(t) | X(t)/E(t) − 1 |

- **Early closes (13:00):** entry is the 12:30 bar open and exit is the 12:59 bar close.
- **Holidays:** non-sessions are absent. C(t−1) always means the previous XNYS session.
- **Missing bars:** a session is **excluded** if any of the four required bars is missing. There is no
  filling or interpolation. Exclusions are counted and reported.
- **Auction cutoffs:** SPY lists on NYSE Arca and QQQ on Nasdaq, and their closing-auction order cutoffs
  differ. The design uses the 15:59 bar close as the exit proxy for both and records this as a known
  approximation.

## 4. Positions (item 5)
- **Signal:** r1 > 0 is +1; r1 < 0 is −1; r1 = 0 exactly is 0 (flat).
- **T-LS (theoretical, statistics only):** position = sign(r1) at E(t), exited at X(t), with no costs or
  borrow constraint. Used only for the predictive regression and the gross symmetric return.
- **E-LO (executable, PRIMARY ECONOMIC TEST):** long when r1 > 0, flat otherwise. Needs only a cash or
  margin account, no borrow, and no settlement conflict, since the whole round trip happens within one day.
- **E-LS (executable long-short, secondary):** short when r1 < 0. This assumes a margin account (at least
  $2,000 equity under the new intraday margin standard), SPY or QQQ is easy to borrow, and no borrow fee
  because the position is never held overnight. Sessions where a short-sale restriction applied (a prior-day
  decline of ≥10%, or a same-day trigger before 15:30) are short-flat. E-LS is **reported, not decisive**,
  because borrow availability at a given broker cannot be verified historically.
- **Benchmark B-LH (unconditional):** long the last half hour every session, with the same costs. E-LO must
  beat it, or else the signal adds nothing beyond the known positive end-of-day drift.

## 5. Frozen costs (item 6)
These apply per round trip, as a fraction of notional, at both entry and exit.

| Component | Base | Stress |
|---|---|---|
| Entry: half-spread + slippage on a marketable order at 15:30 | 1.0 bp | 2.0 bp |
| Exit: closing-auction slippage vs the 15:59-bar proxy | 0.7 bp | 1.5 bp |
| Regulatory fees on the sell side (SEC Section 31 and FINRA TAF), rounded up | 0.3 bp | 0.5 bp |
| **Round trip** | **2.0 bp** | **4.0 bp** |

Commission is $0 at Alpaca. No borrow cost applies, since there are no overnight shorts.

## 6. Statistics (item 6)
- **Predictive regression (T-LS):** r13(t) = a + b·r1(t) + e(t).
- **Newey–West HAC lag:** fixed in advance as L = floor(4·(T/100)^(2/9)), where T is the number of valid
  decision-window sessions (≈7 for T≈2,070), with Bartlett kernel weights. The same L is used for every
  test on that instrument.
- **Economic statistic:** the mean daily net return of E-LO over **all** valid sessions (flat days count as
  0), with a Newey–West t using the same L.
- **Incremental statistic:** the daily difference E-LO − B-LH, both net, with a Newey–West t.
- **Sample requirements:**
  - at least 1,500 valid decision-window sessions per instrument;
  - at least 500 E-LO trading days;
  - excluded sessions at most 2% of calendar sessions.
- **Integrity check:** the alignment check below must pass. Each instrument is run once, with no tuning,
  alternative windows, thresholds, timestamps or instruments.
- **Alignment check:** on 20 randomly sampled sessions (seed frozen), the computed C(t−1), S(t), E(t) and
  X(t) are printed against the raw bars for audit.

## 7. Classification, with precedence (item 6, item 10)
Rules are evaluated top-down, and the first match wins.
1. **DATA-INVALID.** Any sample requirement or integrity check fails for SPY. No inference is drawn.
2. **STOP — NOT EXPLOITABLE.** The SPY E-LO base-cost mean net return ≤ 0, or its Newey–West t < 2.0.
   - The return carries a sub-label: **PREDICTABLE-NOT-EXPLOITABLE** if the T-LS slope b > 0 with Newey–West
     t ≥ 2.0, otherwise **NOT PREDICTABLE**.
3. **STOP — NO INCREMENTAL VALUE.** SPY E-LO passes rule 2, but the E-LO − B-LH mean ≤ 0, or the stress-cost
   E-LO mean net ≤ 0.
4. **SURVIVES-UNREPLICATED.** SPY passes rules 2 and 3, but QQQ fails its sample requirements or its E-LO
   base-cost mean net ≤ 0 (point estimate only; no t requirement).
5. **SURVIVES.** SPY passes rules 2 and 3, and QQQ's E-LO base-cost mean net is > 0.

E-LS, the 2016–2018 window and every descriptive statistic are reported but **cannot change** the
classification.

**Scope of STOP (item 10).** A STOP closes **only H as specified here**: the Gao et al. first-half-hour
signal, applied to SPY/QQQ, with these timestamps, positions and costs. It closes nothing else:
- not market intraday momentum broadly (for example, the Baltussen et al. rest-of-day signal or futures
  markets);
- not other ETFs;
- not any other Sentinel line.

It does, however, bar re-running H with altered parameters within the charter window.

**Meaning of SURVIVES.** It authorizes nothing by itself. It is evidence for a *separate* founder decision
on a frozen-rule paper-forward test.

## 8. Existing modern evidence (item 7)
| Source | What it says | Predictability or net returns? |
|---|---|---|
| Gao et al. (*JFE* 2018), SPY 1993–2013 | Predictive R² 1.6%, which rises to 2.6% when the 12th half hour is added; out-of-sample R² 1.4% | Statistical; gross economic value only |
| Baltussen, Da, Lammers & Martens (*JFE* 2021), 60+ futures, 1974–2020 | Momentum "everywhere", linked to gamma hedging by option and leveraged-ETF dealers; it reverts over the next days | Statistical and mechanism; not net retail ETF returns |
| Zarattini et al., "Beat the Market" (Swiss Finance Institute working paper), SPY 2007–early 2024 | 19.6% annualized net of costs, but for a **different rule**: noise-band breakouts with trailing stops, trading through the day | Net returns for a modified, more flexible rule, so overfitting risk is high; not a replication of H |
| Rosa (cited only within Zarattini et al.) | Predictability declines after 2013 and depends on the volatility regime | **Second-hand only; the primary source has not been retrieved or verified** |
| Heston, Korajczyk & Sadka (cross-section of stocks) | A few basis points of half-hour predictability; hard to profit from without an exogenous reason to trade | Net-of-cost caution (single stocks, not the index) |

**Gap.** I found no accessible primary study that tests H, as specified here, on post-2018 SPY data net of
retail costs against an unconditional last-half-hour benchmark. That gap is the reason for the test. The
available evidence leans toward weak, regime-dependent predictability with an edge close to costs.
**Prior: low to moderate.**

## 9. References (item 8; verified this session unless marked)
- Gao, Han, Li, Zhou (2018). Market intraday momentum. *JFE* 129(2):394–414 —
  https://profiles.wustl.edu/en/publications/market-intraday-momentum/ (DOI not verified here; Codex to
  confirm).
- Baltussen, Da, Lammers, Martens (2021). Hedging demand and market intraday momentum. *JFE* 142(1):377–403.
  DOI 10.1016/j.jfineco.2021.04.029 — open copy https://www3.nd.edu/~zda/intramom.pdf
- Lou, Polk, Skouras (2019). A tug of war: Overnight versus intraday expected returns. *JFE* 134(1):192–213.
  DOI 10.1016/j.jfineco.2019.03.011 — open copy https://personal.lse.ac.uk/polk/research/TugOfWar.pdf
  (replaces the inaccessible link)
- Zarattini et al. "Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)" —
  https://alexandria.unisg.ch/server/api/core/bitstreams/a99aba00-f967-49b3-aceb-f544dc386e0b/content
- Heston, Korajczyk, Sadka. Intraday patterns in the cross-section of stock returns —
  https://arxiv.org/pdf/1005.3535
- FINRA Regulatory Notice 26-10 (April 20, 2026; effective June 4, 2026) —
  https://www.finra.org/rules-guidance/notices/26-10
- Alpaca Market Data API (historical coverage since 2016) —
  https://docs.alpaca.markets/docs/about-market-data-api.md
- Removed with turn-of-month: Etula et al., McConnell & Xu, UCP thesis, Liu (2001–2011).

## 10. Proposed charter amendment A6 (for founder consideration; NOT adopted)
> **A6 — MARKET-EDGE-001-T (single falsification).**
> 1. **Freeze.** Claude commits an evaluator implementing MARKET-EDGE-001-C1 §§2–7 exactly, with a
>    pinned-version environment and a SHA-256 checksum. Codex verifies the code against this design
>    **before** any data is requested.
> 2. **Acquire.** One pull of Alpaca historical 1-minute SIP bars for SPY and QQQ, 2016-01-04 to
>    2026-11-30. Stored once; no persistent or recurring collection.
> 3. **Execute.** One run per instrument. Classification under §7 only. No retries, tuning, alternative
>    windows, timestamps, thresholds, instruments or descriptive salvage.
> 4. **Excluded.** Paper and live orders, broker modification, turn-of-month, crypto (including weekly
>    TSMOM), and any other mechanism. HFX-001 STOP and all holds are unchanged. A STOP closes only H (§7).
> 5. **Expiry.** At the return of the result, or on 2027-03-19, whichever comes first.

## 11. Minimal Codex verification of this design
1. Is §3 free of look-ahead? Entry ≥ signal time, and the exit is a tradable auction proxy.
2. Is §7's precedence complete and unambiguous, with E-LO as the sole decisive economic test and QQQ able
   only to downgrade?
3. Does the 2016 coverage claim match Alpaca's documentation, and are the decision-window dates
   post-journal?
4. Do the references resolve, including Gao's DOI?
5. Are turn-of-month and crypto absent from A6?
