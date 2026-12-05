# OFC-117 — Windows F05: diagnosis, smallest correction, supplemental runbook

Activation **NONE**. Track A **HOLD**. FD-F3-2 offline only. No broker, credentials, operational wiring or new authority.

**Pins.**
- Reference v2: `c1cab91`, unchanged.
- **Reference v2.1: `d293de67d2d5cebd0e5c87f49d8de3ab42ccdcf9`, tree `0ca44dbd369b452e4c71d69a5348f6723abb7c7f`**, at `…/EAR-0025/ofc117_f3/`. It is Claude-authored, with author execution only.

## Diagnosis

The founder's result (OFC-117): F05 expected `TransportFailure(connect, ConnectionRefusedError)` and got `DeadlineExceeded('connect')`. That was raised at `deadline_get.py:180`, the `socket.timeout` branch of `create_connection(timeout=left)`.

**Mechanism (hypothesis, to be confirmed on the founder machine).**
- On Windows, a TCP connect to a port with no listener is not refused immediately: after the RST, the stack retransmits the SYN and reports `WSAECONNREFUSED` only after about 2 s, even on loopback. Python, OpenJDK and curl maintainers document this; see Sources.
- F05's budget is B = 0.6 s, so the total deadline correctly fires first.
- Linux and other platforms refuse immediately, which is what F05 assumed.

**What the failure does and does not show.**
- The **normative properties held**: the call ended within the budget, no connection was established, and no request bytes were sent.
- Only the *failure class* differed, and in the fail-closed direction.
- The test conflated two properties: the classification of an OS refusal, and platform-specific refusal latency.

