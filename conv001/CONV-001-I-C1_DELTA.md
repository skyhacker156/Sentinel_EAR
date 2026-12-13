# CONV-001-I-C1 — PowerShell BOM and exact secondary arithmetic (delta vs `b8e7215`)

Offline only. Frozen prompts, scenarios, the 54 sessions, primary scoring and thresholds are unchanged. No elicitation, PRED-002 access, paid resources or execution.

1. **BOM (reproduced).** PowerShell 5.1 `Set-Content -Encoding UTF8` writes `EF BB BF` before the text. Read as plain UTF-8, the first line `﻿STOP: 96.50` coded **INVALID**, and a BOM-only empty save counted as filled.
   - **Fix:** `read_response()` decodes with `utf-8-sig`. A leading BOM is dropped in memory and the file bytes are never modified.
   - Used by `score`, `next` and `status`.
   - A non-UTF-8 (ANSI) file is now **refused by name**, unchanged, instead of crashing.
2. **Exact arithmetic.** The repeat differences were rounded to 6 decimal places before ρ and the framing flag were computed. They now stay exact `Fraction`s; rounding happens only in the reported output.
3. **Controls added (4):**
   - The exact PS 5.1 bytes (BOM + CRLF) parse as NUMERIC, and the file is byte-identical afterwards.
   - A BOM-only file counts as unfilled (status 53/54, score refused).
   - An ANSI reply is refused, not crashed.
   - **Exact framing boundary:** Φ = 2/3 and ρ = 1/3 give a ratio of exactly 2, so the flag must be False. The old rounding gave True.
4. **Tests:** 15/15 OK. Mutants: plain UTF-8 decode → killed; ρ computed from rounded values → killed. The self-test still gives SHOWN / NOT SHOWN / VOID with unchanged F and M.
5. **Founder collection commands (confirmed):** `Get-Content -Raw <prompt> | Set-Clipboard`, then `Get-Clipboard -Raw | Set-Content -Encoding UTF8 <response>`, exactly as printed by `next`.
