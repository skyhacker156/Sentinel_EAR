# SL-PT-001 · OFC-009 · D13 attempt 01 record and attempt 02 handoff

**Participant:** Claude (Primary Operational Lead). **Activation: NONE.** Attempt 02 runs only after the new written release in §5.

**Unchanged:**

| Item | Value |
|---|---|
| Implementation | `1f157ece60dc231979ee00f596b97c7dc17f2cc7`. No implementation change. |
| Policy digest | `e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b` |
| State root | `%USERPROFILE%\sentinel_paper_3000` |
| Start cut-off | **2026-12-02T23:00:00Z** |

## 1. Attempt 01 record: NO_ENTRY, authorization gate held (founder-observed)

| Item | Value |
|---|---|
| Release | `D13_FOUNDER_RELEASE_RECORD.md` (Claude `548ef46dfea6c8e19906020219387f37482c3d57`) |
| Second feasibility check (pre-START) | PASS |
| Order authority | ACTIVE; binding PASS |
| BUY proposal | valid, rendered with its token |
| Founder input at `approve BUY? >` | `BUY`, **not** the proposal-specific `APPROVE <12 hex>` |
| Engine response | Treated it as a decline (`DECLINED`). The entry phase ended. No authorization was created. |
| Outcome | `NO_ENTRY`; SEND_INTENT 0; exposure FLAT; reconciliation failures 0; ambiguous 0; ledger halts 0; journal verified; authority lock released |
| Class | OBSERVED (founder). Block A1 (§3) turns these into locally recomputed outcomes before attempt 02. |

**Interpretation.** The token gate behaved as designed. An input that is not the exact token never authorizes an order, and it fails safe as a decline. This is **not a defect**, and the implementation stays as it is. The governance cost was one attempt.

**Recovery:** none needed. There is no exposure, nothing uncertain and no unresolved order.

## 2. What changes for attempt 02, and what does not

| Topic | Attempt 02 |
|---|---|
| Attempt 01 folder (`mode_a_run_*`) | **Kept unchanged.** Block A1 recomputes its manifest hashes and does not move, rename or edit anything. |
| The "no run folder" refusal (OFC-008 §3) | Replaced by: **exactly one** prior run folder, **verified clean** by A1 (NO_ENTRY, filled 0/0, zero SEND_INTENT and no order or authorization record anywhere in the account journal, FLAT, reconciliation clean). The live journal must still be **byte-identical** to attempt 01's snapshot. Any second prior run folder: STOP. |
| D15 evidence | A1 re-checks the three D15 artifact hashes from `D15_CLOSURE_RECORD.md`. The D15 snapshot must be a byte prefix of attempt 01's snapshot. |
| Feasibility | Step F (PASS 2026-12-02T04:49:18Z) stands as the pre-release check. **The pre-START probe in the block stays mandatory.** You may re-run block F under a fresh read-only release if you want a newer pre-release reading. |
| Token entry | See §4. **Type `APPROVE`, a space, and the 12 hex characters.** Never just `BUY` or `EXIT`. |
| Exposure caps, approvals, stop conditions T1–T8, no recovery clause, no subsequent entry | Unchanged |
| Engine across invocations | Each run builds a new proposal with a new id (its id hashes the creation time and the quote). Attempt 01's declined id cannot be reused. Offline simulation on the pinned engine (Claude, not independent): a NO_ENTRY invocation followed by a token-approved invocation gave `ROUND_TRIP_COMPLETED` with one BUY and one SELL. |

## 3. Block A1 · offline verification of attempt 01 (no credentials; no broker; GitHub read only)

The verifier is `ofc009_attempt1_verify.py`, sha256 `7d517404d47d31e44774e84af02b6d9c5cf35fd1af0963cb6363a5a038204315`. The attempt 02 block below runs it as its first step and **requires exit 0**. It writes a sanitized `D13A1_VERIFICATION_RETURN.json` plus its manifest to `%USERPROFILE%\EAR-D13A1V-<guid>`. These are published with the D13 evidence afterwards (§7).

**It checks:**
- **Folders:** one D15 smoke folder with unchanged hashes; exactly one run folder.
- **Attempt 01 artifacts:** its three hashes equal its manifest; the chain is recomputed.
- **Continuity:** D15 snapshot ⊂ attempt 01 snapshot = live journal.
- **Proposal and decline:** one PROPOSAL (BUY, OPERATIONAL_TEST, adopted digest, id equal to the canonical hash) and one DECLINED with the same id. The terminal shows the token. The typed input was not the token.
- **No orders:** zero SEND_INTENT, and no order, authorization, halt or refusal record in the **whole** journal.
- **Outcome:** binding PASS. Closure FLAT and operationally closed, with no reconciliation failure and no ambiguous order. `run_result` shows NO_ENTRY, filled 0/0, verified. The digest matches. The D11 report hash equals its manifest and attempt 01's recorded hash.

