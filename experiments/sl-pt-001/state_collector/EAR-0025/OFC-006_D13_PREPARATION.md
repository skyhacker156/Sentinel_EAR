# SL-PT-001 · OFC-006 · D13 preparation: the first governed BTC/USD paper round trip

**Participant:** Claude (Operational Lead). **Activation: NONE. D13 is NOT authorized.**

This package prepares commands only. **Nothing here may be run until:**
1. Codex accepts D15.
2. Codex returns READY on this procedure.
3. You release D13 separately, in writing.

| Item | Value |
|---|---|
| Implementation pin | `1f157ece60dc231979ee00f596b97c7dc17f2cc7` (tree `283626bfb2f04bbd3648a37afb39dcaf36adf388`). **Unchanged.** No implementation code was changed. |
| Adopted policy | `e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b` |
| State root | `%USERPROFILE%\sentinel_paper_3000` (the account-bound root registered at D15). Preserved; no handover. |

## 1. Gate status at the time of writing

| Gate | Status | Evidence |
|---|---|---|
| D2 | **ADOPTED** (founder) | `founder/ear-0025-d11-evidence` @ `cc71b5ddcd061d2ce0a3781ee4c14769ac2f99fa`. See the note below this table. |
| D15 execution return | **NOT RECEIVED** | No D15 return was in the dispatch. None is on any branch (refs checked 2026-12-02 ≈04:40Z). |
| D15 Codex acceptance | **NOT RECEIVED** | — |
| D15 closure record (Claude) | **NOT RECORDED.** Per OFC-006 it is written only after Codex accepts. | It will be `D15_CLOSURE_RECORD.md` on this branch, carrying the line `D15 CLOSED`. The D13 block checks for it. |
| D13 procedure (this file) | Prepared; awaiting Codex review | — |
| D13 | **NOT AUTHORIZED** | — |

**D2 verification** (VERIFIED by Claude against the published bytes):
- **Signed file:** `D2_FOUNDER_DECISION_SIGNED.md`, sha256 `8e8111bdc7122dba76c75b84252f201d424b0645affd56eb7b773023e656cabc`. It equals `SHA256SUMS_D2.txt`.
- **Changes from the populated record** (sha `0e885a53…`): exactly the four expected ones — the title, the status line, three ticked boxes, and the signature line `Patrick Sullivan … 2026-12-02T04:23:53Z`.
- **Unchanged:** the unsigned record and the original manifest.
- **Commit message:** your own wording rather than the D2-2 template. The content is identical, so this does not matter.

## 2. Path to D13 (nothing may be skipped)

| # | Step | Owner |
|---|---|---|
| 1 | D15 block → return the `D15 PASS:` and `journal types:` lines (or the STOP line) | Founder |
| 2 | Independent D15 acceptance (OFC-006 Codex 1–3) | Codex |
| 3 | `D15_CLOSURE_RECORD.md` (`D15 CLOSED`), published on `claude/ear-0025-bounded-closure` | Claude |
| 4 | Review of this procedure → **READY FOR SEPARATE FOUNDER D13 RELEASE** or HOLD | Codex |
| 5 | Methodological review (operational governance experiment, not a profitability test) | Gemini |
| 6 | **Written D13 release** (suggested text in §4) | Founder |
| 7 | D13 block (§5), started **before 2026-12-02T23:00Z** (Dec 2, 6:00 pm EST) | Founder |
| 8 | Stage H export (§9) → `founder/ear-0025-d13-evidence` | Founder |
| 9 | Independent reconstruction of the round trip | Codex |

**If the window is lost**, repeat D11. That gives a new digest, a new D2, a new D15 and a new D13 release.

## 3. What the engine will do (pinned code; for your review and Codex's)

From `operational.run_mode_a` and `lifecycle.Engine` at the pin:

