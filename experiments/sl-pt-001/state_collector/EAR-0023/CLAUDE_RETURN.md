# EAR-0023 · Claude Return (Implementation Lead)

**Participant:** Claude, author of EAR-0021 and EAR-0022. **This is not independent verification of my own implementation.**
**Timestamp:** 2026-12-02T01:57:55Z  **Activation: NONE.** No broker connection, credentials, orders or adoption.
**Machine-readable record:** `CLAUDE_STATE.json` (same folder).

Each item below is marked as one of: **RESOLVED (author)**, **PROPOSED**, **FOUNDER DECISION**, or **FOUNDER DECIDED**. Full detail lives in the EAR-0022 return (`experiments/sl-pt-001/SL-PT-001_EAR-0022_Final_Preparation_Return_Claude_2026-12-01.md`), which is referenced here rather than duplicated.

## 1. Implementation commit and parent baseline

| | Commit | Note |
|---|---|---|
| Baseline | `49b9715fde2775fcf2ef51d81892c44a04d0056a` | EAR-0020, remote `main` |
| EAR-0021 | `707f17f98abd2147011f9724cc56f81324f8e97f` | Parent: baseline |
| **EAR-0022 (implementation)** | **`9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65`** | Parent: EAR-0021; tree `63931f9554fba5b333abe5e2243255cb4a932b26` |
| EAR-0022 documents | `8b737dc0c681ccde59062c5d08e1c6ce324f1d03` | Return and Codex package only |
| This record | branch `claude/ear-0023-state-collector` | On top of `8b737dc`; no code change |