**Tested by Claude** on a simulated D15 plus attempt 01 built with the pinned code: 27/27 PASS.

## 4. Approval entry (the fix for attempt 01)

At `approve BUY? >` the engine expects **exactly** the text inside the quotes on the `[CONTROLS]` line. For example, if the screen shows:

```
[CONTROLS] type 'APPROVE 3f9c02ab7d14' to approve; anything else declines
```

then type `APPROVE 3f9c02ab7d14` (19 characters: the word APPROVE, one space, 12 hex) and press Enter.

**Rules for typing it:**
- **Don't** type `BUY`, `EXIT`, `yes` or `y`.
- **Don't** include the quotes.
- Lower-case hex as shown.
- **The time limit is the next UTC minute boundary.** If the clock in the header is past about :45 when the proposal appears, you may decline with Enter and let the run end NO_ENTRY. That would need another release, so if you can type it in time, take it.
- **Optional, in the Windows console:** select the token text with the mouse, **right-click** to copy, then **right-click** again at the prompt to paste. **Never press Ctrl+C** to copy: with no selection it interrupts the program.
- Each proposal has its **own** token, so the EXIT token is different. Read it fresh.

## 5. New written release for attempt 02 (for your approval; your words govern)

> "D13 attempt 02 released. One attended, governed BTC/USD paper round trip on the designated $3,000 Alpaca paper account under OFC-009 (Claude commit <sha>).
>
> Implementation 1f157ece60dc231979ee00f596b97c7dc17f2cc7; policy e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b; state root %USERPROFILE%\sentinel_paper_3000. Attempt 01 (NO_ENTRY, zero SEND_INTENT, FLAT) is preserved and must verify clean (block A1) before START.
>
> Step F PASS at 2026-12-02T04:49:18Z. The pre-START feasibility check remains mandatory. BUY limit ≥ 59,691.73.
>
> Individual manual approval of the BUY and of each EXIT, by typing its exact APPROVE token.
>
> Codex closed D15 but issued no separate D13 READY; independent post-execution reconciliation is deferred. I acknowledge the dynamic venue minimum risk and zero modeled exit-size headroom.
>
> No automatic orders. No live money. No subsequent entry. Any recovery operation requires separate authorization. Stop after the first round trip and preserve all evidence. Start before 2026-12-02T23:00Z."

## 6. Attempt 02 block (ORDER-CAPABLE; run only after the §5 release)

