# OFC-119 — F05 self-test boundary: cause, correction, focused Windows instructions

Activation **NONE**. Track A **HOLD**. Offline only. No production transport change, no deadline relaxation, no waiver, no broker contact, no credentials. Claude-authored, with author execution only; non-author review is required.

**Pins.**
- New: **`92fabc1579357ebef5b833e9f7cd0d7acf1bb8e6`, tree `1486996e16f4b3947283b6ff9dc395529ef5b021`**, at `…/EAR-0025/ofc117_f3/`.
- Previous: `d293de6`.
- **Only `f05_selftest.py` changed.** `f05_diagnostic.py`, `test_f3.py`, `deadline_get.py`, `fixtures.py` and `provenance.py` are byte-identical to `d293de6`.

## Evidence retained (not rerun)

The founder's OFC-118 diagnostic at `d293de6` **confirmed the delayed-refusal diagnosis**:
- raw refusals took 2.031, 2.047 and 2.078 s;
- the 0.6 s budget produced `deadline:connect` at 0.609 s;
- the 5 s budget produced `refused:ConnectionRefusedError` at 2.032 s.

The diagnostic file is unchanged, so this result stands, and the diagnostic is **not** to be rerun. The original OFC-116 record (22/23 stages; reference 36/37) and the OFC-118 directory are both retained unchanged.

## Cause of the self-test STOP (3/4, check 2)

**Socket semantics in Claude's emulation**, not wall-clock scheduling and not a fake clock (all timing is real monotonic time).
- `windows_like` decided whether a port was closed by making a **real** host connect with a 50 ms timeout.
- That relied on the host refusing at once, which only Linux does.
- On the Windows host, the real refusal takes about 2 s, so the 50 ms connect raised `socket.timeout`. The emulation passed that through as a raw `TIMEOUT` (founder: 0.047–0.063 s), and the diagnostic correctly returned UNEXPECTED.
- Checks 1 and 4 passed only because they accept a deadline outcome.

**Reproduced by Claude on Linux.** Making the host stack Windows-like under the `d293de6` self-test gives exactly `UNEXPECTED (raw TIMEOUT ~0.050 s)`.

## Correction (test-only)

1. `windows_like` now decides "closed" with a **bind probe**: a port can be bound only if nothing is bound to it. It **never connects to a closed port**. Listening fixture ports still pass through to the real connect.
2. **New check 5.** Checks 1–2 are repeated with the underlying host stack itself made Windows-like (`windows_host`). The results must be identical, and the number of real connects to a closed port must be **0**.

**Negative control.** The old `d293de6` emulation, placed into check 5, **fails**: UNEXPECTED, raw TIMEOUT at about 0.050 s, with **6** real connects to a closed port recorded.

**Claude author result (Linux, py3.12.3).** `F05 SELFTEST PASS 5/5`. Check 4 (the v2.1 matrix under emulation) gives 39/39 with `F05c=deadline`. Check 5 gives `real-closed-connects=0`.

## Focused Windows instructions (founder; only after GPT releases them)

Run **only** the two stages that did not complete: the self-test and the standalone v2.1 matrix. Do not rerun the diagnostic. Leave both previous evidence directories untouched.

This block follows GPT's OFC-118 structure, including its corrected logging that keeps the exit code separate from the output. The changes are the pin, the digest for `f05_selftest.py`, the expected `5/5`, and the removed diagnostic stage.

