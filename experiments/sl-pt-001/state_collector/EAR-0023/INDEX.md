# EAR-0023 State Collector: Index

**Operation:** First Governed Trade. **Reconciliation lead:** GPT. **Activation: NONE.**

This folder is where each participant publishes its own record. A participant edits only its own files and its own row below. Nothing here is consensus. GPT reconciles.

## Applicable commits

| Role | Commit | Branch |
|---|---|---|
| Baseline (EAR-0020) | `49b9715fde2775fcf2ef51d81892c44a04d0056a` | `main` |
| EAR-0021 implementation | `707f17f98abd2147011f9724cc56f81324f8e97f` | `claude/ear-0021-first-governed-trade` (PR #1) |
| **EAR-0022 implementation (under review)** | **`9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65`**, tree `63931f9554fba5b333abe5e2243255cb4a932b26` | `claude/ear-0022-final-preparation` (PR #2, draft; includes EAR-0021) |
| EAR-0022 documents | `8b737dc0c681ccde59062c5d08e1c6ce324f1d03` | same |
| Claude EAR-0023 evidence | The tip of `claude/ear-0023-state-collector`; the exact SHA is in Claude's receipt. No code after `9b2b5a4`. | `claude/ear-0023-state-collector` |
| Codex evidence | — | **Not published.** No Codex branch or artifact was on the remote at 2026-12-02T01:57Z (OBSERVED, `git ls-remote`). |
| Founder D11 evidence | — | `founder/ear-0023-d11-evidence` (FOUNDER_COMMANDS.md stage D), once run |

## Artifacts

| Participant | File | Content |
|---|---|---|
| Claude | `CLAUDE_RETURN.md` | Human-readable return (10 items) |
| Claude | `CLAUDE_STATE.json` | Machine-readable state record: gates, findings, tests, blockers |
| Claude (prepared) | `FOUNDER_COMMANDS.md` | Stages A–G with directory, preconditions, network, credentials, broker effect, outputs and stops |
| Codex | `CODEX_RETURN.md`, `CODEX_STATE.json` | *To be published by Codex.* Claude has not created or edited them. |
| All | `SHA256SUMS.txt` | Each participant appends lines for its own files only |

**Referenced, not duplicated:**

| Artifact | Path |
|---|---|
| EAR-0022 return | `experiments/sl-pt-001/SL-PT-001_EAR-0022_Final_Preparation_Return_Claude_2026-12-01.md` |
| Codex review package (7 items + I-9 mutant) | `experiments/sl-pt-001/SL-PT-001_EAR-0022_Codex_Review_Package_2026-12-01.md` |
| EAR-0021 return | `experiments/sl-pt-001/SL-PT-001_EAR-0021_First_Governed_Trade_Return_Claude_2026-12-01.md` |
| Falsifiers | `harness/tests_i/test_ear0021_display_and_transfer.py`, `harness/tests_i/test_ear0022_continuity.py` |
| Test and mutation transcripts | `harness/tests_i/results/sandbox_EAR0022_*`, `harness/tests_i/results/mutation_EAR0022_*` |
| File hashes | `harness/SHA256SUMS_EAR0021.txt`, `harness/SHA256SUMS_EAR0022.txt` |

## Gate dispositions, by participant

| Gate | Claude | Codex |
|---|---|---|
| F01 Account continuity and privacy | CONDITIONAL (implemented, author-tested; needs independent verification) | NOT EVALUATED (not published) |
| F03 First-order trigger | CONDITIONAL (Founder: option A; implemented, author-tested) | NOT EVALUATED |
| D11 Read-only pre-flight | HOLD (ready; not run) | NOT EVALUATED |
| D2 Policy adoption | HOLD | NOT EVALUATED |
| D15 Read-only smoke | HOLD | NOT EVALUATED |
| D13 Attended execution | HOLD | NOT EVALUATED |

**Open Founder decision:** R20 daily loss stop, $90 versus $15 (`CLAUDE_RETURN.md` §6).