**Claude reproduction (Linux, emulating Windows' delayed refusal).** The **original v2 F05 assertion** fails exactly as on the founder machine: `DeadlineExceeded:connect` at 0.601 s, within the 0.72 s ceiling (`f05_selftest.py`, check 1). This is consistent with the hypothesis. It is not proof for the founder machine, which is what the diagnostic below establishes.

## Smallest correction: tests only; production code and budgets unchanged

v2.1 differs from v2 **only in `test_f3.py`**. `deadline_get.py`, `provenance.py` and `fixtures.py` are byte-identical. F05 is replaced by three tests:

| Test | Property | Platform dependence |
| --- | --- | --- |
| **F05a** | An OS refusal (`ConnectionRefusedError` from `create_connection`) is classified `TransportFailure(connect, ConnectionRefusedError)`, promptly | none (injected) |
| **F05b** | A refusal that arrives later than the budget is cut off as `DeadlineExceeded(connect)` within B + slack, after the budget was actually available | none (emulated 2 s refusal) |
| **F05c** | A real closed loopback port: the outcome must be exactly `refused` **or** `deadline:connect`, within B + slack. Anything else fails. The observed outcome is printed for the record | observed, recorded |

Strictness is kept: the deadline bound, the TLS checks, every other failure class and every negative control are unchanged.

**Claude author results (Linux, py3.12.3).**

| Check | Result |
| --- | --- |
| v2.1 matrix | **39/39** twice (F05c `outcome=refused`, 0.000 s) |
| `f05_diagnostic.py` | `IMMEDIATE_REFUSAL`, as expected on Linux |
| `f05_selftest.py` | **PASS 4/4** |

The self-test's four checks are:
1. the original F05 reproduces the founder failure under emulation;
2. the diagnostic reports `DELAYED_REFUSAL` under emulation;
3. the diagnostic reports `UNEXPECTED` if a connect succeeds;
4. the full v2.1 matrix passes 39/39 under emulation, with F05c recording `outcome=deadline`.

**Production note (no change proposed).** On Windows, a refused connection to the venue will likewise surface as `DeadlineExceeded(connect)` at the full 4 s budget, rather than as `ConnectionRefusedError`. This is fail-closed with zero I/O; only the diagnostic label differs. Operational runbooks should read `deadline:connect` on Windows as "unreachable or refused". Shortening SYN retries (`TCP_INITIAL_RTO`) would be a transport behaviour change and is not needed for correctness.

## Supplemental Windows runbook (founder; only after GPT releases it)

What it runs: loopback only, no broker, no credentials, about 2 minutes.

Before starting:
- **Do not modify or delete the original evidence directory** `C:\Users\gosur\AppData\Local\Temp\ofc114-u_25gg_i`. It stays the OFC-116 record (22/23, F05 error). This run does not turn it into a pass.
- Use a **new** PowerShell 5.1 window.

```powershell
$ErrorActionPreference = 'Stop'
function Invoke-GitChecked { & git @args; if ($LASTEXITCODE -ne 0) { throw 'Git failed. Stop here.' } }
Get-Command git, py, openssl -CommandType Application -ErrorAction Stop | Out-Null
& py -3.12 -VV; if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 unavailable.' }
$runRoot = Join-Path $env:TEMP ('ofc117-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $runRoot | Out-Null
$repo = Join-Path $runRoot 'repo'
$env:GIT_TERMINAL_PROMPT = '0'
Invoke-GitChecked -c credential.helper= clone --no-checkout https://github.com/skyhacker156/Sentinel_EAR.git $repo
Invoke-GitChecked -C $repo config core.autocrlf false
Invoke-GitChecked -C $repo checkout --detach d293de67d2d5cebd0e5c87f49d8de3ab42ccdcf9
if ((& git -C $repo rev-parse 'HEAD^{tree}') -ne '0ca44dbd369b452e4c71d69a5348f6723abb7c7f') { throw 'Tree mismatch. Stop.' }
$dir = Join-Path $repo 'experiments\sl-pt-001\state_collector\EAR-0025\ofc117_f3'
$expected = @{
  'deadline_get.py'   = 'f8d09c4402edcb512bf44beab75903ba12705f8f3b5410b758b4ae91e9a4b693'
  'f05_diagnostic.py' = '5051dd8953c4f6824124d01402996d7bf03a50daadf96e0ac0d257d245f6d401'
  'f05_selftest.py'   = 'df85f238fc347492efb6d9e4cbe819c7fba3a3b64027fc47594b162a5e4305e3'
  'fixtures.py'       = 'f72cd037b6527198a67cd28cffa873b9f04b51ddbf1a6670e3c0ea6079ee66f7'
  'provenance.py'     = '0c9a8bccadf8b7b6ac0972f61946ed068bf27d3f002606e88b9ed623c6894400'
  'test_f3.py'        = '5a50b3f0cc76118fdd3ec8c9a795bcda178f00d2a4d064e18773bf63e501f304'
}
foreach ($k in $expected.Keys) {
  if ((Get-FileHash -Algorithm SHA256 (Join-Path $dir $k)).Hash.ToLower() -ne $expected[$k]) { throw "Digest mismatch: $k. Stop." }
}
function Invoke-Logged([string]$name, [string]$script) {
  $out = Join-Path $runRoot "$name.out.log"; $err = Join-Path $runRoot "$name.err.log"
  $p = Start-Process -FilePath 'py' -ArgumentList @('-3.12', '-I', '-B', $script) -WorkingDirectory $dir `
       -NoNewWindow -PassThru -RedirectStandardOutput $out -RedirectStandardError $err
  $null = $p.Handle; $p.WaitForExit()
  Get-Content $out; Get-Content $err
  return $p.ExitCode
}
"== 1 diagnostic";  $c1 = Invoke-Logged 'diagnostic' 'f05_diagnostic.py'
if ($c1 -ne 0) { throw 'Diagnostic UNEXPECTED. Stop; return logs.' }
if (-not (Select-String -Path (Join-Path $runRoot 'diagnostic.out.log') -Pattern 'F05 DIAGNOSIS: DELAYED_REFUSAL' -Quiet)) { throw 'Not DELAYED_REFUSAL. Stop; return logs.' }
"== 2 selftest";    $c2 = Invoke-Logged 'selftest' 'f05_selftest.py'
if ($c2 -ne 0) { throw 'Selftest failed. Stop; return logs.' }
"== 3 matrix v2.1"; $c3 = Invoke-Logged 'matrix' 'test_f3.py'
if ($c3 -ne 0) { throw 'Matrix failed. Stop; return logs.' }
if (-not (Select-String -Path (Join-Path $runRoot 'matrix.err.log') -Pattern 'Ran 39 tests' -Quiet)) { throw 'Matrix count mismatch. Stop.' }
"OFC-117 SUPPLEMENTAL COMPLETE  evidence: $runRoot"
```

**Expected output on Windows.**

| Step | Expected |
| --- | --- |
| 1. diagnostic | R1–R3 `REFUSED` at about 1–2.5 s each; `S … outcome=deadline:connect` at about 0.60 s; `L … outcome=refused:ConnectionRefusedError` at about 2 s; last line `F05 DIAGNOSIS: DELAYED_REFUSAL …` |
| 2. self-test | `F05 SELFTEST PASS 4/4` (about 30 s) |
| 3. matrix v2.1 | the error log shows `Ran 39 tests` and `OK`, plus a line `F05c platform outcome=deadline elapsed=0.6…s` |
| end | `OFC-117 SUPPLEMENTAL COMPLETE` |

**Stop conditions.** Any mismatch in tree or digest; any non-zero exit; any verdict other than `DELAYED_REFUSAL`. A Windows `IMMEDIATE_REFUSAL` would contradict the diagnosis and leave the original F05 unexplained.

**Return.**
- the console transcript;
- the `$runRoot` path;
- a zip of `$runRoot\*.log`.

Keep it alongside the untouched original `ofc114-u_25gg_i` evidence and return both.

## Acceptance framing and owners

- **Windows reference evidence** would be: the original v2 result (36/37, F05 error, retained), **plus** the v2.1 supplemental (39/39), **plus** the diagnostic establishing the cause. The original failure is never replaced.
- **The 23-stage runner `b2bcd18`** pins the v2 archive, so it will keep reporting F05 on Windows. Either GPT records the reference stage as satisfied by the v2.1 supplemental, or the runner is later re-pinned to v2.1. That needs a new runner digest and review; it is optional and not required now.
- **Non-author verification of v2.1** (the `test_f3.py` delta, the diagnostic and the self-test): GPT.
- **Outstanding:** GPT's execution of `0d6923d`, `ed4cd3f` and `4b40cb0`. Authority A and B remain separate and pending.
- **Founder action now: none.** Preserve the logs. Run the supplemental only after GPT releases it in the SITREP.

## Sources

- Python issue 41308: `socket.connect()` slow to report refusal on Windows (about 2 s on localhost, immediate on Linux).
- OpenJDK net-dev, July 2020: Windows typically takes about 2 s to discover no listener on loopback (JDK-8250521).
- curl-library, August 2026: the about 2 s Windows refused-connect delay is SYN-retransmission platform behaviour.
- D. Stenberg, "slow TCP connect on Windows", 2024.
