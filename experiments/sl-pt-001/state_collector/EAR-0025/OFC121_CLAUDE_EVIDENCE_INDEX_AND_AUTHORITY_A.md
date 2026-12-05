# OFC-121 — Evidence index and Authority A decision package (Claude technical lead)

Activation **NONE**. Track A **HOLD**. Offline only. F05 investigation **closed**. Nothing here authorizes implementation; Authority A is proposed, not requested for adoption until its preconditions (§3) are met.

## 1. Evidence index

### Pins

| Role | Commit | Tree |
| --- | --- | --- |
| P2.1 baseline (F-4/F-5 closed) | `0d6923d95a96b371e8dc38edd106cf784f15bf18` | `e80c4235f4702a9bc1d99e7ff784fa59c0b78397` |
| F-3 offline port (Codex) | `ed4cd3f80a7323a7f5dc86ce49674e13637b7ec0` | `a2d5bbac13d0d6a5ed26fae5a01a511887dae9f8` |
| N-1 fix + N-1/N-2/N-3 tests (Claude) | `4b40cb028743a782c8f4fd31397b7e9a2d5fbfcb` | `b9cfa0e5354f6fc954a6525ceca5c45a0da33378` |
| Reference v2 (Claude) | `c1cab91e678f6426691bb63e89eedb41c00279ae` | `75a2ab6894ba23f6a2002b41141a14bf60e13aff` |
| Reference v2.1 (F05 split; Claude) | `d293de67d2d5cebd0e5c87f49d8de3ab42ccdcf9` | `0ca44dbd369b452e4c71d69a5348f6723abb7c7f` |
| v2.1 + self-test fix (Claude) | `92fabc1579357ebef5b833e9f7cd0d7acf1bb8e6` | `1486996e16f4b3947283b6ff9dc395529ef5b021` |
| Claude tools snapshot | `03ef8328480668771580ff89d897c8b487e50091` | `a461128d06cdcf2b76b528e24fa6b4bd95a83d2b` |
| Windows runbook (Codex) | `8ef63edd016dc8dcaefbf651368b43a8a51f1208` | `93d553d92131b71b58e055b3eee708c3db67570a` |
| Runner (Codex) | `b2bcd18ddbad41953ecd3c79b3b4b4e65cc8caf9`; `reproduce.py` SHA-256 `83623403…a424de` | `eee8ebdd34bca61f81f99cad19eca6aecd7ac7a4` |

### Executions, by executor class (do not merge)

| Subject | Claude (non-author) | Codex (author) | Founder (Windows, 3.12.10) | GPT |
| --- | --- | --- | --- | --- |
| `0d6923d` | 400/400, 214/214 ×3 Python versions; A/C/D/R1/R2 | — | OFC-116: baseline 9/9 stages PASS | **open** |
| `ed4cd3f` | 408/408, 214/214 ×3; E1–E12 8/8; G1–G6 | author | OFC-116: candidate 11/11 stages PASS | **open** |
| Runner, 23 stages | 23/23 (Linux 3.12.3) | author | 22/23; `reference` STOP (F05) | **open** |
| Reference v2 | 37/37 (author) | 37/37 (non-author) | 36/37 (F05 error) | — |
| Reference v2.1 / `92fabc1` | 39/39 (author) | — | OFC-118 diagnostic confirmed delayed refusal; OFC-120 self-test 5/5, standalone 39/39 | **open (review)** |

`4b40cb0` (N-1) is listed separately because Claude is its author: 415/415 and 214/214 ×3 Python versions; N1 3/3, N2 3/3, N3 4/4; control `ed4cd3f` 0/3. Founder Windows: not covered. GPT: **open**.

### Archives (SHA-256)

| Archive | SHA-256 |
| --- | --- |
| `ofc107_claude_tools` | `8a905194…b200` |
| `ofc105s_claude_f4_probes` | `07de796c…e353` |
| `ofc108_claude_f5_probes` | `69423101…525c` |
| `ofc110_f3_package` | `e505563f…b6d` |
| `ofc113` G probe | `15737608…abfb` |

### Missing inputs for GPT (no rerun needed)

**M-1. Founder log digests.** The three Windows evidence directories have transcripts, but no published log digests:
- OFC-116: `…\Temp\ofc114-u_25gg_i`
- OFC-118: `…\Temp\ofc118-*`
- OFC-120: `…\Temp\ofc119-*`

The proposed founder command, for GPT to release, reads files only and runs nothing:

```powershell
Get-ChildItem -Path "$env:TEMP\ofc114-u_25gg_i", "$env:TEMP\ofc118-*", "$env:TEMP\ofc119-*" -Recurse -File -Include *.log |
  Get-FileHash -Algorithm SHA256 | ForEach-Object { "$($_.Hash.ToLower())  $($_.Path.Replace($env:TEMP,'%TEMP%'))" }
```

