# MARKET-COUNTERPOSITION-001-D-E3. Helper for the steps before and after the one acquisition. Windows PowerShell 5.1. ASCII only.
# It never contacts Alpaca and never starts the acquisition. The live step is the verified launcher itself, run on its own.
param([Parameter(Mandatory = $true)][ValidateSet('Check', 'RehearseId', 'RehearseSecret', 'Authorize', 'Evidence')][string]$Step)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$sums    = 'a7b5779a121fdee16f66ad0629341402e42d1480557234c0aac72df18b39f294'
$frozen  = '93113197ba5ca40c61f914880e7ae03bcc7ea24075508e327b55de8d5566fb8b'
$launch  = '8dbf67e3bd32f6adff2391853a6954a8dedd88b1528f6408e8819591db80c871'
$ready   = '022a001650a006d19774f32d81236f22eb95eb3a9998444babb9307524d69f45'
$record  = '1a87a750ee24ee2511c22c50e5c1e827f818d4667aa64074319228add96593fc'
$runs = Join-Path $env:USERPROFILE 'SentinelRuns'
$base = Join-Path $runs 'MARKET_COUNTERPOSITION_001'
$code = Join-Path (Join-Path $runs 'cp001_d') 'counterposition-001-d-i1'
$auth = Join-Path $base 'E3_AUTHORIZATION.txt'
$out  = Join-Path $runs 'E3_EVIDENCE'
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

function Test-Ready([string[]]$allowed) {
    Need ($PSVersionTable.PSVersion.Major -eq 5 -and $PSVersionTable.PSVersion.Minor -eq 1) 'Windows PowerShell 5.1'
    $r = Join-Path (Join-Path $runs 'W1_C1_READINESS') 'W1_C1_READINESS_REPORT.txt'
    Need ((Test-Path -LiteralPath $r) -and (Sha $r) -eq $ready) 'Windows readiness PASS is on this machine'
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
    Need ($extra.Count -eq 0) ('no earlier lock, data, log or report' + $(if ($extra.Count) { ': ' + ($extra -join ', ') }))
    Need (-not (Test-Path -LiteralPath $out)) 'no earlier evidence folder'
    $r = Preflight 'E4'
    Need ($r.rc -eq 2 -and $r.text -match 'E4 authorization record is missing') 'E4 is locked'
}

# Reads one hidden value the way the launcher does. Shows its length and whether the study code would accept its form. Stores and sends nothing.
function Rehearse([string]$what) {
    $s = Read-Host "REHEARSAL ONLY. Paste the $what, press Enter once" -AsSecureString
    $b = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($s)
    try {
        $v = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b)
        $form = $v -cmatch '^[A-Za-z0-9/+=_-]{8,128}$'
        $isId = $v -cmatch '^(PK|AK|CK)[A-Z0-9]{10,30}$'
        Write-Host "$($v.Length) characters"
    } finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b); $v = $null; $s = $null }
    if (-not $form) { Write-Host 'NOT OK: empty, too long, or has a space or odd character. Nothing was sent. You may repeat this rehearsal.'; exit 3 }
    if ($what -eq 'secret' -and $isId) { Write-Host 'CHECK: this looks like a key ID, not a secret. You may repeat this rehearsal.'; exit 3 }
    if ($what -eq 'key ID' -and -not $isId) { Write-Host 'CHECK: this does not look like a usual Alpaca key ID. Compare it with your saved copy. You may repeat this rehearsal.'; exit 3 }
    Write-Host 'FORM OK. Compare the length with your saved copy. This cannot show whether Alpaca accepts it.'
}

