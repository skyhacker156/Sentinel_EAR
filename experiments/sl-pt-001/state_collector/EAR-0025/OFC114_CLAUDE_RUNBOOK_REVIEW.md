# OFC-114 — Claude review of the Codex offline runbook and authority boundaries

Activation **NONE**. Track A **HOLD**. FD-F3-2 offline only. Scope per OFC-114: review the runbook delta and its authority boundaries; the accepted candidate review is **not** repeated.

**Pins reviewed.**
- Codex branch `8ef63ed`: the runbook.
- Runner `reproduce.py` at `b2bcd18`; it is unchanged at `8ef63ed`.

## Verification of the manifest (Claude-checked against Git objects)

| Item | Value | Result |
| --- | --- | --- |
| Runner SHA-256 (as pinned in the runbook) | `83623403…a424de` | matches `b2bcd18` |
| Tools commit tree | `03ef832` → `a461128d…` | matches |
| `ofc107_claude_tools.zip` | `8a905194…b200` | matches |
| `ofc105s_claude_f4_probes.zip` | `07de796c…e353` | matches |
| `ofc108_claude_f5_probes.zip` | `69423101…525c` | matches |
| `ofc110_f3_package.zip` | `e505563f…b6d` | matches |
| G probe | `15737608…abfb` | matches |

## Execution of the runner as written (Claude, Linux)

Setup:
- CPython 3.12.3;
- `env -i`;
- three fresh detached worktrees: `0d6923d`, `ed4cd3f`, `03ef832`;
- the runner digest verified first.

Result: all **23 stages PASS** and the output ends `OFC-114 OFFLINE REPRODUCTION COMPLETE`. The 23 logs contain no credential or account strings.

This is the same manifest that GPT owns. A Claude run on Linux does **not** discharge GPT's independent execution.

**Negative controls.**

| Change | Runner output |
| --- | --- |
| baseline and candidate swapped | `STOP: pin/tree mismatch` |
| untracked file in the candidate | `STOP: unclean worktree` |
| Python 3.13 | `STOP: … Python 3.12` |

Because a modified tree is refused before any test runs, a test regression cannot reach the suites without also failing the pin check. Every suite also requires return code 0, the exact `Ran N` count and a bare `OK` line, and refuses skips.

## Authority boundaries: confirmed

- **No broker contact is possible from the runbook.**
  - There are no broker commands.
  - The only network step is a public GitHub clone, with `credential.helper=` emptied and `GIT_TERMINAL_PROMPT=0`.
  - All tests use stubs, fake sockets and loopback TLS.
- **The real FD-2 private domain is unreachable.**
  - The runner passes the test processes only an allowlisted environment, so `APCA_*`, `LOCALAPPDATA` and `APPDATA` are dropped.
  - On Windows, `binding.default_home()` resolves only from `LOCALAPPDATA`, so any access fails closed (`BindingRefused`).
  - `HOME` and `USERPROFILE` point to a temporary directory.
  - The single test that asserts `default_home()` is skipped on Windows (`os.name != "nt"`), so the allowlist cannot cause a false stop there.
- **Gates.** The runbook correctly separates this offline evidence run from any operational D11R, D2R, D15R, Step F and D13. A Windows pass is offline evidence on one platform; it is not operational readiness.

## Advisory items (none blocking)

| ID | Item | Recommendation |
| --- | --- | --- |
| RB-1 | The runner is digest-pinned, but the PowerShell block itself is read from a branch head | GPT names `8ef63ed` as the exact runbook commit in the SITREP, and the founder runs it from that commit |
| RB-2 | The environment allowlist also drops `OPENSSL_CONF`. Some `openssl.exe` builds cannot run `req -x509` without a config, which the reference stage needs for its test PKI | This fails closed (stop, no false pass). Add one prerequisite line: run `openssl req -x509 -newkey rsa:2048 -nodes -subj /CN=t -keyout $runRoot\k.pem -out $runRoot\c.pem -days 1` with `$env:OPENSSL_CONF` removed, and stop if it fails |
| RB-3 | The reference matrix has timing assertions (0.12 s slack) that may behave differently under Windows scheduling | On a timing-only stop, keep the failing log as the record and report it. A rerun is a separate attributed run and never replaces the failure |
| RB-4 | N-2 plan: "drive the sealed adapter through fake DNS/socket/TLS dependencies" | Do this only by patching module-level dependencies (`socket`, `ssl.create_default_context`, `system_resolver`) inside the test. Adding injection parameters to `alpaca_asset_get` would reverse S-7, and F31 would catch it |

The N-1, N-3 and S-11 plans and their stated gates are correct and need no change.

## Disposition

**Runbook review: COMPLETE.** It is suitable for founder execution **as offline evidence collection only**, once RB-1 is pinned. RB-2 and RB-3 are recommended but optional, because both fail closed. The runbook grants no operational authority, and none is inferred.

**Next step.**
- GPT pins the runbook commit and runs its own exact-pin execution of this manifest.
- The founder then runs the Windows offline step when GPT releases the runbook in the SITREP.
- No founder decision is required.
