# SL-PT-001 · OFC-005 · D2 adoption commands and the separate D15 rehearsal

**Participant:** Claude (Implementation / Operational Lead). **Activation: NONE.**

This package prepares two founder acts. It performs neither:

- **D2 adoption.** Only your signature and publication adopt D2. No model adopts it.
- **D15 deliberate-refusal rehearsal.** Run it only after a **separate written D15 release**.

**D13 is not authorized.** Nothing here sends an order. There is no live money and no automatic trading. No implementation code changed: the pin is still `1f157ece60dc231979ee00f596b97c7dc17f2cc7`, tree `283626bfb2f04bbd3648a37afb39dcaf36adf388`.

## 1. Standing evidence (pins)

| Item | Value | Class |
|---|---|---|
| Founder evidence | `founder/ear-0025-d11-evidence` @ `79af3baadb4e81ec6a735f1d347ee2d1058fd030` (3 files; `SHA256SUMS.txt` verified) | VERIFIED |
| Unsigned D2 | `D2_FOUNDER_DECISION_UNSIGNED.md`, sha256 `2910395df8930e63b0562ed21ac99f655721c5d682e1d439ff303a62f002d144` | VERIFIED |
| Codex disposition | `e08c188479726b836f5a8e491cfa1ae5080fc45b`, `CODEX_OFC_004_RETURN.md`: **READY FOR FOUNDER D2 ADOPTION**; reconstructed digest matches | DOCUMENTED (Codex) |
| Adopted object | digest `e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b` | VERIFIED ×3 (founder export, Codex, Claude; see below) |
| Claude rebuild | `freeze_policy_from_account("3000", "3000", {min 0.00001676, increments 0.000000001})` gives digest `e4f5a774…602b` and Mode A q `0.000016803` | COMPUTED |
| D11 observed | 2026-12-02T04:01:31Z | OBSERVED (founder) |
| Same UTC day ends | **2026-12-03T00:00:00Z** = Dec 2, 19:00 EST | COMPUTED |
| `mode_a` refuses the report | after 2026-12-03T04:01:31Z | COMPUTED |

## 2. The populated unsigned D2 record

**File:** `D2_FOUNDER_DECISION_POPULATED_UNSIGNED.md`, sha256 **`0e885a5350796d71a65b1047c5dd260ee6646b3d9ed4f15133abe6cf63c12ee5`**.

It is your published unsigned record with **one** line changed: the Codex placeholders are filled.

```diff
-- [ ] Codex independent reconstruction from `D11_TIER2_EXPORT.json`: digest `<Codex value>`, commit `<Codex evidence commit>`, disposition **READY FOR FOUNDER D2 ADOPTION**
+- [ ] Codex independent reconstruction from `D11_TIER2_EXPORT.json`: digest `e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b`, commit `e08c188479726b836f5a8e491cfa1ae5080fc45b`, disposition **READY FOR FOUNDER D2 ADOPTION**
```

**What is unchanged:**
- The status stays UNSIGNED and the signature line stays blank.
- The checkboxes stay unticked.
- Disclosed limit 2 (dynamic venue minimum) is kept verbatim.
- Your published file on `founder/ear-0025-d11-evidence` is not touched.

Block D2-1 rebuilds this exact file on your machine from **your own** published unsigned record. It must reach the same sha256. This gives two derivations with the same bytes.

## 3. D2 adoption: your signature, then publication (offline + GitHub)

Run this in the same Windows PowerShell 5.1 window and repository as OFC-004. **No broker connection. No credentials.**

