# MARKET-COUNTERPOSITION-001-D-E3 | Founder runbook

Claude, 25 December 2026. **RUN ONCE: INTEGRITY PASS. See `RESULT_RECORD.md`. Do not run block 5 again.** Authorized by the founder's E3 dispatch: SPY, one-minute, SIP, unadjusted, 2016-01-04 to 2024-12-31, 108 monthly
intervals, at most 324 requests, one attempt, no cost. **E4 stays locked.** No trading.

| Pin | Value |
|---|---|
| Version D code and its PASS | `63a0a1240b4ec30c6381a69ce169811dc346ab04`, `03fcec07dc5b0673ab1a28ff118e86c2d1308e93` |
| Launcher | `8dbf67e3bd32f6adff2391853a6954a8dedd88b1528f6408e8819591db80c871` |
| Authorization record `E3_AUTHORIZATION.txt` | `1a87a750ee24ee2511c22c50e5c1e827f818d4667aa64074319228add96593fc` |
| Helper `e3_steps.ps1` | `8f572a84f44b19546e57342876d45b3b0386eed2c3f321d283336ac9a0da3d3c` |
| Holdout ruling named in the record | `ca34294b8a78034ee31cbfafb89c95287995c785`, `1_AMENDMENT_RECORD.md` |

Use an ordinary **Windows PowerShell** window. Paste **one block at a time** and wait for it to finish.

**Before starting:** plug the computer in, turn off sleep, and use a stable connection. Use the Alpaca key pair that worked in the pilot, and confirm in Alpaca's
dashboard that it is still active. **A well-formed but wrong or inactive key spends the only attempt.**

## Block 1. Download the helper and check everything

```powershell
$w = "$env:USERPROFILE\SentinelRuns\e3_tool"
$c = '390d4d5e018bdb09cc41b3688676eeabd706f06c'
$f = "$w\counterposition-001-d-e3\e3_steps.ps1"
if (Test-Path $w) { 'STOP: e3_tool already exists. Send me this line.' } else {
    New-Item -ItemType Directory -Force "$w\git" | Out-Null
    git init --quiet "$w\git"
    git -C "$w\git" fetch --quiet --depth 1 https://github.com/skyhacker156/Sentinel_EAR.git $c
    git -C "$w\git" -c core.autocrlf=false archive --format=zip -o "$w\tool.zip" $c counterposition-001-d-e3
    if (Test-Path "$w\tool.zip") { Expand-Archive "$w\tool.zip" $w }
    if ((Test-Path $f) -and (Get-FileHash -Algorithm SHA256 $f).Hash -eq '8f572a84f44b19546e57342876d45b3b0386eed2c3f321d283336ac9a0da3d3c') {
        powershell -NoProfile -ExecutionPolicy Bypass -File $f -Step Check
    } else { 'STOP: helper missing or hash differs. Send me the window text.' }
}
```

Continue only on `CHECK OK`.

## Block 2. Rehearse the key ID. Nothing is sent or stored

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\SentinelRuns\e3_tool\counterposition-001-d-e3\e3_steps.ps1" -Step RehearseId
```

## Block 3. Rehearse the secret. Nothing is sent or stored

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\SentinelRuns\e3_tool\counterposition-001-d-e3\e3_steps.ps1" -Step RehearseSecret
```

Both must say `FORM OK`, with the lengths you expect. Blocks 2 and 3 may be repeated.

## Block 4. Write the E3 authorization record

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\SentinelRuns\e3_tool\counterposition-001-d-e3\e3_steps.ps1" -Step Authorize
```

Continue only on `AUTHORIZED`. Nothing is spent yet.

## Block 5. LIVE. The one acquisition

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\SentinelRuns\cp001_d\counterposition-001-d-i1\run_counterposition.ps1" -Stage Acquire
```

1. It repeats the offline tests first, for a minute or more. **Type and press nothing until `Alpaca API key ID` appears.**
2. Paste the key ID. Press Enter once.
3. At `Alpaca API secret`, paste the secret. If anything looks wrong **before** you press Enter here, press Ctrl+C: nothing has been sent or spent.
4. Press Enter once. The download starts at once and shows nothing until it ends, perhaps 5 to 20 minutes. **Do not press Ctrl+C or close the window.**

| It ends with | Meaning |
|---|---|
| `INTEGRITY PASS` | Go to block 6 |
| `NO CONCLUSION (A3)` or `VOID (A4)` | Final. Go to block 6. No second attempt |
| `REFUSED` | Stop and send me the text. Do not try again yet |

## Block 6. Record the evidence, whatever block 5 said, unless it was REFUSED

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\SentinelRuns\e3_tool\counterposition-001-d-e3\e3_steps.ps1" -Step Evidence
```

It copies the integrity summary to `SentinelRuns\E3_EVIDENCE`, outside the run folder, and prints the summary and request-log digests. Send me the text of blocks
5 and 6. It holds no key and no price. I will put both digests in Git for custody verification.

**Never** open or share `raw` or `REQUEST_LOG.jsonl`. Do not chart or calculate anything from the data. Leave every folder as it is.

## Limits

- Rehearsed end to end on Linux with synthetic data and stand-ins. The live key prompts have not been used on Windows with this launcher.
- The helper was not independently verified. It takes no part in block 5.
- No check can show in advance that Alpaca accepts the key or fills its pages.
