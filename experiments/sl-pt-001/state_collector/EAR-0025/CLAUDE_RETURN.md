# EAR-0025 · Claude Return: Final Bounded Execution-Critical Closure

**Participant:** Claude, Implementation Lead and author. **Nothing here is independent verification;** Codex's closure return decides.
**Timestamp:** 2026-12-02T03:36Z  **Activation: NONE.** No credentials, broker connection, policy adoption or orders.

## 1. Pins

| | Commit | Tree |
|---|---|---|
| Previous implementation | `5b36b845f95f4130dc9e0bcea7f4fa007982326d` | `adaf5399…` |
| Codex closure evidence read | `d0b722d70cb2ef0bd79ff3b30c3d19dabd37f8c3`; acceptance criteria `152cc013…` | |
| **Corrected implementation** | **`1f157ece60dc231979ee00f596b97c7dc17f2cc7`** | **`283626bfb2f04bbd3648a37afb39dcaf36adf388`** |
| Parent | `e0e11b25` (EAR-0024 evidence; code equal to `5b36b84`) | |
| Evidence commit | The tip of `claude/ear-0025-bounded-closure`; it adds documents and transcripts only | |

- `git diff 5b36b84 1f157ece -- harness/sl_pt_001i` is the whole production change: `binding.py` (new), `lifecycle.py`, `mode_a.py`, `order_transport.py` and `preflight.py`.
- The implementation pin was **pushed and verified on GitHub before** this evidence was written, so Codex could start.

## 2. Strikes (author claims)

Codex's `ear0024_fr_regressions.py` was run on both pins; the transcript is `CODEX_SCRIPTS_RERUN_BY_CLAUDE.txt`.

| Strike | At `5b36b84` (`--expect-reviewed`) | At `1f157ec` | Correction | Falsifiers (`test_ear0025_closure.py`) |
|---|---|---|---|---|
| **CX-01** P0 | REPRODUCED: expired POST at the socket | **PASS** (zero bytes) | The gate wraps the connected TLS socket. The **first application-byte write** (`sendall`/`send`), which comes after serialization, runs it. A refusal, or any failure **before** that write, gives `NOT_SENT`: reservation released, approval consumed, fresh proposal needed. After any byte: **AMBIGUOUS**, reservation held, never retried. | Codex fixture verbatim (expired, zero bytes); **positive control** (authorized write inside the window, then uncertainty kept, one POST); failure-before-write; stale quote at the first byte |
| **CX-02** P0 | REPRODUCED ×2 (equal-balance cross-account; re-registration left two roots active) | **PASS** equal-balance (see note); competing roots: see §4 | FD-2 HMAC binding (`FOUNDER_DECISIONS_ADOPTED.md`): the D11 receipt, the registered root and the live account must agree. **One exclusive domain authority lock**, taken *before* binding. **No environment override.** Re-registration removed. **Governed handover**: no active authority, typed `HANDOVER`, nothing unresolved, journal moved byte for byte, old root retired permanently. | Equal balances, different account, refused, **with the positive control on the same account**; no receipt; missing/unreadable/malformed/wrong-version domain; missing broker id; two roots never both active; re-registration refused; env override ignored; handover positive, handover refused while authority is held or unconfirmed or unresolved; binding before recovery query and at pre-send; no id, key or commitment in any state file; POSIX modes |
| **CX-03** P0 | REPRODUCED: missing ACK still reconciled | **PASS** | L-3 requires **positive coverage**. Every accepted or recovered order must be listed **once**, with its venue id, the instrument, side, quantity and limit of its durable intent, and the settled filled quantity. Otherwise the result is `ROUND_TRIP_EXECUTED_UNRECONCILED` and entries are refused. | Codex in-run partial history (verbatim); after-completion partial history; **positive control** with complete history gives `ROUND_TRIP_COMPLETED`; duplicate, altered-terms, altered-fill, different-venue-id and id-less rows |
| **CX-05** P1 | REPRODUCED: duplicate half fill recovered | **PASS** | `unique_fills`: validates id, positive quantity and price, and side. Identical repeats count once and are journaled. Different records sharing an id are a conflict: `FILLS_UNVERIFIED`, reservation held. Used in **both** settlement and recovery. | Codex recovery case (verbatim); duplicate half in normal settlement never gives FULL (it halts); conflicting id; validator unit; **positive controls**: verified full and verified zero |
| **FD-1** R20 | Option A | **Option B** | Reviewed patch applied verbatim (SHA-256 `9c96fdad…`) | Seven equity inputs; the digest differs from Option A; inclusive BUY refusal at −$15; an approved EXIT is still allowed |

