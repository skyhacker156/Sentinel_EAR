# MARKET-COUNTERPOSITION-001-D-W1 | Windows readiness runbook

Claude, 25 December 2026. **RUN ONCE: HOLD. See `RESULT_RECORD.md`. Do not run again.** Version D only. No Alpaca contact, no key, no market data. Activation NONE.

Open an ordinary **Windows PowerShell** window (not ISE, not PowerShell 7). Paste this whole block once and press Enter.

```powershell
$w = "$env:USERPROFILE\SentinelRuns\w1_tool"
$c = 'cac1a712d6eb05bf06ca97bf9968528a609b384e'
$f = "$w\counterposition-001-d-w1\w1_readiness.ps1"
if (Test-Path $w) { 'STOP: w1_tool already exists. Send me this line.' } else {
    New-Item -ItemType Directory -Force "$w\git" | Out-Null
    git init --quiet "$w\git"
    git -C "$w\git" fetch --quiet --depth 1 https://github.com/skyhacker156/Sentinel_EAR.git $c
    git -C "$w\git" -c core.autocrlf=false archive --format=zip -o "$w\tool.zip" $c counterposition-001-d-w1
    if (Test-Path "$w\tool.zip") { Expand-Archive "$w\tool.zip" $w }
    if ((Test-Path $f) -and (Get-FileHash -Algorithm SHA256 $f).Hash -eq '7fca559d16157fea798dea180bb9e8b02c2418bfb1c31c5898b1e2e81ebfcadc') {
        powershell -NoProfile -ExecutionPolicy Bypass -File $f
    } else { 'STOP: script missing or hash differs. Send me the window text.' }
}
```

Allow about 5 to 15 minutes. The window can look idle for several minutes during the tests. Leave it open.

It never asks for a key. **If anything asks for an Alpaca key, close the window and tell me.**

| Last lines | Meaning |
|---|---|
| `VERDICT: PASS` | Send me all the window text |
| `VERDICT: HOLD` or `STOP` | Send me all the window text. Do not rerun, edit or delete anything |

## What it does

1. Checks Windows, PowerShell 5.1, Git, Python 3.12, free space, and that no earlier lock, environment or Version C copy exists.
2. Fetches Version D at `63a0a1240b4ec30c6381a69ce169811dc346ab04` and checks the manifest, code identity, launcher and all 36 files.
3. Runs the launcher's `Setup`: `numpy` 2.2.6 and `tzdata` 2026.6 from PyPI, hash-checked, in a private folder. Free.
4. Runs `SelfTest` and the seven full-size synthetic scenarios, offline.
5. Shows that E3 and E4 refuse to start, both directly and through the launcher.
6. Writes `SentinelRuns\W1_READINESS\W1_READINESS_REPORT.txt` and prints its SHA-256. Your home path and user name are removed from it.

`-ExecutionPolicy Bypass` applies to that one process. It does not change the machine's setting.

## Tested so far

Rehearsed in PowerShell 7 on Linux, with stand-ins for `py`, `powershell.exe` and the package download. Full run: PASS. Ten forced failures: HOLD each
time. **Windows PowerShell 5.1 itself is what this run tests.**

A PASS is a readiness finding. It does not authorize E3, E4 or any data request.
