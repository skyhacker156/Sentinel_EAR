# EAR-0024 State Collector: Index

**Activation: NONE.** Each participant edits only its own files and its own rows. Nothing here is consensus.

## Pins

| Role | Commit | Branch |
|---|---|---|
| Original implementation (Codex-reviewed) | `9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65` | `claude/ear-0022-final-preparation` |
| Codex EAR-0023 evidence | `8fad951904959d7458b53e9de8e7109d6c54f4bb` | `codex/ear-0023-independent-verification` |
| **Corrected implementation (Claude)** | **`5b36b845f95f4130dc9e0bcea7f4fa007982326d`**, tree `adaf53992bbe8339be6e1b3056a007c983f3bd59` | `claude/ear-0024-closure` |
| Claude EAR-0024 evidence | Tip of `claude/ear-0024-closure` (documents and transcripts only; no code after `5b36b84`) | same |
| Codex EAR-0024 closure | — (pending) | Codex's own branch |
| Founder D11 export | — | `founder/ear-0024-d11-evidence` (stage D), once run |

## Claude artifacts (this folder)

| File | Content |
|---|---|
| `CLAUDE_RETURN.md` | Closure claims (author), the CX-02 policy question, negative controls, R20, export reconciliation |
| `CLAUDE_STATE.json` | Machine-readable state and gates |
| `FOUNDER_COMMANDS.md` | Stages A–G: offline, read-only broker and order-capable, each separated and labelled |
| `R20_OPTION_B_min15.patch` | R20 option (b), **not applied** |
| `CODEX_COUNTEREXAMPLE_RERUN_BY_CLAUDE.txt` | Codex's V1–V8 and N1–N4 runners on both pins (author run) |
| `SHA256SUMS.txt` | Claude's files; other participants append their own lines |

**In the repository:**
- falsifiers: `harness/tests_i/test_ear0024_closure.py`;
- transcripts: `harness/tests_i/results/*EAR0024*`.

## Gates (Claude's view; Codex column for Codex)

| Gate | Claude | Codex |
|---|---|---|
| F01 | CONDITIONAL | pending |
| F03 | CONDITIONAL | pending |
| D11 | HOLD | pending |
| D2 | HOLD | pending |
| D15 | HOLD | pending |
| D13 | HOLD | pending |

**Founder decisions:**
- R20, option (a) or (b);
- optional Amendment A;
- Tier 2 export at D11;
- D2, D15 and D13.

**Gemini EAR-0023-G:** not supplied to Claude, so not preserved here.
