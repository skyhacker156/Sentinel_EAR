# SL-PT-001 · OFC-008 · FIRST CONTACT: final D13 founder handoff

**Participant:** Claude (Primary Operational Lead). **Activation: NONE.**
- **Step F** runs only on your separate read-only release.
- **Step D13** runs only on your separate written D13 release.

**Fixed for this handoff:**

| Item | Value |
|---|---|
| Implementation | `1f157ece60dc231979ee00f596b97c7dc17f2cc7`. **Unchanged.** |
| Policy digest | `e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b` |
| State root | `%USERPROFILE%\sentinel_paper_3000` |
| Hard start cut-off | **2026-12-02T23:00:00Z** (Dec 2, 6:00 pm EST) |

## 0. Standing evidence

| Gate | Reference |
|---|---|
| D2 adopted | founder `cc71b5ddcd061d2ce0a3781ee4c14769ac2f99fa` |
| D15 closed | founder verification `91d82fd45dbea3625965dbc5e1cbde5c184de342`; Codex `a0cbbae20df90a16e7ff4d412052d16eb9bffe49`; `D15_CLOSURE_RECORD.md` on this branch |
| D13 procedure review | Codex `ea698d1d0019ff87fcd24d79e40e16cab3e8f9d0`: **HOLD**, with two listed blockers. (1) D15 acceptance and closure: **resolved** (`a0cbbae`, closure record). (2) Refreshed read-only venue feasibility within the window: **open, until step F passes**. |
| Codex READY on D13 | **None issued.** OFC-008 released Codex from the immediate assignment. Releasing D13 without a Codex READY is **your explicit decision**, so the release text below states it. It is not silent. |
| Post-execution independent reconciliation | **Deferred** to Codex when available. Nothing in D13 counts as independent reconciliation. |

## 1. Sequence

| # | Act | Owner | Gate |
|---|---|---|---|
| 1 | Release step F, read-only (text in §2) | Founder | written |
| 2 | Run block F → return the probe lines | Founder | — |
| 3 | Check the probe lines → **GO** or **NO-GO** for D13 | Claude | — |
| 4 | Written D13 release (text in §4) | Founder | written |
| 5 | Run the D13 block. It runs the probe **again** before `START`. BUY and EXIT approved individually. | Founder (Claude guides from the pasted output) | — |
| 6 | Return the `D13 RESULT` lines; then the stage H export (OFC-006 §9) | Founder | — |
| 7 | Record the outcome; **stop after the first round trip** | Claude | — |

## 2. Step F: refreshed venue feasibility (READ-ONLY)

**Suggested release** (your words govern):

> "Feasibility check released: one read-only run of ofc005_venue_minimum_probe.py (sha256 f49c42bd…ab12) against the $3,000 Alpaca paper account, policy digest e4f5a774…602b. GET requests only. No orders. D13 not authorized."

Run **OFC-006B §4, block F**, unchanged. The block is at Claude `6428154266ffb65eae33dd04edf06c2af06c819f`. It does the following:
1. Checks the pin and the cut-off.
2. Fetches the probe and checks its sha256.
3. Asks for your credentials. They stay in the process only and are cleared afterwards.
4. Makes two GET requests: the BTC/USD asset, and the keyless quote.
5. Prints `FEASIBILITY PASS`, or STOPs.

**GO for D13 requires all PASS:**
- asset active and tradable;
- venue minimum `0.00001676`, and increments `0.000000001`;
- post-fee holding sellable;
- **q × L ≥ $1.003**, which means a limit of at least **59,691.73**;
- before the cut-off.

**NO-GO cases:**
- **Price below the floor:** wait and re-run block F under the same release.
- **Minimum or increments changed:** repeat D11. That gives a new digest, so D2, D15 and D13 all have to be done again.

## 3. D13 block (ORDER-CAPABLE; NOT AUTHORIZED until your written D13 release)

**Compared with OFC-006 §5, it now:**
- checks the Codex commits and the founder D15 return by fixed hash, instead of asking you to paste them;
- asks you to confirm that step F passed.

**Kept unchanged:**
- the **second probe before `START`**;
- every stop condition;
- the single order-capable command.