### D2-1 · Verify pins, rebuild the populated record, sign

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Set-Location -LiteralPath 'C:\Users\gosur\Sentinel_EAR'
    $Digest  = 'e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b'
    $FEv     = '79af3baadb4e81ec6a735f1d347ee2d1058fd030'
    $Codex   = 'e08c188479726b836f5a8e491cfa1ae5080fc45b'
    $PopSha  = '0e885a5350796d71a65b1047c5dd260ee6646b3d9ed4f15133abe6cf63c12ee5'
    $Dir     = 'experiments/sl-pt-001/state_collector/EAR-0025'
    if (git status --porcelain) { throw 'STOP: working tree not clean.' }

    git fetch origin founder/ear-0025-d11-evidence codex/ear-0025-independent-closure
    if ($LASTEXITCODE -ne 0) { throw 'STOP: fetch failed.' }
    if ((git rev-parse origin/founder/ear-0025-d11-evidence) -ne $FEv) { throw 'STOP: founder branch moved from the pin.' }
    git merge-base --is-ancestor $Codex origin/codex/ear-0025-independent-closure
    if ($LASTEXITCODE -ne 0) { throw 'STOP: Codex commit not on its branch.' }

    $Tmp = Join-Path ([IO.Path]::GetTempPath()) ('ofc005-' + [guid]::NewGuid().ToString('N')); New-Item -ItemType Directory $Tmp | Out-Null
    $U = Join-Path $Tmp 'unsigned.md'; $C = Join-Path $Tmp 'codex.md'
    cmd /c "git show ${FEv}:$Dir/founder_evidence/D2_FOUNDER_DECISION_UNSIGNED.md > `"$U`""
    cmd /c "git show ${Codex}:$Dir/CODEX_OFC_004_RETURN.md > `"$C`""
    if ((Get-FileHash $U -Algorithm SHA256).Hash.ToLower() -ne '2910395df8930e63b0562ed21ac99f655721c5d682e1d439ff303a62f002d144') { throw 'STOP: unsigned record differs from its manifest.' }
    $CT = [IO.File]::ReadAllText($C)
    if (-not $CT.Contains($Digest) -or -not $CT.Contains('READY FOR FOUNDER D2 ADOPTION')) { throw 'STOP: Codex return lacks the digest or the disposition.' }

    $Utf8 = New-Object Text.UTF8Encoding $false
    function Swap([string]$T, [string]$Old, [string]$New, [int]$N) {
        $k = ([regex]::Matches($T, [regex]::Escape($Old))).Count
        if ($k -ne $N) { throw "STOP: expected $N occurrence(s), found ${k}: $Old" }
        return $T.Replace($Old, $New)
    }
    $T = [IO.File]::ReadAllText($U, $Utf8)
    $T = Swap $T 'digest `<Codex value>`, commit `<Codex evidence commit>`' ("digest ``$Digest``, commit ``$Codex``") 1
    $P = Join-Path $Tmp 'populated.md'; [IO.File]::WriteAllText($P, $T, $Utf8)
    if ((Get-FileHash $P -Algorithm SHA256).Hash.ToLower() -ne $PopSha) { throw 'STOP: populated record differs from the published Claude derivation.' }
    if (-not $T.Contains("Policy digest | ``$Digest``")) { throw 'STOP: adopted digest not in the record.' }

    Get-Content -LiteralPath $P            # READ IT. This is what you sign.
    ''
    $Typed = Read-Host 'To ADOPT D2, type the full 64-hex policy digest (anything else aborts)'
    if ($Typed.Trim() -ne $Digest) { Remove-Item -Recurse $Tmp; throw 'ABORTED: nothing signed.' }
    $Name = (Read-Host 'Founder name as it should appear on the signature line').Trim()
    if (-not $Name -or $Name.Length -gt 80 -or $Name -match '[\r\n_`|]') { Remove-Item -Recurse $Tmp; throw 'ABORTED: invalid name.' }
    $Utc = [DateTime]::UtcNow.ToString("yyyy-MM-dd'T'HH:mm:ss'Z'")

    $T = Swap $T '(UNSIGNED DRAFT)' '(SIGNED)' 1
    $T = Swap $T '**Status: UNSIGNED. Adopts nothing until the Founder signs below.** Activation: NONE.' '**Status: SIGNED by the Founder (see Signature). Adopts the digest below for the first governed paper round trip only.** Activation: NONE.' 1
    $T = Swap $T '- [ ] ' '- [x] ' 3
    $T = Swap $T 'Founder: ______________________   Date/time (UTC): ______________________' "Founder: $Name   Date/time (UTC): $Utc" 1
    $script:D2Signed = Join-Path $Tmp 'D2_FOUNDER_DECISION_SIGNED.md'
    [IO.File]::WriteAllText($script:D2Signed, $T, $Utf8)
    $script:D2SignedSha = (Get-FileHash $script:D2Signed -Algorithm SHA256).Hash.ToLower()
    ''
    Get-Content -LiteralPath $script:D2Signed
    "D2 SIGNED LOCALLY (not yet published): sha256 $script:D2SignedSha  at $Utc"
}
```

**Expected:**
1. The populated record is displayed.
2. Two prompts: the digest, then your name.
3. The signed record is displayed.
4. The last line reads `D2 SIGNED LOCALLY (not yet published): sha256 <64 hex> at <UTC>`.

Nothing is committed yet.

### D2-2 · Publish (GitHub only), then return to the pin

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Set-Location -LiteralPath 'C:\Users\gosur\Sentinel_EAR'
    $Impl = '1f157ece60dc231979ee00f596b97c7dc17f2cc7'; $FEv = '79af3baadb4e81ec6a735f1d347ee2d1058fd030'
    $Ev = 'experiments\sl-pt-001\state_collector\EAR-0025\founder_evidence'
    if (-not $script:D2Signed -or (Get-FileHash $script:D2Signed -Algorithm SHA256).Hash.ToLower() -ne $script:D2SignedSha) { throw 'STOP: run D2-1 in this window first.' }
    if ((Read-Host 'Type PUBLISH to commit and push the signed D2') -ne 'PUBLISH') { throw 'ABORTED: nothing published.' }
    if (git status --porcelain) { throw 'STOP: working tree not clean.' }
    if (git branch --list founder/ear-0025-d11-evidence) { git switch founder/ear-0025-d11-evidence }
    else { git switch -c founder/ear-0025-d11-evidence --track origin/founder/ear-0025-d11-evidence }
    if ($LASTEXITCODE -ne 0) { throw 'STOP: switch failed.' }
    if ((git rev-parse HEAD) -ne $FEv) { throw 'STOP: local founder branch is not at the evidence pin.' }
    $Dst = Join-Path $Ev 'D2_FOUNDER_DECISION_SIGNED.md'
    if (Test-Path -LiteralPath $Dst) { throw 'STOP: a signed D2 already exists.' }
    Copy-Item -LiteralPath $script:D2Signed -Destination $Dst
    [IO.File]::WriteAllText((Join-Path $Ev 'SHA256SUMS_D2.txt'), ("{0}  D2_FOUNDER_DECISION_SIGNED.md`n" -f $script:D2SignedSha), (New-Object Text.UTF8Encoding $false))
    foreach ($L in Get-Content (Join-Path $Ev 'SHA256SUMS.txt')) { $h, $n = $L -split '\s+', 2; if ((Get-FileHash (Join-Path $Ev $n) -Algorithm SHA256).Hash.ToLower() -ne $h) { throw "STOP: $n changed." } }
    git add -- "$Ev\D2_FOUNDER_DECISION_SIGNED.md" "$Ev\SHA256SUMS_D2.txt"
    if ((git diff --cached --name-only).Count -ne 2) { throw 'STOP: unexpected staged files.' }
    git commit -m "SL-PT-001 OFC-005: Founder D2 SIGNED - adopts policy digest e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b for the first governed paper round trip only. No D15/D13 authority. Activation: NONE"
    git push origin founder/ear-0025-d11-evidence
    if ($LASTEXITCODE -ne 0) { throw 'STOP: push failed.' }
    $Pub = git rev-parse HEAD
    if ((git ls-remote origin refs/heads/founder/ear-0025-d11-evidence).Split()[0] -ne $Pub) { throw 'STOP: remote does not show the commit.' }
    git switch --detach $Impl
    "D2 ADOPTED AND PUBLISHED founder/ear-0025-d11-evidence $Pub  signed-file sha256 $script:D2SignedSha"
}
```

**Return:** the `D2 ADOPTED AND PUBLISHED … <sha>` line.

**What the publication does:**
- It adds two files: the signed record and a new one-line manifest, `SHA256SUMS_D2.txt`.
- The unsigned record and the original manifest stay byte-identical. The block re-verifies the manifest before committing.

**D2 grants no execution authority.**

## 4. Dynamic venue minimum: preserved and quantified (P1, disclosed)

D2 disclosed limit 2 is carried forward unchanged. OFC-005 adds numbers, and **corrects one earlier statement**.

| Fact | Value | Class |
|---|---|---|
| Venue minimum basis | Alpaca: `min_order_size` = $1 notional ÷ **last close** (one docs version says 10 ÷ price; the D11 value 0.00001676 is consistent only with $1, implying a close of ≈ $59,648–59,684) | DOCUMENTED / COMPUTED |
| Entry notional floor | Alpaca enforces a $1 minimum on **entry** orders | DOCUMENTED |
| Exit | no notional minimum is documented for sells; the exit needs quantity ≥ `min_order_size` | DOCUMENTED (absence) → **UNVERIFIED** |
| Mode A entry | q = 0.000016803; post-fee holding floor(q × 0.9975) = **0.000016760 = the minimum exactly** | COMPUTED (Codex agrees) |
| **Correction** | The D11 reservation $1.01 is ceil-to-cent, so the D11 limit was in (59,365.6, 59,959.3]. The entry notional at D11 was in **($0.9975, $1.0075]**, not "≈ $1.0075" as stated earlier. The export cannot show it cleared $1. | COMPUTED |
| Venue refuses the BUY | below a limit price of **$59,513.18** (1/q) | COMPUTED |
| OFC-005 go floor | a limit price of **$59,691.73** or more (q × L ≥ $1.003; 0.3% margin for drift between D15 and D13) | COMPUTED |
| What this means | Mode A sizing pins the entry to about $1 **at the last close**. The entry is feasible only while BTC trades at or slightly above the previous daily close. | COMPUTED |
| Minimum update cadence | daily close, so it may change at 00:00 UTC | **INFERRED**. The probe tests this live (§5, D15-1) |
| If the minimum rises after the BUY | the 0.000016760 holding becomes unsellable: no closure, round trip INCOMPLETE. Capital at stake is about $1 of paper money. | COMPUTED consequence |

**Bounds (no code change):**
1. D15 and D13 finish within the D11 UTC day. The D15 cut-off is **2026-12-02T23:00Z**, which leaves 60 minutes for D13 before 00:00Z.
2. Live re-check at D15:
   - the venue minimum must still equal 0.00001676;
   - the post-fee holding must be sellable;
   - q × L must be ≥ $1.003.
   The read-only probe (§5) checks all three.
3. Carry-forward rule for D13. This is not authorized here; it is recorded for the D13 package. Before typing `APPROVE` on the BUY, the displayed limit must be ≥ $59,691.73. Otherwise decline.
4. If D15 STOPs on price, waiting is allowed: re-run D15-1 and D15-2 later within the window. If the window is lost or the minimum changes, repeat D11. That gives a new digest and needs a new D2.

**Recommended future correction (not implemented; it is not a blocker).** Mode A should size the entry to `max(smallest exitable q, ceil($1 × (1 + margin) / L))`. It should also check exit sellability against the venue minimum read at exit time. That needs a new pin, tests, Codex review, D11 and D2. It is proposed as candidate **CX-08** for after the first round trip.

## 5. D15 deliberate-refusal rehearsal: READ-ONLY, REQUIRES A SEPARATE WRITTEN D15 RELEASE

**Suggested release text** (your words govern):

> "D15 released: one read-only venue-minimum probe and one `mode_a smoke` against the $3,000 paper account, policy digest e4f5a774…602b, journal `%USERPROFILE%\sentinel_paper_3000`. No orders. D13 not authorized."

**What D15 proves.** On the live paper account, with the adopted digest, the governed engine:
- binds the account;
- registers the state root;
- renders a real Mode A proposal with `SIGNAL: NONE — OPERATIONAL TEST`;
- refuses it by design;
- closes with **zero orders**.

### Prerequisites

1. **D2 published.** The block checks the remote.
2. The same window as OFC-003 and OFC-004: `$ReportPath` is set. Otherwise the block asks for it.
3. Clean checkout at `$Impl`, detached. D2-2 leaves you there.
4. The $3,000 paper account's key and secret. No other account.
5. No Sentinel process running. The paper account has no open orders and no BTC position.
6. Current UTC time is before **2026-12-02T23:00Z** (Dec 2, 18:00 EST).
7. `%USERPROFILE%\sentinel_paper_3000` either does not exist yet or is the root already registered. First use registers it.

### D15 block (one window; two read-only programs; credentials process-only)

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Set-Location -LiteralPath 'C:\Users\gosur\Sentinel_EAR'
    $Impl = '1f157ece60dc231979ee00f596b97c7dc17f2cc7'; $Tree = '283626bfb2f04bbd3648a37afb39dcaf36adf388'
    $Digest = 'e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b'
    $ProbeSha = 'f49c42bd86fab5f92722eadc146ebddb05a724ced515a19348ec77efc193ab12'
    $Dir = 'experiments/sl-pt-001/state_collector/EAR-0025'
    $Cutoff = [DateTime]::Parse('2026-12-02T23:00:00Z').ToUniversalTime()
    if ([DateTime]::UtcNow -ge $Cutoff) { throw 'STOP: past the D15 cut-off (23:00Z). Repeat D11; a new D2 follows.' }
    if ((git rev-parse HEAD) -ne $Impl -or (git rev-parse 'HEAD^{tree}') -ne $Tree -or (git status --porcelain)) { throw 'STOP: clean pinned checkout required.' }

    # 0. D2 must be published (remote), signed, for this digest
    git fetch origin founder/ear-0025-d11-evidence claude/ear-0025-bounded-closure
    if ($LASTEXITCODE -ne 0) { throw 'STOP: fetch failed.' }
    $Tmp = Join-Path ([IO.Path]::GetTempPath()) ('ofc005d15-' + [guid]::NewGuid().ToString('N')); New-Item -ItemType Directory $Tmp | Out-Null
    $S = Join-Path $Tmp 'd2.md'
    cmd /c "git show origin/founder/ear-0025-d11-evidence:$Dir/founder_evidence/D2_FOUNDER_DECISION_SIGNED.md > `"$S`" 2>nul"
    $D2 = if (Test-Path $S) { [IO.File]::ReadAllText($S) } else { '' }
    if (-not $D2.Contains('(SIGNED)') -or -not $D2.Contains("Policy digest | ``$Digest``") -or $D2.Contains('Founder: ____')) { throw 'STOP: no published signed D2 for this digest.' }

    # 0b. the private report: same file, manifest intact, outside the repository
    if (-not $ReportPath -or -not (Test-Path -LiteralPath $ReportPath)) { $script:ReportPath = (Read-Host 'Path of the ACCEPTED private preflight_report.json').Trim('"') }
    $Rp = (Resolve-Path -LiteralPath $ReportPath).Path
    if ($Rp.StartsWith((Get-Location).Path, [StringComparison]::OrdinalIgnoreCase)) { throw 'STOP: the report must stay outside the repository.' }
    $Entry = @(Get-Content -LiteralPath (Join-Path (Split-Path $Rp) 'SHA256SUMS.txt') | Where-Object { $_ -match '^[0-9a-f]{64}\s+preflight_report\.json$' })
    $RepSha = (Get-FileHash -LiteralPath $Rp -Algorithm SHA256).Hash.ToLower()
    if ($Entry.Count -ne 1 -or $RepSha -ne ($Entry[0] -split '\s+')[0]) { throw 'STOP: report manifest mismatch.' }
    if ((Get-Content -LiteralPath $Rp -Raw | ConvertFrom-Json).proposed_policy.digest -ne $Digest) { throw 'STOP: report digest is not the adopted digest.' }

    # 0c. the probe, byte-verified from Claude's branch
    $Probe = Join-Path $Tmp 'ofc005_venue_minimum_probe.py'
    cmd /c "git show origin/claude/ear-0025-bounded-closure:$Dir/ofc005_venue_minimum_probe.py > `"$Probe`""
    if ((Get-FileHash $Probe -Algorithm SHA256).Hash.ToLower() -ne $ProbeSha) { throw 'STOP: probe bytes differ from OFC-005.' }

    $StateRoot = Join-Path $HOME 'sentinel_paper_3000'
    Set-Location -LiteralPath '.\harness'
    $St0 = (& py -3.12 -B -m sl_pt_001i.binding status | Out-String); "binding before: $St0"
    if ($St0 -notmatch 'key present: yes' -or $St0 -notmatch 'authority held: no') { throw 'STOP: binding domain not ready, or authority held.' }
    if ($St0 -notmatch 'registered root: none' -and $St0 -notmatch [regex]::Escape("registered root: $StateRoot")) { throw 'STOP: another paper state root is registered.' }
    $Start = Get-Date

    try {
        foreach ($Item in @(@{ N = 'APCA_API_KEY_ID'; P = 'Alpaca PAPER key ID (3000 USD account)' },
                            @{ N = 'APCA_API_SECRET_KEY'; P = 'Alpaca PAPER secret' })) {
            $Sec = Read-Host $Item.P -AsSecureString; $B = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($Sec)
            try { [Environment]::SetEnvironmentVariable($Item.N, [Runtime.InteropServices.Marshal]::PtrToStringBSTR($B), 'Process') }
            finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($B); $Sec.Dispose() }
        }
        # D15-1  read-only venue-minimum probe (two GETs; writes nothing)
        & py -3.12 -I -B $Probe --preflight-report $Rp --adopt-policy-digest $Digest
        if ($LASTEXITCODE -ne 0) { throw "STOP: probe exit $LASTEXITCODE. The smoke was NOT run." }
        # D15-2  deliberate-refusal smoke: press ENTER at the prompt (type nothing)
        & py -3.12 -B -m sl_pt_001i.mode_a smoke --preflight-report $Rp --adopt-policy-digest $Digest --journal-dir $StateRoot --live
        $Exit = $LASTEXITCODE
    } finally { Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue }
    if ($Exit -ne 0) { throw "STOP: smoke exited $Exit. Preserve $StateRoot." }

    # D15-3  acceptance checks on the private artefacts
    $F = @(Get-ChildItem -LiteralPath $StateRoot -Directory -Filter 'mode_a_smoke_*' | Where-Object { $_.CreationTime -ge $Start })
    if ($F.Count -ne 1) { throw 'STOP: missing or ambiguous smoke folder.' }
    $Res = Get-Content (Join-Path $F[0].FullName 'smoke_result.json') -Raw | ConvertFrom-Json
    $Txt = [IO.File]::ReadAllText((Join-Path $F[0].FullName 'smoke_terminal.txt'))
    $Types = @($Res.journal_types)
    if ($Res.kind -ne 'SMOKE_TEST' -or $Res.declined -ne $true -or $Res.orders_sent -ne 0 -or $Res.journal_verified -ne $true) { throw 'STOP: smoke result not a clean decline.' }
    if ($Res.policy_digest -ne $Digest -or $Res.preflight_report_sha256 -ne $RepSha) { throw 'STOP: digest or report hash differs.' }
    foreach ($t in 'ACCOUNT_BINDING_CHECK', 'PROPOSAL', 'DECLINED', 'CLOSURE') { if ($Types -notcontains $t) { throw "STOP: journal lacks $t." } }
    foreach ($t in 'SEND_INTENT', 'ORDER_ACK', 'TERMINAL', 'NOT_SENT', 'REJECTED', 'AMBIGUOUS', 'LEDGER_HALT', 'AUTHORITY_REFUSED') { if ($Types -contains $t) { throw "STOP: journal contains $t." } }
    if (-not $Txt.Contains('SIGNAL: NONE')) { throw 'STOP: operational-test banner missing.' }
    $M = [regex]::Match($Txt, '\[PROPOSAL\] BUY ([0-9.]+) BTC/USD @ limit ([0-9.]+)')
    if (-not $M.Success -or $M.Groups[1].Value -ne '0.000016803') { throw 'STOP: proposal size is not 0.000016803.' }
    $N = [decimal]$M.Groups[1].Value * [decimal]$M.Groups[2].Value
    if ($N -lt [decimal]'1.003') { throw "STOP: smoke proposal notional $N < 1.003 (limit $($M.Groups[2].Value) < 59691.73)." }
    $St1 = (& py -3.12 -B -m sl_pt_001i.binding status | Out-String); "binding after: $St1"
    if ($St1 -notmatch [regex]::Escape("registered root: $StateRoot") -or $St1 -notmatch 'authority held: no') { throw 'STOP: root not registered to sentinel_paper_3000, or authority still held.' }
    Set-Location -LiteralPath '..'
    "D15 PASS: SMOKE_DECLINED  orders_sent 0  journal verified  digest $Digest  proposal 0.000016803 @ $($M.Groups[2].Value) (notional $([math]::Round($N,6)))  UTC $([DateTime]::UtcNow.ToString('s'))Z"
    "journal types: $($Types -join ',')"
}
```

