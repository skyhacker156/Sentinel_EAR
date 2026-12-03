# SL-PT-001 · OPERATIONAL HANDOFF: FIRST CONTACT (continuity of command)

**Published under OFC-011.** It supersedes `HANDOFF.md` as the primary continuity record; `HANDOFF.md` is kept for history.

| Item | Value |
|---|---|
| Last update | 2026-12-03 ≈01:55Z (Dec 2, 20:55 EST), by Claude (Primary Operational Lead) |
| Repository | `https://github.com/skyhacker156/Sentinel_EAR` |
| Branch | `claude/ear-0025-bounded-closure` |
| Folder | `experiments/sl-pt-001/state_collector/EAR-0025/` |
| Successor (on Claude's unavailability) | **Codex**: primary operational coordination |
| Strategy | GPT |
| Methodological oversight | Gemini |

**Activation: NONE. Nothing is authorized at the time of writing.**

**Rolling rule.** Update this file after every material milestone, newly discovered blocker, implementation correction or founder authorization.

| Owner | Who updates it |
|---|---|
| Claude, while available | Claude |
| After transfer | Codex |

**Evidence classes used below:**
- **OBSERVED-F**: founder console or founder-run tool output.
- **AUTHOR**: verified by the author of the code or tool (Claude, unless stated).
- **INDEPENDENT**: verified by a party that did not write it (Codex for Claude's work).
- **COMPUTED / INFERRED / UNVERIFIED**: as named.

---

## A. Operational state

### A1. Center of gravity

**FIRST CONTACT**: one completed, governed, reconciled BTC/USD round trip on the $3,000 Alpaca **paper** account.
- BUY, then EXIT; each approved individually by the founder typing its proposal token.
- Mode A operational test, `SIGNAL: NONE — OPERATIONAL TEST`.
- No financial claim.

### A2. Completed milestones

| Milestone | Result | Evidence | Class |
|---|---|---|---|
| EAR-0025 implementation | CX-01/02/03/05 closed; 354 + 214 tests | `1f157ece…` | AUTHOR + INDEPENDENT (Codex EAR-0025 closure) |
| C0 Windows custody | PASS | Codex `0b67cfef` `FOUNDER_C0_VERIFIED.md` | OBSERVED-F + INDEPENDENT |
| D11 pre-flight (2026-12-02T04:01:31Z) | PASS 14/14; private receipt RECORDED | founder `79af3ba` `D11_TIER2_EXPORT.json` | OBSERVED-F |
| D2 policy adoption | Founder SIGNED `e4f5…` (2026-12-02T04:23:53Z) | founder `cc71b5d`; Codex reconstruction `e08c188` | OBSERVED-F + INDEPENDENT |
| D15 deliberate-refusal rehearsal (04:27:00Z) | PASS; 0 orders; CLOSED | founder `91d82fd`; Codex acceptance `a0cbbae`; `D15_CLOSURE_RECORD.md` | OBSERVED-F + INDEPENDENT |
| Step F feasibility (04:49:18Z) | PASS (founder-reported; Claude did not see the lines) | `D13_FOUNDER_RELEASE_RECORD.md` | OBSERVED-F |
| D13 attempt 01 | **NO_ENTRY**: `BUY` typed instead of the token; the gate declined | OFC-009; founder-run verifier A1 27/27 PASS, return sha `bfc7e43b…a8a1` (local, unpublished) | OBSERVED-F (tool AUTHOR-written) |
| D13 attempt 02 | **NO_ENTRY; STOP T3; UNRESOLVED** (below) | `D13_ATTEMPT02_RESULT_RECORD.md` | OBSERVED-F |

### A3. Attempt 02 in detail

**Run folder:** `mode_a_run_2026-12-02T045837Z_bae419`

| File | sha256 (OBSERVED-F) |
|---|---|
| `run_result.json` | `366b4587f398a16e3b49b8c0ab3c7ef0bdc36fae610decd78d79c26d48cc171e` |
| `run_terminal.txt` | `7fb9073d9fb67eadb1262184ba4ff8ef98472dd632db975857393d79e62105a0` |
| `journal_snapshot.jsonl` | `bb138d64cf57a255d13c3586d04e7e5670bca74dab53ffc5b3f58a95345c9b62` |

| # | Created (UTC) | Decision bar | Limit | Founder typed | Effect |
|---|---|---|---|---|---|
| 1 | 04:58:38 | 04:57 | 60118.31 | own token, before 04:58:56 | the **only SEND_INTENT**: outcome **NOT_SENT or REJECTED**, undetermined |
| 2 | 04:58:56 | 04:57 | 60120.773 | own token, after 04:59:00 | AUTHORIZATION_KILLED (R21 expected) |
| 3 | 04:59:21 | 04:58 | 60092.52 | **proposal 2's token** | decline; entry phase ended |

**Whole-journal counts:** SEND_INTENT 1, TERMINAL 0, AUTHORIZATION_KILLED 1, AMBIGUOUS 0, LEDGER_HALT 0. **Lock released.**

### A4. Outstanding transmission-boundary diagnosis (BLOCKING)

**Narrowing (COMPUTED from the pinned `lifecycle.execute`, `_not_sent` and `settle`):**
- The 04:58:56Z render shows `reserved $0 / 0 BTC open reservations 0`.
- Only NOT_SENT, REJECTED or TERMINAL release a reservation, and TERMINAL is 0.
- An ack left OPEN would have held the reservation.
- **So the outcome is NOT_SENT or REJECTED.**

**Resolution:** founder-run offline Block DX (§C1). Its classification rule was fixed in advance (§C3).

### A5. Exposure and reconciliation (latest observation)

**Observed 2026-12-02T04:59:39Z** by the engine's closure on the founder console, after an authoritative broker read:

| Item | Value |
|---|---|
| Exposure | FLAT; held 0 BTC |
| Cash | $3,000 |
| Reserved | $0 |
| Open reservations | 0 |
| AMBIGUOUS | 0 |
| Reconciliation failures | 0 |
| Halted | no |
| Operationally closed | yes |
| Accounting final | no (end-of-day fee posting) |

No broker read has been made since then. The next one is D11R, read-only.

### A6. Authorization state (now)

| Authority | State |
|---|---|
| Order-capable execution | **NOT AUTHORIZED.** Barred while attempt 02 is unresolved (OFC-010). |
| Broker connectivity (any, including read-only) | **NOT AUTHORIZED.** Each read-only step (D11R, D15R, step F) needs its own written founder release. |
| Recovery operation | Not authorized; needs separate authorization |
| D2 `e4f5…` | Adopted; **expires with its report at 2026-12-03T04:01:31Z**. Superseded by D2R. |
| D13 attempt 02 release | **Consumed** (executed; NO_ENTRY) |
| Codex D13 READY | **Never issued.** The founder released explicitly without it (recorded). |
| Independent post-execution reconciliation | **DEFERRED** to Codex |

---

## B. Technical state

### B1. Pins

| Item | Value |
|---|---|
| Implementation | `1f157ece60dc231979ee00f596b97c7dc17f2cc7`, tree `283626bfb2f04bbd3648a37afb39dcaf36adf388`. Package `harness/sl_pt_001i`; frozen Stage A `harness/sl_pt_001`. **No change since EAR-0025.** |
| Adopted policy | `e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b`: R20 Option B $15; R7 $150; R8 $300; R12 $2,700; venue minimum 0.00001676; increments 0.000000001; f_res 0.0025; Mode A q 0.000016803 |
| BUY go floor | L ≥ 59,691.73 (q × L ≥ $1.003) **for this q only**. Recomputed for any new q as 1.003/q, rounded up. |

### B2. Branches and evidence commits

| Branch | Tip | Contents |
|---|---|---|
| `claude/ear-0025-bounded-closure` | this commit | Implementation history (impl `1f157ece`), state collector, all OFC packages and tools |
| `founder/ear-0025-d11-evidence` | `91d82fd45dbea3625965dbc5e1cbde5c184de342` | D11 Tier 2 export, D2 unsigned and signed, D15 verification return |
| `codex/ear-0025-independent-closure` | `a0cbbae20df90a16e7ff4d412052d16eb9bffe49` | Codex OFC-004 D2 reconstruction (`e08c188`), OFC-006 HOLD (`ea698d1`), OFC-007 D15 acceptance (`a0cbbae`) |
| `main` | `49b9715f…` | **Never pushed to by Claude.** No merge, no force-push. |

### B3. Founder Windows environment

| Item | Value |
|---|---|
| Shell | Windows PowerShell 5.1 |
| Python | `py -3.12` |
| Repository | `C:\Users\gosur\Sentinel_EAR`, kept **detached at `1f157ece…`** with a clean tree |
| State root (account-bound, registered, private) | `C:\Users\gosur\sentinel_paper_3000`. Holds the journal `sl_pt_001i_state_paper\journal.jsonl` and the folders listed below. |
| Binding domain (private; never exported) | `%LOCALAPPDATA%\SentinelEAR\`: `key\binding.key`, `registry\registry.json` (with D11 receipts), authority lock |
| D11 report (private) | `C:\Users\gosur\EAR-D11-<guid>\check_<UTC>_<id>\preflight_report.json`, with `SHA256SUMS.txt`. Kept in `$ReportPath` in a live window; otherwise the blocks prompt for it. |
| Attempt 01 return (local, unpublished) | `C:\Users\gosur\EAR-D13A1V-41ea736b01814a35b118dc85e4ba7997\` |
| Credentials | Typed at `Read-Host -AsSecureString`; process-only; cleared in `finally`. **Never in files, logs or chat.** |
| Git output | `cmd /c "git show REV:path > file"` for byte-exact retrieval |

**Folders in the state root:**

| Folder | Role |
|---|---|
| `mode_a_smoke_2026-12-02T042615Z_733179` | D15 |
| `mode_a_run_2026-12-02T045215Z_7d753a` | attempt 01 |
| `mode_a_run_2026-12-02T045837Z_bae419` | attempt 02 |

### B4. Tools and procedures (author-written unless noted)

**Founder tooling** (state collector, not the pinned harness):

| Tool | sha256 | Use | Independent review |
|---|---|---|---|
| `ofc004_stage_d_export.py` | `71d33833f7e011c2dc59d0193411b6be0d7f85b877519eb239421d0eb4041776` | D11 Tier 2 export and unsigned D2 | Codex (OFC-004) |
| `ofc005_venue_minimum_probe.py` | `f49c42bd86fab5f92722eadc146ebddb05a724ced515a19348ec77efc193ab12` | **Retired** (fixed to 2026-12-02) | partial (OFC-006) |
| `ofc010_venue_probe.py` | `52aacf8c85a9e02c1c5cd5775b6814369781f3edac15e1ad5eec4101d89c3992` | Feasibility probe v2; `--utc-day-end` required | **none** |
| `ofc006b_d15_verify.py` | `c8ed6949cc835bb3db2a062f286a2ab427222843493de94f1c00c4f86e584138` | D15 offline verifier | Codex (OFC-007) |
| `ofc009_attempt1_verify.py` | `7d517404d47d31e44774e84af02b6d9c5cf35fd1af0963cb6363a5a038204315` | Attempt 01 verifier | **none** |
| `ofc010_attempt02_diagnose.py` | `7a8d23e62a67cd3e0331ffc266ac2405641d6c3a5b382aca77da1c9bbebefa58` | Attempt 02 diagnostic | **none** |
| `export_round_trip_evidence.py` | `bb36ecb61eedecb84f98a543e3c30d35394ea70fd6132e8e28ee24f9cb58ec66` | Stage H export | **none** |
| `ofc006_export_sanitize_check.py` | `5903dbad423ce862abf3412aa1f90f8814376c2efd38abaace4546e494d4bd98` | Stage H identifier scrub | **none** |

**Procedures:**

| Procedure | Location |
|---|---|
| D11 | `OFC-003_D11_FOUNDER_COMMANDS.md` §4 |
| Stage D / D2 | `OFC-004_STAGE_D_AND_D2.md` |
| D2 sign, D15 | `OFC-005_D2_ADOPTION_AND_D15.md` §3 and §5 |
| D13 procedure, stop conditions T1–T8, recovery F1–F6, stage H | `OFC-006_D13_PREPARATION.md` §§3–9 |
| D15 verification | `OFC-006B_D15_VERIFICATION.md` |
| D13 handoff | `OFC-008_D13_HANDOFF.md` |
| Attempt 02 block | `OFC-009_D13_ATTEMPT_02.md` §6 |
| Diagnosis and renewal plan | `OFC-010_RESUMPTION.md` |

### B5. Known defects, limitations, risks

| Id | Severity | Description | Disposition |
|---|---|---|---|
| ATT02 | **BLOCKING** | One SEND_INTENT outcome undetermined | Block DX |
| OFC10-F1 | P1 latent (simulated) | After `ORDER_ACK`, a single non-terminal by-COID read leaves the order `OPEN`, and `run_mode_a` never re-reads it in-run. The run ends `ENTRY_UNRESOLVED` with a real fill unknown to the ledger. A re-run recovers to `COMPLETED_EXACT_FLAT` (simulated). | Founder decision: (a) recovery clause in the attempt 03 release, recommended by Claude; or (b) CX-09 bounded re-read (code). Codex to assess. |
| VENUE-MIN | P1, disclosed | The venue minimum resets at 00:00Z (INFERRED); post-fee holding equals the minimum (zero headroom); entry only works near or above the prior close | Same-UTC-day bound; the probe; the BUY floor |
| CX-08 | P1 proposal | Size the entry from the live price | Not implemented |
| OFC6-F4 | P1, UNVERIFIED | An intraday BTC fee deduction would make every EXIT be killed before sending; a re-run recovers | Recovery needs authorization |
| OFC6-F5 | P1 | The engine permits a new entry after completion | Procedural: never re-run after a completed round trip |
| R21-UX | P2 | Effective approval window = the rest of the current UTC minute | Operational rule (§C5) |
| ACCT | open | Paper fee posting and accounting finality | Later read-only L-2 gate |

---

## C. Operational continuation

### C1. NEXT FOUNDER ACTION: Block DX (offline diagnostic)

**What this block is:** offline. No credentials, no broker connection. It only reads GitHub to fetch the tool by hash. It writes a sanitized return to `%USERPROFILE%\EAR-D13A2DX-<guid>`. No release is needed beyond your instruction to run it, since it connects to nothing.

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

**Expected output:**
- About 30 `PASS` lines covering integrity, continuity, correspondence and closure.
- Three lines of the form `PROPOSAL n: L … created … bar … (superseded from …) typed <class> approved … killed […] declined … intents …`.
- `TRANSMISSION BOUNDARY: <class>`.
- `SEND_INTENT: {…reason or http/code/message…}`.
- `DIAGNOSIS COMPLETE return sha256 …`.

**Acceptance:**
- exit 0;
- every check PASS;
- the boundary starts with `NOT_SENT` or `REJECTED`.

### C2. Then: Block DX-P (publish both returns, GitHub only)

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

**Expected:** `PUBLISHED attempt 01 + 02 returns founder/ear-0025-d11-evidence <sha>`.

### C3. Classification rule (fixed before the result; no reinterpretation)

| Boundary | Class | Action |
|---|---|---|
| `NOT_SENT_LATE_CHECK_BEFORE_TRANSPORT` / `NOT_SENT_SEND_GATE_ZERO_BYTES` | Operational (timing) | Renewal (§C6) → attempt 03 |
| `NOT_SENT_TRANSPORT_BEFORE_FIRST_BYTE` | Operational (transient network); HOLD if it repeats | Renewal → attempt 03 |
| `REJECTED…` 403 `40310000` | HOLD | Read the message. Account or venue state (D11R checks it). Correct only if the request is at fault. |
| `REJECTED…` 422 `42210000` | **Correction likely** (terms: notional, precision, TIF) | HOLD; correction package (for example CX-08) → new pin, tests, independent review → renewal |
| `OTHER` / `UNDETERMINED` / integrity FAIL | HOLD | Preserve; escalate |

### C4. Mandatory stop conditions (all phases)

**Stop, preserve everything, and report** on any of:
- any `STOP` / `FAIL` / `refused:` / `ABORTED` line;
- a non-zero exit;
- a hash or manifest mismatch;
- a state root holding folders other than the three in §B3;
- any AMBIGUOUS, `LEDGER_HALT`, `FILLS_UNVERIFIED`/`FILLS_INVALID`, reconciliation failure, or open exposure after a run;
- any order not in the journal or not approved;
- any unexpected prompt;
- the clock passing the start cut-off.

**Never:**
- edit, move or delete anything in `sentinel_paper_3000` or `%LOCALAPPDATA%\SentinelEAR`;
- hand over or re-register the binding;
- trade in the Alpaca dashboard;
- re-run `mode_a` without a release covering it.

### C5. Approval rule for any further attempt

At `approve BUY? >` / `approve EXIT? >`, type **exactly** `APPROVE <12 hex>` from the **current** `[CONTROLS]` line.

**Never:**
- an earlier token;
- `BUY`, `EXIT` or `yes`;
- quotes;
- Ctrl+C. Copy by mouse selection and right-click.

**Timing.** A proposal goes stale at the next UTC minute boundary after its decision bar completes. Type immediately anyway: a late token is refused with nothing sent, and the next proposal arrives. Anything other than the exact token is a **decline**, and a decline ends the entry phase.

### C6. Expired conditions and renewal (operating day 2026-12-03 UTC; start cut-off **2026-12-03T23:00:00Z** = Dec 3, 18:00 EST)

**Expired:**
- the D13 start cut-off of 2026-12-02;
- the venue-minimum day;
- the D11 report window (at 04:01:31Z).

**Renewal, in order.** Each step needs its own written founder release:

| Step | Gate | Procedure | Acceptance |
|---|---|---|---|
| R1 | **D11R**, read-only broker | `OFC-003` §4 block **unchanged** | `D11 ACCEPTED: digest <new> …`; 14/14; receipts ≥ 2; open orders 0; BTC 0; equity ≈ 3000 |
| R2 | **D2R** export, offline + GitHub | `OFC-004` D-0 to D-3 with `$Ev = ...\EAR-0025\founder_evidence_20261203` and `git switch -c founder/ear-0025-renewal-20261203` | Exporter PASS lines; published sha |
| R3 | **D2R** reconstruction and signature | **Codex** reconstructs the digest from the new Tier 2 export (INDEPENDENT). The operational lead publishes a sign block with constants (OFC-005 §3 pattern). If no independent reconstruction exists, the record must say so explicitly. | Founder-signed record published |
| R4 | **D15R** smoke, read-only broker | OFC-005 §5 pattern: new digest; probe `ofc010_venue_probe.py --utc-day-end 2026-12-04T00:00:00Z`; smoke folder count rules updated for the 4 existing folders | `D15 PASS … orders_sent 0` |
| R5 | Attempt 03 handoff | Pre-check verifier for all preserved folders (attempt 01, attempt 02, D15, D15R); step F and pre-START probe v2; BUY floor = 1.003/q_new; §C5 rule; OFC10-F1 decision | Codex review; founder written release |

### C7. Remaining pathway to D13 attempt 03

DX → classification → DX-P → (correction package if §C3 says so) → R1 → R2 → R3 → R4 → attempt 03 package → independent review → **founder written release** → attempt 03 → stage H export → independent post-execution reconciliation.

---

## D. Authority and verification

### D1. Who has said what

| Kind | Examples here |
|---|---|
| Founder observation | Console returns (D11, D15, attempts 01 and 02), founder-run tool outputs, all releases and signatures |
| Author verification | Claude's simulations and tests of its own tools and engine paths; Claude's reconstruction of digests; this handoff |
| Independent verification | Codex: EAR-0025 closure, C0, D2 reconstruction `e08c188`, D15 acceptance `a0cbbae` |

### D2. Gates that cannot be waived

1. Separate written founder release for **every** broker-connected step, read-only or order-capable.
2. Founder-signed D2 for the exact digest in use.
3. Pre-START feasibility probe inside the order-capable block.
4. Individual token approval of each BUY and EXIT.
5. Same-UTC-day bound and the start cut-off.
6. Stop conditions (§C4).
7. Diagnosis of attempt 02 before any order-capable execution.
8. No subsequent entry after a completed round trip.
9. Recovery only under separate authorization.

### D3. Deferred independent review

| Item | State |
|---|---|
| Codex D13 READY | Never issued |
| Independent review of `ofc009_attempt1_verify.py`, `ofc010_attempt02_diagnose.py`, `ofc010_venue_probe.py`, stage H tools | Pending |
| Independent post-execution reconciliation | Pending |
| OFC10-F1 assessment | Pending |

### D4. Prohibitions

- **No silent policy change.** A change to any policy field, threshold or rule needs a new digest, a founder-signed D2, and a disclosure in this file.
- No silent gate waiver.
- No mission expansion.
- No automatic or unattended orders.
- No live money.
- No push to `main`; no force-push.
- No credentials, account identifiers, account-derived hashes, binding key, registry contents or raw journals in any committed file, log or chat.

### D5. Transfer of command (OFC-011)

When Claude is unavailable, **Codex assumes primary operational coordination**.

**Codex may:**
- prepare diagnostics;
- prepare implementation corrections where justified;
- prepare verification procedures;
- prepare founder-executable instructions.

**Codex may not:**
- place orders;
- waive gates;
- expand the mission.

**Rules once Codex is the implementer:**
- Its work must be labelled **AUTHOR**, not independent.
- Independent review then requires a party that did not write the work.
- Codex keeps this file current (rolling rule) on its own branch.
- Codex cites the Claude commit this file was taken from.

GPT keeps strategic coordination. Gemini stays available for methodological oversight.
