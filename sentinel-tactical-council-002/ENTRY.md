# Synchronized entry and staleness check, before the outcome

**Cutoff 2026-12-30 01:43:45.928 UTC (20:43:46 ET). Latency 199 seconds; the 90-second target was missed** (COUNCIL-001: 367 s). Window ends 01:58:45.928 UTC. No feed gaps.

| Coin | Since packet | Flow 3 min now | Flow 60 s now |
|---|---|---|---|
| BTC | **+14.4 bp** | +0.72 | +0.83 |
| ETH | +9.8 bp | +0.43 | -0.46 |
| SOL | +4.2 bp | -0.53 | +0.48 |
| XRP | +5.3 bp | +0.16 | +0.16 |

Market 5-minute median: +3.1 bp at the packet, **+10.6 bp** now (15 up, 2 down). Same direction, so no lean is stale.

| Call | Entry | Target | Loss limit | Status | Opposite entry |
|---|---|---|---|---|---|
| Gemini original, BTC LONG 15/15 | 48293.575 | 48366.015 | 48221.134 | **STALE, rule 1:** BTC already moved 14.4 of the 15 bp target | 48281.031 |
| GPT reference BTC LONG 25/20, **not a call** | 48293.575 | 48414.309 | 48196.987 | **STALE, rule 1** | 48281.031 |
| All finals, Claude control, **selection** | ABSTAIN | - | - | 0 bp | - |

Baskets: all four coins UP and all four DOWN, 25/25 bp, opened at the same cutoff.
**No valid trade remains.** Stale calls are tracked for information only. Shorts are hypothetical. Trading activation NONE.
