# OFC-126 — Founder-executed route for the outstanding checks, and acceptance-rule options

Activation **NONE**. Track A **HOLD**. Offline only. This is a proposal, not adoption and not a waiver. Codex is offline; OFC-125 produced no return and none is credited.

## 1. What is actually outstanding (no redundant runs)

| Pin | Author | Non-author **execution** | Non-author **code review** | Outstanding |
| --- | --- | --- | --- | --- |
| `0d6923d` P2.1 baseline | Codex | Claude (Linux ×3 Python versions); founder Windows OFC-116 9/9 stages | Claude (OFC-105S/108) | GPT-specific execution (infrastructure-blocked) → rule option R-1 |
| `ed4cd3f` F-3 port | Codex | Claude (×3); founder Windows OFC-116 11/11 stages | Claude (OFC-113) | same |
| `92fabc1` reference v2.1 + self-test | **Claude** | **founder Windows**: OFC-118 diagnostic (same file at `d293de6`), OFC-120 self-test 5/5 and matrix 39/39 | **none** | **GPT code review only**; no execution needed |
| `4b40cb0` N-1 + N-1/N-2/N-3 tests | **Claude** | **none** | **none** | **founder execution (§2) + GPT code review (§3)** |

## 2. Minimum founder route: N-1 candidate `4b40cb0` only (released only after GPT review)