if ($Step -eq 'Check') {
    Test-Ready @('venv')
    $r = Preflight 'E3'
    Need ($r.rc -eq 2 -and $r.text -match 'E3 authorization record is missing') 'E3 is still locked'
    Write-Host 'CHECK OK. Go to block 2.'
} elseif ($Step -eq 'RehearseId') { Rehearse 'key ID' } elseif ($Step -eq 'RehearseSecret') { Rehearse 'secret' }
elseif ($Step -eq 'Authorize') {
    Test-Ready @('venv')
    $src = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) 'E3_AUTHORIZATION.txt'
    Need ((Sha $src) -eq $record) 'authorization text is the published one'
    [IO.File]::Copy($src, $auth, $false)
    Need ((Sha $auth) -eq $record) 'E3 authorization record written'
    $r = Preflight 'E3'
    Need ($r.rc -eq 0 -and $r.text -eq 'PREFLIGHT OK') 'E3 preflight accepts it'
    $r = Preflight 'E4'
    Need ($r.rc -eq 2) 'E4 is still locked'
    Need (-not (Test-Path -LiteralPath (Join-Path $base 'E3.lock'))) 'the one attempt is unspent'
    Write-Host 'AUTHORIZED. Go to block 5 when you are ready.'
} else {
    Need (Test-Path -LiteralPath (Join-Path $base 'E3.lock')) 'the attempt was started'
    New-Item -ItemType Directory -Path $out | Out-Null
    $L = New-Object System.Collections.Generic.List[string]
    $L.Add('MARKET-COUNTERPOSITION-001-D-E3 EVIDENCE')
    $L.Add('UTC ' + [DateTime]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ssZ'))
    $L.Add('E3.lock ' + ([IO.File]::ReadAllText((Join-Path $base 'E3.lock')).Trim() -replace "\s+", ' '))
    $sum = Join-Path $base 'INTEGRITY_SUMMARY.json'; $log = Join-Path $base 'REQUEST_LOG.jsonl'; $raw = Join-Path $base 'raw'
    foreach ($f in @('E3_AUTHORIZATION.txt', 'INTEGRITY_SUMMARY.json', 'INTEGRITY_SUMMARY.sha256')) {
        $p = Join-Path $base $f
        if (Test-Path -LiteralPath $p) { [IO.File]::Copy($p, (Join-Path $out $f), $false); $L.Add("$f " + (Sha $p)) } else { $L.Add("$f MISSING") }
    }
    $lh = 'MISSING'; if (Test-Path -LiteralPath $log) { $lh = Sha $log }
    $L.Add("REQUEST_LOG.jsonl $lh")
    if (Test-Path -LiteralPath $raw) {
        $files = @(Get-ChildItem -LiteralPath $raw -Recurse -File | ForEach-Object { $_.FullName.Substring($raw.Length + 1).Replace('\', '/') })
        [Array]::Sort($files, [StringComparer]::Ordinal)
        $list = ($files | ForEach-Object { (Sha (Join-Path $raw $_)) + '  ' + $_ + "`n" }) -join ''
        [IO.File]::WriteAllText((Join-Path $out 'RAW_PAGES.sha256'), $list)
        $L.Add("raw pages $($files.Count), list " + (Sha (Join-Path $out 'RAW_PAGES.sha256')))
    } else { $L.Add('raw pages none') }
    if (Test-Path -LiteralPath $sum) {
        $text = [IO.File]::ReadAllText($sum); $j = $text | ConvertFrom-Json
        $said = [IO.File]::ReadAllText((Join-Path $base 'INTEGRITY_SUMMARY.sha256')).Substring(0, 64)
        $L.Add('summary digest agrees: ' + ($said -eq (Sha $sum)))
        $L.Add('log digest agrees: ' + ($j.custody -and $j.custody.request_log_sha256 -eq $lh))
        $L.Add('summary names this code: ' + ($j.code_sha256 -eq $frozen))
    }
    $L.Add('E4 files present: ' + (@('E4.lock', 'E4_AUTHORIZATION.txt', 'REPORT.json' | Where-Object { Test-Path -LiteralPath (Join-Path $base $_) }).Count))
    $file = Join-Path $out 'E3_EVIDENCE.txt'
    [IO.File]::WriteAllText($file, (($L -join "`n") + "`n"))
    $L | ForEach-Object { Write-Host $_ }
    Write-Host ('EVIDENCE_SHA256=' + (Sha $file))
    if (Test-Path -LiteralPath $sum) { Write-Host '--- INTEGRITY_SUMMARY.json. Holds counts and checks, no prices ---'; Write-Host $text }
    Write-Host '--- END. Send me this window text. Leave every folder as it is. ---'
}
exit 0
