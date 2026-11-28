# SL-PT-001 Strike I-3 Supplement Return: Maturity Leverage

**Date:** 2026-11-28 · **Author:** Claude · **Base:** EAR-0005 (applied by the Founder as `f42175e`) · **Patch:** EAR-0006 (not pushed)
**Boundary:** Local development and offline testing only. No connectivity, credentials, orders, push, installs or expenditure. Nothing in this strike requires a new dependency.

## 1. Mature-component reuse assessment

Sources were checked on 2026-11-28 and are listed at the end.

| Component | Relevant capability | Alpaca crypto fit | License | Dependencies | Interference with Sentinel safeguards |
|---|---|---|---|---|---|
| **Freqtrade** | Pairlist filters (volume, spread, volatility, price), dry-run, backtesting | Runs on CCXT, which has an Alpaca exchange; Alpaca is not among Freqtrade's developer-tested exchanges [UNV] | GPL-3.0 | Large Python stack (pandas, numpy, ccxt, sqlalchemy, …); Docker recommended | **High.** It owns its order loop, sizing and exits. Manual approval per order, our COID scheme, AMBIGUOUS containment and exact L-2 reconciliation would all have to be bolted onto someone else's engine |
| **FreqAI** | Adaptive ML modelling inside Freqtrade | Same as Freqtrade | GPL-3.0 (part of Freqtrade) | Freqtrade plus ML libraries | **High.** It is an adaptive weighting mechanism, which §5 forbids |
| **Hummingbot** | Market-making and execution strategies; connector framework | No Alpaca connector found | Apache-2.0 | Large (Cython, conda) | **High.** Autonomous strategy loop; aimed at market making, not one attended IOC round trip |
| **QuantConnect LEAN** | Backtest/live engine, Alpaca brokerage plugin, Alpaca data provider, Alpaca fee/brokerage model | Yes: equities, options and crypto via `Lean.Brokerages.Alpaca` | Apache-2.0 | .NET runtime; the LEAN CLI needs a paid QuantConnect organisation for live use | **High.** Wholesale engine migration. Its Alpaca model also differs from ours, e.g. 3× crypto leverage on margin accounts |
| **alpaca-py (official SDK)** | Typed trading and market-data clients, streaming | Native | Apache-2.0 | 7 runtime packages (pydantic, requests, websockets, msgpack, …) | **Medium.** `TradingClient` can submit and cancel, which defeats the structural GET-only pre-flight. It would also add third-party code between the guard and the socket |
| **CCXT** | Unified crypto API; has an Alpaca exchange | Native | MIT | Moderate | **Medium.** Same submit-capable-client problem; unified structures hide Alpaca-specific fields (fee posting, COID) |
| **TA-Lib / pandas-ta** | Reference indicator definitions | n/a | TA-Lib wrapper BSD-2; pandas-ta MIT | TA-Lib needs a C library; pandas-ta needs pandas | **Low**, but there is no gain: the radar uses only returns, SMA, realised volatility and relative volume |

## 2. Adopted and rejected

**Adopted (conventions and contracts, not code):**
- **The Alpaca API contract itself.** Endpoint shapes, symbols, the crypto TIF set (gtc/ioc) and the published fee tiers are the borrowed maturity. They are used directly through the existing stdlib transport.
- **Freqtrade's pairlist-filter pattern.** Universe → spread / liquidity / volatility / price filters → rank. The radar already implements it: spread ≤ 50 bps, top-of-book ≥ $2k, cost burden ≤ 1, eligibility. Borrowed as a design convention; no code taken (GPL).
- **Conventional indicator definitions.** Simple returns, SMA 20/50 on 5-minute closes, close-to-close realised volatility and relative volume. These match the standard definitions in TA-Lib and pandas-ta, so no library is needed.

**Rejected for the current milestone:**
- **Freqtrade, FreqAI, Hummingbot and LEAN.** Each would replace the governed execution path instead of accelerating it. That is a platform migration, which the directive excludes. FreqAI is also out of scope under §5.
- **alpaca-py and CCXT, for now.** They add dependencies on the operating machine. They put a submit-capable client into the read-only path, defeating the AST guarantee. And the stdlib transport is already built and tested.
  - **Reconsider alpaca-py only** if the order-capable strike needs websocket order updates. It would sit behind the existing guard, never in pre-flight.
- **TA-Lib and pandas-ta.** No indicator gap exists; adoption would add a C build or pandas for no milestone gain.

**Stopping-rule results (§6):**

