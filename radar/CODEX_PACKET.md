# MARKET-RADAR-001-A — Codex verification packet (static, low compute)

Blind-first: frozen artifact and neutral questions only. No browser needed.
Artifact: `radar/market_radar_001.pine`, SHA-256 `d92744f178ad2690452a9691a80d8af5506c51600cf03d36bff645f49b3da9ed`, on `claude/market-radar-001-a`.

1. Recompute the SHA-256. Match?
2. List every `request.*()` call with its timeframe and `lookahead` argument. Can any return data from a
   bar later than the current one on historical bars?
3. Does any plotted value, shape or table cell depend on an unconfirmed bar? Trace `conf()` and every
   `barstate.isconfirmed` use.
4. Are divergence marks placed on the bar where the pivot becomes known, or earlier? Any negative `offset`?
5. Does the RVOL baseline include the current bar?
6. Any order, alert, `alertcondition`, webhook or strategy call present? (Expected: none.)

Answer PASS / FAIL / CANNOT CHECK per item, one line each. Commit to `codex/market-radar-001-a-v`.
Browser demonstration: **not requested** until the founder frees an indicator slot.
