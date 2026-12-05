& {
$ErrorActionPreference = 'Stop'
$old = Join-Path $env:TEMP 'ofc126-8cc380be1a0643159434732d81ab2fb2'
$repo = Join-Path $old 'repo'
$n1 = Join-Path $old 'n1'
if (!(Test-Path -LiteralPath $repo -PathType Container) -or !(Test-Path -LiteralPath $n1 -PathType Container)) { throw 'STOP: original checkout missing' }
if ((& git -C $n1 rev-parse HEAD) -ne '4b40cb028743a782c8f4fd31397b7e9a2d5fbfcb') { throw 'STOP: N-1 pin mismatch' }
if ((& git -C $n1 rev-parse 'HEAD^{tree}') -ne 'b9cfa0e5354f6fc954a6525ceca5c45a0da33378') { throw 'STOP: N-1 tree mismatch' }
$dirty = & git -C $n1 status --porcelain --untracked-files=no
if ($LASTEXITCODE -ne 0 -or $dirty) { throw 'STOP: N-1 tracked files changed' }
$runRoot = Join-Path $env:TEMP ('ofc128-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $runRoot | Out-Null
Write-Host "Evidence: $runRoot"
$probeRoot = Join-Path $runRoot 'gpt-probe'
& git -C $repo -c credential.helper= fetch origin 3434702771a7e49acb156bb1aead9248949a7a7d
if ($LASTEXITCODE -ne 0) { throw 'STOP: fetch failed' }
& git -C $repo worktree add --detach $probeRoot 3434702771a7e49acb156bb1aead9248949a7a7d
if ($LASTEXITCODE -ne 0) { throw 'STOP: worktree failed' }
if ((& git -C $probeRoot rev-parse HEAD) -ne '3434702771a7e49acb156bb1aead9248949a7a7d') { throw 'STOP: GPT probe pin mismatch' }
$probe = Join-Path $probeRoot 'OFC128_GPT_N1_PROBE.py'
$blob = & git -C $probeRoot rev-parse 'HEAD:OFC128_GPT_N1_PROBE.py'
if ($LASTEXITCODE -ne 0 -or (& git hash-object $probe) -ne $blob) { throw 'STOP: GPT probe blob mismatch' }
$home2 = Join-Path $runRoot 'home'
New-Item -ItemType Directory -Path $home2 | Out-Null
Get-ChildItem Env: | Where-Object { $_.Name -match '^(APCA_|ALPACA_)' } | ForEach-Object { Remove-Item -LiteralPath ("Env:" + $_.Name) }
foreach ($v in 'LOCALAPPDATA','APPDATA','OPENSSL_CONF') { Remove-Item -LiteralPath ("Env:" + $v) -ErrorAction SilentlyContinue }
$env:HOME = $home2
$env:USERPROFILE = $home2
$env:PYTHONDONTWRITEBYTECODE = '1'
$h = Join-Path $n1 'harness'
$ti = Join-Path $h 'tests_i'
$env:PYTHONPATH = "$h;$ti"
$out = Join-Path $runRoot 'gpt-n1-probe.out.log'
$err = Join-Path $runRoot 'gpt-n1-probe.err.log'
$p = Start-Process -FilePath 'py' -ArgumentList @('-3.12','-B',$probe) -WorkingDirectory $h -NoNewWindow -PassThru -RedirectStandardOutput $out -RedirectStandardError $err
$null = $p.Handle
$p.WaitForExit()
Get-Content -LiteralPath $out | Out-Host
Get-Content -LiteralPath $err | Out-Host
$all = (Get-Content -LiteralPath $out -Raw) + (Get-Content -LiteralPath $err -Raw)
Get-ChildItem -LiteralPath $old,$runRoot -File -Filter '*.log' | Sort-Object FullName | Get-FileHash -Algorithm SHA256 | ForEach-Object { "$($_.Hash.ToLower())  $($_.Path.Replace($env:TEMP,'%TEMP%'))" }
if ($p.ExitCode -ne 0 -or $all -notmatch 'Ran 3 tests' -or $all -notmatch '(?m)^OK\s*$') { throw 'STOP: GPT probe failed or count differs; retain logs' }
Write-Host "OFC-128 FOCUSED COMPLETE evidence: $runRoot"
}