```powershell
# ORDER-CAPABLE. Run alone, only after step F PASS and your separate written D13 release.
& {
    $ErrorActionPreference = 'Stop'
    Set-Location -LiteralPath 'C:\Users\gosur\Sentinel_EAR'
    $Impl = '1f157ece60dc231979ee00f596b97c7dc17f2cc7'; $Tree = '283626bfb2f04bbd3648a37afb39dcaf36adf388'
    $Digest = 'e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b'
    $ProbeSha = 'f49c42bd86fab5f92722eadc146ebddb05a724ced515a19348ec77efc193ab12'
    $Dir = 'experiments/sl-pt-001/state_collector/EAR-0025'
    if ([DateTime]::UtcNow -ge [DateTime]::Parse('2026-12-02T23:00:00Z').ToUniversalTime()) { throw 'STOP: past the 23:00Z start cut-off. Do not start D13.' }
    if ((git rev-parse HEAD) -ne $Impl -or (git rev-parse 'HEAD^{tree}') -ne $Tree -or (git status --porcelain)) { throw 'STOP: clean pinned checkout required.' }

    # 0. gate chain (GitHub only)
    git fetch origin founder/ear-0025-d11-evidence claude/ear-0025-bounded-closure codex/ear-0025-independent-closure
    if ($LASTEXITCODE -ne 0) { throw 'STOP: fetch failed.' }
    foreach ($P in @(@('a0cbbae20df90a16e7ff4d412052d16eb9bffe49', 'origin/codex/ear-0025-independent-closure'),
                     @('ea698d1d0019ff87fcd24d79e40e16cab3e8f9d0', 'origin/codex/ear-0025-independent-closure'),
                     @('91d82fd45dbea3625965dbc5e1cbde5c184de342', 'origin/founder/ear-0025-d11-evidence'))) {
        git merge-base --is-ancestor $P[0] $P[1]; if ($LASTEXITCODE -ne 0) { throw "STOP: $($P[0]) not on $($P[1])." }
    }
    $Tmp = Join-Path ([IO.Path]::GetTempPath()) ('ofc008-' + [guid]::NewGuid().ToString('N')); New-Item -ItemType Directory $Tmp | Out-Null
    function Show-Remote([string]$Ref, [string]$Path) { $o = Join-Path $Tmp ([guid]::NewGuid().ToString('N')); cmd /c "git show ${Ref}:$Path > `"$o`" 2>nul"; if (Test-Path $o) { [IO.File]::ReadAllText($o) } else { '' } }
    $D2 = Show-Remote 'origin/founder/ear-0025-d11-evidence' "$Dir/founder_evidence/D2_FOUNDER_DECISION_SIGNED.md"
    if (-not $D2.Contains('(SIGNED)') -or -not $D2.Contains("Policy digest | ``$Digest``")) { throw 'STOP: no published signed D2 for this digest.' }
    if (-not (Show-Remote 'origin/claude/ear-0025-bounded-closure' "$Dir/D15_CLOSURE_RECORD.md").Contains('D15 CLOSED')) { throw 'STOP: D15 closure record missing.' }
    if (-not (Show-Remote 'origin/founder/ear-0025-d11-evidence' "$Dir/founder_evidence/D15_VERIFICATION_RETURN.json").Contains('"verdict": "D15 EVIDENCE VERIFIED"')) { throw 'STOP: founder D15 verification return missing.' }
    if ((Read-Host 'Type FEASIBILITY PASSED if step F printed FEASIBILITY PASS today') -ne 'FEASIBILITY PASSED') { throw 'ABORTED: run step F first.' }
    if ((Read-Host 'Type D13 RELEASED IN WRITING to confirm your separate written release') -ne 'D13 RELEASED IN WRITING') { throw 'ABORTED: no D13 release.' }

    # 0b. private report, state root, D15 smoke, no prior run
    if (-not $ReportPath -or -not (Test-Path -LiteralPath $ReportPath)) { $script:ReportPath = (Read-Host 'Path of the ACCEPTED private preflight_report.json').Trim('"') }
    $Rp = (Resolve-Path -LiteralPath $ReportPath).Path
    $Entry = @(Get-Content -LiteralPath (Join-Path (Split-Path $Rp) 'SHA256SUMS.txt') | Where-Object { $_ -match '^[0-9a-f]{64}\s+preflight_report\.json$' })
    $RepSha = (Get-FileHash -LiteralPath $Rp -Algorithm SHA256).Hash.ToLower()
    if ($Entry.Count -ne 1 -or $RepSha -ne ($Entry[0] -split '\s+')[0]) { throw 'STOP: report manifest mismatch.' }
    $StateRoot = Join-Path $HOME 'sentinel_paper_3000'
    $Smoke = @(Get-ChildItem -LiteralPath $StateRoot -Directory -Filter 'mode_a_smoke_*' -ErrorAction SilentlyContinue)
    if ($Smoke.Count -ne 1 -or $Smoke[0].Name -ne 'mode_a_smoke_2026-12-02T042615Z_733179') { throw 'STOP: the state root does not hold exactly the closed D15 smoke folder.' }
    if (@(Get-ChildItem -LiteralPath $StateRoot -Directory -Filter 'mode_a_run_*' -ErrorAction SilentlyContinue).Count -ne 0) { throw 'STOP: a D13 run folder already exists. A re-run is recovery only (OFC-006 section 8).' }
    $Probe = Join-Path $Tmp 'ofc005_venue_minimum_probe.py'
    cmd /c "git show origin/claude/ear-0025-bounded-closure:$Dir/ofc005_venue_minimum_probe.py > `"$Probe`""
    if ((Get-FileHash $Probe -Algorithm SHA256).Hash.ToLower() -ne $ProbeSha) { throw 'STOP: probe bytes differ.' }

    Set-Location -LiteralPath '.\harness'
    $St0 = (& py -3.12 -B -m sl_pt_001i.binding status | Out-String); "binding before: $St0"
    if ($St0 -notmatch [regex]::Escape("registered root: $StateRoot") -or $St0 -notmatch 'authority held: no') { throw 'STOP: state root not registered here, or authority held.' }
    $Start = Get-Date

    try {
        foreach ($Item in @(@{ N = 'APCA_API_KEY_ID'; P = 'Alpaca PAPER key ID (3000 USD account)' },
                            @{ N = 'APCA_API_SECRET_KEY'; P = 'Alpaca PAPER secret' })) {
            $Sec = Read-Host $Item.P -AsSecureString; $B = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($Sec)
            try { [Environment]::SetEnvironmentVariable($Item.N, [Runtime.InteropServices.Marshal]::PtrToStringBSTR($B), 'Process') }
            finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($B); $Sec.Dispose() }
        }
        # D13-1  SECOND feasibility check, immediately before START (preserved; read-only)
        & py -3.12 -I -B $Probe --preflight-report $Rp --adopt-policy-digest $Digest
        if ($LASTEXITCODE -ne 0) { throw "STOP: probe exit $LASTEXITCODE. D13 NOT started; nothing sent." }
        if ((Read-Host 'PROBE PASS. Type START to begin the attended round trip (anything else stops)') -ne 'START') { throw 'ABORTED before the run; nothing sent.' }
        # D13-2  the ONLY order-capable command
        & py -3.12 -B -m sl_pt_001i.mode_a run --preflight-report $Rp --adopt-policy-digest $Digest --journal-dir $StateRoot --live --paper-orders-authorized
        $Exit = $LASTEXITCODE
    } finally { Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue }

    # D13-3  result (read-only; never an automatic re-run)
    $F = @(Get-ChildItem -LiteralPath $StateRoot -Directory -Filter 'mode_a_run_*' | Where-Object { $_.CreationTime -ge $Start })
    if ($Exit -ne 0 -or $F.Count -ne 1) { throw "STOP: run exit $Exit, run folders $($F.Count). Preserve $StateRoot; report. Do not re-run without the recovery clause." }
    $Res = Get-Content (Join-Path $F[0].FullName 'run_result.json') -Raw | ConvertFrom-Json
    $Types = @($Res.journal_types); $C = $Res.closure
    $St1 = (& py -3.12 -B -m sl_pt_001i.binding status | Out-String)
    Set-Location -LiteralPath '..'
    "D13 RESULT: milestone $($Res.milestone)  sequence $($C.execution_sequence)  exposure $($C.exposure_state)  operationally_closed $($C.operationally_closed)  reconciliation_failures $(@($C.reconciliation_failures).Count)  ambiguous $(@($C.ambiguous).Count)  entry_attempts $($Res.entry_attempts)  exit_attempts $($Res.exit_attempts)  journal_verified $($Res.journal_verified)  UTC $([DateTime]::UtcNow.ToString('s'))Z"
    "counts: SEND_INTENT $(@($Types | ? { $_ -eq 'SEND_INTENT' }).Count)  TERMINAL $(@($Types | ? { $_ -eq 'TERMINAL' }).Count)  AUTHORIZATION_KILLED $(@($Types | ? { $_ -eq 'AUTHORIZATION_KILLED' }).Count)  AMBIGUOUS $(@($Types | ? { $_ -eq 'AMBIGUOUS' }).Count)  LEDGER_HALT $(@($Types | ? { $_ -eq 'LEDGER_HALT' }).Count)  authority-lock: $(if ($St1 -match 'authority held: no') {'released'} else {'HELD'})"
    if ($Res.milestone -eq 'ROUND_TRIP_COMPLETED' -and $C.execution_sequence -eq 'COMPLETED_EXACT_FLAT' -and $C.operationally_closed -eq 'yes' -and @($C.reconciliation_failures).Count -eq 0 -and $Res.journal_verified -eq $true) {
        'D13 OPERATIONALLY COMPLETE. Accounting final: no (fee posting). Independent reconciliation: DEFERRED. NO FURTHER ENTRY IS AUTHORIZED: do not run mode_a again.'
    } else { 'D13 STOP: see OFC-006 section 7. Preserve everything; report the two lines above.' }
}
```