| Phase | Behaviour |
|---|---|
| Start | Before any proposal: account binding check; resume from the D15 journal (killing any restored ACTIVE authorization); broker resync with L-1..L-3 reconciliation. Any failure refuses the run before a proposal. |
| BUY | One proposal at a time. The size is always 0.000016803 BTC. The limit is ceil(ask) on the grid; IOC. **You type `APPROVE <12 hex>`. Anything else declines, and a decline ends the entry phase** (`NO_ENTRY`). At most **3** BUY proposals per invocation (an IOC that expires unfilled, or an approval refused at send, leads to the next one). Never more than one filled entry. |
| Gates at send | Authorization unexpired (90 s); decision bar not superseded (R21); quote ≤ 15 s (R4); limit within 1% band (R5); R6/R7 ($150)/R8 ($300)/R12 ($2,700)/R19 caps/R20 ($15); exact flat; last reconciliation passed; broker state equals ledger; send ≤ 10 s after the intent; first-byte send gate. **Any failure kills the authorization with nothing sent.** |
| Hold | 120 s automatic wait after a filled BUY. **The hold authorizes nothing.** |
| EXIT | Sells the whole ledger holding; limit floor(bid); IOC. **Each EXIT needs its own `APPROVE`.** A decline or a refusal does **not** end the exit phase: a new EXIT proposal follows about 30 s later, up to 10 per invocation. |
| Uncertainty | Transport uncertainty after a byte → AMBIGUOUS. The reservation is held; the order is queried by COID only, never resent. Absence never releases it. |
| End | `CLOSURE` with reconciliation, then the milestone, then artefacts (`run_result.json`, `run_terminal.txt`, `journal_snapshot.jsonl`) in a new `mode_a_run_*` folder. |

**Effective approval window: shorter than the displayed 90 s** (COMPUTED from `LiveMarket.bar_t` and R21). The decision bar is the latest *completed* 1-minute bar. It is superseded at the next UTC minute boundary, once that bar is published. In practice, type the token **before the UTC clock reaches the next whole minute** after the proposal render. A proposal rendered at :50 leaves about 10 s. A late approval is refused with nothing sent, and the next proposal arrives as attempt 2 or 3.

## 4. Suggested D13 release text (your words govern)

> "D13 released: one attended Mode A round trip on the $3,000 Alpaca paper account, BTC/USD, policy digest e4f5a774…602b, state root %USERPROFILE%\sentinel_paper_3000, procedure OFC-006 at Claude commit <sha> as reviewed by Codex <sha>. Individual approval of the BUY and of each EXIT. Recovery clause: one re-run of the same command solely to exit or resolve an open or uncertain position, declining any BUY proposal. No subsequent entry. Start before 2026-12-02T23:00Z."

Without a recovery clause, any open position after the run is a STOP-and-report. Nothing more is executed.

## 5. D13 block: ORDER-CAPABLE, NOT AUTHORIZED; run only after steps 1–6

Use one Windows PowerShell 5.1 window: the same machine and Windows user as D11 and D15, with `$ReportPath` still set (otherwise the block asks for it).