```powershell
# ORDER-CAPABLE. D13 ATTEMPT 02. Run alone, only after your written attempt-02 release.
& {
    $ErrorActionPreference = 'Stop'
    Set-Location -LiteralPath 'C:\Users\gosur\Sentinel_EAR'
    $Impl = '1f157ece60dc231979ee00f596b97c7dc17f2cc7'; $Tree = '283626bfb2f04bbd3648a37afb39dcaf36adf388'
    $Digest = 'e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b'
    $ProbeSha = 'f49c42bd86fab5f92722eadc146ebddb05a724ced515a19348ec77efc193ab12'
    $A1Sha = '7d517404d47d31e44774e84af02b6d9c5cf35fd1af0963cb6363a5a038204315'
    $Dir = 'experiments/sl-pt-001/state_collector/EAR-0025'
    if ([DateTime]::UtcNow -ge [DateTime]::Parse('2026-12-02T23:00:00Z').ToUniversalTime()) { throw 'STOP: past the 23:00Z start cut-off.' }
    if ((git rev-parse HEAD) -ne $Impl -or (git rev-parse 'HEAD^{tree}') -ne $Tree -or (git status --porcelain)) { throw 'STOP: clean pinned checkout required.' }

    # 0. gate chain and tools (GitHub only)
    git fetch origin founder/ear-0025-d11-evidence claude/ear-0025-bounded-closure codex/ear-0025-independent-closure
    if ($LASTEXITCODE -ne 0) { throw 'STOP: fetch failed.' }
    foreach ($P in @(@('a0cbbae20df90a16e7ff4d412052d16eb9bffe49', 'origin/codex/ear-0025-independent-closure'),
                     @('91d82fd45dbea3625965dbc5e1cbde5c184de342', 'origin/founder/ear-0025-d11-evidence'))) {
        git merge-base --is-ancestor $P[0] $P[1]; if ($LASTEXITCODE -ne 0) { throw "STOP: $($P[0]) not on $($P[1])." }
    }
    $Tmp = Join-Path ([IO.Path]::GetTempPath()) ('ofc009-' + [guid]::NewGuid().ToString('N')); New-Item -ItemType Directory $Tmp | Out-Null
    function Get-Tool([string]$Name, [string]$Sha) { $o = Join-Path $Tmp $Name; cmd /c "git show origin/claude/ear-0025-bounded-closure:$Dir/$Name > `"$o`""; if ((Get-FileHash $o -Algorithm SHA256).Hash.ToLower() -ne $Sha) { throw "STOP: $Name bytes differ." }; $o }
    $Probe = Get-Tool 'ofc005_venue_minimum_probe.py' $ProbeSha
    $A1 = Get-Tool 'ofc009_attempt1_verify.py' $A1Sha
    $o = Join-Path $Tmp 'cr.md'; cmd /c "git show origin/claude/ear-0025-bounded-closure:$Dir/D15_CLOSURE_RECORD.md > `"$o`" 2>nul"
    if (-not (Test-Path $o) -or -not ([IO.File]::ReadAllText($o)).Contains('D15 CLOSED')) { throw 'STOP: D15 closure record missing.' }
    if ((Read-Host 'Type ATTEMPT 02 RELEASED IN WRITING to confirm your separate written release') -ne 'ATTEMPT 02 RELEASED IN WRITING') { throw 'ABORTED: no attempt-02 release.' }

    # 0b. private report; offline verification of attempt 01 (required PASS)
    if (-not $ReportPath -or -not (Test-Path -LiteralPath $ReportPath)) { $script:ReportPath = (Read-Host 'Path of the ACCEPTED private preflight_report.json').Trim('"') }
    $Rp = (Resolve-Path -LiteralPath $ReportPath).Path
    $StateRoot = Join-Path $HOME 'sentinel_paper_3000'
    $script:D13A1Out = Join-Path $HOME ('EAR-D13A1V-' + [guid]::NewGuid().ToString('N'))
    & py -3.12 -I -B $A1 --harness (Join-Path (Get-Location).Path 'harness') --state-root $StateRoot --report $Rp --digest $Digest --out $script:D13A1Out
    if ($LASTEXITCODE -ne 0) { throw "STOP: attempt 01 did not verify clean (exit $LASTEXITCODE). Preserve everything; report." }
    $Prior = @(Get-ChildItem -LiteralPath $StateRoot -Directory -Filter 'mode_a_run_*')
    if ($Prior.Count -ne 1) { throw 'STOP: expected exactly one prior run folder.' }
    $PriorName = $Prior[0].Name; "attempt 01 preserved and verified: $PriorName"

    Set-Location -LiteralPath '.\harness'
    $St0 = (& py -3.12 -B -m sl_pt_001i.binding status | Out-String); "binding before: $St0"
    if ($St0 -notmatch [regex]::Escape("registered root: $StateRoot") -or $St0 -notmatch 'authority held: no') { throw 'STOP: state root not registered here, or authority held.' }

    try {
        foreach ($Item in @(@{ N = 'APCA_API_KEY_ID'; P = 'Alpaca PAPER key ID (3000 USD account)' },
                            @{ N = 'APCA_API_SECRET_KEY'; P = 'Alpaca PAPER secret' })) {
            $Sec = Read-Host $Item.P -AsSecureString; $B = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($Sec)
            try { [Environment]::SetEnvironmentVariable($Item.N, [Runtime.InteropServices.Marshal]::PtrToStringBSTR($B), 'Process') }
            finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($B); $Sec.Dispose() }
        }
        # D13-1  mandatory feasibility check immediately before START (read-only)
        & py -3.12 -I -B $Probe --preflight-report $Rp --adopt-policy-digest $Digest
        if ($LASTEXITCODE -ne 0) { throw "STOP: probe exit $LASTEXITCODE. Attempt 02 NOT started; nothing sent." }
        ''
        'APPROVAL ENTRY: at "approve BUY? >" type exactly APPROVE<space><12 hex> from the [CONTROLS] line (no quotes). Not BUY.'
        if ((Read-Host 'PROBE PASS. Type START to begin the attended round trip (anything else stops)') -ne 'START') { throw 'ABORTED before the run; nothing sent.' }
        # D13-2  the ONLY order-capable command
        & py -3.12 -B -m sl_pt_001i.mode_a run --preflight-report $Rp --adopt-policy-digest $Digest --journal-dir $StateRoot --live --paper-orders-authorized
        $Exit = $LASTEXITCODE
    } finally { Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue }

    # D13-3  result (read-only; never an automatic re-run)
    $F = @(Get-ChildItem -LiteralPath $StateRoot -Directory -Filter 'mode_a_run_*' | Where-Object { $_.Name -ne $PriorName })
    if ($Exit -ne 0 -or $F.Count -ne 1) { throw "STOP: run exit $Exit, new run folders $($F.Count). Preserve $StateRoot; report. No re-run without a separate authorization." }
    if (-not (Test-Path -LiteralPath (Join-Path $StateRoot $PriorName))) { throw 'STOP: attempt 01 folder missing.' }
    $Res = Get-Content (Join-Path $F[0].FullName 'run_result.json') -Raw | ConvertFrom-Json
    $Types = @($Res.journal_types); $C = $Res.closure
    $St1 = (& py -3.12 -B -m sl_pt_001i.binding status | Out-String)
    Set-Location -LiteralPath '..'
    "D13 RESULT (attempt 02): milestone $($Res.milestone)  sequence $($C.execution_sequence)  exposure $($C.exposure_state)  operationally_closed $($C.operationally_closed)  reconciliation_failures $(@($C.reconciliation_failures).Count)  ambiguous $(@($C.ambiguous).Count)  entry_attempts $($Res.entry_attempts)  exit_attempts $($Res.exit_attempts)  journal_verified $($Res.journal_verified)  UTC $([DateTime]::UtcNow.ToString('s'))Z"
    "counts (whole journal): SEND_INTENT $(@($Types | ? { $_ -eq 'SEND_INTENT' }).Count)  TERMINAL $(@($Types | ? { $_ -eq 'TERMINAL' }).Count)  AUTHORIZATION_KILLED $(@($Types | ? { $_ -eq 'AUTHORIZATION_KILLED' }).Count)  AMBIGUOUS $(@($Types | ? { $_ -eq 'AMBIGUOUS' }).Count)  LEDGER_HALT $(@($Types | ? { $_ -eq 'LEDGER_HALT' }).Count)  authority-lock: $(if ($St1 -match 'authority held: no') {'released'} else {'HELD'})"
    "attempt 01 verification return (sanitized, unpublished): $script:D13A1Out"
    if ($Res.milestone -eq 'ROUND_TRIP_COMPLETED' -and $C.execution_sequence -eq 'COMPLETED_EXACT_FLAT' -and $C.operationally_closed -eq 'yes' -and @($C.reconciliation_failures).Count -eq 0 -and $Res.journal_verified -eq $true) {
        'D13 OPERATIONALLY COMPLETE. Accounting final: no (fee posting). Independent reconciliation: DEFERRED. NO FURTHER ENTRY IS AUTHORIZED: do not run mode_a again.'
    } else { 'D13 STOP: see OFC-006 section 7. Preserve everything; report the lines above.' }
}
```

**During the run:**
- The checklist from OFC-008 §5 applies unchanged: BUY limit ≥ 59,691.73, q 0.000016803, the caps, the SIGNAL line, the digest, the RECONCILE line. Then the EXIT checks: quantity equal to held, limit about at the bid, no new exposure.
- Paste me the probe lines, and if you can, the BUY proposal block.
- Stop conditions T1–T8 (OFC-006 §7) are unchanged.

**If attempt 02 also ends `NO_ENTRY`:** stop. A third attempt needs a new release.

## 7. After the run (unchanged, with one addition)

1. Return the three result lines.
2. Run OFC-006 §9: H-1 (export plus sanitizer) uses the **last** run folder. Its journal snapshot covers D15, attempt 01 and attempt 02.
3. In H-2, also copy `D13A1_VERIFICATION_RETURN.json` and `SHA256SUMS_D13A1.txt` from `%USERPROFILE%\EAR-D13A1V-<guid>` into `founder_evidence`, and `git add` them with the D13 export. H-2's check for "unexpected staged files" then needs to expect 4 files. I'll give you the exact amended H-2 when you report the result.
4. Claude records the outcome as **founder-observed operational closure**. Accounting final: **no**. Independent reconciliation: **DEFERRED**. **Stop after the first round trip.**