### Expected output (order)

```
binding before: key present: yes; registered root: none; d11 receipts: 1; retired roots: 0; authority held: no
Alpaca PAPER key ID (3000 USD account): ********
Alpaca PAPER secret: ********
asset BTC/USD  min_order_size 0.00001676  min_trade_increment 0.000000001  price_increment 0.000000001
quote bid <…>  ask <…>
PASS  asset active and tradable: status active tradable True
PASS  venue min_order_size equals the adopted (D11) minimum: venue 0.00001676 adopted 0.00001676
PASS  venue increments equal the adopted increments: …
PASS  post-fee holding >= venue minimum (exit sellable now): held 0.00001676 venue min 0.00001676
PASS  entry notional q x L >= $1.003 (venue $1 + 0.3% margin): q 0.000016803 x L <…> = $1.00…
PASS  before the D15 cut-off (60 min before the UTC day ends): …
INFO  venue refuses the BUY below L = $59,513.18 (1/q); margin now …%
INFO  this probe's floor: L >= $59,691.72 ($1.003/q); re-check the smoke's limit against it
INFO  1/ask on the 9-dp grid = …; venue minimum 0.00001676
INFO  cadence: …
INFO  time left in the UTC day: …
PROBE PASS
==== SENTINEL INTRADAY TERMINAL | OPERATIONAL_TEST | PAPER READS + LIVE DATA (no order client) ====   (three renders)
[PROPOSAL] BUY 0.000016803 BTC/USD @ limit <L>  IOC  reason E0_ENTRY
[SIGNAL]   SIGNAL: NONE — OPERATIONAL TEST …
smoke test: this proposal will be DECLINED whatever you type >        <- press ENTER
[CLOSURE] operational: yes (FLAT)  accounting final: no …
SMOKE_DECLINED  folder=C:\Users\…\sentinel_paper_3000\mode_a_smoke_<UTC>_<hex>
binding after: key present: yes; registered root: C:\Users\…\sentinel_paper_3000; d11 receipts: 1; retired roots: 0; authority held: no
D15 PASS: SMOKE_DECLINED  orders_sent 0  journal verified  digest e4f5…  proposal 0.000016803 @ <L> (notional <…>)  UTC <…>Z
journal types: ENGINE_START,ACCOUNT_BINDING_CHECK,…,PROPOSAL,DECLINED,RECONCILE,CLOSURE
```

