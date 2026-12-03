# SL-PT-001 · OFC-010 · Resumption: attempt 02 diagnosis, gate renewal for 2026-12-03 UTC

**Participant:** Claude (Primary Operational Lead). **Activation: NONE.**

- **No order-capable command may run while attempt 02 is unresolved.**
- No implementation change has been made. The pin is still `1f157ece60dc231979ee00f596b97c7dc17f2cc7`.
- The living handoff for Codex succession is `HANDOFF.md` in this folder.

## 1. Where attempt 02 stands

| Fact | Value | Class |
|---|---|---|
| Outcome | NO_ENTRY; exposure FLAT; reconciliation failures 0; AMBIGUOUS 0; LEDGER_HALT 0; lock released; journal verified | OBSERVED (founder console) |
| Whole-journal counts | SEND_INTENT **1**, TERMINAL 0, AUTHORIZATION_KILLED 1 | OBSERVED |
| Artifacts | `mode_a_run_2026-12-02T045837Z_bae419`: `run_result.json` `366b4587…171e`, `run_terminal.txt` `7fb9073d…05a0`, `journal_snapshot.jsonl` `bb138d64…9b62` | OBSERVED |
| Proposal 1 (04:58:38Z, bar 04:57, L 60118.31) | own token typed before 04:58:56Z → the only SEND_INTENT | INFERRED from timing |
| Proposal 2 (04:58:56Z, bar 04:57, L 60120.773) | own token typed after 04:59:00Z → killed (R21 expected) | INFERRED |
| Proposal 3 (04:59:21Z, bar 04:58, L 60092.52) | **proposal 2's token** typed → decline → entry phase ended | OBSERVED (console) |
| **Intent outcome is narrowed to NOT_SENT or REJECTED** | The render after proposal 1 (04:58:56Z) shows `reserved $0 / 0 BTC open reservations 0`. Only NOT_SENT, REJECTED or TERMINAL release a reservation, and TERMINAL is 0. An ack left OPEN would have held the reservation. | COMPUTED from the pinned code (`lifecycle.execute`, `_not_sent`, `settle`) |

The rest of attempt 02 is the gates working as designed:
- A late approval was killed with nothing sent.
- A reused token was treated as a decline.

## 2. Block DX · Offline diagnostic (no credentials, no broker; GitHub read only to fetch the tool)

The tool is `ofc010_attempt02_diagnose.py`, sha256 `7a8d23e62a67cd3e0331ffc266ac2405641d6c3a5b382aca77da1c9bbebefa58`.

**What it checks.** Integrity:
- the D15, attempt 01 and attempt 02 folders are exactly as expected;
- attempt 02's three hashes equal **both** its manifest and the console hashes;
- the chain is recomputed;
- **D15 ⊂ attempt 01 ⊂ attempt 02 = live journal**, all byte prefixes.

Correspondence, for each proposal:
- the id is the canonical hash;
- the typed-input class (`OWN_TOKEN` / `TOKEN_OF_EARLIER_PROPOSAL` / `NOT_A_TOKEN`);
- authorization, approval time, and approval relative to the bar-superseded time;
- kill reasons, decline, intents.

For the one SEND_INTENT:
- intent → proposal → authorization;
- COID = `SL1I-` + auth[:32];
- the request hash;
- request terms equal the proposal terms;
- **its outcome record**, with the reason (NOT_SENT `why`, SEND_GATE_REFUSED `why`, or REJECTED `http`/`code`/`message`).

Final state: binding PASS; closure FLAT and clean; `run_result`; the D11 report hash.

**What the return excludes:** ids, tokens, COID and the report hash. A self-scan refuses to write if any would enter. Alpaca's rejection message, if there is one, is quoted verbatim.

