# MRS-001C founder-local execution (Windows PowerShell 5.1)

The archive `raw(10).jsonl` is founder-local and not in the repository, so Claude could not run the replay. This is one bounded offline run. It needs no network after the git fetch, no broker and no credentials. Do not use `raw(10)(1).jsonl` (an identical duplicate, excluded by MRS-001B), and do not upload or commit the raw file.

## 1. Get the implementation

```powershell
cd C:\PATH\TO\Sentinel_EAR
git fetch origin claude/mrs-001c
git checkout claude/mrs-001c
git log -1 --format=%H
```
Expected: the commit SHA reported in `MRS-001C_RETURN.md` or a later commit on `claude/mrs-001c`.

## 2. Verify archive identity (STOP on mismatch)

```powershell
$raw = "C:\PATH\TO\raw(10).jsonl"
(Get-FileHash -LiteralPath $raw -Algorithm SHA256).Hash.ToLower()
```
Expected: `d5076ef34e28b2ae092a45d00ec59c2fe27ab6b8101eec0e7aa195d5cd7f2c4f`. If it differs, STOP and report the hash. Don't run step 4.

## 3. Self-test (synthetic fixture, no market data)

```powershell
py -3 mrs001c\test_replay.py
```
Expected: `PASS 10/10 (synthetic fixture only; no OP01 data)`.

## 4. Single run

```powershell
py -3 mrs001c\replay.py --archive $raw --out mrs001c\results --founder-reuse-permission MRS-001C
echo "exit=$LASTEXITCODE"
```
By passing `--founder-reuse-permission MRS-001C`, you confirm that offline reuse of OP01 is permitted for this study. Run it once and do not rerun with other settings. There are none to change.

Exit codes:
* `0`: completed. `results.json` has `status` = `SCORED` (full table and slope) or `STOP_COVERAGE` (fewer than two accepted blocks of each pressure sign, or zero pressure variance; only coverage and exclusions are published).
* `2`: global STOP (hash, parse, count, key reconciliation, ambiguous UTC timestamp, decreasing receipt order or nonconsecutive BTC match IDs). The printed line names the reason. No outputs are written in this case. Report the line exactly.
* `3`: permission flag not given.

## 5. Return the derived outputs

The `mrs001c\results\` folder contains only derived block rows: `blocks.csv`, `results.json` and `SHA256SUMS.txt`. It holds no raw records.

```powershell
Get-Content mrs001c\results\SHA256SUMS.txt
git add mrs001c\results
git commit -m "MRS-001C: founder-local execution outputs (derived only)"
git push origin claude/mrs-001c
```
If you prefer not to push to this branch, paste the full console output and `SHA256SUMS.txt` into chat instead. Claude will then check the checksums against the committed files.
