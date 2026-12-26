# MARKET-COUNTERPOSITION-001-D-E4 | Founder runbook

Claude, 25 December 2026. **RUN ONCE: STOP. See `RESULT_RECORD.md`. Do not run block 3 again.** One offline evaluation of frozen Version D on the E3 data. No key, no market request, no trading.

| Pin | Value |
|---|---|
| Version D code and its PASS | `63a0a1240b4ec30c6381a69ce169811dc346ab04`, `03fcec07dc5b0673ab1a28ff118e86c2d1308e93` |
| E3 evidence and its custody PASS | `458967f1d6efe619aaea564f8fc5425c689d59fd`, `ffd3819a801c0b7968474d701b80bd1b0ab1ad08` |
| Integrity summary named in the record | `fd85164d3009c5e4fdb98d5b0f42aa866f7f3f0ee151ce4b61accbaccb7ac80c` |
| Authorization record `E4_AUTHORIZATION.txt` | `a28bdaee42b871976422a855f19ed751456d866b89e982d5d0577237b8cbede3` |
| Helper `e4_steps.ps1` | `445bed04992abfcc1f9a27ff48b29c35008ba13a45beb6e744527a86c61724c0` |

Use an ordinary **Windows PowerShell** window. Paste one block at a time and wait for it to finish. Keep the computer plugged in.

## Block 1. Download the helper and check everything

```powershell
$w = "$env:USERPROFILE\SentinelRuns\e4_tool"
$c = 'd0873d385c49daabe498c0285c589aacf55f7ebf'
$f = "$w\counterposition-001-d-e4\e4_steps.ps1"
if (Test-Path $w) { 'STOP: e4_tool already exists. Send me this line.' } else {
    New-Item -ItemType Directory -Force "$w\git" | Out-Null
    git init --quiet "$w\git"
    git -C "$w\git" fetch --quiet --depth 1 https://github.com/skyhacker156/Sentinel_EAR.git $c
    git -C "$w\git" -c core.autocrlf=false archive --format=zip -o "$w\tool.zip" $c counterposition-001-d-e4
    if (Test-Path "$w\tool.zip") { Expand-Archive "$w\tool.zip" $w }
    if ((Test-Path $f) -and (Get-FileHash -Algorithm SHA256 $f).Hash -eq '445bed04992abfcc1f9a27ff48b29c35008ba13a45beb6e744527a86c61724c0') {
        powershell -NoProfile -ExecutionPolicy Bypass -File $f -Step Check
    } else { 'STOP: helper missing or hash differs. Send me the window text.' }
}
```

Continue only on `CHECK OK`.

## Block 2. Write the E4 authorization record

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\SentinelRuns\e4_tool\counterposition-001-d-e4\e4_steps.ps1" -Step Authorize
```

Continue only on `AUTHORIZED`. Nothing is spent yet.

## Block 3. LIVE. The one evaluation

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\SentinelRuns\cp001_d\counterposition-001-d-i1\run_counterposition.ps1" -Stage Evaluate
```

It repeats the offline tests first, about 5 minutes, then evaluates in perhaps a minute. **Do not press Ctrl+C or close the window.** Once started, an
interruption spends the evaluation and it is VOID. The line starting `ROW` is the verdict. It is final whatever it says. If it says `REFUSED`, stop and send the text.

## Block 4. Record the evidence, unless block 3 was REFUSED

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\SentinelRuns\e4_tool\counterposition-001-d-e4\e4_steps.ps1" -Step Evidence
```

It copies the report to `SentinelRuns\E4_EVIDENCE` and prints it. Send the text of blocks 3 and 4. It holds aggregates only.

Do not open `raw`, chart SPY from it, or calculate anything further. Leave every folder as it is.

## Rehearsed

Full sequence in PowerShell 7 on Linux, on 2,246 synthetic sessions with after-hours bars and 217 pages: peak memory 317 MB, 16 seconds. An altered page,
an altered log, a missing record and a second run were all refused. The helper was not independently verified. It takes no part in block 3.
