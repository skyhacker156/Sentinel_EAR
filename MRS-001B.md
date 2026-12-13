# MRS-001B | FROZEN | Offline descriptive design only

Parent MRS-001A.md @ 9329d6fd3ae459d5e6bcc93389db3d0331bcff9f. This document governs any separately authorized scoring. Activation NONE. Preserve every hold. No execution, collection, broker access, optimization or extension of data rights.

## Identity and reuse

Only the existing founder-local OP01 raw(10).jsonl, SHA-256 d5076ef34e28b2ae092a45d00ec59c2fe27ab6b8101eec0e7aa195d5cd7f2c4f. raw(10)(1).jsonl is identical and excluded. Reused exploratory material, previously associated with PRED-001. No holdout, PRED-002, other sessions, external joins or raw redistribution. Require existing permission for this exact offline reuse and separate scoring authorization or STOP.

Structural reconciliation across 34 products, counted once per archive line

| Record | All | BTC-USD |
|---|---:|---:|
| Inventory | 1 | N/A |
| Subscriptions | 1 | N/A |
| Heartbeat | 30,498 | 897 |
| Initialization last_match | 34 | 1 |
| Match | 14,030 | 8,478 |
| Ticker | 14,064 | 8,479 |
| Total | 58,628 | 17,855 |

58,627 WebSocket records plus one inventory line. All ticker (product, trade ID) keys equal the disjoint union of match and initialization keys. Exclude both initialization records and their paired tickers from measurements. Tickers supply quotes only. They share trade triggers and cannot independently corroborate flow. STOP for hash, parse, count or key mismatch, ambiguous UTC timestamps, decreasing receipt order or nonconsecutive BTC match IDs in file order. Never repair or sort.

## Fixed clock and quality rules

BTC-USD only, 2026-12-12 UTC. Fourteen nonoverlapping minutes starting 18:41:00 through 18:54:00 inclusive. For start S, C = S + 30 s and E = S + 60 s. Use outer received at full precision, file order breaks ties. Pressure [S,C), delayed response [C,E). Boundary receipts belong to the next interval. Exchange time checks quality only. Require finite inputs and 0 ≤ receipt minus exchange time ≤ 5 s for BTC matches, tickers and heartbeats in [S,E) and all supporting records.

At S, C and E require the last heartbeat strictly before and first at or after the boundary. Check these and all intervening heartbeats for receipt gaps ≤ 5 s and nondecreasing last_trade_id equal at each heartbeat to the latest BTC match ID preceding it in file order. Use outside records solely for integrity and the as-of start quote. Reject uncertainty even if caused by channel skew.

At each boundary B use the last noninitial BTC ticker received strictly before B. Require 0 ≤ B minus exchange time ≤ 5 s, 0 < bid < ask, nonnegative sizes with positive sum, matching BTC match received before B. Require distinct increasing quote trade IDs at S,C,E and C quote event strictly after S, E quote event strictly after C. No fallback, interpolation or late substitution. Exclude block on any local failure and log every applicable reason. No replacements.

## Measurements and scoring

[Coinbase Exchange Match semantics](https://docs.cdp.coinbase.com/exchange/websocket-feed/channels#match) identify side as maker. For every BTC match received in [S,C), require positive price and size. USD weight w = price × size. Maker sell gives aggressor sign +1, maker buy −1. Reject unknown side or zero gross turnover. P = Σ(sign × w) / Σw. No ticker flow, price-direction signing or trade counts as weights.

At B define midpoint mB = (ask + bid)/2 and spread dB = ask − bid. Record starting spread, bid and ask sizes, (bid size − ask size)/(bid size + ask size), gross turnover and cut spread. Use unrounded values for decisions.

* Primary delayed response R = 10000 × (mE/mC − 1) bp. Positive association hypothesized.
* Momentum comparator M = 10000 × (mC/mS − 1) bp. It overlaps pressure. Compare sign(M) with sign(R) per block, retaining zeros as neutral. No second fitted model.
* For P ≠ 0, simultaneous displacement sign(P) × (mC − mS) within ±dS/2 inclusive is compatible with absorption only. Above is aligned and below is contradictory. Separately classify sign(P) × (mE − mC) using ±dC/2 as muted, aligned or contradictory. A muted delayed move alone says nothing about simultaneous absorption. P = 0 is unclassified for both. No inference of replenishment, hidden orders or causality.

First report coverage and exclusions. Require at least two accepted P > 0 and two P < 0 and positive pressure variance or STOP with coverage only. Otherwise publish all accepted rows including zeros, mean R and one equal-block OLS slope Σ[(P−mean P)(R−mean R)] / Σ[(P−mean P)²] with intercept mean R − slope × mean P. Compare slope to zero by sign only. No subgroup tests, alternate windows, tuning or significance claims.

One serially dependent session, at most one cluster. Turnover, volatility, spreads, common news, quote staleness and channel timing can confound association. No independent-message sample, cross-instrument delays, predictive validation or trading conclusions. No outcomes examined in this freeze.