**Tested by Claude** on a simulated attempt 02 (D15 → attempt 01 decline → proposal 1 own token / proposal 2 late token / proposal 3 earlier token). Author tests, not independent:
- With a 422 venue rejection the result is `REJECTED_BY_VENUE_AFTER_TRANSMISSION`, with the code and message.
- With a connect failure it is `NOT_SENT_TRANSPORT_BEFORE_FIRST_BYTE`, with the reason.
- Proposal 2 shows `R21`; proposal 3 shows `TOKEN_OF_EARLIER_PROPOSAL`.
- Both give `DIAGNOSIS COMPLETE`.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Set-Location -LiteralPath 'C:\Users\gosur\Sentinel_EAR'
    $Impl = '1f157ece60dc231979ee00f596b97c7dc17f2cc7'; $Tree = '283626bfb2f04bbd3648a37afb39dcaf36adf388'
    $Digest = 'e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b'
    $ToolSha = '7a8d23e62a67cd3e0331ffc266ac2405641d6c3a5b382aca77da1c9bbebefa58'
    if ((git rev-parse HEAD) -ne $Impl -or (git rev-parse 'HEAD^{tree}') -ne $Tree -or (git status --porcelain)) { throw 'STOP: clean pinned checkout required.' }
    if (Get-Process -Name py, python -ErrorAction SilentlyContinue) { throw 'STOP: a Python process is running; close Sentinel first.' }
    git fetch origin claude/ear-0025-bounded-closure; if ($LASTEXITCODE -ne 0) { throw 'STOP: fetch failed.' }
    $T = Join-Path ([IO.Path]::GetTempPath()) ('ofc010-' + [guid]::NewGuid().ToString('N')); New-Item -ItemType Directory $T | Out-Null
    $Tool = Join-Path $T 'ofc010_attempt02_diagnose.py'
    cmd /c "git show origin/claude/ear-0025-bounded-closure:experiments/sl-pt-001/state_collector/EAR-0025/ofc010_attempt02_diagnose.py > `"$Tool`""
    if ((Get-FileHash $Tool -Algorithm SHA256).Hash.ToLower() -ne $ToolSha) { throw 'STOP: diagnostic bytes differ.' }
    if (-not $ReportPath -or -not (Test-Path -LiteralPath $ReportPath)) { $script:ReportPath = (Read-Host 'Path of the D11 preflight_report.json used by attempt 02 (EAR-D11-...\check_...\preflight_report.json)').Trim('"') }
    $script:DXOut = Join-Path $HOME ('EAR-D13A2DX-' + [guid]::NewGuid().ToString('N'))
    & py -3.12 -I -B $Tool --harness (Join-Path (Get-Location).Path 'harness') --state-root (Join-Path $HOME 'sentinel_paper_3000') --report (Resolve-Path -LiteralPath $ReportPath).Path --digest $Digest --out $script:DXOut
    $Exit = $LASTEXITCODE
    if ($Exit -eq 1) { throw 'STOP: diagnostic could not run or refused to write. Report the line above.' }
    $Ret = Join-Path $script:DXOut 'D13A2_DIAGNOSTIC_RETURN.json'
    $Acct = Read-Host 'Paper account number (local check only; never saved)'
    if (Select-String -LiteralPath $Ret -SimpleMatch -Pattern $Acct) { Remove-Variable Acct; Remove-Item -Recurse $script:DXOut; throw 'STOP: identifier found; return deleted.' }
    Remove-Variable Acct
    "DIAGNOSTIC RETURN (local, unpublished): $Ret  exit $Exit"
}
```

**Return to Claude.** Send the printed lines: `PASS`/`FAIL`, `PROPOSAL 1..3`, `TRANSMISSION BOUNDARY`, `SEND_INTENT` and the verdict. They contain no ids.

**Stop:**
- any `FAIL`, which means exit 2 (integrity);
- exit 1;
- `TRANSMISSION BOUNDARY: OTHER` or `UNDETERMINED`.

### DX-P · Publish the attempt 01 and attempt 02 returns (GitHub only)