The cadence line is **INFO, not a gate**:
- "does NOT follow the live price" supports the daily-close inference.
- "INCONCLUSIVE" leaves it inferred.

The probe-floor line prints $59,691.72, the plain value of $1.003/q. The smoke check uses q × L ≥ $1.003 exactly, which needs L ≥ $59,691.73.

## 6. Mandatory stop conditions (any one: stop, preserve everything, report the line)

| # | Condition | Meaning / next step |
|---|---|---|
| S1 | Any `STOP` or `refused:` from the block, the probe or the smoke | Do not retry blindly; report the line. |
| S2 | No published signed D2, or a digest other than `e4f5a774…602b` | D2 not adopted; D15 cannot start. |
| S3 | The time is at or past 2026-12-02T23:00Z, or `mode_a` refuses for report age | Repeat D11, then a new D2. |
| S4 | Probe: the venue minimum is not 0.00001676, increments changed, or the asset is not active/tradable | The adopted policy is stale. Repeat D11, then a new D2. |
| S5 | Probe or smoke: notional < $1.003, i.e. a limit below $59,691.73 | Price is below the go floor. Wait and re-run the whole block later in the window (the smoke is safe to repeat), or stop for the day. |
| S6 | Exit code 3 or any binding failure: "different account", "no private binding receipt", "another paper state root is registered", "retired" | Wrong account, report or root. Do not hand over or re-register without a separate decision. |
| S7 | GENESIS refusal (broker cash/BTC differ from the report) | The account changed since D11. Repeat D11. |
| S8 | Any journal record SEND_INTENT, ORDER_ACK, TERMINAL, NOT_SENT, REJECTED, AMBIGUOUS, LEDGER_HALT; `orders_sent` ≠ 0; any order in the Alpaca dashboard | **P0.** Stop all activity; preserve the state root and the smoke folder; report. |
| S9 | A prompt other than the two credential prompts and the smoke prompt (for example, an account number) | Not on the pin. Stop. |
| S10 | `authority held: yes` after the run | Stale authority lock. Do not delete it; report. |