## 4. Written D13 release (present only after step F is GO; your words govern)

> "D13 released. One attended Mode A round trip on the $3,000 Alpaca paper account, BTC/USD, long-only IOC limit orders, policy digest e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b, state root %USERPROFILE%\sentinel_paper_3000, procedure OFC-008 at Claude commit <sha>.
>
> I individually approve the BUY and each EXIT by typing its token, and only if its checklist holds. The BUY limit must be ≥ 59,691.73.
>
> Basis: D15 closed (Codex a0cbbae). The Codex D13 review ea698d1 was a HOLD. Its D15 blocker is resolved, and its feasibility blocker is resolved by step F at <UTC>. **I release D13 without a separate Codex READY.** Independent post-execution reconciliation is deferred to Codex.
>
> Recovery clause: one re-run of the same command, solely to exit or resolve an open or uncertain position, declining every BUY proposal.
>
> No subsequent entry. Start before 2026-12-02T23:00Z."

If you leave out the recovery clause, any open position after the run is STOP-and-report.

## 5. During the run: what you see and do

The full table is in OFC-006 §6. In short:

| # | Screen | You |
|---|---|---|
| 1 | Two confirmations: `FEASIBILITY PASSED`, then `D13 RELEASED IN WRITING` | Type them |
| 2 | `binding before: … sentinel_paper_3000 … authority held: no`, credentials, probe lines → `PROBE PASS` | Check the probe lines as in step F |
| 3 | `Type START` | `START` |
| 4 | **BUY proposal**, then `approve BUY? >` | Check the BUY rules below. If all hold, type the exact `APPROVE <12 hex>` **before the UTC minute turns**. Otherwise press Enter, which declines. |
| 5 | Fill render (`held 0.000016803 BTC`), then a 120 s hold with no prompt | Wait |
| 6 | **EXIT proposal**, then `approve EXIT? >` | Check the EXIT rules below; type the **new** token |
| 7 | `[CLOSURE] operational: yes (FLAT)` → `ROUND_TRIP_COMPLETED folder=…` → `D13 RESULT`, `counts`, `D13 OPERATIONALLY COMPLETE` | **Paste those three lines to me** |

