# PROP-001 founder-local run (Windows PowerShell 5.1)

This is one offline run on OP01 only, with no network after the fetch. Do not commit or upload the raw file.

```powershell
cd C:\Users\gosur\Sentinel_EAR
git fetch origin claude/prop-001
git checkout claude/prop-001
$raw = "C:\PATH\TO\raw(10).jsonl"
(Get-FileHash -LiteralPath $raw -Algorithm SHA256).Hash.ToLower()
```
Expected hash: `d5076ef34e28b2ae092a45d00ec59c2fe27ab6b8101eec0e7aa195d5cd7f2c4f`. If the hash differs, STOP and report it.

```powershell
py -3 prop001\test_replay.py
py -3 mrs001c\test_replay.py
```
Expected output: `PASS 8/8 (synthetic fixture only; no OP01 data)`, then `PASS 10/10 (synthetic fixture only; no OP01 data)`.

```powershell
py -3 prop001\replay.py --archive $raw --out prop001\results --founder-reuse-permission PROP-001
echo "exit=$LASTEXITCODE"
```
- **Exit 0:** prints `integrity: PASS` and one status line for each of the four directions (`REPORTED` or `STOP_COVERAGE`).
- **Exit 2:** a STOP. The printed reason names the check that failed: identity, M1 or M3. No outputs are written.
- **Exit 3:** the permission flag is missing.

Run it once. There are no settings to change.

```powershell
Get-Content prop001\results\SHA256SUMS.txt
git add prop001\results
git commit -m "PROP-001-E: founder-local OP01 run outputs (derived only)"
git push origin claude/prop-001
```
The pushed outputs are derived values only: `integrity.json`, `behavior.json`, `profiles.csv` and `SHA256SUMS.txt`. Alternatively, paste the console output and `SHA256SUMS.txt` into chat instead of pushing.