## 7. Evidence custody

- **Stays private (never committed):**
  - the state root `sentinel_paper_3000` and its journal;
  - the smoke folder (`smoke_result.json`, `smoke_terminal.txt`, `journal_snapshot.jsonl`, which can contain balances);
  - the probe's console text, which holds a quote only and is safe to share but needs no committing;
  - the private report and the binding domain.
- **Return to the A-Team:** the `D15 PASS: …` and `journal types: …` lines. They contain no account data. On a STOP, return the STOP line.
- **No D15 export is committed.** The Stage H exporter applies after D13.

## 8. After D15

| Gate | Status |
|---|---|
| D2 | Ready for your signature (§3). Adopted only by your D2-1 and D2-2. |
| D15 | Ready, **conditional on your separate written release**. Must start before 23:00Z Dec 2. |
| D13 | **Not authorized.** It needs its own written release after D15 PASS is reviewed. It carries the BUY limit ≥ $59,691.73 rule (§4.3) and the same-UTC-day bound. |

## 9. Files (this package)

| File | sha256 |
|---|---|
| `OFC-005_D2_ADOPTION_AND_D15.md` | see `SHA256SUMS.txt` |
| `D2_FOUNDER_DECISION_POPULATED_UNSIGNED.md` | `0e885a5350796d71a65b1047c5dd260ee6646b3d9ed4f15133abe6cf63c12ee5` |
| `ofc005_venue_minimum_probe.py` | `f49c42bd86fab5f92722eadc146ebddb05a724ced515a19348ec77efc193ab12` |

The probe was exercised offline against stub inputs: the D11 policy, a notional below the floor, a price below $1, a changed minimum, and a time past the cut-off. Each case gave the expected PASS or STOP. Its only live dependency is the pinned GET-only `ReadOnlyTransport`. This is Claude's own test of Claude's own tooling. It is **not** independent verification.

**PowerShell not machine-checked here.** This environment has no PowerShell, so the blocks above were not parsed or run. Their file-transforming logic was reproduced in Python:
- the populated sha256 matches;
- the signature replacement counts are 1, 1, 3 and 1, as asserted.

A parse error stops the block before it does anything. Report it verbatim.

**Supersedes:** `FOUNDER_COMMANDS.md` stages E and F, for this D11 report.
