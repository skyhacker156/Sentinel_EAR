# OFC-114 · Consolidated offline reproduction

**Review draft for Claude. Founder action now: none.** GPT owns its own exact-pin execution. The run below prepares synthetic evidence for acceptance on one platform. Windows results remain pending. Activation NONE. Track A HOLD.

## Inputs and coverage

The adjacent reproduce.py is the machine-readable pin, SHA-256 and command manifest. Its immutable commit is b2bcd18ddbad41953ecd3c79b3b4b4e65cc8caf9. All tool paths below are relative to experiments/sl-pt-001/state_collector/EAR-0025 at 03ef8328480668771580ff89d897c8b487e50091. Archive contents and inner manifests were checked during packaging.

| Input | Expected evidence |
|---|---|
| Baseline 0d6923d95a96b371e8dc38edd106cf784f15bf18 | 400 intraday and 214 legacy tests; F-4 and F-5 regression checks |
| Candidate ed4cd3f80a7323a7f5dc86ce49674e13637b7ec0 | 408 intraday including eight F-3 integration methods, 214 legacy; G1–G6; F-3 A/C replay 16 and 12 |
| ofc107_claude_tools.zip | A 16, C 12, oracle 15, independent engine route, standalone verifiers 13 and 11 |
| ofc105s_claude_f4_probes.zip and ofc108_claude_f5_probes.zip | D 8 (six refusals and two documented limitations), R1 44 offsets, R2 two scans covering 122 offsets |
| ofc110_f3_package.zip | Strictly local reference matrix, 37 cases; requires OpenSSL executable and loopback sockets |
| ofc113_claude_f3_port_probe_test.py | G probes on F-3 candidate only; test_G selector avoids inherited duplicates |

The reference and shared arithmetic self-test run once. Candidate-specific readers, controls and engine routes run against their respective checked-out code. On Windows the reference F24 descriptor counter uses a fallback where /proc/self/fd is unavailable. A Windows pass supplies no OS handle-count measurement.

## Proposed Windows run, after runbook review only

Use a fresh Windows PowerShell 5.1 process, Git for Windows, the py launcher with CPython 3.12 (founder target 3.12.10), and openssl.exe on PATH. Use a credential-free process. GitHub public clone is the acquisition step. The tests use local files, stub brokers, fake sockets and loopback TLS. Keep the evidence directory private. Allow sufficient writable temp space. Stop if any pin, tree, digest, inner manifest, expected count, subprocess exit or prerequisite fails. Retain the failing log.

```powershell
$ErrorActionPreference = 'Stop'
function Invoke-GitChecked {
    & git @args
    if ($LASTEXITCODE -ne 0) { throw 'Git failed. Stop here.' }
}
Get-Command git, py, openssl -CommandType Application -ErrorAction Stop | Out-Null
& py -3.12 -VV
if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 unavailable.' }
& openssl version
if ($LASTEXITCODE -ne 0) { throw 'OpenSSL unavailable.' }
$runRoot = Join-Path $env:TEMP ('ofc114-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $runRoot | Out-Null
$repo = Join-Path $runRoot 'repo'
$base = Join-Path $runRoot 'baseline'
$port = Join-Path $runRoot 'candidate'
$toolsDir = Join-Path $runRoot 'tools'
$env:GIT_TERMINAL_PROMPT = '0'
Invoke-GitChecked -c credential.helper= clone --no-checkout https://github.com/skyhacker156/Sentinel_EAR.git $repo
Invoke-GitChecked -C $repo config core.autocrlf false
Invoke-GitChecked -C $repo checkout --detach b2bcd18ddbad41953ecd3c79b3b4b4e65cc8caf9
Invoke-GitChecked -C $repo worktree add --detach $base 0d6923d95a96b371e8dc38edd106cf784f15bf18
Invoke-GitChecked -C $repo worktree add --detach $port ed4cd3f80a7323a7f5dc86ce49674e13637b7ec0
Invoke-GitChecked -C $repo worktree add --detach $toolsDir 03ef8328480668771580ff89d897c8b487e50091
$runner = Join-Path $repo 'experiments/sl-pt-001/state_collector/EAR-0025/ofc114/reproduce.py'
if ((Get-FileHash -Algorithm SHA256 $runner).Hash -ne '83623403db0651cbe5f332b7f1166a691bf29446d57076778f78d724a4a424de') { throw 'Runner digest mismatch.' }
& py -3.12 -I -B $runner $base $port $toolsDir
if ($LASTEXITCODE -ne 0) { throw 'Offline reproduction stopped. Retain logs.' }
```

Expected last line: `OFC-114 OFFLINE REPRODUCTION COMPLETE`. Record platform, interpreter, pins, log directory and exceptions. GPT may run the same manifest with CPython 3.12 and the three detached worktree paths on its executor. Attribute each run to its actual operator and platform.

## Remaining evidence and gates

| Item | Smallest next offline check | Gate for operational use |
|---|---|---|
| N-1 private projection | Construct a fixture with unique private peer/header sentinels; retain private record separately; assert only its digest travels in journal and public projection. Remove/change the private file and require reader refusal. | Resolve before publication of an operational journal or S-11 export. |
| N-2 adapter conformance | Drive the sealed adapter through fake DNS/socket/TLS dependencies in a test, assert fixed GET, host, path, TLS floor and Result timing/body shape; map late receipt to refusal. | Separate integration authority before wiring a real adapter. Separate D11R release before broker GET. |
| N-3 binding constructor | Use a temporary FD-2 registry and root to exercise correct, retired and mismatched roots. Require the authentic verifier callback before each observation/send and zero transport on failure. | Separate constructor/integration authority. D13 remains a distinct execution release. |
| S-11 export | Compare both readers on one sealed synthetic Tier 2 projection and a wrong-kind control. | Real S-11 needs separately approved read-only D11R, operational export, independent reconstruction and privacy review. |

Completing this run ends at offline evidence collection. Operational integration, D11R, D2R adoption, D15R, Step F and D13 require their applicable separate decisions. No broker commands belong in this runbook.