| Built this strike | Mature implementation exists? | Advances the milestone? | Differentiated? | Measurable? |
|---|---|---|---|---|
| Outcome follow-up | not for this record format | yes (§3 horizons) | yes | yes |
| A/B/C longitudinal record | no | prepares §5 | yes | yes, prospectively |
| Wider terminal columns | n/a (display only) | yes (§3) | — | — |

Nothing else was built.

## 3. Strike I-3 standing

| | |
|---|---|
| New suite | **135/135** on Python 3.12.3 and 3.13.18 (EAR-0005: 126) |
| Frozen suite | **214/214** on both; frozen listing verifies |
| Mutations | **28/28 detected** (5 new for this supplement) |
| Windows (Founder) | EAR-0005: 126/126 and 214/214; offline pre-flight `PREFLIGHT_PASS`, with a report hash byte-identical to Linux |

**Added in this supplement:**
- **Terminal display (§3).** The shortlist now shows:

  | Column | Meaning |
  |---|---|
  | score | radar ranking score |
  | r15% | 15-minute momentum |
  | RSbtc% | relative strength vs BTC |
  | relvol | relative volume |
  | rv30bp | 30-minute realised volatility |
  | liq$k | top-of-book liquidity |
  | costbp | estimated round-trip cost |
  | burden | cost burden |

  It fits the 96-column terminal.
- **Outcome follow-up (§3).** `preflight outcomes --scan-report …` fetches bars **after** the fact for **every** member with a reference price, rejected members included. It records 5/15/30-minute hypothetical gross and net-of-cost returns; immature horizons stay `PENDING`. The horizons stay **PROPOSED – NOT FROZEN** until you adopt them.
- **Longitudinal comparators (§5).** `sl_pt_001i/longitudinal.py`, records only:
  - **A, conventional:** derived mechanically from the radar population.
  - **B, fresh AI:** manually supplied; citing Sentinel history is refused.
  - **C, history-informed AI:** manually supplied; it must cite history references with a commit or hash.
  - **Commitment:** each assessment is hashed. It counts as **PROSPECTIVE** for a horizon only if committed before that horizon matures. The `attach` command stamps the commit time when it runs, so a self-reported time is ignored and nothing can be backdated.
  - **Scoring:** all comparators are scored against **one shared outcome record**.
  - **Tallies:** `DESCRIPTIVE_ONLY`, with `superiority_claim: NONE`.
  - **Not built:** retrieval, fusion and weighting.
- **Housekeeping:** fixed the file-handle `ResourceWarning`s you saw in the new tests.

## 4. Exact commands: first read-only market scan (separately authorised, D12)

First apply EAR-0006:

```powershell
cd $HOME\Sentinel_EAR
git am "$HOME\Downloads\EAR-0006_strikeI3_supplement.patch"
cd harness
py -3.12 -B -I -m unittest discover -s tests_i        # expect Ran 135 ... OK
```

**Scan.** This needs paper keys because the asset listing is authenticated; bars and quotes are keyless. Run it only after you authorise D12.

```powershell
cd $HOME\Sentinel_EAR\harness
$env:APCA_API_KEY_ID = Read-Host "Alpaca PAPER key id"
$s = Read-Host "Alpaca PAPER secret" -AsSecureString
$env:APCA_API_SECRET_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s))
py -3.12 -B -m sl_pt_001i.preflight scan --live-read-only --out "$HOME\sentinel_preflight"
```

**Outcome follow-up.** Run at least 31 minutes later, in the same window or after setting the keys again:

```powershell
$scan = Get-ChildItem "$HOME\sentinel_preflight\scan_*\scan_report.json" | Sort-Object LastWriteTime | Select-Object -Last 1
py -3.12 -B -m sl_pt_001i.preflight outcomes --scan-report $scan.FullName --live-read-only --out "$HOME\sentinel_preflight"
Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY; Remove-Variable s
```

**Optional: attach a B or C assessment** (local only, no network). It must be committed within 5 minutes of the scan to count for the 5-minute horizon.

```powershell
py -3.12 -B -m sl_pt_001i.longitudinal attach --scan-report $scan.FullName --assessment "$HOME\sentinel_preflight\B.json" --out "$HOME\sentinel_preflight"
```

`B.json` format:

```json
{"comparator": "B", "assessor": "GPT (fresh, scan metrics only)", "informed_by": ["A"],
 "stances": {"BTC/USD": {"stance": "NEUTRAL", "rationale": "..."}}}
```

For C, also add `"history_refs": [{"ref": "...", "digest": "<commit>"}]`.

