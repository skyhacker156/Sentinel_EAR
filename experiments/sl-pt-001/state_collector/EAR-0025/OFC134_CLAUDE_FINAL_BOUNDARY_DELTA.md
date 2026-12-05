# OFC-134 — Final offline-boundary delta (Claude; **author results only**)

Activation **NONE**. Track A **HOLD**. FD-A-1 offline scope only. No B implementation, credentials, broker contact or real network.

## Final candidate

- **`97cbb702fd445711de41e33596c77fc958b64723`**, tree **`74a8a6517780a0f46427f79779768d115e66ccd6`**
- Branch `claude/ofc-132-a`; parent `13912ac`.
- Diff versus `13912ac`:
  - `harness/sl_pt_001i/f3_operational.py`: +32/−12 (boundary only);
  - `…/ofc132/test_a_integration.py`: probes C1–C4.
- `f3_transport.py` is unchanged (SHA-256 `f8d09c44…`, reference v2). Engine, rules, schemas and CLI are unchanged.

## Correction (both mechanisms GPT identified)

1. **Shared-resolver interleaving.**
   - A process-wide `_BOUNDARY` lock covers the whole substitute → sealed call (where the resolver is captured) → restore sequence, across all adapter instances.
   - It is acquired with `timeout = stop − now`, the call's own absolute deadline.
   - If the deadline has already passed, or the lock can't be acquired within it, the call is refused with **no I/O**.
   - The lock is released, and the resolver restored, in `finally` on every path.
2. **Mutable endpoint.**
   - The endpoint is validated into an **immutable `(str, int)` snapshot** at construction.
   - `local_endpoint` is a read-only property.
   - The snapshot is **re-validated immediately before any I/O**.

## Focused author evidence

All of these use fakes and spies only, and make zero DNS or connect attempts by construction.

| Probe | Result |
| --- | --- |
| **C1** two overlapping adapters (A then B after 50 ms; the fake reads the resolver late) | serialized (concurrency 1); each sees its own endpoint; resolver restored |
| **C1 control**: the same run with the process lock replaced by a no-op | **reproduces the OFC-134 mechanism**: concurrency 2, A sees B's endpoint, **B would use the EXTERNAL resolver**, and the global is left corrupted |
| **C2** boundary held elsewhere | refused within the 0.3 s deadline (+ slack); an expired deadline is refused at once; zero transport calls |
| **C3** the transport raises inside the boundary | resolver restored; boundary released |
| **C4** the caller mutates the endpoint list after construction | snapshot used (still loopback). Attribute assignment → `AttributeError`. Direct tampering with the snapshot is refused before I/O. Bad types and hosts are refused (`bytes` host, `bool` port, `localhost`, wrong arity) |

The C probes were stable across 8 consecutive runs.

**Test-authoring note, kept visible.** My first C-probe draft compared the resolver against a class attribute, which bound it as a method. Its control therefore called the real resolver. The module network guard **blocked that lookup** (`paper-api.alpaca.markets`), so nothing left the machine. I fixed the draft to use a module-level identity constant, and the control now restores global state.

## Final exact-pin run (once, from a clean worktree of `97cbb70`; Linux, CPython 3.12.3; `env -i`; no network)

The worktree was clean before and after the run.

| Stage | Result | Log SHA-256 |
| --- | --- | --- |
| intraday | 415 OK | `0adbafdc…1f4943a` |
| legacy | 214 OK | `91d8f41a…5521d80a` |
| N-1/N-3 | 7 OK | `35f8f544…9ad51776` |
| N-2 | 3 OK | `24be9167…dd9eba9552f` |
| parity | 16 + 12 OK | `236a3420…58ddac0` |
| G | 6 OK | `7cbb7dfa…f439e866e5d` |
| GPT OFC-128 probe (GPT-authored) | 3 OK | `7534648d…eb97d218` |
| **A integration** (A01–A14, C1 and its control, C2–C4, Z1–Z2) | **21 OK**, 141 s | `69f89084…57390347` |

## Founder runbook (release-ready text, unchanged from OFC-133 except pin, tree, folder prefix, A count and end marker)

