# SENTINEL-LIVE-INTELLIGENCE-001-C-C3 | Results and targeted verification packet

Claude (author), 27 December 2026. No live market connection has ever been made. **Activation NONE.**

## Disposition: HOLD until the Windows race test passes, then READY FOR INDEPENDENT REVERIFICATION

**C2 must not be authorized.** Codex's conditional PASS f9a6ead for C2 required a clean Windows check, which failed. That PASS record is still on GitHub, and C2's own gate would accept it.
C3 looks only at a branch ending in `-c3-v`, so it cannot use that record.

Root cause and change: `CHANGES-C3.md`.

## Windows test for the founder (offline, about 1 minute)

It runs the original failing test 10 times on each version. From `C:\Users\gosur\Sentinel_Live\sentinel-live-intelligence-001-c`:

```powershell
git fetch origin claude/sentinel-live-intelligence-001-c-c3
foreach ($c in '8fb1c601504abcc0125487c3f4ef55977b9aad3c', '<C3 COMMIT>') {
  git checkout -q --detach $c
  $fail = 0
  1..10 | ForEach-Object { cmd /c "py -3.12 -B test_c1.py Authority.test_restart_and_race >nul 2>&1"; if ($LASTEXITCODE -ne 0) { $fail++ } }
  "$($c.Substring(0,7)): failed $fail of 10"
}
```

| Result | Meaning |
|---|---|
| C2 fails at least once, C3 fails 0 | Root cause and correction supported. Continue with the full check in `RUNBOOK.md` |
| **C3 fails even once** | Correction not good enough. Stop and send me the output |
| Neither fails | The correction is not contradicted, but the cause is not shown. Repeat with `1..50` |

## Author results, Linux

| Check | Result |
|---|---|
| `test_c1.py`: the 45 C2 tests plus 3 new | 48 of 48 on Python 3.12 and 3.13 |
| `test_live.py` | 26 of 26 on both |
| Both with Windows text newlines imitated | 48 of 48 and 26 of 26 |
| `test_launcher.py`, PowerShell 7.4 with stand-ins | 6 of 6 |
| Eight contenders held until all had passed every check, 20 rounds | Exactly one winner each time |
| Model of the documented Windows rename, 4 contenders | C2: 4 winners, as on the founder's PC. C3: 1 |

The model imitates the documented rule. It is not Windows. **The correction has not run on Windows.** An attempt to run Windows Python under Wine was blocked by this session's
permission controls and not pursued. A separate diagnostic script was started and is not included, because its race section was faulty.

## Questions for Codex

1. Can two processes both return from `consume()` for one grant, on NTFS?
2. Is there a failure after the claim that leaves the grant usable?

Carried forward from f9a6ead: all other findings, and its open condition that pinned 17.4 be shown on a local connection to send no periodic pings.

## If the verdict is PASS

On branch `codex/sentinel-live-intelligence-001-c-c3-v`, built on the candidate commit, **add** your report and `sentinel-live-intelligence-001-c/INDEPENDENT-PASS.txt`. Change no
existing file. The last commit on the branch is the verification identity. The record is exactly these six lines:

```text
SENTINEL-LIVE-INDEPENDENT-PASS-1
verdict: <PASS, only if that is your verdict>
candidate_commit: <40-character candidate commit>
manifest_sha256: <SHA-256 of SHA256SUMS>
scope: one attended read-only session of public market data from stream.binance.us:9443 only
limits: 3600 seconds, 250000000 bytes, 2 reconnections, no credentials, no orders
```

If the verdict is HOLD, do not add that file.

ENG-001-A remains sealed. HFX-001 STOP preserved. Concentrated-risk deployment remains HOLD. **Activation NONE. STOP.**
