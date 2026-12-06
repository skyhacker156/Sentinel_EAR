# OFC-179 — Raw eligibility closure (Claude; **author results only**)

Activation NONE. No credentials, broker contact, orders or releases. Founder PowerShell NONE. No self-acceptance.

## Successor

| | |
| --- | --- |
| Branch | `claude/ofc-164-op` |
| Commit | **`b4a9233d82a95e88a57b4c71674df6db783125f3`** |
| Tree | **`c2ffb0e5002c49ac2c510b3464835d470afa4754`** |
| Parent | `cb8cdb4` (Codex OFC-178 `f58e036`) |

**Delta: 2 files, +98 / −32.** In `harness/sl_pt_001i/p21_paper.py` only the eligibility functions and their three call sites changed. The other file is `ofc164/test_p21_paper.py`. Nothing else changed: policy, D2R, FD-C-7 P-A, FD-V-2, FD-C-3, binding, deadlines and anchors are all untouched.

## Correction

**`raw_eligibility_failures(acct)`** is applied to the fresh broker response at **Step F** and **PRE_START**, before feasibility, proposal or intent. It reuses the adopted raw predicates (`preflight.validate_account` and the run_check multiplier/shorting check), without coercion:
- `status` and `crypto_status` must be the text `"ACTIVE"`, and `currency` the text `"USD"`. The type must be `str`, the value exact, and the field present.
- `trading_blocked`, `account_blocked` and `shorting_enabled` must be JSON `false` **by identity** (`is False`).
- `multiplier` must be the text `"1"` or the integer `1`; a bool is excluded. This is stricter than run_check's `in ("1", 1)`, which `True` satisfies.
- A missing or malformed value, or a non-object body, fails.

**`projected_eligibility_failures(proj)`** is used by the renewal reader only. It checks the canonical projected strings (`ACTIVE` / `ACTIVE` / `USD` / `"1"` / `"False"` ×3). It makes **no raw-type claim**, because a projection cannot carry raw types. The raw check always runs before the projection is written.

There was no refreeze, and nothing else changed.

## Targeted author evidence (Linux, CPython 3.12.3, `env -i`, sockets refused; FakeAlpaca only)

**G1** runs 10 raw negatives at **both** boundaries (20 subtests):
- the string `"False"` for each of `trading_blocked`, `account_blocked` and `shorting_enabled`;
- a genuine `true`, and the falsy integer `0`;
- `EUR` currency, and missing currency;
- `INACTIVE` status, and missing `crypto_status`;
- `multiplier = true`.

Each is refused with the offending field named. The side effects are checked **independently of the exception**: zero POSTs, zero SEND_INTENT, and at Step F no new D11 receipt. The positive cases (genuine `false`/`USD`/`"1"`, and integer `1`) produce no failures, and every round-trip test still passes on genuine values.

**G3** confirms the valid canonical projection verifies. Six projected negatives are refused: `EUR`, `"None"`, `"false"`, `"True"`, multiplier `"True"`, and missing currency.

**C suite: 31/31.**

**Mutations.** Each was detected, then restored byte-identical:

| Mutation | Detected by |
| --- | --- |
| Pa: flags compared by `str()` | G1 |
| Pb: USD dropped from the raw check | G1, G3 |
| Pc: projection check removed | G3 |
| Pd: Step F raw check removed | G1 |
| Pe: USD dropped from the projection check | G3 |

**Final required author run.** Run once, from a clean worktree of `b4a9233`; the tree was clean afterwards.

| Stage | Result | Log SHA-256 |
| --- | --- | --- |
| intraday | 415 OK | `06e5f4d04ed17515a11820348004cbcb6920873646df1bde5ac1c6b3dfa98ac6` |
| legacy | 214 OK | `8385571ad58f27ac11b54c1c06b4471b22058ae461b3fa00be65dd93c7b85255` |
| N-1/N-3 | 7 OK | `399f2af6c7be196eb4671938301e97f4fa14db6c3aa894241722dc586696609a` |
| N-2 | 3 OK | `1e7a6af2b9c3d894caa66721e3fff5b7b4ef107cbfcd91ecdf286c5f7b5e4a77` |
| parity | 16 + 12 OK | `80c2f6830b57f9ac4a287fbce0d9a73986665d50af65be397733e554623b46ea` |
| G | 6 OK | `632da46819bebb9fb041f6f8c608bd2b676953f104a57644b405d3af0a327d63` |
| GPT probe | 3 OK | `7534648daa7b170a4db96958c943c0faed63a2b806dcd802eef69832eb97d218` |
| A | 21 OK | `d66685a9ebf407cb46ec6b749e8ec3807d0bf07eb8987f1198f8529925dfc82b` |
| B | 17 OK | `7ab8a2080747e2a6353c243e7a35f42c914928aae88526c0d31cfc67f51b6aa1` |
| **C** | **31 OK** | `126bd88fe6e97d7946649964cce2b3597b3dc17d7a3a502b514bb766303055cf` |

## Notes for the independent verifier

- The OFC-177 controls at `00d4e72` target the `cb8cdb4` interfaces. The function `eligibility_failures` is now split into `raw_eligibility_failures` and `projected_eligibility_failures`. Any control that imports the old name needs re-pinning; that is a package defect, not a production defect.
- The run_check multiplier predicate (`in ("1", 1)`, which accepts `True`) is unchanged in `preflight.py`. It is out of this scope, and is disclosed here only.

## Next

Codex reruns the OFC-178 `check.py`, the OFC-177 six controls and the impacted renewal and Step F cases against `b4a9233`. Then, if those pass, the mandated final-pin suite once. D15R, Step F and D13 remain HOLD.