```powershell
# ORDER-CAPABLE. NOT AUTHORIZED BY OFC-006. Run alone, after Codex D15 acceptance, Claude's D15 closure record,
# Codex READY on OFC-006, and your written D13 release.
& {
    $ErrorActionPreference = 'Stop'
    Set-Location -LiteralPath 'C:\Users\gosur\Sentinel_EAR'
    $Impl = '1f157ece60dc231979ee00f596b97c7dc17f2cc7'; $Tree = '283626bfb2f04bbd3648a37afb39dcaf36adf388'
    $Digest = 'e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b'
    $ProbeSha = 'f49c42bd86fab5f92722eadc146ebddb05a724ced515a19348ec77efc193ab12'
    $Dir = 'experiments/sl-pt-001/state_collector/EAR-0025'
    $Cutoff = [DateTime]::Parse('2026-12-02T23:00:00Z').ToUniversalTime()
    if ([DateTime]::UtcNow -ge $Cutoff) { throw 'STOP: past the 23:00Z start cut-off. Do not start D13.' }
    if ((git rev-parse HEAD) -ne $Impl -or (git rev-parse 'HEAD^{tree}') -ne $Tree -or (git status --porcelain)) { throw 'STOP: clean pinned checkout required.' }

    # 0. the gate chain, from GitHub
    git fetch origin founder/ear-0025-d11-evidence claude/ear-0025-bounded-closure codex/ear-0025-independent-closure
    if ($LASTEXITCODE -ne 0) { throw 'STOP: fetch failed.' }
    $Tmp = Join-Path ([IO.Path]::GetTempPath()) ('ofc006-' + [guid]::NewGuid().ToString('N')); New-Item -ItemType Directory $Tmp | Out-Null
    function Show-Remote([string]$Ref, [string]$Path) { $o = Join-Path $Tmp ([guid]::NewGuid().ToString('N')); cmd /c "git show ${Ref}:$Path > `"$o`" 2>nul"; if (Test-Path $o) { [IO.File]::ReadAllText($o) } else { '' } }
    $D2 = Show-Remote 'origin/founder/ear-0025-d11-evidence' "$Dir/founder_evidence/D2_FOUNDER_DECISION_SIGNED.md"
    if (-not $D2.Contains('(SIGNED)') -or -not $D2.Contains("Policy digest | ``$Digest``")) { throw 'STOP: no published signed D2 for this digest.' }
    $D15 = Show-Remote 'origin/claude/ear-0025-bounded-closure' "$Dir/D15_CLOSURE_RECORD.md"
    if (-not $D15.Contains('D15 CLOSED')) { throw 'STOP: D15 closure not recorded (needs Codex acceptance first).' }
    foreach ($Q in 'Codex commit ACCEPTING D15', 'Codex commit returning READY on OFC-006') {
        $C = (Read-Host $Q).Trim()
        if ($C -notmatch '^[0-9a-f]{40}$') { throw "STOP: not a full commit id: $Q" }
        git merge-base --is-ancestor $C origin/codex/ear-0025-independent-closure
        if ($LASTEXITCODE -ne 0) { throw "STOP: $C is not on the Codex branch." }
    }
    if ((Read-Host 'Type D13 RELEASED IN WRITING to confirm your separate written release') -ne 'D13 RELEASED IN WRITING') { throw 'ABORTED: no D13 release.' }

    # 0b. private report and state root
    if (-not $ReportPath -or -not (Test-Path -LiteralPath $ReportPath)) { $script:ReportPath = (Read-Host 'Path of the ACCEPTED private preflight_report.json').Trim('"') }
    $Rp = (Resolve-Path -LiteralPath $ReportPath).Path
    $Entry = @(Get-Content -LiteralPath (Join-Path (Split-Path $Rp) 'SHA256SUMS.txt') | Where-Object { $_ -match '^[0-9a-f]{64}\s+preflight_report\.json$' })
    $RepSha = (Get-FileHash -LiteralPath $Rp -Algorithm SHA256).Hash.ToLower()
    if ($Entry.Count -ne 1 -or $RepSha -ne ($Entry[0] -split '\s+')[0]) { throw 'STOP: report manifest mismatch.' }
    $StateRoot = Join-Path $HOME 'sentinel_paper_3000'
    $Smoke = @(Get-ChildItem -LiteralPath $StateRoot -Directory -Filter 'mode_a_smoke_*' -ErrorAction SilentlyContinue | Sort-Object Name)
    if ($Smoke.Count -lt 1) { throw 'STOP: no D15 smoke folder in the state root.' }
    $SR = Get-Content (Join-Path $Smoke[-1].FullName 'smoke_result.json') -Raw | ConvertFrom-Json
    if ($SR.declined -ne $true -or $SR.orders_sent -ne 0 -or $SR.policy_digest -ne $Digest -or $SR.preflight_report_sha256 -ne $RepSha) { throw 'STOP: the latest D15 smoke is not a clean decline for this report and digest.' }
    if (@(Get-ChildItem -LiteralPath $StateRoot -Directory -Filter 'mode_a_run_*' -ErrorAction SilentlyContinue).Count -ne 0) { throw 'STOP: a D13 run folder already exists. A re-run is recovery only (section 8).' }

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
        # D13-1  refreshed venue minimum and entry feasibility (read-only; required by OFC-006)
        & py -3.12 -I -B $Probe --preflight-report $Rp --adopt-policy-digest $Digest
        if ($LASTEXITCODE -ne 0) { throw "STOP: probe exit $LASTEXITCODE. D13 NOT started; nothing sent." }
        if ((Read-Host 'PROBE PASS. Type START to begin the attended round trip (anything else stops)') -ne 'START') { throw 'ABORTED before the run; nothing sent.' }
        # D13-2  the ONLY order-capable command
        & py -3.12 -B -m sl_pt_001i.mode_a run --preflight-report $Rp --adopt-policy-digest $Digest --journal-dir $StateRoot --live --paper-orders-authorized
        $Exit = $LASTEXITCODE
    } finally { Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue }

    # D13-3  result (read-only; no automatic re-run, ever)
    $F = @(Get-ChildItem -LiteralPath $StateRoot -Directory -Filter 'mode_a_run_*' | Where-Object { $_.CreationTime -ge $Start })
    if ($Exit -ne 0 -or $F.Count -ne 1) { throw "STOP: run exit $Exit, run folders $($F.Count). Preserve $StateRoot; report. Do not re-run without the recovery clause." }
    $Res = Get-Content (Join-Path $F[0].FullName 'run_result.json') -Raw | ConvertFrom-Json
    $Types = @($Res.journal_types); $C = $Res.closure
    $St1 = (& py -3.12 -B -m sl_pt_001i.binding status | Out-String)
    Set-Location -LiteralPath '..'
    "D13 RESULT: milestone $($Res.milestone)  sequence $($C.execution_sequence)  exposure $($C.exposure_state)  operationally_closed $($C.operationally_closed)  reconciliation_failures $(@($C.reconciliation_failures).Count)  ambiguous $(@($C.ambiguous).Count)  entry_attempts $($Res.entry_attempts)  exit_attempts $($Res.exit_attempts)  journal_verified $($Res.journal_verified)  UTC $([DateTime]::UtcNow.ToString('s'))Z"
    "counts: SEND_INTENT $(@($Types | ? { $_ -eq 'SEND_INTENT' }).Count)  TERMINAL $(@($Types | ? { $_ -eq 'TERMINAL' }).Count)  AUTHORIZATION_KILLED $(@($Types | ? { $_ -eq 'AUTHORIZATION_KILLED' }).Count)  AMBIGUOUS $(@($Types | ? { $_ -eq 'AMBIGUOUS' }).Count)  LEDGER_HALT $(@($Types | ? { $_ -eq 'LEDGER_HALT' }).Count)  authority-lock: $(if ($St1 -match 'authority held: no') {'released'} else {'HELD'})"
    if ($Res.milestone -eq 'ROUND_TRIP_COMPLETED' -and $C.execution_sequence -eq 'COMPLETED_EXACT_FLAT' -and $C.operationally_closed -eq 'yes' -and @($C.reconciliation_failures).Count -eq 0 -and $Res.journal_verified -eq $true) {
        'D13 OPERATIONALLY COMPLETE. Accounting final: no (fee posting). NO FURTHER ENTRY IS AUTHORIZED: do not run mode_a again.'
    } else { 'D13 STOP: see OFC-006 section 7. Preserve everything; report the two lines above.' }
}
```

## 6. Manual interaction sequence and expected terminal

| # | You see | You do |
|---|---|---|
| 1 | Two prompts for the Codex commits, then `Type D13 RELEASED IN WRITING …` | Paste the two full commit ids; type the phrase |
| 2 | `binding before: … registered root: …\sentinel_paper_3000 … authority held: no` | — |
| 3 | Two credential prompts (`********`) | Paper key and secret of the $3,000 account |
| 4 | Probe lines ending `PROBE PASS` (as in OFC-005 §5) | Check `venue … 0.00001676`, notional ≥ $1.003 |
| 5 | `PROBE PASS. Type START …` | `START` |
| 6 | A terminal render: `OPERATIONAL_TEST \| ALPACA PAPER ORDERS`, `order authority: ACTIVE`, `[POSITION] FLAT held 0 BTC` | — |
| 7 | **BUY proposal** render (see below), then `approve BUY? >` | Run the BUY checklist below. If everything passes, type the exact `APPROVE <12 hex>` from `[CONTROLS]` before the next UTC minute. Otherwise press **Enter** (decline). |
| 8 | `> APPROVE …`, then a render with `[POSITION] … held 0.000016803 BTC` (fill) | Nothing. The 120 s hold runs; no prompt. |
| 9 | **EXIT proposal**, then `approve EXIT? >` | Run the EXIT checklist below; type its **new** token |
| 10 | Final render `[CLOSURE] operational: yes (FLAT) accounting final: no (…)`; then `ROUND_TRIP_COMPLETED folder=…\mode_a_run_<UTC>_<hex>` with three sha256 lines | — |
| 11 | `D13 RESULT: …`, `counts: …`, `D13 OPERATIONALLY COMPLETE …` | Return those three lines |

**BUY checklist.** Every line is on screen, and you approve only if every one holds:
- `[PROPOSAL] BUY 0.000016803 BTC/USD @ limit L IOC reason E0_ENTRY`, with **L ≥ 59691.73**. This is the OFC-005 go floor; below it, decline.
- `reservation` about $1.01–$1.02, and `[EXPOSURE] … (R8 cap $300) reservation … (R7 cap $150) leverage none, long only`.
- `[SIGNAL] SIGNAL: NONE — OPERATIONAL TEST`.
- `[POLICY] digest e4f5a774…602b`.
- `[RECONCILE] authority ACTIVE AMBIGUOUS 0 open reservations 0 halted: no`.
- The header clock is still in the same UTC minute as the render, or you have enough seconds to type 19 characters before it changes.

**EXIT checklist:**
- `[PROPOSAL] EXIT <held qty> BTC/USD @ limit ≈ bid IOC reason OPERATIONAL_EXIT`, where the quantity equals `[POSITION] held`. Normally that is 0.000016803.
- `[EXPOSURE] reduces held BTC … no new exposure`.
- The same `SIGNAL` and `POLICY` lines as the BUY.

**Rules during the run:**
- **Never type a token you did not just read** from the current `[CONTROLS]` line. Each token is single-use and tied to one proposal.
- An EXIT refused at send (for example, a late approval) produces another EXIT proposal about 30 s later. Approve it if the checklist holds.
- **Do not close the window and do not press Ctrl+C** while an order is in flight. To end the run cleanly, decline with Enter.
- **Do not trade in the Alpaca dashboard.** A manual order is an unmediated broker order, and L-3 fails.

## 7. Mandatory stop conditions (stop, preserve the state root and the run folder, report the lines)

| # | Condition |
|---|---|
| T1 | Any `STOP`, `refused:` or `ABORTED` from the block; any startup refusal (binding, GENESIS/continuity, reconciliation, open orders, foreign position) |
| T2 | Probe not `PROBE PASS`, or a BUY limit below 59,691.73 (decline; do not approve) |
| T3 | Milestone other than `ROUND_TRIP_COMPLETED`: `NO_ENTRY`, `ENTRY_UNRESOLVED`, `ROUND_TRIP_INCOMPLETE`, `ROUND_TRIP_EXECUTED_UNRECONCILED`, `ROUND_TRIP_EXECUTED_RESIDUAL_DUST` |
| T4 | Any AMBIGUOUS, `LEDGER_HALT`, `FILLS_UNVERIFIED`/`FILLS_INVALID`, `ABSENCE_EVIDENCED`, `STATE_DRIFT…`, or reconciliation failure |
| T5 | More than one filled BUY, any SELL larger than the holding, any order not in the journal, or any order you did not approve (**P0**) |
| T6 | Repeated EXIT refusals with `broker BTC/USD position differs from ledger`. See §8 F2: decline the remaining EXIT proposals with Enter and let the run end. |
| T7 | The authority lock is still held after the run; an unexpected prompt (for example, an account number); the clock reaches 00:00Z with exposure open |
| T8 | **After `ROUND_TRIP_COMPLETED`: do not run `mode_a` again.** The engine itself would permit another entry (`entries_permitted: yes`). The prohibition is procedural, by your D13 terms. |

## 8. Failure handling and recovery (pinned behaviour; nothing is retried automatically)

| Case | What the engine does | What you do |
|---|---|---|
| F1 · Approval late or a gate fails at send | Authorization `KILLED`; **nothing sent**; the next proposal follows (BUY ≤ 3, EXIT ≤ 10) | Approve the next one if its checklist holds; otherwise Enter |
| F2 · Paper venue deducts the BTC fee intraday (UNVERIFIED; Alpaca documents end-of-day fee posting) | Simulated offline: every EXIT is killed before sending with "position differs from ledger"; the invocation ends `ROUND_TRIP_INCOMPLETE` with the position open. **One re-run resyncs from the broker and exits the broker quantity** (final `COMPLETED_EXACT_FLAT`; that invocation's own label reads `NO_ENTRY`) | Only under the recovery clause: re-run the same `run` command once; decline any BUY; approve the EXIT |
| F3 · Window closed or Ctrl+C mid-run | Journal is durable (SEND_INTENT is fsynced before send); artefacts for that invocation are not written | Recovery clause only: re-run; it recovers by COID **without resending**, or refuses |
| F4 · AMBIGUOUS | Queried by COID; the reservation is held; absence never releases it; entries blocked | STOP (T4). No disposition, handover or manual order without a separate decision |
| F5 · IOC unfilled | `TERMINAL` 0 filled; reservation released; next BUY proposal (≤ 3) | Normal; approve only if its checklist holds |
| F6 · Exit not achievable before 00:00Z | The venue minimum may change at the close (INFERRED). The exit sells 0.000016803, which is 0.26% above today's minimum. | Report. Manual liquidation is a separate founder decision; it creates an unmediated order that L-3 will flag. |

**Recovery re-run (only with the release's recovery clause):** the §5 block refuses when a `mode_a_run_*` folder exists. Run the bare command instead, in the same window, after setting the credentials as in D15:

```powershell
# RECOVERY ONLY (D13 recovery clause). Decline every BUY proposal. Approve only the EXIT that closes the position.
Set-Location -LiteralPath 'C:\Users\gosur\Sentinel_EAR\harness'
py -3.12 -B -m sl_pt_001i.mode_a run --preflight-report $ReportPath --adopt-policy-digest e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b --journal-dir (Join-Path $HOME 'sentinel_paper_3000') --live --paper-orders-authorized
```

The final state is read from the **last** invocation's `closure.execution_sequence`, which covers the whole account journal, not from that invocation's milestone label.

## 9. Final reconciliation and sanitized evidence export (offline + GitHub; after D13)

**Reconciliation evidence is engine output, not a separate script:**
- `closure.reconciliation_failures` must be empty: L-1 request equals intent; L-2 cash and BTC equal the broker; L-3 every accepted order present once, with its terms and filled quantity.
- `execution_sequence` must be `COMPLETED_EXACT_FLAT`.
- `accounting_final` stays **no** until the end-of-day fee posting. That L-2 fee check is a later read-only gate under its own release.

### H-1 · Export (Tier 1), sanitize and check (offline)

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Set-Location -LiteralPath 'C:\Users\gosur\Sentinel_EAR'
    $Dir = 'experiments/sl-pt-001/state_collector/EAR-0025'
    $ExpSha = 'bb36ecb61eedecb84f98a543e3c30d35394ea70fd6132e8e28ee24f9cb58ec66'; $SanSha = '5903dbad423ce862abf3412aa1f90f8814376c2efd38abaace4546e494d4bd98'
    git fetch origin claude/ear-0025-bounded-closure; if ($LASTEXITCODE -ne 0) { throw 'STOP: fetch failed.' }
    $T = Join-Path ([IO.Path]::GetTempPath()) ('ofc006h-' + [guid]::NewGuid().ToString('N')); New-Item -ItemType Directory $T | Out-Null
    $Exp = Join-Path $T 'export_round_trip_evidence.py'; $San = Join-Path $T 'ofc006_export_sanitize_check.py'
    cmd /c "git show origin/claude/ear-0025-bounded-closure:$Dir/export_round_trip_evidence.py > `"$Exp`""
    cmd /c "git show origin/claude/ear-0025-bounded-closure:$Dir/ofc006_export_sanitize_check.py > `"$San`""
    if ((Get-FileHash $Exp -Algorithm SHA256).Hash.ToLower() -ne $ExpSha -or (Get-FileHash $San -Algorithm SHA256).Hash.ToLower() -ne $SanSha) { throw 'STOP: tool bytes differ.' }
    $Run = @(Get-ChildItem -LiteralPath (Join-Path $HOME 'sentinel_paper_3000') -Directory -Filter 'mode_a_run_*' | Sort-Object Name)[-1].FullName   # LAST invocation
    $Raw = Join-Path $T 'raw_export.json'; $script:D13Export = Join-Path $T 'D13_ROUND_TRIP_EXPORT.json'
    py -3.12 -I $Exp (Join-Path $Run 'journal_snapshot.jsonl') (Join-Path $Run 'run_result.json') $Raw          # Tier 1; add --tier2 only if you approve balances and P&L
    if ($LASTEXITCODE -ne 0) { throw 'STOP: export refused (journal chain).' }
    py -3.12 -I $San (Join-Path $Run 'journal_snapshot.jsonl') $Raw $script:D13Export
    if ($LASTEXITCODE -ne 0) { throw 'STOP: identifier residue; nothing to publish.' }
    $Acct = Read-Host 'Paper account number (local check only; never saved)'
    if (Select-String -LiteralPath $script:D13Export -SimpleMatch -Pattern $Acct) { Remove-Variable Acct; Remove-Item $script:D13Export; throw 'STOP: identifier found; export deleted.' }
    Remove-Variable Acct
    Get-Content $script:D13Export      # REVIEW: event types, sides, q, L, fill prices, outcomes, closure; no ids, no account data
    "EXPORT READY (not published): $script:D13Export"
}
```

