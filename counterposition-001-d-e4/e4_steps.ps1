# MARKET-COUNTERPOSITION-001-D-E4. Helper for the steps before and after the one evaluation. Windows PowerShell 5.1. ASCII only.
# It contacts no one, asks for no key and never starts the evaluation. The live step is the verified launcher itself.
param([Parameter(Mandatory = $true)][ValidateSet('Check', 'Authorize', 'Evidence')][string]$Step)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$sums    = 'a7b5779a121fdee16f66ad0629341402e42d1480557234c0aac72df18b39f294'
$frozen  = '93113197ba5ca40c61f914880e7ae03bcc7ea24075508e327b55de8d5566fb8b'
$launch  = '8dbf67e3bd32f6adff2391853a6954a8dedd88b1528f6408e8819591db80c871'
$e3auth  = '1a87a750ee24ee2511c22c50e5c1e827f818d4667aa64074319228add96593fc'
$summary = 'fd85164d3009c5e4fdb98d5b0f42aa866f7f3f0ee151ce4b61accbaccb7ac80c'
$reqlog  = '8358248458fd5adb2e2adf313cda54111fd735c7ae27dfa0aaf31606c3fd802e'
$pages   = '48ffaa680e4ba85c1fe3b483a7a8c44092abc379f531a7299b410d366648ab48'
$record  = 'a28bdaee42b871976422a855f19ed751456d866b89e982d5d0577237b8cbede3'
$runs = Join-Path $env:USERPROFILE 'SentinelRuns'
$base = Join-Path $runs 'MARKET_COUNTERPOSITION_001'
$code = Join-Path (Join-Path $runs 'cp001_d') 'counterposition-001-d-i1'
$auth = Join-Path $base 'E4_AUTHORIZATION.txt'
$out  = Join-Path $runs 'E4_EVIDENCE'
$raw  = Join-Path $base 'raw'
$py   = Join-Path (Join-Path (Join-Path $base 'venv') 'Scripts') 'python.exe'
$main = Join-Path (Join-Path $code 'src') 'cp_main.py'