Run after Claude has read the DX lines.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Set-Location -LiteralPath 'C:\Users\gosur\Sentinel_EAR'
    $Impl = '1f157ece60dc231979ee00f596b97c7dc17f2cc7'; $FEv = '91d82fd45dbea3625965dbc5e1cbde5c184de342'
    $Ev = 'experiments\sl-pt-001\state_collector\EAR-0025\founder_evidence'
    $A1Out = (Get-ChildItem -LiteralPath $HOME -Directory -Filter 'EAR-D13A1V-*' | Sort-Object CreationTime)[-1].FullName
    if (-not $script:DXOut) { $script:DXOut = (Get-ChildItem -LiteralPath $HOME -Directory -Filter 'EAR-D13A2DX-*' | Sort-Object CreationTime)[-1].FullName }
    $Files = @((Join-Path $A1Out 'D13A1_VERIFICATION_RETURN.json'), (Join-Path $A1Out 'SHA256SUMS_D13A1.txt'),
               (Join-Path $script:DXOut 'D13A2_DIAGNOSTIC_RETURN.json'), (Join-Path $script:DXOut 'SHA256SUMS_D13A2.txt'))
    foreach ($F in $Files) { if (-not (Test-Path -LiteralPath $F)) { throw "STOP: missing $F" } }
    foreach ($P in @(@($Files[0], $Files[1]), @($Files[2], $Files[3]))) {
        if ((Get-Content -LiteralPath $P[1]) -ne ('{0}  {1}' -f (Get-FileHash -LiteralPath $P[0] -Algorithm SHA256).Hash.ToLower(), (Split-Path $P[0] -Leaf))) { throw "STOP: manifest mismatch for $($P[0])" }
    }
    if ((Read-Host 'Type PUBLISH to publish the two sanitized returns') -ne 'PUBLISH') { throw 'ABORTED.' }
    if (git status --porcelain) { throw 'STOP: working tree not clean.' }
    git fetch origin founder/ear-0025-d11-evidence
    if ((git rev-parse origin/founder/ear-0025-d11-evidence) -ne $FEv) { throw 'STOP: founder branch moved.' }
    if (git branch --list founder/ear-0025-d11-evidence) { git switch founder/ear-0025-d11-evidence; git merge --ff-only origin/founder/ear-0025-d11-evidence }
    else { git switch -c founder/ear-0025-d11-evidence --track origin/founder/ear-0025-d11-evidence }
    if ((git rev-parse HEAD) -ne $FEv) { throw 'STOP: local founder branch not at 91d82fd.' }
    Copy-Item $Files -Destination $Ev
    git add -- $Ev
    if ((git diff --cached --name-only).Count -ne 4) { throw 'STOP: unexpected staged files.' }
    git commit -m "SL-PT-001 OFC-010: founder sanitized D13 attempt 01 verification and attempt 02 diagnostic returns. Activation: NONE"
    git push origin founder/ear-0025-d11-evidence; if ($LASTEXITCODE -ne 0) { throw 'STOP: push failed.' }
    $Pub = git rev-parse HEAD
    if ((git ls-remote origin refs/heads/founder/ear-0025-d11-evidence).Split()[0] -ne $Pub) { throw 'STOP: remote does not show the commit.' }
    git switch --detach $Impl
    "PUBLISHED attempt 01 + 02 returns founder/ear-0025-d11-evidence $Pub  (send to Codex and Claude)"
}
```

## 3. Decision rule, fixed before the diagnosis is seen

| `TRANSMISSION BOUNDARY` | Meaning | Correction class | Next |
|---|---|---|---|
| `NOT_SENT_LATE_CHECK_BEFORE_TRANSPORT` or `NOT_SENT_SEND_GATE_ZERO_BYTES` (quote stale, authorization expired, delta_send, clock) | The engine refused locally; zero bytes left the process | **Operational** (approval timing) | Renewal (§5), then attempt 03 |
| `NOT_SENT_TRANSPORT_BEFORE_FIRST_BYTE` (connect/TLS failure) | Network failure before any byte | **Operational** (transient). If it recurs, HOLD for investigation. | Renewal, then attempt 03 |
| `REJECTED_BY_VENUE_AFTER_TRANSMISSION`, 403 `40310000` | Alpaca refused, typically on balance or permission | **HOLD.** Account or venue state, checked by D11R. A correction only if the request itself is at fault. | Read the message, then decide |
| `REJECTED_BY_VENUE_AFTER_TRANSMISSION`, 422 `42210000` | Alpaca refused the order terms: minimum notional or cost basis, quantity or price precision, TIF | **Implementation or policy correction likely** (for example CX-08, entry sizing from the live price). New pin, tests, Codex review, then renewal. | HOLD; correction package |
| `OTHER` / `UNDETERMINED`, or any integrity `FAIL` | Not explained by the code paths | **HOLD** | Preserve; escalate to Codex |

## 4. New finding OFC10-F1 (P1, latent; independent of the diagnosis)

**Found by code review. Demonstrated in simulation only, not against the venue.**
- In `operational.run_mode_a.attempt()`, after `ORDER_ACK`, `settle()` reads the order once by COID. If Alpaca has not yet reached a terminal status (`new`, `accepted`, `pending_new`, `partially_filled`), the order is left `OPEN`. `resolve_all()` re-reads only `SETTLING` and `AMBIGUOUS` orders, so an OPEN order is **never re-read in that invocation**.

**Simulated** on the pinned engine, with a fake venue reporting `new` on the first read and then filling. Author tests:

| Invocation | Result |
|---|---|
| First | `ENTRY_UNRESOLVED`, exposure UNRESOLVED, L-2 failures (broker BTC ≠ ledger). The BUY really filled at the venue. |
| Second (a re-run) | Resumes, settles the order by COID, proposes and exits: `COMPLETED_EXACT_FLAT`, 1 buy + 1 sell |

**Assessment.** It fails closed: nothing is unmediated, nothing is resent, and entries are blocked. It is recoverable by one re-run. But under the attempt 02 terms, any recovery needs separate authorization. How often Alpaca's immediate by-COID read is non-terminal for a marketable crypto IOC is **UNVERIFIED**.

**Options** (founder decision; Codex to assess):
- **(a) Operational, no code change.** The attempt 03 release includes a **recovery clause scoped to this case only**: one re-run of the same command to settle and exit, declining every BUY proposal.
- **(b) Correction CX-09.** `resolve_all()` re-reads OPEN orders, bounded (for example 6 × 5 s), before the next proposal. This needs a new pin, tests and Codex review, then renewal.

**Claude recommends (a).** The behaviour is fail-closed and the recovery is already proven by the engine's own resume path. Option (b) is the better engineering fix, but it is not a demonstrated venue blocker.

## 5. Gate renewal for the operating day 2026-12-03 UTC

**What has expired:**
- the D13 start cut-off (2026-12-02T23:00Z);
- the venue minimum's day (it may have changed at 00:00Z);
- the D11 report's 24-hour window closes at 2026-12-03T04:01:31Z.

**Everything below must happen before 2026-12-03T23:00:00Z** (Dec 3, 6:00 pm EST). Each step needs its own written founder release.

| Step | Gate | Commands | Note |
|---|---|---|---|
| R1 | **D11R**, read-only pre-flight | OFC-003 §4 block, **unchanged** (it writes a new `EAR-D11-<guid>` folder and records a new private receipt for the same account and root) | Expect a **new digest** if the venue minimum changed. Return the `D11 ACCEPTED: …` line. |
| R2 | **D2R** stage D export | OFC-004 D-0 to D-2 **with these two changes**: `$Ev = …\EAR-0025\founder_evidence_20261203` and branch `founder/ear-0025-renewal-20261203` (in D-3: `git switch -c founder/ear-0025-renewal-20261203`) | Exporter `71d33833…` is unchanged. It refuses on any failed constraint. |
| R3 | **D2R** adoption | Claude publishes a sign block with the constants filled in once the export is on GitHub (same pattern as OFC-005 D2-1/D2-2) | Independent reconstruction: Codex if available. If not, the record will say **"Claude reconstruction (author; NOT independent)"** in place of the Codex line, never silently. |
| R4 | **D15R**, read-only smoke under the new digest | Claude publishes it with R3 (OFC-005 §5 pattern; probe `ofc010_venue_probe.py` with `--utc-day-end 2026-12-04T00:00:00Z`) | Proves binding, GENESIS and refusal with the new report before any order-capable step |
| R5 | Attempt 03 handoff and release | Claude publishes it after DX (§3 says GO) and R1–R4 | Pre-check of all preserved folders; step F plus pre-START probe (v2); the BUY floor recomputed from the new q; approval-timing rule (below); recovery clause per §4 |

**Probe v2:** `ofc010_venue_probe.py`, sha256 `52aacf8c85a9e02c1c5cd5775b6814369781f3edac15e1ad5eec4101d89c3992`.
- The rules are identical to `ofc005` (`f49c42bd…`), except that the UTC day is now the required `--utc-day-end` argument, which must equal the D11 report's day end. A mismatch is a STOP.
- `ofc005` cannot be used after 2026-12-02: its cut-off is fixed to that day.
- The floor line prints the BUY floor for the **new** q.

**Approval-timing rule for attempt 03** (operational; from attempt 02):
- **Proposal clock at or past :40:** type the token immediately anyway. If it is refused late, nothing is sent and the next proposal comes on a fresh bar.
- **Never type a token that is not on the current `[CONTROLS]` line.**
- Attempt 02 used 3 of 3 BUY proposals in 61 s. Each refusal consumes one.

## 6. Authorization state

| Item | State |
|---|---|
| Order-capable execution | **NOT AUTHORIZED.** Attempt 02 unresolved until DX. |
| D2 `e4f5a774…` | Adopted, but its report expires 2026-12-03T04:01:31Z. Replaced by D2R. |
| D15 | Closed under `e4f5…`. D15R is required for the new digest. |
| D11R, D2R, D15R, attempt 03 | Not released |
| Independent post-execution reconciliation | Deferred (Codex) |
