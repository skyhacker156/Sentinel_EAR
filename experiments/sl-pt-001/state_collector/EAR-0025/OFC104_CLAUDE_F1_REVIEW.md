# OFC-104 — Claude independent review of the Codex F-1 correction `1c71e8d`

Activation NONE. Non-author review. Synthetic or stub inputs only.

## Pins

| Item | Value |
| --- | --- |
| Candidate | `1c71e8d56778b31a30bdf7673efe6f36ac5a1d61`, tree `feca1a643f477b2789957dc23f554ef1d2d6e357` (verified by Claude) |
| Handoff | `beea8d3` (`codex/ofc-104-p21-f1`), handoff file only |
| Parent | `499e97b`. Delta: `p21.py` +42/−5, `p21_evidence.py` +16, `test_ofc103_p21.py` +58, author return |
| Untouched | `lifecycle.py`, `operational.py`, policy fields, authorization, transport and P2. Scope is as dispatched |

The archive (chatgpt.com library link) is not reachable; Claude reviewed the git tree instead.

## A. Author code, independently executed by Claude

| Check | Result |
| --- | --- |
| Targeted `test_ofc103_p21.py` | **19/19 OK** |
| `tests_i` | **395/395 OK** |
| `tests` (legacy) | **214/214 OK** |
| Standalone P2 closure self-test (`5622777`) against the candidate | **11/11 PASS** (historical P2 only) |
| `p21_evidence` audit on a Claude-generated fee-in-BTC round-trip journal, closure re-run after 20 s | **exit 0**. A copy with an edited `P21_RESIDUAL.quantity_increment` exits 1: the journal hash chain catches it. Codex's own test covers a re-chained false increment |

### Source review of the fix
- **Sub-grid dust shortcut.** Allowed only when all of the following hold:
  - inventory is strictly between zero and one increment;
  - nothing is pending (no ambiguity, open reservation or halt);
  - available equals held;
  - the **current** reconciliation passed, with the same held quantity, and no SEND_INTENT, FILL, TERMINAL, AMBIGUOUS or drift event since;
  - an attributable observation with the adopted increment exists.
  
  Metadata freshness is correctly **not** required, because a sub-grid amount is below every valid positive m. The proof (reconciliation sequence, grid observation digest, increment) is journaled, and the audit re-checks it.
- **`exit_candidate()`** is now `floor_to(available, dq) > 0` with nothing pending. Eligible inventory is never suppressed (A13), and sub-grid dust no longer drives futile retries (A14).
- **Failed or pending reconciliation** gives the new `INVENTORY_UNRESOLVED`, never dust or zero.
- **F-2 mapping** is published (author return §F-2): EXACT_ZERO → FLAT; BELOW_QUANTITY (including proven sub-grid) → DUST, with the residual-dust milestone and no closure; BELOW_NOTIONAL → UNRESOLVED with an explicit reason; ELIGIBLE → SELLABLE; the three unresolved states → UNRESOLVED and an incident. **Accepted.** Below-notional stays conservative, which is spec-safe and now explicit.

## B. Claude tools (Claude-run; GPT to execute independently; not self-certified)

| Tool | `1c71e8d` | `499e97b` (control) |
| --- | --- | --- |
| Oracle self-test | 15/15 | — |
| Engine route (asks 30000/44093/100000/50010) | **PASS**, H_policy `700c4ad4…` unchanged | PASS |
| Adversarial `ofc103_claude_adversarial_test.py` (SHA-256 `42909c205daf999e0d6e78d8b7d7207a0adc9239eebe2457c1c4603906c7e0c7`) | **16/16** | 12/16 (A9, A10, A14, A16 fail) |

**Correction to Claude's own fixture.** In `4ac2051`, A10 expected dust for an injected sub-grid balance that had **never been reconciled**. OFC-104 says unverified balances must never be dust. Claude's expectation was over-specified, and the candidate's `INVENTORY_UNRESOLVED` is correct. A10 has been revised accordingly.

New cases:
- **A15:** proven dust followed by a newer invalid observation (changed increment) → the proof is lost and the state becomes UNRESOLVED.
- **A16:** proven-dust `P21_RESIDUAL` records carry proof both at run end and after T_meta.

The control run fails exactly the F-1 cases, which shows the suite discriminates.

## Disposition

- **F-1: CLOSED** at `1c71e8d`.
- **F-2: CLOSED** (mapping published and accepted).
- **F-3** (cancellable total I/O in a real adapter, plus operational provenance) remains an operational blocker outside offline scope.
- **The offline candidate `1c71e8d` has no remaining Claude findings.**
- **C8 is still open, as Codex states:**
  - publication-grade P2.1 Stage D/export;
  - standalone reconstruction;
  - complete persisted P2.1 closure verification with terminal outcomes;
  - the closure-verifier migration.
  
  The P2.1 implementation therefore **is not verified end-to-end**. GPT's independent execution, including of Claude's tools, is still outstanding.

P2 HOLD. P3 offline. No runtime adoption, broker contact or release.

**Next:** Codex publishes the C8 migration. Claude then reviews it and runs old and new closure fixtures. GPT executes the exact pin and Claude's tools.
