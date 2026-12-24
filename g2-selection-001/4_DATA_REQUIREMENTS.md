# G2-SELECTION-001 · 4 · Data requirements and acquisition constraints

**Nothing here is authorized.** No data is acquired, no key is used and no request is sent.

## Required dataset

| Item | Specification |
|---|---|
| Source | Alpaca market data, `data.alpaca.markets`, historical stock bars v2. Read-only |
| Symbol / feed / adjustment | SPY / **sip** / **raw** |
| Timeframe and span | 1Min, 2016-01-04 to 2026-11-30 |
| Fields | t, o, h, l, c, v (n and vw may be kept but are unused) |
| Request ceiling | **393 requests**, in monthly chunks of up to 10,000 rows. No retries except under the 403 rule below |
| Expected size | About 290 MB of raw JSON at most (001-A estimate, all hours) |
| Plan | Free Basic plan. Historical SIP is documented as free when the window ended at least 15 minutes ago. **This has not been proven on the founder's account** (MARKET-15M-001-C §2) |

## Dependency: MARKET-15M-001, restored as data access only

- Uses MARKET-15M-001-C (`28dbbc33`) and the verified probe MARKET-014-A-C2, code `61b10d1d`, Codex PASS `0d3f1151`.
- MARKET-15M-001's own 15-minute study stays on **HOLD**. Only its access path is restored.
- **E0 prerequisite:** one founder-local probe run, 44 requests, on 15 December 2026 for SPY and QQQ, with all seven
  verdicts PASS. Any other result ends acquisition. The study is then recorded as NO CONCLUSION, data inaccessible,
  and G2′ as partial.
- **Open founder ruling,** carried from 15M-001-C §8. Either adopt the 403 rule (a plain FORBIDDEN or UNAUTHORIZED on
  the first request may be rerun once if a local read of the message shows bad credentials), or keep the strict STOP.
  **Until you rule, it is strict STOP.**

## Constraints

1. **Zero incremental expenditure.** There is no paid plan and no IEX substitute. If SIP is refused, the study stops.
2. **Founder-local.** Keys exist only on the founder's machine, entered at a hidden prompt and cleared at exit. Claude
   never sees or holds a key.
3. **Raw prices stay local.** They are never committed or sent, because of Alpaca's data terms. Only sanitized
   aggregates, per-file SHA-256 hashes, and row and session counts leave the machine.
4. **The acquisition code** is a thin wrapper on the verified probe's download function. It needs separate
   authorization to implement and an independent check before use (E1, E2). Redirects are refused and only the bars
   endpoint is allowed.
5. **One pass.** One acquisition. A completeness check against §1 of the protocol runs before evaluation. A failed
   check ends the study as NO CONCLUSION. There is no second download.
6. **Not exposure.** No account, order, position, paper session or live stream is involved.

## Data already seen

The sample overlaps published research, and SPY's behaviour in this period is widely known. It is not truly unseen
data. The founder's 17 December IEX archive is not used.
