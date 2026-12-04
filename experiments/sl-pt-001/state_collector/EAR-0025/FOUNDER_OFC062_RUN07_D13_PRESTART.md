# OFC-062 — Run 07: Step F-07 record, D13-07 / pre-START-07 releases, final aligned procedure

**READY FOR FOUNDER D13-07 RELEASE — conditional on the Codex timing review returning no blocking defect** (GPT awaits it). Activation NONE.

## 1. Step F-07 — founder-observed (release consumed)

| Item | Value |
| --- | --- |
| Observed | 2026-12-04T01:56:50Z |
| Fresh report SHA-256 | `270d844a8a5a70785f911daee92e449fd9cbc1fe64c1b7283b071d3d6b4ff5f6` |
| Preflight | 14/14 PASS, receipt RECORDED |
| Feasibility | `RUN03 FEASIBILITY PASS`, adopted digest `6e7a6204…da6b` matched |
| Calibration | **PreDur 2 s**, **StartupSec 2 s** |

**Alignment arithmetic (Claude):** W = (15 − PreDur − H − StartupSec) mod 60 = (15 − 2 − 4 − 2) = **:07**. This matches GPT's reconciliation.

Nominal timeline:
1. Launch at :07.
2. Preflight and checker done at about :09.
3. START typed at about :11–:13.
4. Second checker and guard at about :12–:14.
5. Proposal at about :14–:16.

The guard admits a proposal anywhere in [:05, :25], so START may come as late as about :22. The checker's 15 s rule (observation at about :07–:08) independently ends at about :22. The two bounds agree.

## 2. New finding (Claude, ARBITER): R21 also governs the EXIT leg

In the pinned source, the R21 check in `_rule_failures` is unconditional, so it applies to EXIT. In first-contact mode `run_mode_a` makes **one** EXIT attempt and then stops. An EXIT refused by R21 therefore leaves the position open (`ROUND_TRIP_INCOMPLETE`): an **incident** that needs a separate recovery release.

The EXIT proposal is created about **120 s (hold) + settle** after the BUY send. Settle takes about 1–11 s, depending on the `fill_wait_s = 5` re-reads. So **the EXIT proposal's second ≈ your BUY-approval second + 2 to 12 s.**

