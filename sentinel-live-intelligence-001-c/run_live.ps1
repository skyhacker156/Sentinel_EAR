# SENTINEL-LIVE-INTELLIGENCE-001-C launcher. Windows PowerShell 5.1. ASCII only. Installs nothing. No credentials.
# Usage: powershell -ExecutionPolicy Bypass -File run_live.ps1 -Stage Check | Authorize | Run
param([Parameter(Mandatory = $true)][ValidateSet('Check', 'Authorize', 'Run')][string]$Stage)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Join-Path (Join-Path $env:USERPROFILE 'SentinelEvidence') 'LIVE001'
$auth = Join-Path $root 'FD-LIVE-BINANCEUS-001.txt'
$live = Join-Path $here 'live.py'
function Stop-Refused([string]$Why) { Write-Host "REFUSED: $Why"; exit 2 }
function Get-Sha([string]$Path) { return (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLower() }

$manifest = Join-Path $here 'SHA256SUMS'
if (-not (Test-Path -LiteralPath $manifest)) { Stop-Refused 'SHA256SUMS is missing' }
foreach ($line in [IO.File]::ReadAllLines($manifest)) {
    $path = Join-Path $here $line.Substring(66)
    if (-not (Test-Path -LiteralPath $path)) { Stop-Refused "missing file $($line.Substring(66))" }
    if ((Get-Sha $path) -ne $line.Substring(0, 64)) { Stop-Refused "checksum mismatch for $($line.Substring(66))" }
}
Write-Host "Files match SHA256SUMS. Its own SHA-256 is $(Get-Sha $manifest)"
Write-Host 'Compare that value with the published one before you go on.'

$exe = 'python'
$pre = @('-B')
if (Get-Command py -ErrorAction SilentlyContinue) { $exe = 'py'; $pre = @('-3.12', '-B') }
& $exe @pre $live preflight --root $root
if ($LASTEXITCODE -ne 0) { Stop-Refused 'preflight failed' }

if ($Stage -eq 'Check') {
    # Python writes test results to the error stream, which PowerShell 5.1 can mistake for a failure if redirected. It is not redirected here.
    & $exe @pre (Join-Path $here 'test_live.py')
    if ($LASTEXITCODE -ne 0) { Stop-Refused 'offline tests failed' }
    Write-Host 'CHECK OK. Nothing was sent to the network.'
    exit 0
}

if ($Stage -eq 'Authorize') {
    Write-Host 'This authorizes ONE attended 60-minute read-only session within the next 8 hours.'
    $commit = (Read-Host 'Commit of the independent verification PASS (40 characters)').Trim().ToLower()
    if ($commit -notmatch '^[0-9a-f]{40}$') { Stop-Refused 'that is not a 40-character commit' }
    if ((Read-Host 'Type AUTHORIZE to continue') -cne 'AUTHORIZE') { Stop-Refused 'not authorized' }
    $now = [DateTime]::UtcNow
    $text = @(
        'FD-LIVE-BINANCEUS-001',
        'decision: AUTHORIZE',
        "live_py_sha256: $(Get-Sha $live)",
        "verification_commit: $commit",
        'scope: one attended read-only session of public market data from stream.binance.us:9443 only',
        'limits: 60 minutes, 1 GiB, 2 reconnections, no credentials, no orders',
        "issued_utc: $($now.ToString('yyyy-MM-ddTHH:mm:ssZ', [Globalization.CultureInfo]::InvariantCulture))",
        "expires_utc: $($now.AddHours(8).ToString('yyyy-MM-ddTHH:mm:ssZ', [Globalization.CultureInfo]::InvariantCulture))")
    [IO.File]::WriteAllLines($auth, $text, [Text.Encoding]::ASCII)
    Write-Host "Written: $auth"
    exit 0
}

if (-not (Test-Path -LiteralPath $auth)) { Stop-Refused 'no authorization record. Run -Stage Authorize first' }
$extra = @()
$offset = $null
try {
    $found = [regex]::Matches((& w32tm /stripchart /computer:time.windows.com /samples:3 /dataonly | Out-String), '([+-]\d+\.\d+)s')
    if ($found.Count -gt 0) { $offset = $found[$found.Count - 1].Groups[1].Value.TrimStart('+') }
} catch { $offset = $null }
if ($offset) {
    Write-Host "PC clock offset against time.windows.com: $offset s"
    $extra = @("--clock-offset=$offset")
} else {
    Write-Host 'WARNING: clock offset could not be measured. The session can run, but its system check will show the clock as unproven.'
}
& $exe @pre $live run --root $root --auth $auth @extra
exit $LASTEXITCODE
