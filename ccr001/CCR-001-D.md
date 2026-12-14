# Subutai | CCR-001-D | Offline driver review

Activation NONE. HFX-001 economic STOP remains in force. No historical run is authorized here. The synthetic suite is the only execution performed. The driver still requires independent review and a separate founder decision before historical use.

Parent and independent review 35c766435e99c98ab07e19f9553bb5c155765991. Verified implementation 8e428be0e62b65e369cb9e8d60d5cda9ffed4942. Protocol CCR-001-B-C2. Original manifests, analysis, acquisition and integrity modules remain unchanged. CCR-001-D.sha256 covers the three added driver files.

## Author checks

Python 3.12.16 and NumPy 2.3.5 passed 7/7 driver tests. A synthetic generator supplied every response in the 1,063-window plan locally. The success case passed through the unchanged integrity and analysis functions with one analysis call. A small fixture exercised the genuine measured-count STOP. Other tests cover CLI ordering and raw ties, wrong seal, output isolation, write failure and analysis exceptions. Printed STOP lines are expected in these tests. No real observations were used.

## PowerShell 5.1 | Synthetic review

From the local Sentinel_EAR repository, supply the full published driver commit from the dispatch. Use an unused worktree path. Requires Python 3.12 with NumPy installed. These commands only fetch code and run synthetic tests.

```powershell
$ErrorActionPreference = 'Stop'
$pin = Read-Host 'Full published CCR-001-D commit'
if ($pin -notmatch '^[0-9a-f]{40}$') { throw 'Invalid pin' }
git fetch origin codex/ccr-001-d
if ($LASTEXITCODE -ne 0 -or (git rev-parse FETCH_HEAD) -ne $pin) { throw 'Pin mismatch' }
git -c core.autocrlf=false worktree add --detach ..\CCR001-D $pin
if ($LASTEXITCODE -ne 0) { throw 'Worktree failed' }
Set-Location ..\CCR001-D\ccr001
function Test-CcrManifest([string]$File) {
    foreach ($line in (Get-Content -LiteralPath $File)) {
        if ($line -notmatch '^([0-9a-f]{64})  (.+)$') { throw 'Malformed checksum' }
        $path = Join-Path (Split-Path -Parent (Resolve-Path $File).Path) $Matches[2]
        if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $Matches[1]) { throw "Mismatch $path" }
    }
}
Test-CcrManifest ..\CCR-001-B-C2.sha256
Test-CcrManifest SHA256SUMS.txt
Test-CcrManifest CCR-001-I-V.sha256
Test-CcrManifest CCR-001-D.sha256
py -3.12 -IB .\test_driver.py
if ($LASTEXITCODE -ne 0) { throw 'Synthetic verification failed' }
```

## Future single run | HOLD

Only after independent driver clearance and separate founder authorization, in the same verified shell and directory. The archive must already have a C2 summary. Never modify a seal or summary. Use the previously recorded external SHA-256 of the SEAL.sha256 file itself. Do not calculate the expected digest from the archive being checked. The output directory must be new, with an existing parent outside the archive and repository.

```powershell
if ((Read-Host 'Enter separately authorized driver commit') -ne $pin) { throw 'HOLD' }
if ((git rev-parse HEAD) -ne $pin -or (git status --porcelain)) { throw 'Unclean or changed checkout' }
Test-CcrManifest SHA256SUMS.txt
Test-CcrManifest CCR-001-D.sha256
$archive = 'C:\SentinelData\CCR001-candles'
$out = 'C:\SentinelData\CCR001-derived'
$seal = Read-Host 'Previously recorded external seal digest'
if ($seal -notmatch '^[0-9a-f]{64}$' -or (Test-Path -LiteralPath $out)) { throw 'STOP' }
py -3.12 -IB .\driver.py --archive $archive --seal-sha256 $seal --out $out
$code = $LASTEXITCODE
if (Test-Path -LiteralPath "$out\SHA256SUMS.txt") { Test-CcrManifest "$out\SHA256SUMS.txt" }
else { throw 'Incomplete package. Preserve directory and stop.' }
Get-Content -LiteralPath "$out\run.json"
if ($code -ne 0) { throw 'STOP. Preserve outputs. Do not retry.' }
```

The interface invokes analysis once per integrity-cleared invocation. Exclusive directory creation protects prior output. It cannot enforce authorization or prevent another invocation with a different path. Never retry automatically.

## Output contract

- integrity.json is flushed, synced and closed before analysis. Integrity refusal records a STOP and skips analysis. Publish integrity separately before behavioral results, subject to authorization.
- results.json preserves the complete frozen return, including partial STOP reports. p_display.json lists each raw p alongside min(1, p), with null preserved. Holm values and decisions remain untouched. No bootstrap draws are regenerated or exported.
- run.json records status, stage, Python and NumPy versions, pins, driver digest, external seal when valid and standing holds. Unexpected exceptions are identified by type to avoid exposing source content.
- SHA256SUMS.txt is written last for the derived files. Exit 0 means COMPLETE. Exit 2 means STOP or usage failure. Any nonzero exit, missing file or checksum failure requires stopping. Preserve partial outputs. No raw candle data is copied to the output.