Publish only this digest list. The logs stay private. The list seals the transcripts that GPT reconciled against files that exist.

**M-2. GPT independent execution.** It is outstanding for `0d6923d`, `ed4cd3f` and `4b40cb0`, and as a review of v2.1 and `92fabc1`. The runner manifest is the exact input for the first two. For `4b40cb0` the commands are in `OFC115_CLAUDE_NEXT_STAGE_PACKAGE.md` §5.

## 2. What Authority A is

Authorize **offline implementation** of the F-3 **operational constructor**, so that the code which would later run a real read-only D11R exists and is verified. That code would still be unreachable and would load no credentials.

**In scope.**
- **A1. Factory.** An F-3 factory that reuses P2's `mode_a.build_engine` order unchanged:
  1. `get_account` through the broker interface;
  2. take the exclusive authority lock (`acquire_authority`) **for the whole invocation**;
  3. call `bind_execution(home, state_root, report, account_id)`;
  4. lock the state directory;
  5. resume.

  It returns an F-3 engine that receives the `bind_execution` verifier (rechecked against a fresh account read before each observation and each send) in place of the test-supplied callback. This closes N-3.
- **A2. Sealed adapter in the harness.** Port reference `alpaca_asset_get` into the harness byte-for-byte from v2 (the transport is unchanged in v2.1) as the engine's adapter. It replaces `AssetReplay` only on the operational path. `AssetReplay` remains for fixtures.
- **A3. Private provenance store.** The N-1 store is persisted under the private state root, never in the journal or any export.
- **A4. Credential seam (type only).** The factory accepts credential headers as an in-memory mapping passed by its caller. **No code in A reads credentials from the environment, files or a keystore.**
- **A5. Tests (offline).**
  - Fake broker and fake account reader.
  - A loopback TLS adapter, patched at module level only, N-2 style.
  - E7–E12 equivalents against the operational engine.
  - N-3 constructor cases (lock, retired root, mismatched root, mismatched account → zero adapter calls and zero submits).
  - A process-wide socket guard that fails on any non-loopback connect.
  - CLI isolation: `--p21` still refused before policy load.

**Explicitly not authorized by A.**
- enabling or registering any CLI or entry route to the factory;
- loading real credentials;
- any non-loopback network I/O;
- D11R or any broker contact;
- D2R, D15R, Step F or D13;
- orders, recovery, deployment or release artifacts.

Authority B (one live read-only D11R) stays a separate later decision.

## 3. Preconditions before implementation starts

1. Founder adopts A, with exact text as in §5.
2. Non-author verification (GPT; Codex reserve if needed) of `4b40cb0`, because A builds on N-1, and a review of v2.1 / `92fabc1`.
3. GPT consolidated execution of `0d6923d` and `ed4cd3f` (runner manifest). Deferral of this is not waiver.

## 4. Acceptance criteria for the A candidate

These are evaluated by a non-author; Claude would implement.
- (a) Every existing suite passes, plus N-1/N-2/N-3, E1–E12 and G1–G6.
- (b) The socket guard records **zero** non-loopback connect attempts across the whole run.
- (c) A source check shows no read of `APCA_*`/`ALPACA_*` or of credential files anywhere in the harness. Credentials occur only in test fakes.
- (d) The `--p21` routes are refused before policy load, and no import path reaches the factory from `mode_a` or `preflight` `main`.
- (e) Constructor failure cases leave zero adapter calls, zero submits, and the registry byte-identical except for an allowed first-use registration.
- (f) G3-style search: no account id, commitment or key in any persisted byte. Private provenance appears only under the private root.
- (g) Negative controls: remove the verifier wiring, or let the test callback stand in, and N-3 tests fail; remove the socket guard's loopback allowance, and the loopback tests fail.

## 5. Founder decision (for when the preconditions are met; not requested now)

> **FD-A-1 — F-3 operational constructor, offline.**
> ADOPT: authorize offline implementation of items A1–A5 of OFC-121 §2, with entry routes disabled, no credential loading, no non-loopback I/O, and acceptance under §4 by a non-author. Authority B, D2R, D15R, Step F and D13 remain separate.
> DECLINE: F-3 remains reference plus fixture only. The first real D11R cannot be prepared.
> DEFER: no change.

**Recommendation: ADOPT once the §3 items 2–3 are complete.** It is the smallest step that converts the verified pieces (sealed adapter, N-1 store, binding contract) into the one code path that Authority B would exercise, while still being unable to reach the broker.

## 6. Blockers and the next founder action

**Blockers.**
- GPT M-2.
- Founder M-1 (digest list only, when GPT releases it).

**Founder action now: none.** No PowerShell and no decision. Next: GPT releases M-1 and completes M-2. Then FD-A-1 is presented for adoption.
