# EAR-0025 · Founder Decisions: Adopted and Integrated

Recorded by Claude from the EAR-0025 dispatch (Founder, 2026-12-01). **Activation: NONE.**

These decisions do **not** adopt a D2 digest and do **not** authorize D11, D15 or D13.

| ID | Decision (as adopted) | Integration at `1f157ece60dc231979ee00f596b97c7dc17f2cc7` | Status |
|---|---|---|---|
| **FD-1** | R20 Option B: **R20 = min($15, 3% of verified equity)**. At $3,000 the stop is $15. | The reviewed patch `R20_OPTION_B_min15.patch` (SHA-256 `9c96fdadc1cb00390ae1561e44f2784b84a4bf17604ff90eef18fb9e9ae722f7`) is applied verbatim: `freeze_policy_from_account`, its docstring, and `test_ear0024_r20_option_b.py`. | ADOPTED, integrated (author) |
| **FD-2** | Private account continuity: the Codex minimum HMAC exception (verbatim text below) | `sl_pt_001i/binding.py`, `mode_a.build_engine`, the live `preflight check` receipt, and the Engine verifier before recovery and at every pre-send | ADOPTED, integrated (author) |
| F03 | Mode A operational test, `SIGNAL: NONE — OPERATIONAL TEST` | Unchanged | ADOPTED earlier (EAR-0022) |

## FD-1: what holds

- The BUY refusal is **inclusive** at the threshold: realised loss ≤ −$15 within 24 h refuses a BUY.
- An approved, exposure-reducing **EXIT is still allowed** after the threshold. Tested in `test_ear0025_closure.R20_OptionB_Adopted`.
- Any D11 report from the corrected pin carries `daily_loss_stop = 15` at $3,000 equity. Its digest therefore differs from any Option A digest, which is tested.
- **No Option A digest may be adopted.**
- **Unchanged disclosure:** realised loss is booked from cash deltas, and delayed fee posting can make it provisional. That is P1 before any **subsequent** entry. It does not bind the first round trip.

## FD-2: adopted text (verbatim)

> Sentinel may persist one versioned HMAC-SHA-256 commitment to the authenticated paper account identifier in the founder's OS-protected local state registry, solely to bind the accepted D11 report and the one registered paper state root to that same account at GENESIS, subsequent invocations and recovery. The local key shall be randomly generated and stored separately under OS user protection. Missing, mismatched or unreadable binding shall withhold authority. The raw identifier shall remain in memory, and the key, commitment and private registry shall stay outside logs, exported evidence, and version control. Approved public evidence may record only the binding check outcome.

## How the implementation maps to the clauses

| Clause | Implementation |
|---|---|
| One versioned HMAC-SHA-256 commitment | `HMAC-SHA-256(key, "sentinel-ear/v1/alpaca-paper-account-id\0" + account id)`. The registry has `version: 1`, one `paper.commitment`, and one D11 receipt per accepted report file. Every receipt must equal the bound commitment. |
| Founder's OS-protected local registry | `%LOCALAPPDATA%\SentinelEAR\registry\registry.json` (Windows); `~/.local/share/sentinel_ear/registry/registry.json` mode 0600 in a 0700 directory (POSIX) |
| Bind accepted D11 + one root, at GENESIS, later invocations and recovery | The live D11 `check` records a receipt for its own report file (SHA-256 of the file). `build_engine` requires: receipt equals HMAC(live account id); registered root equals `--journal-dir`; registered commitment equals HMAC(live account id). The Engine verifier repeats the check **before any recovery query** and **at every pre-send**. |
| Random key, stored separately | `secrets.token_bytes(32)` in `…\SentinelEAR\key\binding.key`, a different directory from the registry, created exclusively (`O_EXCL`) |
| Missing, mismatched or unreadable binding withholds authority | Each case is refused with a message that carries no value. Tested: missing key, unreadable registry, malformed or unknown-version registry, missing receipt, receipt for another account, registered commitment mismatch, missing broker identifier. |
| Raw identifier in memory only | Taken from `/v2/account` per invocation. It is passed to `commitment()` and never written. The pre-flight hands it to the receipt step through an in-memory list that is then cleared. |
| Key, commitment and registry outside logs, evidence and VCS | Journals and results record only `ACCOUNT_BINDING_CHECK {"outcome": "PASS"}`. Tested: none of the id, key or commitment appears in any state-root file. The private domain is outside the repository. The stage H exporter emits only binding outcomes. |

## Windows OS protection: what it really is

- **Location.** `%LOCALAPPDATA%` is inside the user profile. Its default NTFS ACL allows only the user, SYSTEM and Administrators, and it does not roam.
- **One-time hardening.** `FOUNDER_COMMANDS.md` stage C0 runs `icacls` to remove inheritance and grant only the current user.
- **Not encrypted at rest.** There is no DPAPI. An administrator, a SYSTEM process or malware running as the user can read the key.
- **This is file-system protection, not cryptographic protection.** That is the bound of the adopted exception. DPAPI wrapping is possible future hardening and is not implemented.