| BUY approved at | EXIT proposal lands at about | Time left for the EXIT approval |
| --- | --- | --- |
| :18–:25 | :20–:37 | about 23–40 s |
| :41 (Run 06's 26 s pace) | :43–:53 | about **7–17 s**: high risk |

**Operator-level remedy (no code, no gate change):**
- **Approve the BUY between :18 and :28.** With the proposal at about :15, that is about 3–13 s of review. The screen is predictable, so prepare from the checklist (§5) and only verify; you are not reading it fresh. If you cannot finish verifying by **:30**, **decline the BUY**. A clean NO_ENTRY is far better than an EXIT that will fall late in its minute.
- **Be primed for the EXIT.** During the 120 s hold, keep the window focused. When the EXIT screen appears, verify and paste the new token promptly. **Do not decline the EXIT.** Declining is itself an incident. If it lands late in a minute anyway, approve as fast as you safely can.

**Residual (disclosed):** if the EXIT is still refused (R21 or R4), Run 07 ends with an open paper position of about $10. That is classified as an incident and resolved only under a separate written recovery release (`mode_a recover`). **Codex:** please include this EXIT-timing interaction in the OFC-062 timing review. A durable fix (for example aligning or re-proposing the first-contact EXIT) would be engineering, and is not proposed or authorized here.

## 3. D13-07 release — sign separately

> **FOUNDER RELEASE — OFC-062 / Run 07 D13**
> Following Step F-07 PASS (2026-12-04T01:56:50Z) and conditional upon an immediate pre-START-07 feasibility PASS, I authorize one attended BTC/USD Alpaca Paper long-only limit IOC round-trip attempt for **Run 07** at implementation `feed27281feeb524b082d7e1fba2af626c9a34d3`, adopted digest `6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b` (D2R-07), D11R report `8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842`, the existing account-bound root and the Run 07 smoke prefix. Individual manual BUY and EXIT approvals, each with its own current token. No automatic orders, top-up, subsequent entry or unauthorized recovery. The aligned launch block's timing guard may abort before `mode_a` starts; **any ABORT or STOP consumes this release.** Stop after one round trip, refusal or unresolved incident. Single invocation. No rerun.
> Signed: __________ UTC: __________

## 4. Pre-START-07 release — sign separately

> **FOUNDER RELEASE — OFC-062 / Run 07 pre-START**
> I authorize one immediate authenticated read-only Alpaca Paper feasibility refresh for Run 07, BTC/USD only, at implementation `feed27281feeb524b082d7e1fba2af626c9a34d3`, profile OFC-014-B, 20 bp, against adopted digest `6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b`. GET only. No order or recovery authority.
> Signed: __________ UTC: __________

## 5. Execution: the OFC-058 §4c block, with one tightening

Use [OFC-058 §4c](OFC058_RUN06_CLOSURE_AND_RUN07_TIMING.md) unchanged, **except** replace its newest-folder line:

```powershell
    if ($Newest[0].Name -notlike 'mode_a_smoke_2026-12-04*') { throw 'STOP: newest mode_a folder is not the D15R-07 smoke.' }
```
with the exact Run 07 prefix:
```powershell
    if ($Newest[0].Name -cne 'mode_a_smoke_2026-12-04T015341Z_47ae11') { throw 'STOP: newest mode_a folder is not the D15R-07 smoke.' }
```

The block uses PreDur 2 and StartupSec 2 from this window and prints `ALIGN: launching pre-START at :7`.

**Operator timeline:**

| When | Action |
| --- | --- |
| Any time | Type `RUN07 RELEASED`, then `PRE-START RELEASED`, then the key and secret. The block waits, then launches at :07 |
| About :09 | `RUN03 FEASIBILITY PASS` prints. **Type `START` immediately** |
| :12–:14 | The guard prints the predicted proposal second. It aborts if that is outside [:05, :25] |
| About :15 | **BUY screen.** Verify: `ALPACA PAPER ORDERS`; `SIGNAL: NONE — OPERATIONAL TEST`; decision bar = the previous minute; about 0.00019 BTC; reservation about $10.21; `[HEADROOM] 20 bp; minimum send bid …`; digest `6e7a6204…`. **Copy the CONTROLS token, paste it, press Enter once, between :18 and :28.** Not verified by :30 → blank Enter (decline) |
| About 120 s later | **EXIT screen.** Verify EXIT, quantity about 0.00019 (post-fee), limit near the bid, digest. **Copy the new token, paste it, press Enter once, promptly.** Never reuse the BUY token |
| After | Stop at the final `mode_a` line |

## 6. Run 07 offline closure (same window, immediately after)

This is the OFC-041 §H block with the historical list extended to Run 06.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    $VerifierCommit = '5622777ae64c306da9ae6044c301d74f30a54ed1'
    $VerifierPath = 'experiments/sl-pt-001/state_collector/EAR-0025/ofc041_run06_closure_verifier.py'
    $VerifierSha = '4931e433c0798d84e0dd06c55efb75a003aceec62b976460b1daea72eed0ca48'
    $Tmp = Join-Path $HOME ('EAR-RUN07-VERIFY-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $Tmp | Out-Null
    $Verifier = Join-Path $Tmp 'run_verifier.py'
    git -C $Run06Repo fetch origin claude/ofc-040-reconstitution
    $Src = git -C $Run06Repo show "${VerifierCommit}:$VerifierPath" | Out-String
    if ($LASTEXITCODE -ne 0) { throw 'STOP: verifier commit not available.' }
    [IO.File]::WriteAllText($Verifier, $Src.TrimEnd("`r","`n").Replace("`r`n","`n") + "`n", (New-Object Text.UTF8Encoding $false))
    if ((Get-FileHash -LiteralPath $Verifier -Algorithm SHA256).Hash.ToLowerInvariant() -cne $VerifierSha) { throw 'STOP: verifier hash mismatch.' }
    $Hist = 'mode_a_run_2026-12-02T045215Z_7d753a,mode_a_run_2026-12-02T045837Z_bae419,mode_a_run_2026-12-03T033652Z_477526,mode_a_run_2026-12-03T034954Z_b5ef43,mode_a_run_2026-12-03T040008Z_9d8c1d,' + $Run06Folder
    & py -3.12 -I -B $Verifier --harness (Join-Path $Run06Repo 'harness') --root $Run06Root --report $Run06Report --digest $Run06Digest --historical $Hist
    $Code = $LASTEXITCODE
    Push-Location -LiteralPath (Join-Path $Run06Repo 'harness')
    try {
        $Status = @(& py -3.12 -B -m sl_pt_001i.binding status)
        if ($LASTEXITCODE -ne 0 -or -not ($Status -match 'authority held: no') -or
            -not ($Status -match ('registered root: ' + [regex]::Escape($Run06Root) + ';'))) { throw 'STOP: bound root or authority-lock release unverified.' }
    } finally { Pop-Location }
    'RUN07 OFFLINE: correct bound root; authority lock released'
    if ($Code -eq 2) { throw 'INCIDENT: preserve all evidence. No recovery, rerun or resend without a separate written release.' }
    if ($Code -ne 0) { throw 'STOP: Run 07 closure not established. Preserve all evidence.' }
}
```

The verifier's output labels still read "RUN06", because the pinned verifier is unchanged. Its prefix rule requires the D15R-07 smoke, which it now finds after the Run 06 folder.

## 7. Return

1. Both signed releases with their UTC times.
2. The `ALIGN`, `T pre-START launch`, `T START typed` and `T launch guard` lines.
3. The pre-START 14 PASS lines, the receipt, both FEASIBILITY lines and the digest.
4. The approximate wall-clock times at which you approved the BUY and the EXIT.
5. The final `mode_a` line (path redacted) and its manifest.
6. The §6 output.

Or return the first STOP or ABORTED line.
