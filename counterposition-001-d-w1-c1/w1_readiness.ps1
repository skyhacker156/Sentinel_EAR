# MARKET-COUNTERPOSITION-001-D-W1-C1. Windows readiness check for the verified Version D code. Windows PowerShell 5.1. ASCII only.
# Contacts GitHub (the pinned code) and PyPI (two hash-pinned packages, through the launcher's own Setup). Never Alpaca. Asks for no key.
# One attempt. It stops at the first failure, retries nothing, deletes nothing and changes no permission.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$commit  = '63a0a1240b4ec30c6381a69ce169811dc346ab04'
$pass    = '03fcec07dc5b0673ab1a28ff118e86c2d1308e93'
$folder  = 'counterposition-001-d-i1'
$sums    = 'a7b5779a121fdee16f66ad0629341402e42d1480557234c0aac72df18b39f294'
$frozen  = '93113197ba5ca40c61f914880e7ae03bcc7ea24075508e327b55de8d5566fb8b'
$launch  = '8dbf67e3bd32f6adff2391853a6954a8dedd88b1528f6408e8819591db80c871'
$repo    = 'https://github.com/skyhacker156/Sentinel_EAR.git'

$runs = Join-Path $env:USERPROFILE 'SentinelRuns'
$base = Join-Path $runs 'MARKET_COUNTERPOSITION_001'
$work = Join-Path $runs 'cp001_d'
$code = Join-Path $work $folder
$out  = Join-Path $runs 'W1_C1_READINESS'
$venvPy = Join-Path (Join-Path (Join-Path $base 'venv') 'Scripts') 'python.exe'
$report = New-Object System.Collections.Generic.List[string]
$script:hold = $null

