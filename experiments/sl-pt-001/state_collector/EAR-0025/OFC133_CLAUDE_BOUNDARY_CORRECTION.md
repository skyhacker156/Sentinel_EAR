# OFC-133 — Authority A offline-boundary correction (A-G1) and acceptance-test repairs

Activation **NONE**. Track A **HOLD**. FD-A-1 offline scope only. Claude-authored, with **author results only**. No B implementation and no real network calls.

## Candidate

- **`13912ac24d9767ead93a0b3399afd0ee746c6efe`**, tree **`55f25d79095b175435168556f6ae8aa26d1fbc8c`**
- Branch `claude/ofc-132-a`; parent `5400cce` (superseded).
- Diff versus `5400cce`: `harness/sl_pt_001i/f3_operational.py` (+23/−5, effective) and `…/ofc132/test_a_integration.py`.
- `f3_transport.py` is unchanged: SHA-256 `f8d09c44…b693`, byte-identical to reference v2.

## A-G1: GPT finding confirmed, and corrected

**Confirmed.** In `5400cce`, `SealedAssetAdapter.get` called the real sealed GET with the system resolver. Only the tests redirected it. A direct, unpatched `f3_invocation(..., d11r=True)` could have attempted external DNS and connect. **Mutation M3** restores that behaviour exactly, and the new A13 fails against it. The module network guard blocked the lookup, so nothing left the machine.

**Correction: the smallest one, inside the adapter only.**
- `SealedAssetAdapter(…, local_endpoint=None)`. The endpoint must be a loopback literal (`127.0.0.1` or `::1`) with an integer port from 1 to 65535. It is validated **in `f3_invocation` before any account read, lock or registry access**.
- `get()` **refuses before any DNS or connect** when no endpoint is bound, with the message "FD-A-1 offline boundary …".
- When an endpoint is bound, `f3_transport`'s own module resolver points at it **for the call only**, and is restored in `finally`. The sealed entry point is unchanged, so the fixed origin, path and port, strict TLS and deadline all still apply.
- Lifting the boundary is an Authority B decision.

**Test-side change.** The suite no longer patches the resolver: loopback routing is done by the product boundary. The only remaining test patch is the default TLS context, pointed at the test CA.

## Acceptance repairs requested by OFC-133

| Test | Change |
| --- | --- |
| **A06** | Split into two cases. (a) **First use:** `bind_execution` registers the root **before** the state lock, the mode_a order; the registry diff is exactly `paper.root`. (b) **Already registered:** refusal leaves the registry byte-identical. In both cases the other holder's `state.lock` **remains** and our authority lock is **released**. |
| **A09** | Existing `d11_receipts` values are asserted unchanged, not only the added key |
| **A13 (new negative control)** | A default, **completely unpatched** invocation (no endpoint, no resolver or TLS patch) with `d11r=True`: the D11R read is refused at the offline boundary, `adapter.calls == 0`, and a spy on `socket.connect`/`getaddrinfo` records **zero attempts, not even loopback** |
| **A14 (new)** | The endpoints `203.0.113.9`, `paper-api.alpaca.markets`, a string port and port 0 are all refused before any lock; the registry is unchanged |

## Executed once on `13912ac` (Claude, Linux, CPython 3.12.3, `env -i`, no network)

| Stage | Result | Log SHA-256 |
| --- | --- | --- |
| A integration (A01–A14, Z1–Z2) | **16 OK**, 157 s | `e61e2de4…2671b` |
| intraday | 415 OK | `60146d2d…be27ae` |
| legacy | 214 OK | `c8fb8e03…f31cd` |
| N-1/N-3 | 7 OK | `5776d80f…dc641` |
| N-2 | 3 OK | `98609d3e…05dda` |
| parity | 16 + 12 OK | `03ece9cc…29b75` |
| G | 6 OK | `ac638406…187f3` |
| GPT OFC-128 probe (GPT-authored) | 3 OK | `f4175614…f29b75` |

**Mutation checks.**

| Mutation | Effect |
| --- | --- |
| M1 (authority released early) | A02 fails (from `5400cce`; the logic is unchanged) |
| M2 (verifier bypass) | A07 fails |
| **M3 (boundary removed)** | **A13 fails** |

Each file was restored byte-identical before the runs above.

**Deferred, as OFC-133 directs** (they do not invalidate this experiment): crash-time lock persistence (a stale `authority.lock` after a hard kill is the existing P2 behaviour, with manual deletion documented), and closure export from the operational subclass (S-11/B).

## Founder runbook proposal (for GPT to specify and release; do not run before release)

This is the OFC-127 corrected block with three changes:
1. the pin becomes `13912ac`/`55f25d79`, and the worktree is named `a`;
2. two stages are added: the A suite, and GPT's OFC-128 probe, which is blob-verified;
3. the stage set is otherwise unchanged.

It runs in about 4 minutes; the A suite includes one real-time Mode A hold.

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
$runRoot = Join-Path $env:TEMP ('ofc133-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $runRoot | Out-Null
Write-Host "Evidence: $runRoot"
$repo = Join-Path $runRoot 'repo'; $a = Join-Path $runRoot 'a'; $tools = Join-Path $runRoot 'tools'; $gp = Join-Path $runRoot 'gpt'
$env:GIT_TERMINAL_PROMPT = '0'
Invoke-GitChecked -c credential.helper= clone --no-checkout https://github.com/skyhacker156/Sentinel_EAR.git $repo
Invoke-GitChecked -C $repo config core.autocrlf false
Invoke-GitChecked -C $repo worktree add --detach $a 13912ac24d9767ead93a0b3399afd0ee746c6efe
Invoke-GitChecked -C $repo worktree add --detach $tools 03ef8328480668771580ff89d897c8b487e50091
Invoke-GitChecked -C $repo worktree add --detach $gp 3434702771a7e49acb156bb1aead9248949a7a7d
if ((& git -C $a rev-parse 'HEAD^{tree}') -ne '55f25d79095b175435168556f6ae8aa26d1fbc8c') { throw 'STOP: candidate tree mismatch' }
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
Invoke-Stage 'a-integration' "$h;$ti;$ref" @($at)                                 @('Ran 16 tests','(?m)^OK\s*$')
Get-ChildItem -LiteralPath $runRoot -File -Filter '*.log' | Sort-Object Name | Get-FileHash -Algorithm SHA256 | ForEach-Object { "$($_.Hash.ToLower())  $($_.Path.Replace($env:TEMP,'%TEMP%'))" }
Write-Host "OFC-133 AUTHORITY A FOUNDER RUN COMPLETE evidence: $runRoot"
}
```

**Expected output.** Eight `PASS a-…` lines, then 16 log digests, then `OFC-133 AUTHORITY A FOUNDER RUN COMPLETE`.

**Stop conditions.** Any tree, blob or digest mismatch, any non-zero exit, a missing count, or skipped tests. This is the first Windows run of the A suite: a failure is evidence and is not to be rerun to obtain a pass.

## Next

1. GPT reviews the `13912ac` delta and specifies the A acceptance procedure.
2. GPT releases the block, possibly amended.
3. The founder runs it.

**Founder action now: none.** Authority B remains separate and has not been implemented.