```powershell
& {
$ErrorActionPreference = 'Stop'
function Invoke-GitChecked { & git @args; if ($LASTEXITCODE -ne 0) { throw 'STOP: Git failed' } }
if (-not (Get-Command openssl -CommandType Application -ErrorAction SilentlyContinue)) {
    $gitRoot = Split-Path (Split-Path (Get-Command git -ErrorAction Stop).Source -Parent) -Parent
    $ssl = Join-Path $gitRoot 'usr\bin\openssl.exe'
    if (!(Test-Path -LiteralPath $ssl)) { throw 'STOP: OpenSSL not on PATH' }
    $env:Path = "$(Split-Path $ssl -Parent);$env:Path"
}
Get-Command git, py, openssl -CommandType Application -ErrorAction Stop | Out-Null
& py -3.12 -VV
if ($LASTEXITCODE -ne 0) { throw 'STOP: Python unavailable' }
& openssl version
if ($LASTEXITCODE -ne 0) { throw 'STOP: OpenSSL unavailable' }
$runRoot = Join-Path $env:TEMP ('ofc119-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $runRoot | Out-Null
Write-Host "Evidence: $runRoot"
$repo = Join-Path $runRoot 'repo'
$env:GIT_TERMINAL_PROMPT = '0'
Invoke-GitChecked -c credential.helper= clone --no-checkout https://github.com/skyhacker156/Sentinel_EAR.git $repo
Invoke-GitChecked -C $repo config core.autocrlf false
Invoke-GitChecked -C $repo checkout --detach 92fabc1579357ebef5b833e9f7cd0d7acf1bb8e6
if ((& git -C $repo rev-parse HEAD) -ne '92fabc1579357ebef5b833e9f7cd0d7acf1bb8e6' -or (& git -C $repo rev-parse 'HEAD^{tree}') -ne '1486996e16f4b3947283b6ff9dc395529ef5b021') { throw 'STOP: pin mismatch' }
$dir = Join-Path $repo 'experiments/sl-pt-001/state_collector/EAR-0025/ofc117_f3'
$expected = @{
'deadline_get.py'='f8d09c4402edcb512bf44beab75903ba12705f8f3b5410b758b4ae91e9a4b693'
'f05_diagnostic.py'='5051dd8953c4f6824124d01402996d7bf03a50daadf96e0ac0d257d245f6d401'
'f05_selftest.py'='cd626fbd141947d84af91bb56cdffb53f240c8b8ba05dcbb692c50e0ecd664fc'
'fixtures.py'='f72cd037b6527198a67cd28cffa873b9f04b51ddbf1a6670e3c0ea6079ee66f7'
'provenance.py'='0c9a8bccadf8b7b6ac0972f61946ed068bf27d3f002606e88b9ed623c6894400'
'test_f3.py'='5a50b3f0cc76118fdd3ec8c9a795bcda178f00d2a4d064e18773bf63e501f304'
}
foreach ($k in $expected.Keys) {
 if ((Get-FileHash -Algorithm SHA256 (Join-Path $dir $k)).Hash -ne $expected[$k]) { throw "STOP: digest mismatch $k" }
}
Get-ChildItem Env: | Where-Object { $_.Name -match '^(APCA_|ALPACA_)' } | ForEach-Object { Remove-Item -LiteralPath ("Env:" + $_.Name) }
Remove-Item Env:OPENSSL_CONF -ErrorAction SilentlyContinue
function Invoke-Logged([string]$name,[string]$script) {
 $out = Join-Path $runRoot "$name.out.log"
 $err = Join-Path $runRoot "$name.err.log"
 $p = Start-Process -FilePath 'py' -ArgumentList @('-3.12','-I','-B',$script) -WorkingDirectory $dir -NoNewWindow -PassThru -RedirectStandardOutput $out -RedirectStandardError $err
 $null = $p.Handle
 $p.WaitForExit()
 Get-Content -LiteralPath $out | Out-Host
 Get-Content -LiteralPath $err | Out-Host
 if ($p.ExitCode -ne 0) { throw "STOP: $name failed; retain logs" }
}
Invoke-Logged 'selftest' 'f05_selftest.py'
if (-not (Select-String -LiteralPath (Join-Path $runRoot 'selftest.out.log') -Pattern 'F05 SELFTEST PASS 5/5' -Quiet)) { throw 'STOP: selftest marker absent' }
Invoke-Logged 'matrix' 'test_f3.py'
if (-not (Select-String -LiteralPath (Join-Path $runRoot 'matrix.err.log') -Pattern 'Ran 39 tests' -Quiet) -or -not (Select-String -LiteralPath (Join-Path $runRoot 'matrix.err.log') -Pattern '^OK$' -Quiet)) { throw 'STOP: matrix result mismatch' }
Write-Host "OFC-119 FOCUSED COMPLETE evidence: $runRoot"
}
```

**Expected output on Windows** (about 1.5 minutes).

| Step | Expected |
| --- | --- |
| self-test | checks 1–5 `ok`; check 5 shows `real-closed-connects=0`; last line `F05 SELFTEST PASS 5/5` |
| matrix | `matrix.err.log` contains `Ran 39 tests` and `OK`, plus `F05c platform outcome=deadline elapsed=0.6…s` (consistent with the confirmed diagnosis) |
| end | `OFC-119 FOCUSED COMPLETE` |

**Stop conditions.** Any pin or digest mismatch, any non-zero exit, a missing marker, or a matrix result other than 39 tests OK.

If F05c reports `outcome=refused` instead, the matrix still passes, because both outcomes are bounded. But that would be inconsistent with the confirmed diagnosis, so report it.

**Return.** The console transcript and a zip of `$runRoot\*.log`, kept alongside the OFC-116 and OFC-118 directories.

## Evidence assembly for GPT

The Windows reference record would be:
- **OFC-116:** 36/37, F05 error;
- **OFC-118:** confirmed diagnosis at `d293de6`;
- **OFC-119:** self-test 5/5 and v2.1 matrix 39/39.

No earlier record is replaced.

**Outstanding.**
- Non-author review of v2.1 and of this self-test fix.
- GPT execution of `0d6923d`, `ed4cd3f` and `4b40cb0`.
- Authority A/B (separate, pending).

**Founder action now: none** until GPT releases the block above.
