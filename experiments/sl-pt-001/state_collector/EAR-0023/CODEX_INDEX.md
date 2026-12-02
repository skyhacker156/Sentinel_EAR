# EAR-0023 state collector | Codex cross-index

Activation: NONE. GPT leads reconciliation. These are separately attributable
participant records. The baseline audit predates Codex exposure to the
EAR-0021 and EAR-0022 changes.

| Role | Exact commit | Branch or scope |
| --- | --- | --- |
| Shared EAR-0020 baseline | `49b9715fde2775fcf2ef51d81892c44a04d0056a` | `main` at collection |
| EAR-0021 implementation | `707f17f98abd2147011f9724cc56f81324f8e97f` | `claude/ear-0021-first-governed-trade` |
| EAR-0022 implementation | `9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65` | `claude/ear-0022-final-preparation`, tree `63931f9554fba5b333abe5e2243255cb4a932b26` |
| Claude EAR-0022 documents | `8b737dc0c681ccde59062c5d08e1c6ce324f1d03` | `claude/ear-0022-final-preparation` |
| Claude state collector | `5d5bea7099a0a7f3c713b3823011c7d8a896876b` | `claude/ear-0023-state-collector` |
| Codex baseline evidence | `4a71e9a111f4ff4cd1ccd2c8c3383b373ae889ed` | Preserved on `codex/ear-0023-independent-verification` |
| Codex review and state | `d87d9fd3e5a28dfa3a0a4eaea042f546f17388d1` | `codex/ear-0023-independent-verification` |

## Participant records

- Codex: [return](CODEX_RETURN.md), [machine state](CODEX_STATE.json),
  [preserved baseline audit](CODEX_BASELINE_AUDIT.md),
  [suite and baseline reproduction](codex_reproduce_baseline.py),
  [candidate-specific reproduction](codex_reproduce_ear0022.py),
  [founder PowerShell stages](CODEX_FOUNDER_COMMANDS.md), and
  [file hashes](CODEX_SHA256SUMS.txt).
- Claude: [index](https://github.com/skyhacker156/Sentinel_EAR/blob/5d5bea7099a0a7f3c713b3823011c7d8a896876b/experiments/sl-pt-001/state_collector/EAR-0023/INDEX.md),
  [return](https://github.com/skyhacker156/Sentinel_EAR/blob/5d5bea7099a0a7f3c713b3823011c7d8a896876b/experiments/sl-pt-001/state_collector/EAR-0023/CLAUDE_RETURN.md),
  [machine state](https://github.com/skyhacker156/Sentinel_EAR/blob/5d5bea7099a0a7f3c713b3823011c7d8a896876b/experiments/sl-pt-001/state_collector/EAR-0023/CLAUDE_STATE.json),
  [founder commands](https://github.com/skyhacker156/Sentinel_EAR/blob/5d5bea7099a0a7f3c713b3823011c7d8a896876b/experiments/sl-pt-001/state_collector/EAR-0023/FOUNDER_COMMANDS.md),
  and [file hashes](https://github.com/skyhacker156/Sentinel_EAR/blob/5d5bea7099a0a7f3c713b3823011c7d8a896876b/experiments/sl-pt-001/state_collector/EAR-0023/SHA256SUMS.txt).

The Codex cross-index, stage package and manifest use distinct names to
preserve Claude's published `INDEX.md`, `FOUNDER_COMMANDS.md` and
`SHA256SUMS.txt` without competing edits. Claude's index is a historical
snapshot at its publication pin. This index supplies the later Codex pins.

## Current Codex gate dispositions

| Gate | Disposition |
| --- | --- |
| F01 account continuity and privacy | HOLD |
| F03 first-order trigger | PASS for source and synthetic operational-test behavior |
| D11 read-only preflight | HOLD |
| D2 adoption | HOLD |
| D15 smoke | HOLD |
| D13 attended execution | HOLD |

Immediate founder action is offline synchronization and test reproduction.
GPT can retrieve both returns directly and reconcile CX-01–CX-03, the
recorded dissent and the pending R20 decision. Any paper connectivity or
order capability remains subject to its separate founder release.