**Expected:**
```
exported tier 1: <n> events, milestone ROUND_TRIP_COMPLETED
SANITIZED: <k> identifier occurrence(s) replaced; no identifier-shaped residue; wrote …
```
Then the export is displayed for your review.

### H-2 · Publish (GitHub only), then return to the pin

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Set-Location -LiteralPath 'C:\Users\gosur\Sentinel_EAR'
    $Impl = '1f157ece60dc231979ee00f596b97c7dc17f2cc7'; $Ev = 'experiments\sl-pt-001\state_collector\EAR-0025\founder_evidence'
    if (-not $script:D13Export -or -not (Test-Path $script:D13Export)) { throw 'STOP: run H-1 first.' }
    if ((Read-Host 'Type PUBLISH to publish the sanitized D13 export') -ne 'PUBLISH') { throw 'ABORTED.' }
    if (git status --porcelain) { throw 'STOP: working tree not clean.' }
    git fetch origin founder/ear-0025-d11-evidence; git switch -c founder/ear-0025-d13-evidence origin/founder/ear-0025-d11-evidence
    if ($LASTEXITCODE -ne 0) { throw 'STOP: branch exists or switch failed.' }
    Copy-Item $script:D13Export (Join-Path $Ev 'D13_ROUND_TRIP_EXPORT.json')
    $H = (Get-FileHash (Join-Path $Ev 'D13_ROUND_TRIP_EXPORT.json') -Algorithm SHA256).Hash.ToLower()
    [IO.File]::WriteAllText((Join-Path $Ev 'SHA256SUMS_D13.txt'), "$H  D13_ROUND_TRIP_EXPORT.json`n", (New-Object Text.UTF8Encoding $false))
    git add -- "$Ev\D13_ROUND_TRIP_EXPORT.json" "$Ev\SHA256SUMS_D13.txt"
    git commit -m "SL-PT-001 D13: sanitized Tier 1 first-round-trip export (operational governance test; no financial claim)"
    git push -u origin founder/ear-0025-d13-evidence; if ($LASTEXITCODE -ne 0) { throw 'STOP: push failed.' }
    $Pub = git rev-parse HEAD
    if ((git ls-remote origin refs/heads/founder/ear-0025-d13-evidence).Split()[0] -ne $Pub) { throw 'STOP: remote does not show the commit.' }
    git switch --detach $Impl
    "PUBLISHED founder/ear-0025-d13-evidence $Pub  export sha256 $H  (send to Codex)"
}
```

**What the export holds:**
- **Included:** event sequence and types; aliased ids (O1, P1, A1, V1); side, q, L, R, IOC, fill quantities and prices; outcomes; reconciliation and closure dispositions; milestone; binding-check outcomes.
- **Never included:** client, venue, authorization, proposal or fill ids; request hashes; account data; key or commitment.
- **Stays private:** the raw journal, `run_result.json` and `run_terminal.txt`.

## 10. Findings (OFC-006)

| # | Severity | Finding | Disposition |
|---|---|---|---|
| OFC6-F1 | P1 (evidence tooling) | `export_round_trip_evidence.py` let a body field `type` (the order type `limit`) overwrite the record type. PROPOSAL events were exported as `limit`. Found by running it on a simulated round trip. | **Fixed** (founder tooling only; the harness is untouched). The field is renamed `order_type` and the record type is kept. New sha `bb36ecb6…`. Supersedes the `FOUNDER_COMMANDS.md` stage H copy. |
| OFC6-F2 | P1 (custody) | The exporter keeps free-text `failures`/`why`/`reconciliation_failures`. Engine texts can embed a venue order id or fill activity id. | **Closed by** `ofc006_export_sanitize_check.py`: it replaces journal identifiers with `[ID]` and refuses on any UUID, `SL1I-` or 32+ hex residue. Tested on injected cases. |
| OFC6-F3 | P2 (operability) | The effective approval window is the time to the next UTC minute (R21), not the displayed 90 s | Disclosed. The checklist says to type before the minute turns. Late typing fails closed (nothing sent). |
| OFC6-F4 | P1 (UNVERIFIED venue behaviour) | If paper deducts the BTC fee intraday, the first invocation cannot exit (kill loop). Recovery is one re-run, which resyncs. | Simulated; bounded by the recovery clause (§4, §8 F2). Alpaca documents end-of-day posting. |
| OFC6-F5 | P1 (governance) | After `ROUND_TRIP_COMPLETED` the engine reports `entries_permitted: yes`; a re-run would propose a new BUY | Procedural bar (T8, release text). A code-level single-round-trip latch is a candidate correction, not implemented. |
| OFC6-F6 | P2 | A recovery invocation's milestone label describes that invocation only (`NO_ENTRY` after an exit-only re-run) | Read `closure.execution_sequence` (§8). |

**Offline simulations by Claude** (fake venue, not independent; pinned engine):
- **Normal path:** `ROUND_TRIP_COMPLETED`, `COMPLETED_EXACT_FLAT`, 2 orders (buy and sell, IOC, `SL1I-`), no reconciliation failures. The export plus sanitizer passed with 19 events.
- **Intraday BTC-fee path:** invocation 1 gave `ROUND_TRIP_INCOMPLETE` with 10 killed EXITs and nothing sent. Invocation 2 gave `COMPLETED_EXACT_FLAT`.

**Not machine-checked here:** the PowerShell blocks, because this environment has no PowerShell.

## 11. Requested from Codex (OFC-006 items 4–7) and Gemini

- **Codex:**
  - BUY/EXIT individual approval, expiry (90 s and R21), exposure gates and failure handling, against the pinned code cited in §3.
  - Whether the §4 recovery clause and the T8 procedural no-re-entry bar are acceptable without a code latch.
  - The refreshed venue-minimum and feasibility gate (D13-1 probe and the L ≥ 59,691.73 checklist line).
  - Tools: `export_round_trip_evidence.py` at `bb36ecb6…` and `ofc006_export_sanitize_check.py` at `5903dbad…`.
- **Gemini:**
  - The refusal-to-execution transition.
  - That every success criterion here is operational: governance, reconciliation, custody. None is economic. `run_result.claim` reads "operational verification only; no predictive or economic claim".