function Sha([string]$p) { return (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLower() }
function Need([bool]$ok, [string]$what) {
    if ($ok) { Write-Host "ok    $what"; return }
    Write-Host "FAIL  $what"
    Write-Host 'STOP. Do not continue, retry, edit or delete anything. Send me this window text.'
    exit 10
}
function Preflight([string]$s) { $t = (& $py -I -B $main "preflight-$s" | Out-String).Trim(); return @{ rc = $LASTEXITCODE; text = $t } }

# The same list, built the same way, as the one recorded after E3. Reads file bytes only to hash them.
function Get-PageList {
    $files = @(Get-ChildItem -LiteralPath $raw -Recurse -File | ForEach-Object { $_.FullName.Substring($raw.Length + 1).Replace('\', '/') })
    [Array]::Sort($files, [StringComparer]::Ordinal)
    $text = ($files | ForEach-Object { (Sha (Join-Path $raw $_)) + '  ' + $_ + "`n" }) -join ''
    $h = [Security.Cryptography.SHA256]::Create().ComputeHash([Text.Encoding]::UTF8.GetBytes($text))
    return @{ n = $files.Count; sha = (($h | ForEach-Object { $_.ToString('x2') }) -join '') }
}
function Test-Inputs {
    Need ((Sha (Join-Path $base 'INTEGRITY_SUMMARY.json')) -eq $summary) 'integrity summary is the verified one'
    Need ((Sha (Join-Path $base 'REQUEST_LOG.jsonl')) -eq $reqlog) 'request log is the recorded one'
    $g = Get-PageList
    Need ($g.n -eq 217 -and $g.sha -eq $pages) '217 raw pages are the recorded ones'
    Need ((Sha (Join-Path $base 'E3_AUTHORIZATION.txt')) -eq $e3auth) 'E3 authorization is the recorded one'
    Need ([IO.File]::ReadAllText((Join-Path $base 'E3.lock')).StartsWith($frozen)) 'E3 was run by this code'
}
function Test-Ready {
    $allowed = 'venv', 'E3_AUTHORIZATION.txt', 'E3.lock', 'raw', 'REQUEST_LOG.jsonl', 'INTEGRITY_SUMMARY.json', 'INTEGRITY_SUMMARY.sha256'
    Need ($PSVersionTable.PSVersion.Major -eq 5 -and $PSVersionTable.PSVersion.Minor -eq 1) 'Windows PowerShell 5.1'
    Need ((Test-Path -LiteralPath (Join-Path $code 'SHA256SUMS')) -and (Sha (Join-Path $code 'SHA256SUMS')) -eq $sums) 'Version D manifest'
    Need ((Sha (Join-Path $code 'FROZEN_CODE.sha256')) -eq $frozen) 'code identity'
    Need ((Sha (Join-Path $code 'run_counterposition.ps1')) -eq $launch) 'launcher'
    $bad = 0; $n = 0
    foreach ($line in [IO.File]::ReadAllLines((Join-Path $code 'SHA256SUMS'))) {
        $n++; $p = Join-Path $code ($line.Substring(66).Replace('/', [string][IO.Path]::DirectorySeparatorChar))
        if (-not (Test-Path -LiteralPath $p) -or (Sha $p) -ne $line.Substring(0, 64)) { $bad++ }
    }
    Need ($n -eq 36 -and $bad -eq 0) '36 of 36 code files'
    Need (-not (Test-Path -LiteralPath (Join-Path $runs 'cp001_rehearsal'))) 'no Version C copy'
    $free = [math]::Round((New-Object System.IO.DriveInfo ([IO.Path]::GetPathRoot($env:USERPROFILE))).AvailableFreeSpace / 1e9, 1)
    Need ($free -ge 4) "free space $free GB"
    $extra = @(Get-ChildItem -LiteralPath $base -Force | Where-Object { $allowed -notcontains $_.Name } | ForEach-Object { $_.Name })
    Need ($extra.Count -eq 0) ('nothing unexpected in the run folder, no E4 lock or report' + $(if ($extra.Count) { ': ' + ($extra -join ', ') }))
    Need (-not (Test-Path -LiteralPath $out)) 'no earlier E4 evidence folder'
    Test-Inputs
    $r = Preflight 'E4'
    Need ($r.rc -eq 2 -and $r.text -match 'E4 authorization record is missing') 'E4 is still locked'
}

if ($Step -eq 'Check') {
    Test-Ready
    Write-Host 'CHECK OK. Go to block 2.'
} elseif ($Step -eq 'Authorize') {
    Test-Ready
    $src = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) 'E4_AUTHORIZATION.txt'
    Need ((Sha $src) -eq $record) 'authorization text is the published one'
    [IO.File]::Copy($src, $auth, $false)
    Need ((Sha $auth) -eq $record) 'E4 authorization record written'
    $r = Preflight 'E4'
    Need ($r.rc -eq 0 -and $r.text -eq 'PREFLIGHT OK') 'E4 preflight accepts it: code, summary, log and every page'
    Need (-not (Test-Path -LiteralPath (Join-Path $base 'E4.lock'))) 'the one evaluation is unspent'
    Write-Host 'AUTHORIZED. Go to block 3 when you are ready.'
} else {
    Need (Test-Path -LiteralPath (Join-Path $base 'E4.lock')) 'the evaluation was started'
    Need (-not (Test-Path -LiteralPath $out)) 'no earlier E4 evidence folder'
    New-Item -ItemType Directory -Path $out | Out-Null
    $L = New-Object System.Collections.Generic.List[string]
    $L.Add('MARKET-COUNTERPOSITION-001-D-E4 EVIDENCE')
    $L.Add('UTC ' + [DateTime]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ssZ'))
    $L.Add('E4.lock ' + ([IO.File]::ReadAllText((Join-Path $base 'E4.lock')).Trim() -replace "\s+", ' '))
    foreach ($f in @('E4_AUTHORIZATION.txt', 'REPORT.json', 'REPORT.sha256')) {
        $p = Join-Path $base $f
        if (Test-Path -LiteralPath $p) { [IO.File]::Copy($p, (Join-Path $out $f), $false); $L.Add("$f " + (Sha $p)) } else { $L.Add("$f MISSING") }
    }
    $rep = Join-Path $base 'REPORT.json'; $said = Join-Path $base 'REPORT.sha256'
    if ((Test-Path -LiteralPath $rep) -and (Test-Path -LiteralPath $said)) { $L.Add('report digest agrees: ' + ([IO.File]::ReadAllText($said).Substring(0, 64) -eq (Sha $rep))) }
    $g = Get-PageList
    $L.Add('inputs unchanged since E3: summary ' + ((Sha (Join-Path $base 'INTEGRITY_SUMMARY.json')) -eq $summary) + ', log ' + ((Sha (Join-Path $base 'REQUEST_LOG.jsonl')) -eq $reqlog) + ', pages ' + ($g.n -eq 217 -and $g.sha -eq $pages))
    $L.Add('code identity unchanged: ' + ((Sha (Join-Path $code 'FROZEN_CODE.sha256')) -eq $frozen))
    $file = Join-Path $out 'E4_EVIDENCE.txt'
    [IO.File]::WriteAllText($file, (($L -join "`n") + "`n"))
    $L | ForEach-Object { Write-Host $_ }
    Write-Host ('EVIDENCE_SHA256=' + (Sha $file))
    if (Test-Path -LiteralPath $rep) { Write-Host '--- REPORT.json. Aggregates only, no prices ---'; Write-Host ([IO.File]::ReadAllText($rep)) }
    Write-Host '--- END. Send me this window text. Leave every folder as it is. ---'
}
exit 0