function Hide([string]$s) {
    $s = $s.Replace($env:USERPROFILE, '<HOME>')
    if ($env:USERNAME -and $env:USERNAME.Length -gt 2) { $s = $s -replace [regex]::Escape($env:USERNAME), '<USER>' }
    return $s
}
function Say([string]$s) { $s = Hide $s; $report.Add($s); Write-Host $s }
function Stop-Hold([string]$why) { $script:hold = $why; throw 'HOLD' }
function Sha([string]$p) { return (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLower() }
function Need([bool]$ok, [string]$what) { if ($ok) { Say "ok    $what" } else { Say "FAIL  $what"; Stop-Hold $what } }

function Join-Args([string[]]$argv) { return (($argv | ForEach-Object { if ($_ -match '^[A-Za-z0-9_.:/=+-]+$') { $_ } else { '"' + $_ + '"' } }) -join ' ') }
# Runs one program with no keyboard input. Returns exit code and text. Only a program started here is ever stopped.
function Run([string]$exe, [string[]]$argv, [int]$minutes) {
    $i = New-Object System.Diagnostics.ProcessStartInfo
    $i.FileName = $exe
    # C1: quotes only where needed. The Windows py launcher reads the raw command line and does not recognize "-3.12" in quotes.
    $i.Arguments = Join-Args $argv
    $i.UseShellExecute = $false
    $i.RedirectStandardInput = $true; $i.RedirectStandardOutput = $true; $i.RedirectStandardError = $true
    $p = [System.Diagnostics.Process]::Start($i)
    $p.StandardInput.Close()
    $a = $p.StandardOutput.ReadToEndAsync(); $b = $p.StandardError.ReadToEndAsync()
    if (-not $p.WaitForExit($minutes * 60000)) { $p.Kill(); return @{ rc = -1; text = "timed out after $minutes minutes" } }
    $p.WaitForExit()
    return @{ rc = $p.ExitCode; text = ($a.Result + "`n" + $b.Result) }
}
function Tail($r) { foreach ($l in @($r.text -split "`r?`n" | Where-Object { $_.Trim() } | Select-Object -Last 25)) { Say "      | $l" }
    [IO.File]::WriteAllText((Join-Path $out 'FAILURE_OUTPUT.txt'), (Hide $r.text)) }
function Launcher([string]$stage, [int]$minutes) {
    return Run 'powershell.exe' @('-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-File', (Join-Path $code 'run_counterposition.ps1'), '-Stage', $stage) $minutes
}
# Anything of the study's own, apart from the package environment.
function Study-Files { if (Test-Path -LiteralPath $base) { return @(Get-ChildItem -LiteralPath $base -Force | Where-Object { $_.Name -ne 'venv' } | ForEach-Object { $_.Name }) }; return @() }

if (Test-Path -LiteralPath $out) { Write-Host 'STOP: W1-C1 was already started on this machine. There is no second attempt. Send me this line.'; exit 2 }
New-Item -ItemType Directory -Force -Path $out | Out-Null

try {
    Say 'MARKET-COUNTERPOSITION-001-D-W1-C1 READINESS REPORT'
    Say ('UTC ' + [DateTime]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ssZ'))
    Say "code commit $commit | implementation PASS $pass"

    Say '-- 1. Machine, read-only'
    Say ('      Windows ' + [Environment]::OSVersion.Version.ToString() + ' | PowerShell ' + $PSVersionTable.PSVersion.ToString())
    Need ($PSVersionTable.PSVersion.Major -eq 5 -and $PSVersionTable.PSVersion.Minor -eq 1) 'this is Windows PowerShell 5.1'
    Need ([bool](Get-Command git -ErrorAction SilentlyContinue)) 'Git is installed'
    $r = Run 'git' @('--version') 1
    Say ('      ' + $r.text.Trim())
    Need ([bool](Get-Command py -ErrorAction SilentlyContinue)) 'the Python launcher "py" is installed'
    $r = Run 'py' @('--list') 1
    foreach ($l in @($r.text -split "`r?`n" | Where-Object { $_.Trim() } | Select-Object -First 15)) { Say "      py list | $($l.Trim())" }
    $r = Run 'py' @('-3.12', '-c', 'import sys;print(sys.version.split()[0],sys.maxsize>2**32)') 1
    Say ('      Python ' + $r.text.Trim())
    Need ($r.rc -eq 0 -and $r.text.Trim() -match '^3\.12\.\d+ True$') 'Python 3.12, 64-bit'
    $free = [math]::Round((New-Object System.IO.DriveInfo ([IO.Path]::GetPathRoot($env:USERPROFILE))).AvailableFreeSpace / 1e9, 1)
    Say "      free space $free GB"
    Need ($free -ge 4) 'at least 4 GB free'
    foreach ($k in 'APCA_API_KEY_ID', 'APCA_API_SECRET_KEY') {
        if (Test-Path "Env:$k") { Remove-Item "Env:$k"; Say "      $k was set; hidden from this run only, value not read" }
    }
    Need (@(Study-Files).Count -eq 0) ('no lock, record or data from an earlier run' + $(if (@(Study-Files).Count) { ': ' + (@(Study-Files) -join ', ') }))
    Need (-not (Test-Path -LiteralPath (Join-Path $base 'venv'))) 'no earlier package environment'
    Need (-not (Test-Path -LiteralPath $work)) 'no earlier Version D copy'
    Need (-not (Test-Path -LiteralPath (Join-Path $runs 'cp001_rehearsal'))) 'no Version C rehearsal copy'

    Say '-- 2. Fetch the exact commit from GitHub'
    $git = Join-Path $work 'git'
    New-Item -ItemType Directory -Force -Path $git | Out-Null
    Need ((Run 'git' @('init', '--quiet', $git) 1).rc -eq 0) 'local folder ready'
    $r = Run 'git' @('-C', $git, 'fetch', '--quiet', '--depth', '1', $repo, $commit) 10
    if ($r.rc -ne 0) { Tail $r }
    Need ($r.rc -eq 0) 'commit fetched'
    Need ((Run 'git' @('-C', $git, 'rev-parse', 'FETCH_HEAD') 1).text.Trim() -eq $commit) 'fetched commit is the pinned one'
    $zip = Join-Path $work 'code.zip'
    Need ((Run 'git' @('-C', $git, '-c', 'core.autocrlf=false', 'archive', '--format=zip', '-o', $zip, $commit, $folder) 2).rc -eq 0) 'Version D folder exported'
    Expand-Archive -LiteralPath $zip -DestinationPath $work

    Say '-- 3. Hashes'
    Need ((Sha (Join-Path $code 'SHA256SUMS')) -eq $sums) "manifest $sums"
    Need ((Sha (Join-Path $code 'FROZEN_CODE.sha256')) -eq $frozen) "code identity $frozen"
    Need ((Sha (Join-Path $code 'run_counterposition.ps1')) -eq $launch) "launcher $launch"
    $n = 0; $bad = @(); $names = @{ 'SHA256SUMS' = $true }
    foreach ($line in [IO.File]::ReadAllLines((Join-Path $code 'SHA256SUMS'))) {
        $name = $line.Substring(66); $names[$name] = $true; $n++
        $path = Join-Path $code ($name.Replace('/', [string][IO.Path]::DirectorySeparatorChar))
        if (-not (Test-Path -LiteralPath $path) -or (Sha $path) -ne $line.Substring(0, 64)) { $bad += $name }
    }
    $extra = @(Get-ChildItem -LiteralPath $code -Recurse -Force -File | ForEach-Object { $_.FullName.Substring($code.Length + 1).Replace('\', '/') } | Where-Object { -not $names.ContainsKey($_) })
    Need ($n -eq 36 -and $bad.Count -eq 0) ("36 of 36 files match" + $(if ($bad.Count) { ', except: ' + ($bad -join ', ') }))
    Need ($extra.Count -eq 0) 'no unlisted file'

    Say '-- 4. Setup: two hash-pinned packages from PyPI, private to this project'
    $r = Launcher 'Setup' 15
    if ($r.rc -ne 0) { Tail $r }
    Need ($r.rc -eq 0 -and $r.text -match 'SETUP OK') 'Setup'
    $r = Run $venvPy @('-I', '-B', '-c', 'import sys,importlib.metadata as m;print(sys.version.split()[0],m.version(''numpy''),m.version(''tzdata''))') 2
    Say ('      private environment: Python, numpy, tzdata = ' + $r.text.Trim())
    Need ($r.rc -eq 0 -and $r.text.Trim() -match '^3\.12\.\d+ 2\.2\.6 2026\.6$') 'package versions'

    Say '-- 5. Offline tests. The first set can take several minutes, with nothing shown'
    $r = Launcher 'SelfTest' 30
    $counts = (@([regex]::Matches($r.text, 'Ran (\d+) tests? in') | ForEach-Object { $_.Groups[1].Value }) -join ', ')
    Say "      tests run by suite: $counts"
    if ($r.rc -ne 0) { Tail $r }
    Need ($r.rc -eq 0 -and $r.text -match 'SELFTEST OK' -and $r.text -notmatch 'FAILED \(') 'SelfTest'
    foreach ($c in 76, 29, 11) { Need ($counts -split ', ' -contains "$c") "suite of $c tests ran" }
    $r = Run $venvPy @('-I', '-B', (Join-Path (Join-Path $code 'tests') 'test_full.py')) 40
    if ($r.rc -ne 0) { Tail $r }
    Need ($r.rc -eq 0 -and $r.text -match 'Ran 7 tests') 'full-size synthetic scenarios, 7 of 7'

    Say '-- 6. The live stages must refuse'
    $main = Join-Path (Join-Path $code 'src') 'cp_main.py'
    foreach ($s in 'E3', 'E4') {
        $r = Run $venvPy @('-I', '-B', $main, "preflight-$s") 2
        Need ($r.rc -eq 2 -and $r.text -match "REFUSED: $s authorization record is missing" -and $r.text -notmatch 'PREFLIGHT OK') "$s preflight refuses: no authorization record"
    }
    foreach ($p in @(@('Acquire', 'E3'), @('Evaluate', 'E4'))) {
        $r = Launcher $p[0] 5
        Need ($r.rc -eq 2 -and $r.text -match "REFUSED: $($p[1]) authorization record is missing" -and $r.text -notmatch 'API key|API secret') "launcher $($p[0]) refuses before asking for a key"
    }
    Need (@(Study-Files).Count -eq 0) 'no lock, log, data or report was created'
    $r = Run $venvPy @('-I', '-B', $main, 'identity') 2
    Need ($r.rc -eq 0 -and $r.text -match "CODE_SHA256=$frozen") 'code identity is unchanged at the end'
} catch {
    if (-not $script:hold) { $script:hold = 'unexpected error: ' + $_.Exception.Message; Say ('FAIL  ' + $script:hold) }
}

if ($script:hold) { Say "VERDICT: HOLD | failed check: $($script:hold)" } else { Say 'VERDICT: PASS | ready for a separate E3 decision. Nothing is authorized.' }
Say 'No Alpaca request, key, price or outcome was involved.'
$file = Join-Path $out 'W1_C1_READINESS_REPORT.txt'
[IO.File]::WriteAllText($file, (($report -join "`n") + "`n"), (New-Object System.Text.UTF8Encoding($false)))
Write-Host ('REPORT_SHA256=' + (Sha $file))
if ($script:hold) { Write-Host 'Do not rerun, edit or delete anything. Send me this window text.'; exit 10 }
exit 0
