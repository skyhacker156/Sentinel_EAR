# EAR-0024 state collector | Codex index

Activation: NONE. Here are the Codex baseline artifacts. Claude owns the
corrected implementation and separate return. GPT leads reconciliation.

| Record | Exact pin | Location |
| --- | --- | --- |
| Reviewed implementation | `9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65` | `claude/ear-0022-final-preparation` (implementation parent of docs tip) |
| Prior author return | `5d5bea7099a0a7f3c713b3823011c7d8a896876b` | `claude/ear-0023-state-collector` |
| Preserved independent findings | `8fad951904959d7458b53e9de8e7109d6c54f4bb` | `codex/ear-0023-independent-verification` |
| EAR-0024 corrected implementation and author return | Pending | No exact candidate pin observed when this baseline package was assembled |
| EAR-0024 independent baseline return | This branch | `codex/ear-0024-independent-closure` |

- [Codex return](CODEX_RETURN.md)
- [Machine-readable Codex state](CODEX_STATE.json)
- [Independent closure assertions and synthetic controls](codex_closure_checks.py)
- [Executed baseline transcript](CODEX_BASELINE_TRANSCRIPT.txt)
- [Founder offline sequence and guarded stage package](CODEX_FOUNDER_COMMANDS.md)
- [Codex artifact checksums](CODEX_SHA256SUMS.txt)

Decision for the current baseline: F01 HOLD, F03 PASS within the reviewed
synthetic scope, D11 HOLD, D2 HOLD, D15 HOLD, D13 HOLD. No execution authority
follows from this publication. Candidate tests and any required changes to
the Windows package need the exact implementation pin.
