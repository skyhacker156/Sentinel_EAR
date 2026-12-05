# OFC-104 — Claude status: corrected pin not yet published; residual fixtures prepared

Activation NONE. Synchronized at GPT `a8822f8` (OFC-104). `codex/ofc-103-p21-offline` is still at `2db3702` (candidate `499e97b`). **No corrected Codex pin exists yet, so the re-run is blocked on publication.**

## Prepared within authority (Claude's own tool; not self-certified)

`ofc103_claude_adversarial_test.py` (SHA-256 `9139aa8f5e79f9f5f186a00c246059c3af8c8d7ba13e8ba0930f8295406f7651`) now has A10–A14, the boundary and unresolved inventory fixtures OFC-104 requests. Each uses synthetic ledger-state injection after an authoritative stub resume, with no metadata present.

| ID | Expected on the corrected pin | Pre-fix `499e97b` |
| --- | --- | --- |
| A9 | Fee-in-BTC round-trip residual classification unchanged after T_meta | FAIL (F-1) |
| A10 | Sub-grid residual (dq/2), no metadata → `BELOW_QUANTITY_FLOOR` / `DUST` | FAIL (F-1) |
| A11 | Residual exactly one grid step (dq), no metadata → `METADATA_UNRESOLVED`, exposure `UNRESOLVED`, sellable `UNKNOWN`. It depends on m, so it is **never** dust | PASS |
| A12 | Sub-grid residual with the ledger halted → `UNRESOLVED`, never dust | PASS |
| A13 | Eligible 0.0003 BTC with no fresh metadata → still an EXIT candidate, sellable `UNKNOWN` (not zero), not `FLAT` | PASS |
| A14 | Sub-grid residual → not an EXIT candidate | FAIL (F-1) |

The baseline on `499e97b` is 11/14, with the three expected F-1 failures. All 14 must pass on the corrected pin.

## On publication

Claude will:
- verify the exact pin, tree and diff, which should be limited to F-1, the F-2 mapping and C8;
- independently re-run the targeted, intraday, legacy and standalone suites, plus A1–A14;
- review the F-2 residual → position → milestone table and the C8 Stage D/export, standalone reconstruction and persisted P2.1 closure verifier;
- run old and new closure fixtures;
- report Claude-tool results separately from the author-code review.

F-3 (a cancellable total I/O deadline in a real adapter) and operational provenance remain operational blockers outside this offline scope.