Eight stages, about 4 minutes. Expected output: eight `PASS a-…` lines, 16 log digests, then `OFC-134 AUTHORITY A FOUNDER RUN COMPLETE`. The stop conditions are as in OFC-133.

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
& py -3.12 -VV; if ($LASTEXITCODE -ne 0) { throw 'STOP: Python 3.12 unavailable' }
& openssl version; if ($LASTEXITCODE -ne 0) { throw 'STOP: OpenSSL unavailable' }
$runRoot = Join-Path $env:TEMP ('ofc134-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $runRoot | Out-Null
Write-Host "Evidence: $runRoot"
$repo = Join-Path $runRoot 'repo'; $a = Join-Path $runRoot 'a'; $tools = Join-Path $runRoot 'tools'; $gp = Join-Path $runRoot 'gpt'
$env:GIT_TERMINAL_PROMPT = '0'
Invoke-GitChecked -c credential.helper= clone --no-checkout https://github.com/skyhacker156/Sentinel_EAR.git $repo
Invoke-GitChecked -C $repo config core.autocrlf false
Invoke-GitChecked -C $repo worktree add --detach $a 97cbb702fd445711de41e33596c77fc958b64723
Invoke-GitChecked -C $repo worktree add --detach $tools 03ef8328480668771580ff89d897c8b487e50091
Invoke-GitChecked -C $repo worktree add --detach $gp 3434702771a7e49acb156bb1aead9248949a7a7d
if ((& git -C $a rev-parse 'HEAD^{tree}') -ne '74a8a6517780a0f46427f79779768d115e66ccd6') { throw 'STOP: candidate tree mismatch' }
if ((& git -C $tools rev-parse 'HEAD^{tree}') -ne 'a461128d06cdcf2b76b528e24fa6b4bd95a83d2b') { throw 'STOP: tools tree mismatch' }
$probe = Join-Path $gp 'OFC128_GPT_N1_PROBE.py'
if ((& git hash-object $probe) -ne '5ee4e8b3642ae2eef2c8463698d939187d0f7bfc') { throw 'STOP: GPT probe blob mismatch' }
$area = 'experiments\sl-pt-001\state_collector\EAR-0025'
$art = Join-Path $tools $area
$zips = @{ 'ofc107_claude_tools.zip' = '8a90519472b940e06e3744bbcf32c31f423a06baf81ec68eb489232ba786b200'
           'ofc110_f3_package.zip'   = 'e505563f9dd4850aac95fc3c6f19bc41fa206108fe57a8aa2df2e8b88bb3ed6d' }
$ev = Join-Path $runRoot 'ev'; New-Item -ItemType Directory -Path $ev | Out-Null
foreach ($z in $zips.Keys) {
  $p = Join-Path $art $z
  if ((Get-FileHash -Algorithm SHA256 $p).Hash -ne $zips[$z]) { throw "STOP: digest mismatch $z" }
  Expand-Archive -LiteralPath $p -DestinationPath $ev
}
$oracle = Join-Path $ev 'ofc107_claude_tools'; $ref = Join-Path $ev 'ofc110_f3'
$h = Join-Path $a 'harness'; $ti = Join-Path $h 'tests_i'
$home2 = Join-Path $runRoot 'home'; New-Item -ItemType Directory -Path $home2 | Out-Null
Get-ChildItem Env: | Where-Object { $_.Name -match '^(APCA_|ALPACA_)' } | ForEach-Object { Remove-Item -LiteralPath ("Env:" + $_.Name) }
foreach ($v in 'LOCALAPPDATA','APPDATA','OPENSSL_CONF') { Remove-Item -LiteralPath ("Env:" + $v) -ErrorAction SilentlyContinue }
$env:HOME = $home2; $env:USERPROFILE = $home2; $env:ORACLE_DIR = $oracle; $env:PYTHONDONTWRITEBYTECODE = '1'
function Invoke-Stage([string]$name, [string]$pythonpath, [string[]]$pyargs, [string[]]$must) {
  $env:PYTHONPATH = $pythonpath
  $out = Join-Path $runRoot "$name.out.log"; $err = Join-Path $runRoot "$name.err.log"
  $p = Start-Process -FilePath 'py' -ArgumentList (@('-3.12','-B') + $pyargs) -WorkingDirectory $h -NoNewWindow -PassThru `
       -RedirectStandardOutput $out -RedirectStandardError $err
  $null = $p.Handle; $p.WaitForExit()
  Get-Content -LiteralPath $out | Out-Host; Get-Content -LiteralPath $err | Out-Host
  if ($p.ExitCode -ne 0) { throw "STOP: $name failed; retain logs" }
  $all = (Get-Content -LiteralPath $out -Raw) + (Get-Content -LiteralPath $err -Raw)
  foreach ($m in $must) { if ($all -notmatch $m) { throw "STOP: $name missing '$m'" } }
  if ($all -match '(?m)^OK \(skipped=') { throw "STOP: $name skipped tests" }
  Write-Host "PASS $name"
}
$n2 = Join-Path $a "$area\ofc115\test_n2_adapter_conformance.py"
$par = Join-Path $a "$area\ofc115\ofc115_parity.py"
$at = Join-Path $a "$area\ofc132\test_a_integration.py"
Invoke-Stage 'a-intraday'    "$h;$ti" @('-m','unittest','discover','-s','tests_i') @('Ran 415 tests','(?m)^OK\s*$')
Invoke-Stage 'a-legacy'      "$h;$ti" @('-m','unittest','discover','-s','tests')   @('Ran 214 tests','(?m)^OK\s*$')
Invoke-Stage 'a-n1n3'        "$h;$ti" @('-m','unittest','test_ofc115_n1_n3')      @('Ran 7 tests','(?m)^OK\s*$')
Invoke-Stage 'a-n2'          "$h;$ref" @($n2)                                     @('Ran 3 tests','(?m)^OK\s*$')
Invoke-Stage 'a-parity'      "$h;$ti;$oracle;$ref" @($par)                        @('Ran 16 tests','Ran 12 tests')
Invoke-Stage 'a-G'           "$h;$ti;$oracle;$art" @('-m','unittest','-k','test_G','ofc113_claude_f3_port_probe_test') @('Ran 6 tests','(?m)^OK\s*$')
Invoke-Stage 'a-gpt-probe'   "$h;$ti" @($probe)                                   @('Ran 3 tests','(?m)^OK\s*$')
Invoke-Stage 'a-integration' "$h;$ti;$ref" @($at)                                 @('Ran 21 tests','(?m)^OK\s*$')
Get-ChildItem -LiteralPath $runRoot -File -Filter '*.log' | Sort-Object Name | Get-FileHash -Algorithm SHA256 | ForEach-Object { "$($_.Hash.ToLower())  $($_.Path.Replace($env:TEMP,'%TEMP%'))" }
Write-Host "OFC-134 AUTHORITY A FOUNDER RUN COMPLETE evidence: $runRoot"
}
```

## Next

1. GPT reviews the `97cbb70` delta and states the explicit A acceptance procedure.
2. GPT releases the block above.
3. The founder runs it once.

Authority B remains separate; the OFC-132 outline is unchanged. **Founder action now: none.**