Remote state at 01:57Z (OBSERVED, `git ls-remote`): `main` = baseline. Claude branches `claude/ear-0021-first-governed-trade` (PR #1) and `claude/ear-0022-final-preparation` (PR #2, draft). **No Codex branch or artifact was present.**

## 2. F01, account continuity and privacy: RESOLVED (author)

- Nothing derived from the account id or account number is persisted any longer: not in the journal, not in the folder name, not in any result file.
- **Continuity check.** Continuity is proven at every start by the journal's acknowledged Sentinel orders: COID → venue order id from `ORDER_ACK`, plus orders found on recovery. Every one must appear in this account's order history.
- **Refused (fail-closed):**
  - unreadable or truncated history;
  - Sentinel orders at the broker that the journal lacks;
  - a corrupted journal;
  - a legacy `ACCOUNT_BOUND` journal;
  - an unresolved ambiguous intent.
- **State folder:** `sl_pt_001i_state_{paper|offline}`.
- **Falsifiers.** `harness/tests_i/test_ear0022_continuity.py` (22 tests) covers all six cases in the EAR-0022 dispatch, plus privacy.
- **Disclosed residual (INFERRED; Codex asked to challenge).** Before the first acknowledged order, the check is vacuous. Nothing account-specific is held then.
- **Open:**
  - The `positions` and FILL-activity body hashes are still recorded. Whether those bodies carry an account id on paper is UNVERIFIED (F12).

## 3. F03, Mode A operational test: FOUNDER DECIDED (option A); implemented (author)

- **Display.** Every Mode A proposal shows `SIGNAL: NONE — OPERATIONAL TEST`. The size stays the smallest exitable, and the hold stays 120 s.
- **The hold authorizes nothing.** It only delays the offer of an exit, and each leg needs its own typed approval. Falsifier `test_hold_never_authorizes_exit`: the BUY is approved, every EXIT is declined, and no sell request leaves the process.
- **No claims.** SMA-20/50 stays a separate economic research objective. No predictive, economic or profitability claim attaches to a Mode A result.

## 4. Test results and targeted falsifiers (OBSERVED, author runs)

| Suite | Result | Python |
|---|---|---|
| `tests_i` | 307/307 OK | 3.12.3, 3.13.18 |
| Frozen Stage A `tests` | 214/214 OK | 3.12.3, 3.13.18 |
| Mutation campaign (`tests_i/mutate_i5.py`) | 125/126 detected, clean control | 3.12.3, 3.13.18 |
| Founder Windows | not reported (UNVERIFIED) | — |

- **The single mutation miss** is "I8R window filter removed". The author classifies it as equivalent, P2: completeness marks any out-of-window bar INVALID, and the refusal returns before the filter. Codex has been asked to confirm.
- **Transcripts:** `harness/tests_i/results/sandbox_EAR0022_*` and `mutation_EAR0022_*`.
- **File hashes:** `harness/SHA256SUMS_EAR0021.txt` and `harness/SHA256SUMS_EAR0022.txt`.

## 5. Outstanding defects and limitations

| ID | Class | Status |
|---|---|---|
| F04: the effective approval window can be shorter than 90 s (R21) | P1 operational | DISCLOSED; on screen; approve within the same clock minute |
| F06: no maximum age for the pre-flight report | P2 | PROPOSED procedure: D11, D15 and D13 on the same day |
| F10: live paper behaviour unobserved (IOC statuses, FILL lag, fees) | known | Observed only at D13; designed to refuse or halt |
| F11: GENESIS continuity is vacuous | P2 residual | DISCLOSED |
| F12: positions and FILL body hashes recorded | P2 | OPEN |
| F07, F08, F09 | P2 | Recorded, moot or deferred (see `CLAUDE_STATE.json`) |

**No P0 or P1 defect is open on the author's side.** That is the author's view, not a verified state.

## 6. Daily loss stop (R20): FOUNDER DECISION

| Value | Source | Status |
|---|---|---|
| $15 | Intraday supersession plan §4.4 / FD-I5 (2026-11-28), written for the $500 account | PROPOSED, never adopted |
| $90 | `freeze_policy_from_account`: R20 = 3% of verified equity (Strike I-3 §5, `f42175e`); $15 at $500, $90 at $3,000 | PROPOSED (part of D2) |

- **Calculation (COMPUTED):** 3% × 3000 = 90; 15 / 3000 = 0.5%.
- **Effect on the first trade:** none (notional about $18).
- **No adopted source exists, and neither value is selected.**
- **Options:**
  - **(a) keep $90:** no change;
  - **(b) $15:** a one-line change, `min($15, 3% of equity)`, as EAR-0023.
- **Timing:** decide before D11, because the digest embeds R20.

## 7. D11 pre-flight readiness: ready; HOLD until the Founder runs it

- **What it is:** a GET-only, paper-host-only read-only check with 14 required checks. No account identifier is recorded, and neither is the account body's hash.
- **Commands:** `FOUNDER_COMMANDS.md`, stages A–D. Stage D adds a **sanitized excerpt** for publication, so that Codex and GPT can recompute the digest without the full report.

## 8. D2 policy-adoption requirements: HOLD

All five are required:
1. D11 `PREFLIGHT_PASS` from `LIVE_READ_ONLY_PAPER` on the $3,000 account.
2. The R20 decision. If it is (b), EAR-0023 and a new D11 first.
3. The digest recomputed without Sentinel code by the Founder **and** independently by Codex.
4. Adoption in the same record of D16 (marketable limits) and D18 (I4-G01–G03; D8 = strict flat).
5. An explicit signed Founder record. Stage E prepares a draft only.

## 9. D15 smoke-test prerequisites: HOLD

**Prerequisites:**
- D11 PASS and D2 adopted, on the same day;
- Codex verification of EAR-0021/0022 with no open P0 or P1;
- separate Founder authorization;
- a new `--journal-dir` for the $3,000 account.

**What it does:** GET-only paper reads plus keyless data, one real-data screen, and one proposal that is declined whatever is typed. **It cannot send an order:** the broker view is read-only, and any non-GET is `NOT_SENT` before I/O.

## 10. D13 attended-execution prerequisites: HOLD

**Prerequisites:**
- D15 `SMOKE_DECLINED` reviewed;
- **separate explicit Founder authorization**;
- `--live --paper-orders-authorized`.

**Run:** one Mode A round trip, with typed approval of the BUY and of every EXIT. **Milestone:** `ROUND_TRIP_COMPLETED`, `…_RESIDUAL_DUST`, `…_INCOMPLETE`, `NO_ENTRY` or `ENTRY_UNRESOLVED`. The command is documented in `FOUNDER_COMMANDS.md` stage G, which is **not authorized**.

## Consensus discipline

| Category | Content |
|---|---|
| Agreement between models | None claimed: Codex has not published |
| Independently reproduced results | None yet |
| Verified repository evidence | Commit, tree and file hashes above (reproducible by anyone) |
| Unresolved disagreement | None known |
| Founder decisions | F03 = A (taken); R20, D2, D15 and D13 (open) |
| External observations still required | D11 live output; live paper behaviour at D13 |