**What to send back:**
- `scan_report.json` and `terminal_snapshot.txt`;
- later, `outcome_report.json`;
- each folder's `SHA256SUMS.txt`.

**How to read the result:**
- `NO_QUALIFYING_OPPORTUNITY` is a valid result.
- `INSUFFICIENT_COVERAGE` is reported separately; it means the data coverage was inadequate, not that there was no opportunity.

## 5. Representative longitudinal opportunity record

Files:
- `tests_i/results/sample_longitudinal_record_FIXTURE.json`
- `tests_i/results/sample_outcome_report_FIXTURE.json`
- `tests_i/results/sample_longitudinal_tally_FIXTURE.json`

All market data is **synthetic**. **B and C are labelled `EXAMPLE_PLACEHOLDER`: they are not genuine AI assessments.**

```
longitudinal_id 46fe58ce7bfd…  population_record_id <scan population>  data_class PROSPECTIVE_REALTIME (fixture)
members: 10 (all listed assets, ineligible included)
comparators:
  A CONVENTIONAL_MARKET_ANALYSIS  assessor radar-0.1  committed = observation instant
      AVAX/USD FAVOR "radar rank 1; setups MOMENTUM" · BTC/USD AVOID "no setup" · …   eligibility 5/15/30 PROSPECTIVE
  B FRESH_AI_INTERPRETATION       committed +60 s   informed_by [A]  history_refs []   eligibility 5/15/30 PROSPECTIVE
  C HISTORY_INFORMED_AI_INTERP.   committed +120 s  informed_by [A, B]
      history_refs: Sentinel_EAR Strike I-2 return @8bd1cb0 (52 bps taker cost vs 30-min vol);
                    Sentinel_SITF SL-MI-002 memo @2606c92                         eligibility 5/15/30 PROSPECTIVE
  each: assessment_digest (SHA-256 of the committed body)
evaluation: NOT_EVALUATED · superiority_claim NONE · requires Founder-frozen horizons, metric, minimum sample
proposed_metric: FAVOR mean net − all-assessed mean, per comparator and horizon (PROPOSED, NOT FROZEN)
tally (descriptive, e.g. C @15 min): FAVOR n=1 −0.39% · NEUTRAL n=6 −0.36% · AVOID n=1 −0.62%  (synthetic; n counts correlated members)
```

## 6. Exact remaining blockers to the first paper round trip

1. **Push EAR-0005 and EAR-0006 (D10)** if GPT should see them.
2. **D11, live read-only pre-flight.** Run it; it must return `PREFLIGHT_PASS`.
3. **D2, capital limits.** Adopt them, then freeze the policy digest the pre-flight reports. The real asset increments replace the UNVERIFIED defaults.
4. **D8 (dust) and D9 (FD v5 source access).** Decide both.
5. **Order-capable strike (Claude, next build).** Its parts:
   - a separate order-capable transport behind the same guard, never reachable from pre-flight;
   - response adaptation to the engine's `_http` shape;
   - live corrected V1/V2 plus Q1–Q5 → `Quote` and decision bar;
   - a bounded smoke test: one live render and one declined proposal, with no order.
6. **D13, paper-order authorisation.** Then attended Mode A:
   - smallest exitable size, IOC limit, 120 s hold, about 15 minutes;
   - manual approval of every order;
   - reconcile, closure, and a milestone record.

The scan (D12) and the horizon freeze are **not** blockers for the round trip. That round trip stays independent of any signal.

## Sources

- [Freqtrade exchange notes](https://gitcode.com/GitHub_Trending/fr/freqtrade/blob/develop/docs/exchanges.md)
- [Freqtrade / FreqAI license (GPL-3.0)](https://summary.ecosyste.ms/projects/357309)
- [Hummingbot license (Apache 2.0)](https://github.com/dust/hummingbot)
- [QuantConnect Alpaca brokerage](https://www.quantconnect.com/docs/v2/lean-cli/live-trading/brokerages/alpaca)
- [QuantConnect Alpaca brokerage model](https://quantconnect.com/docs/v2/writing-algorithms/reality-modeling/brokerages/supported-models/alpaca)
- [alpaca-py (Apache-2.0, 7 deps)](https://depscope.dev/pkg/pypi/alpaca-py)
- [CCXT Alpaca](https://docs.ccxt.com/exchanges/alpaca)
- [TA-Lib Python (BSD-2)](https://raw.githubusercontent.com/TA-Lib/ta-lib-python/master/README.md)
- [pandas-ta (MIT)](https://sourceforge.net/mirror/pandas-ta)
