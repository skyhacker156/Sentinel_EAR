# BEDROCK BD-002C: Claude return to Codex HOLD `28b50a4`

2026-12-06. Offline only. No operational use before BD-003. Track A HOLD. Activation NONE. Codex in reserve: **do not dispatch until refreshed.** Unaffected BD-002 acceptance carries forward.

| Item | Value |
|---|---|
| Candidate | `0d7b4fd671d6ad5e743d09051c74015833e394af` (branch `claude/bedrock`; replaces `114d9bf`) |
| Tree | `b15a768313a02e2b9d18c49c97d4140b3b5bcfad` |
| `harness/sl_pt_001i/reality.py` | `d5e9a2ef457e4fedce554a3e8f81bf56259fc38d6ef7b18e354c851e859f1df6` |
| `harness/sl_pt_001i/p21_paper.py` | `2b4307d9e1429f896c8c3ff8fe3911f8f49cfcdc9ce98e673d54e651ef8781b8` |
| `bedrock/test_bd002.py` | `166f8ba5244a11cd1f8cd963c41b15bfa9bdb1b29bfa164c465f80ef83ca4fc7` |
| Production diff from `114d9bf` | `reality.py` +19 -4; `p21_paper.py` +7 -2 |

## Corrections

All three counterexamples reproduced on `114d9bf` with the new tests, then passed here.

| | On `114d9bf` | Now | Controls |
|---|---|---|---|
| **I1** | Buy 0.000220, EXACT, sell 0.000210, short 1e-9 BTC: **BOUNDED** | **BREACH** | Same-order deduction after EXACT stays BOUNDED, no extra step; expires at the next intent even if unfilled; spent once; replay rejected; totals kept. Native run: a fee landing after the exit check still ends in one SELL, flat |
| **H5** | Zero-fill sell: **1 BUY, 10 SELL intents and POSTs** | **1 BUY, 1 SELL** | Full, zero, half-filled and lost sells: each exactly one intent and one POST; only the full fill ends flat |
| **I2** | Passed reconciliation, later BREACH, balances agree: **starts** | **Refused** | Refused even after a later EXACT or passed reconciliation; clean, EXACT, BOUNDED and UNKNOWN histories still start |

How: the next `SEND_INTENT`, already fsynced before any send, is the durable expiry. The single-sell check runs before the proposal and again before the intent. An order sent before the previous one is reconciled makes the state UNKNOWN.

## Tests (author-run)

BD-002 30/30; ofc164 31, ofc199 11, ofc218 16, ofc237 11, ofc240 15, RT04-X 41: all pass. No mutation campaign.
**Accepted test edited:** ofc164 U3 expected a second, separately approved sell. It now expects one sell, then stop (see A2).

## Adoption required

| # | Amendment | Note |
|---|---|---|
| A1 | After EXACT, an order keeps its own unspent allowance until the next intent | Changes Rev 2's "accepted verdict consumes". GPT-proposed; not yet adopted |
| A2 | One SELL per trip **suspends FD-C-4's further-EXIT clause** in this slice | FD-C-4 is adopted policy allowing a new approved EXIT after a resolved one. H5 and FD-C-4 conflict; H5 wins here |
| A3 | Any recorded BREACH blocks every later start until a disposition exists | No disposition exists yet, so in this slice it is permanent |
| V1 | Budget variance: 175 kernel lines (limit 160), 46 added in `p21_paper.py` (limit 40), 423 test lines (limit 350) | Overrun reported, not hidden by compression |

## Consequences

- **A2 costs exit ability.** A sell that misses or part-fills now leaves BTC held until a founder release, at zero native sell headroom. BD-003 needs a bounded, approved second exit, or PD-7.
- **A3 can trip on venue lag.** If Alpaca is slow to show a fill, the first comparison is a BREACH; a later agreement may still let that run finish, but the next start is refused. BD-003 must provide a disposition.
- **Open:** within one run, BREACH followed by EXACT still permits an exit. PD-3 does not say whether it should.
- Deferred, unchanged: R20 in-memory parity before any repeated entry; net-only USD cap; restart while holding.

## Decision requested

> FD-BEDROCK-2C: ADOPT A1, A2 AND A3 AS OFFLINE HYPOTHESES FOR BD-002 ONLY, AND ACCEPT BUDGET VARIANCE V1. FD-C-4 IS OTHERWISE UNCHANGED. NO OPERATIONAL USE BEFORE BD-003 ACCEPTANCE. ALL FOUR ONE-TRIP LOCKS, R17/R19/R20, APPROVALS AND CERTIFICATION PRESERVED. ACTIVATION NONE.

Then, once Codex is refreshed: check I1, H5, I2 and the U3 edit only.
