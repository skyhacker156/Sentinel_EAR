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
$probeRoot = Join-Path $runRoot 'gpt-probe'
Invoke-GitChecked -C $repo worktree add --detach $probeRoot e233ef5c2ae02b794ba2f4ea06d24ca5028c7c76
if ((& git -C $probeRoot rev-parse HEAD) -ne 'e233ef5c2ae02b794ba2f4ea06d24ca5028c7c76') { throw 'STOP: GPT probe pin mismatch' }
$probe = Join-Path $probeRoot 'OFC127_GPT_N1_PROBE.py'
$blob = & git -C $probeRoot rev-parse 'HEAD:OFC127_GPT_N1_PROBE.py'
if ($LASTEXITCODE -ne 0 -or (& git hash-object $probe) -ne $blob) { throw 'STOP: GPT probe blob mismatch' }
Invoke-Stage 'gpt-n1-probe' "$h;$ti" @($probe) @('Ran 3 tests','(?m)^OK\s*$')
Get-ChildItem -LiteralPath $runRoot -File -Filter '*.log' | Sort-Object Name | Get-FileHash -Algorithm SHA256 | ForEach-Object { "$($_.Hash.ToLower())  $($_.Path.Replace($env:TEMP,'%TEMP%'))" }
Write-Host "OFC-127 N-1 FOUNDER RUN COMPLETE evidence: $runRoot"
}