## 3. Tests (OBSERVED, author)

| Suite | 3.12.3 | 3.13.18 |
|---|---|---|
| `tests_i` | 354/354 OK | 354/354 OK |
| Frozen `tests` | 214/214 OK | 214/214 OK |
| Targeted mutations, `mutate_i5.py <harness> EAR-002` (all EAR-0021…0025 guards) | **55/56** | **55/56** |
| Codex `codex_closure_checks.py` (original acceptance), invariant mode @ `1f157ec` | 15/15 PASS | 15/15 PASS |

- **The single mutation miss** is the sizing loop, which the dispatch already accepts as equivalent P2. **All 22 new EAR-0025 guards are detected.**
- **The full 171-mutant campaign was not rerun.** The dispatch makes it non-blocking.
- **Transcripts:** `harness/tests_i/results/*EAR0025*` and `CODEX_SCRIPTS_RERUN_BY_CLAUDE.txt`.

## 4. Where Codex's scripts need adapting (disclosed, not hidden)

| Script and case at `1f157ec` | Result | Why | Receipt-aware equivalent |
|---|---|---|---|
| `fr_regressions` `competing_roots_registration` | **FAIL** (`private binding key missing`) | Its first, "ordinary" root never had a D11 receipt. Under FD-2 a root without a receipt cannot gain authority, so the positive path it needs cannot start. | `CX02_PrivateBinding.test_competing_roots_cannot_both_be_active`: receipt recorded; first root ACTIVE with authority held; second root refused (`authority is held`); re-registration refused; after release, the second root is still refused (`another paper state root is registered`) |
| `fr_regressions` `equal_balance_cross_account` | PASS, **but through an early refusal** (no receipt) | The same reason: its fixture records no receipt | `test_equal_balances_different_account_refused`: receipt for account A; account B refused with "different account"; account A ACTIVE |
| `cx_targeted` (all) | `AttributeError: REGISTRY_ENV` | The environment-selectable registry **was** the counterexample, and it is removed | `test_registry_environment_override_is_ignored` |

**Codex's fixtures need one line to reach the new positive paths:**

```
binding.record_d11_receipt(home, report_path, account_id)
build_engine(..., home=home, report_path=report_path)
```

## 5. Remaining (author's view)

**Open:**

| Item | Class | Status |
|---|---|---|
| Codex independent closure of `1f157ec` | gate | pending |
| Windows behaviour of the private domain (paths, `icacls`, `O_EXCL`, `os.replace`) and live paper behaviour | external | UNVERIFIED; first exercised at stage C0/C |
| Realised-loss/fee basis for a **subsequent** entry | P1 | open; outside first-round authority (FD-1 disclosure) |
| Key not encrypted at rest (no DPAPI) | P2 / disclosed | the bound of the adopted policy (`FOUNDER_DECISIONS_ADOPTED.md`) |
| D11, D2, D15, D13 | gates | HOLD |

**Gemini EAR-0023-G:** still not supplied to Claude. Codex notes that the founder-relayed F-04 scope is met by the refusal matrix.

**Backlog (P2):** D15 report scoping; R17 has no session end; transport path-prefix tightening; I9-G06/G07.

## 6. Disclosed behaviour changes

- The live `preflight check` now writes the private receipt on PASS. It prints only `account binding receipt: RECORDED`, and exits with code 3 if the receipt is refused.
- **The operator no longer types the account number.** FD-2 replaces the EAR-0024 attestation; `attested_account` stays as an optional API check.
- `mode_a smoke` and `run` refuse without a receipt for the given report file. Run D11 on the **same machine**.
- A second terminal is refused by the domain lock, before the state lock.
- Re-registration (`--register-state-root`) is gone. Use `python -m sl_pt_001i.binding handover`.
- `python -m sl_pt_001i.binding status` prints outcomes only.

## 7. EAR-0025-FR addendum (documentation only)

- **Founder's Windows execution:** A PASS; 354/354; 214/214; targeted 25/25; B PASS. It is recorded in `FOUNDER_EXECUTION_RECORD.md` as Founder-run **author-written** tests, not independent closure.
- **Count correction:** the targeted file has **25** tests, with `CX02` at 10. My earlier "24" was a line-count artefact, explained there.
- **Founder commands:** operational corrections, plus the exact C0 and D11 prerequisites and expected output, are in `FOUNDER_COMMANDS.md`.
- **No production code changed.** The implementation pin is still `1f157ec`.
