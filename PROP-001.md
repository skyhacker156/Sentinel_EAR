# Subutai | PROP-001 | Cross-instrument information propagation | Claude return: STOP (data access and permission)

Activation NONE. No collection, restricted data access, optimization, broker access or financial execution. All holds preserved. No raw data examined. Every count below comes from repository records; none comes from a new computation on market data.

## Verdict: STOP
Claude cannot run any analysis, for two independent reasons.
1. **No archive is reachable.** OP01, Oracle R2, BB-002-R1 and the BB-004-P2 recordings are all founder-local. None is on any Sentinel_EAR branch or in this session (checked 2026-12-13).
2. **No reuse permission is recorded for PROP.** MRS-001B limits OP01 to its own offline scoring, with "no extension of data rights". Oracle R2 has been reused by GPT for VANISH and HALF-LIFE, but its hash, results and any reuse grant are not in the repository. PRED-002 held data stay excluded.

The assessment below is structural. §8 gives the smallest analysis that could proceed once the founder grants reuse and either runs it locally or provides the archive.

## 1. Exchange time versus receipt time
| Clock | Properties | Use |
|---|---|---|
| Receipt (`received`) | Local wall clock, unknown offset and drift. All products arrive over one WebSocket, so cross-product receipt order reflects the feed's serialization and the observer's own path, not event order. | Integrity checks only. Never used for ordering. |
| Exchange (`time` on matches, tickers and heartbeats) | Microsecond engine timestamps. A ticker carries its trade's time. It is not verified that timestamps from different products share one clock or a comparable resolution. | Candidate ordering clock, after integrity tests (§8 M1–M3). |

Known: MRS-001A found BTC, ETH and SOL receipt minus exchange time always inside 0–5 s. That bounds the lag but does not show synchronized clocks.

## 2. Coverage and simultaneous observation
| Archive | Products and channels | Duration | Liquid enough for propagation |
|---|---|---|---|
| OP01 raw(10) | 34 products: matches, ticker, heartbeat | ~897 s | Only BTC, ETH and SOL: 8,478 / 1,186 / 866 matches, about 9.5 / 1.3 / 1.0 trades/s. The other 31 products share about 3,500 matches, roughly 0.13/s each. |
| Oracle R2 | 398 products: matches, ticker, heartbeat | Not in repo | Unknown. VANISH reported 136/104/69 usable observations at 10/30/60 s, which points to sparse activity. |
| BB-002-R1 | 398 products: matches, heartbeat | 180 s | No tickers, so trade arrival only. Designated development data. |
| ORC-002-R1 | 398 products | ~18–21 s effective | VOID. Unusable. |

All products in each archive were observed at the same time over one connection. **OP01 BTC→ETH/SOL is the only pairing with enough events.** It is one session: one cluster and a single regime.

## 3. Trade clustering and synchronization
- **What to measure:** synchronization of trade arrivals (counts and USD turnover per bin, on the exchange clock), not quotes. Tickers fire only when trades happen, so a follower's quote is stale between its own trades. That means "quote response" is really "the follower's next trade" (MRS-001A).
- **Why there is no Poisson null:** arrivals are bursty, and heartbeats run at 1 s. A rate test assuming independent arrivals would overstate synchronization.

## 4. Identifying disturbances before looking at outcomes
- **Definition:** a disturbance is defined on the leader (BTC) using only BTC records up to time t. Proposal: the top 5% of 1 s BTC USD-turnover bins, on the exchange clock, with no follower data and no later BTC data. The threshold is fixed in advance.
- **Separation:** follower activity is never used to define or filter disturbances.
- **Repeats and overlap:** disturbances less than 10 s apart are merged, with the first bin taken as onset. This avoids overlapping response windows.

## 5. Ordering of follower responses
- **Measure:** the follower's turnover in exchange-time bins at offsets −5…+5 s around each onset, compared with the baseline in §7.
- **Asymmetry:** pre-onset bins are measured as well. Elevated follower activity before the BTC onset rules out a simple BTC-leads reading.
- **What can be said:** ordering only, not causality. With ~1 trade/s in the followers, offsets below 1 s cannot be resolved in this data.

## 6. Alternative explanations to report
- **Exchange batching:** shared or identical microsecond timestamps across products, and trade runs with one timestamp. Measure how often they occur (M2) before interpreting any 0 s synchronization.
- **Common shocks:** a market-wide move hits every product in the same bin. That is synchronization, not propagation, and the two cannot be told apart at zero lag.
- **Observer latency:** receipt ordering and bursts of delivery. Excluded by using the exchange clock, but bursts can still drop or delay frames, which M3 checks.
- **Mechanical linkage:** cross-product quoting or arbitrage activity. No participant identity or AI involvement can be inferred.
- **Selection:** a single 15-minute session, chosen after the fact (OP01 was reused for PRED-001).

## 7. Baseline that preserves dependence
- **Method:** circular time shifts of the follower series relative to the fixed BTC disturbance onsets. Use every shift of k seconds with 60 ≤ |k| ≤ 300, on the exchange clock.
- **What it preserves:** each series' clustering, autocorrelation and intensity.
- **What it breaks:** only the alignment between the two series.
- **Limitation:** it assumes rough stationarity within 15 minutes, and the wraparound joins the start and end of the session.
- **Not used:** within-window sign or time permutation, which destroys the clustering under test.
- **Reporting:** the observed aligned value as a rank among the shifted values. This is descriptive and carries no significance claim for one session.

## 8. Shortest defensible resolution, and the analysis ready to freeze
**Resolution: 1 s exchange-time bins.** Nothing finer, for three reasons:
- follower trade rates are about 1/s;
- heartbeats run at 1 s;
- clock comparability across products is unverified.

Sub-second ordering would need M1 and M2 to pass, and even then it would only be an integrity observation.

**Measurement-integrity findings (published first, separately):**
- **M1:** receipt minus exchange per product (median and spread), and whether the offset is common across products.
- **M2:** how often exchange timestamps coincide within and across products, and runs that share one timestamp.
- **M3:** receipt gaps longer than 2 s, heartbeat gaps, and nonconsecutive trade IDs per product.
- **STOP if** BTC, ETH or SOL has nonconsecutive IDs inside the window, or if M1 offsets differ across products by more than 1 s.

**Behavioral findings (published only after the integrity findings):**
- **B1:** how many disturbances there are under §4.
- **B2:** follower turnover by offset bin, −5…+5 s.
- **B3:** the rank of the aligned value under the §7 shifts.
- **B4:** the same profile with BTC and the follower swapped (reverse direction).
- **STOP** with coverage only if there are fewer than 20 disturbances.

Scope: OP01, BTC with ETH and SOL, one session, stdlib replay, compute measured in seconds. No other archive unless it is separately authorized.

## 9. Required to unblock (founder)
1. Grant PROP-001 offline reuse for OP01, archive hash d5076ef3…c2fe27ab6b8101eec0e7aa195d5cd7f2c4f. Optionally grant Oracle R2 as well, after its hash and duration are published.
2. Choose one route:
   - founder-local execution of a Claude-written replay, which then needs separate implementation authorization; or
   - giving Claude the archive.
3. Adopt §4, §7 and §8 as frozen before any data is opened.

Even with a positive result, synchronization at 1 s in one session can only be described. It says nothing about identity, causality, prediction or profitability.