**Approve the BUY only if all of these hold:**
- the line reads `BUY 0.000016803 BTC/USD @ limit L`, with **L ≥ 59691.73**;
- the reservation is about $1.01–$1.02;
- the R7 cap shows $150 and the R8 cap $300;
- the line `SIGNAL: NONE — OPERATIONAL TEST` is there;
- the digest is `e4f5…602b`;
- the `[RECONCILE]` line shows AMBIGUOUS 0, open reservations 0, halted: no.

**Approve the EXIT only if all of these hold:**
- the quantity equals `[POSITION] held` (normally 0.000016803);
- the limit is about at the bid;
- the screen says `reduces held BTC … no new exposure`.

**Never:**
- type a token you didn't just read;
- press Ctrl+C or close the window while an order is in flight;
- trade in the Alpaca dashboard;
- run `mode_a` again after `ROUND_TRIP_COMPLETED`.

**Stop conditions and recovery:**
- Stop conditions T1–T8: OFC-006 §7, unchanged.
- Recovery F1–F6: OFC-006 §8. This includes the intraday BTC-fee case, which is recovered by the one re-run allowed under the release clause.

## 6. After the run

1. **Return** the three lines from step 7.
2. **Export.** Run OFC-006 §9, H-1 then H-2:
   - `export_round_trip_evidence.py` sha `bb36ecb6…`;
   - sanitizer sha `5903dbad…`;
   - Tier 1 only, unless you approve Tier 2;
   - published to `founder/ear-0025-d13-evidence`.
3. **Claude records** the outcome as **founder-observed operational closure**:
   - accounting final: **no**, pending the end-of-day fee posting and its L-2 check;
   - **independent reconciliation: DEFERRED** to Codex.
4. **Stop.** There is no further entry authority, and no further D13 command will be prepared.