**Scope.**
- Six stages, the same set as OFC-124 stage B.
- Credential-free, loopback only, about 2 minutes.
- No broker commands.
- The private FD-2 domain is unreachable: `LOCALAPPDATA` and `APPDATA` are removed, and `HOME`/`USERPROFILE` point to a scratch folder. This is the same environment Codex's runner used successfully on this machine.
- Previous evidence directories are not touched.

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
$runRoot = Join-Path $env:TEMP ('ofc126-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $runRoot | Out-Null
Write-Host "Evidence: $runRoot"
$repo = Join-Path $runRoot 'repo'; $n1 = Join-Path $runRoot 'n1'; $tools = Join-Path $runRoot 'tools'
$env:GIT_TERMINAL_PROMPT = '0'
Invoke-GitChecked -c credential.helper= clone --no-checkout https://github.com/skyhacker156/Sentinel_EAR.git $repo
Invoke-GitChecked -C $repo config core.autocrlf false
Invoke-GitChecked -C $repo worktree add --detach $n1 4b40cb028743a782c8f4fd31397b7e9a2d5fbfcb
Invoke-GitChecked -C $repo worktree add --detach $tools 03ef8328480668771580ff89d897c8b487e50091
if ((& git -C $n1 rev-parse 'HEAD^{tree}') -ne 'b9cfa0e5354f6fc954a6525ceca5c45a0da33378') { throw 'STOP: N-1 tree mismatch' }
if ((& git -C $tools rev-parse 'HEAD^{tree}') -ne 'a461128d06cdcf2b76b528e24fa6b4bd95a83d2b') { throw 'STOP: tools tree mismatch' }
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
$h = Join-Path $n1 'harness'; $ti = Join-Path $h 'tests_i'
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
$n2 = Join-Path $n1 "$area\ofc115\test_n2_adapter_conformance.py"
$par = Join-Path $n1 "$area\ofc115\ofc115_parity.py"
Invoke-Stage 'n1-intraday' "$h;$ti" @('-m','unittest','discover','-s','tests_i') @('Ran 415 tests','(?m)^OK\s*$')
Invoke-Stage 'n1-legacy'   "$h;$ti" @('-m','unittest','discover','-s','tests')   @('Ran 214 tests','(?m)^OK\s*$')
Invoke-Stage 'n1-n1n3'     "$h;$ti" @('-m','unittest','test_ofc115_n1_n3')      @('Ran 7 tests','(?m)^OK\s*$')
Invoke-Stage 'n1-n2'       "$h;$ref" @($n2)                                     @('Ran 3 tests','(?m)^OK\s*$')
Invoke-Stage 'n1-parity'   "$h;$ti;$oracle;$ref" @($par)                        @('Ran 16 tests','Ran 12 tests')
Invoke-Stage 'n1-G'        "$h;$ti;$oracle;$art" @('-m','unittest','-k','test_G','ofc113_claude_f3_port_probe_test') @('Ran 6 tests','(?m)^OK\s*$')
Get-ChildItem -LiteralPath $runRoot -Filter *.log | Get-FileHash -Algorithm SHA256 | ForEach-Object { "$($_.Hash.ToLower())  $($_.Path.Replace($env:TEMP,'%TEMP%'))" }
Write-Host "OFC-126 N-1 FOUNDER RUN COMPLETE evidence: $runRoot"
}
```

**Expected output.** Six `PASS n1-…` lines in order: intraday 415, legacy 214, N-1/N-3 7, N-2 3, parity 16+12, G 6. Then 12 log digests, then `OFC-126 N-1 FOUNDER RUN COMPLETE`.

**Stop conditions.** Any tree or digest mismatch, any non-zero exit, a missing count, or skipped tests.

**Disclosure.** This is the **first Windows execution of the N-1/N-3/N-2 tests**. A Windows-specific failure is evidence: keep it unchanged and report it. Do not rerun to obtain a pass.

**Return.** The transcript, including the digest list. The logs stay private.

## 3. Independent versus author-supplied evidence, and the review GPT must do

| Evidence for N-1 (`4b40cb0`) | Specified by | Independence |
| --- | --- | --- |
| `tests_i` suite, including **Codex's E1–E12** (`test_ofc112_f3`), which exercises the changed reader and writer paths | Codex / baseline | **Independent of the N-1 change.** The tests predate it, and all pass with the new code |
| `tests` legacy suite | baseline | independent (unaffected surface) |
| N-1/N-3 tests, the N-2 conformance test, G probes | Claude | **author-supplied** |
| `ofc115_parity.py` | Codex's script, plus a 3-line Claude change | mixed; the diff is in OFC-115 §5 |

**Gaps that need non-author code review, not execution.** For GPT, from the GitHub connector:
1. **N-1 diff** `ed4cd3f..4b40cb0`, four harness files, about 40 lines:
   - `load_provenance`: requires an exact file set equal to the journaled digests, canonical bytes (`data == jcs_bytes(record)`) and `sha256 == digest`;
   - `verify_observation`: refuses any `f3_fixture` keys other than `{kind, public}`;
   - the F-3 `audit` requires the store;
   - Stage D and the closure writer receive the store from the engine, not from the journal.

   Check that nothing private is still read from, or written to, the journal or Tier 2.
2. **Test adequacy** of the author-supplied N-1 tests. Do the sentinels cover every private field (peer IP, port, kept headers)? Is there an extra-file case (a private file present with no journal digest)? It is covered by the set-equality `require`, but **no author test exercises it.** That is a candidate for an independently specified probe.
3. **`92fabc1`.**
   - Production bytes are unchanged: compare the `SHA256SUMS` hash lists for `deadline_get.py`, `fixtures.py` and `provenance.py`.
   - F05c accepts exactly two outcomes.
   - The self-test's bind-probe is a **fixture heuristic** for "nothing bound here", not universal listener detection (as GPT noted). It is used only inside the emulation.

**Optional, independently specified probe (preferred over more author tests).** GPT writes a small probe file from §3.2 above, for example:
- an extra private file is refused;
- each private field's sentinel is absent from the journal and Tier 2;
- a v1-shaped journal (`record` inside `f3_fixture`) is refused by the full bundle reader.

The founder runs it as a seventh stage, with the same block plus one `Invoke-Stage` line. Claude does not write it.

## 4. Acceptance-rule amendment options (founder decision; proposal only)

| Option | Rule | Effect |
| --- | --- | --- |
| **R-1** | For **Codex-authored** pins (`0d6923d`, `ed4cd3f`): accept the existing independent evidence (Claude non-author execution and review, plus founder Windows execution) in place of GPT-specific execution, which is infrastructure-blocked | Closes M-2 for those pins on evidence that already exists |
| **R-2** | For **Claude-authored** pins (`4b40cb0`, `92fabc1`): accept **founder execution** (§2; already done for `92fabc1`) **plus GPT non-author code review** (§3), and an independently specified GPT probe where §3.2 applies, in place of GPT execution. This is conditional on GPT recording that the evidence is adequate | Keeps every Claude-authored change under a non-Claude reviewer and a non-Claude executor |
| **R-3** | Defer acceptance until an independent executor is available (Codex usage restored, or GPT infrastructure) | No progress toward Authority A until then |

**Claude recommendation: R-1 + R-2.** Neither waives a check. Each replaces an unavailable executor with a named, attributable one and keeps author independence. R-3 is the conservative alternative.

## 5. Exact next founder action

1. **Now: none.**
2. GPT reviews §3 (and optionally specifies the probe), then releases §2 in the SITREP.
3. You run §2 and return the transcript.
4. GPT presents R-1/R-2/R-3 for your decision.
5. If the evidence is adequate, FD-A-1 follows.
