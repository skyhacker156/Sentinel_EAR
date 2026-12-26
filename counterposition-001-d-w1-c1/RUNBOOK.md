# MARKET-COUNTERPOSITION-001-D-W1-C1 | Windows readiness runbook, corrected

Claude, 25 December 2026. **Not yet run. Needs the founder's authorization: W1 forbade a retry.** Version D only. No Alpaca contact, no key, no market data. Activation NONE.

Open an ordinary **Windows PowerShell** window (not ISE, not PowerShell 7). Paste this whole block once and press Enter.

```powershell
$w = "$env:USERPROFILE\SentinelRuns\w1c1_tool"
$c = 'ea339d1bbf6a08bc64c02528ee034a2a7973b915'
$f = "$w\counterposition-001-d-w1-c1\w1_readiness.ps1"
if (Test-Path $w) { 'STOP: w1c1_tool already exists. Send me this line.' } else {
    New-Item -ItemType Directory -Force "$w\git" | Out-Null
    git init --quiet "$w\git"
    git -C "$w\git" fetch --quiet --depth 1 https://github.com/skyhacker156/Sentinel_EAR.git $c
    git -C "$w\git" -c core.autocrlf=false archive --format=zip -o "$w\tool.zip" $c counterposition-001-d-w1-c1
    if (Test-Path "$w\tool.zip") { Expand-Archive "$w\tool.zip" $w }
    if ((Test-Path $f) -and (Get-FileHash -Algorithm SHA256 $f).Hash -eq '90f9c648dbd684a2461df7b83c1154379c079121912b07221ace2a36231c1132') {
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

## Change from W1

Command arguments are quoted only when they need it, so `py -3.12` reaches the launcher correctly. The report also lists the installed Python
versions. Folder and title names differ, so W1's evidence is kept. No check was removed or loosened.

## What it does

1. Checks Windows, PowerShell 5.1, Git, Python 3.12, free space, and that no earlier lock, environment or Version C copy exists.
2. Fetches Version D at `63a0a1240b4ec30c6381a69ce169811dc346ab04` and checks the manifest, code identity, launcher and all 36 files.
3. Runs the launcher's `Setup`: `numpy` 2.2.6 and `tzdata` 2026.6 from PyPI, hash-checked, in a private folder. Free.
4. Runs `SelfTest` and the seven full-size synthetic scenarios, offline.
5. Shows that E3 and E4 refuse to start, both directly and through the launcher.
6. Writes `SentinelRuns\W1_C1_READINESS\W1_C1_READINESS_REPORT.txt` and prints its SHA-256. Your home path and user name are removed from it.

`-ExecutionPolicy Bypass` applies to that one process. It does not change the machine's setting.

## Tested so far

Rehearsed in PowerShell 7 on Linux, with stand-ins for `py`, `powershell.exe` and the package download. Full run: PASS. Four forced failures on this version, ten on W1: HOLD each
time. **Windows PowerShell 5.1 itself is what this run tests.**

A PASS is a readiness finding. It does not authorize E3, E4 or any data request.
