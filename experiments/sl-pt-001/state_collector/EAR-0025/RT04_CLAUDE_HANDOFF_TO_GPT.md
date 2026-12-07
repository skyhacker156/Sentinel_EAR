# RT04: Claude handoff to GPT


> **UPDATE:** broker read COMPLETE; FD-RT04X-1 approved and built. Sections 1 and 4 to 6 are superseded. **Do not run section 5 again.** Current: `RT04X_CLAUDE_CANDIDATE.md`. Next: Codex check of RT04-X.
2026-12-06. Activation NONE. Track A HOLD. **Start here;** this is the current summary of Claude's RT04 returns. It authorizes nothing.

## 1. State

| Item | Status |
|---|---|
| RT04 | UNRESOLVED, certified=no; one BUY filled, no EXIT sent |
| E1 (ledger side) | COMPLETE, PASS |
| FD-RECON-1 build and offline test | COMPLETE (founder-approved) |
| Codex check of the reader | HOLD at `54330a7`, corrected; **re-check PENDING: the next action** |
| Broker read | NOT RELEASED |
| RT04-X (exit-only successor) | PROPOSED; not authorized, not built, no pin |

## 2. Findings

1. **Ledger at RECONCILE seq 251:** cash $2,989.816430582, BTC 0.000220568. BUY filled in full at 46169.75, gross $10.183569418.
2. **Broker values at seq 251 were never recorded.** The historical deltas stay UNKNOWN permanently; a later read is a new checkpoint.
3. **Established defect:** after a BUY the harness accepts exactly $0 of cash difference. Sufficient to block the EXIT; not shown to be the only
   cause. Codex confirmed by static review (`99d3894`).
4. **Fee UNKNOWN.** Alpaca's sample CFEE record has no order or fill link, so per-fill certification may be unsatisfiable.
5. **No command at `760790b` can exit** a held position, and the sealed RT04 closure can never be certified as it stands.
6. **Correction to `RT04_CLAUDE_RECONCILIATION.md` section 5 item 4:** "one pinned cent-rounding rule, taken from E2" is WITHDRAWN. Codex is right
   that one reading cannot identify the venue's rule. RT04-X needs a separate founder-approved tolerance.
7. **Exit price floor:** $10.03 needs a bid of at least $45,473.51 (0.000220568 BTC held) or $45,587.60 (0.000220016, illustrative).

## 3. Pins

| Item | Value |
|---|---|
| Reader candidate | `15ddf398c835529a7860442e9b085d009db8bdc0`, tree `b873966d5da620f4d6c23a3880aa41a7596b4ec1` |
| Reader SHA-256 | `6758cf79219ce3513842bae545037529f58a4a81e4807277a79c487e8f426304` |
| Tests SHA-256 | `b5b22ad3ceab3e466b92bc6b1805a7474f812e969a723bbc8ccd6b28ef6c0cf8` |
| Proposed release SHA-256 | `40d1e40e0be5ed7d1bc394774b0c117b4489a3a3cf6bbdb6006a3c0689f39fd5`, expires 2026-12-08T05:00:00Z |
| RT04 closure | `8453cfd96b132ea11dcaa47ccc7f8fdc917cf51d6359537ba02b83a446a77b39` |
| Harness baseline | `760790b9cba94fe1cabaadd8e2d19ef3a5975724` |

Details, same folder: `FD_RECON_1_EMPTY_ID_CORRECTION.md` (current pins), `FD_RECON_1_SHORT_ID_CORRECTION.md`, `FD_RECON_1_PRIVACY_CORRECTION.md`, `FD_RECON_1_CLAUDE_READER.md` (original; its pins are superseded), `RT04_CLAUDE_E1_RESULT.md`, `RT04_CLAUDE_RECONCILIATION.md`.

## 4. Proposed dispatches

**Codex (send now)**
> Subutai: FD-RECON-1 targeted reader verification. Review only `rt04_recon/rt04_recon_read.py`, its tests and `FD-RECON-1_RELEASE.json` at 15ddf398c835529a7860442e9b085d009db8bdc0
> (under experiments/sl-pt-001/state_collector/EAR-0025). Confirm: (1) GET-only, one host, fixed paths, no retry; (2) account binding checked before any other read;
> (3) early refusals send nothing and leave the release unused; (4) no identifiers or credentials printed or saved, journal and closure untouched; (5) delta sign
> correct, no fee or cause inferred; (6) digests match. Focus on FD_RECON_1_EMPTY_ID_CORRECTION.md (your 54330a7 HOLD). Run the new test offline. Return PASS or HOLD with findings on your branch. No broker access, no broad regression. Activation NONE.

**Founder (only after Codex PASS)**
> FD-RECON-1-RUN: RELEASE ONE GET-ONLY RT04 RECONCILIATION READ UNDER EXACT RELEASE SHA-256 40d1e40e0be5ed7d1bc394774b0c117b4489a3a3cf6bbdb6006a3c0689f39fd5. ONE RUN, NO RETRY. NO ORDER, CANCEL, EXIT, RECOVERY, POLICY CHANGE OR FEE INFERENCE.

**Claude:** standby. On Codex HOLD, fix only the finding (new digests). On read output, report the new-checkpoint deltas and draft the RT04-X decision.
**Gemini:** standby.
**GPT:** update FOUNDER_SITREP.md with the corrected pins.

## 5. Founder run block (ONLY after Codex PASS and FD-RECON-1-RUN)

Windows PowerShell 5.1, new window, RT04 PC. It asks for the release digest, then the paper API key and secret (hidden). Untested on Windows.

```powershell
& {
$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$Rel = (Read-Host 'FD-RECON-1-RUN release SHA-256').Trim().ToLower()
$Base = 'https://raw.githubusercontent.com/skyhacker156/Sentinel_EAR/15ddf398c835529a7860442e9b085d009db8bdc0/experiments/sl-pt-001/state_collector/EAR-0025/rt04_recon/'
$Dir = Join-Path $env:TEMP ('rt04-recon-' + [guid]::NewGuid().ToString('N')); New-Item -ItemType Directory -Path $Dir | Out-Null
$X = Join-Path $Dir 'rt04_recon_read.py'; $R = Join-Path $Dir 'FD-RECON-1_RELEASE.json'
Invoke-WebRequest -UseBasicParsing -OutFile $X -Uri ($Base + 'rt04_recon_read.py')
Invoke-WebRequest -UseBasicParsing -OutFile $R -Uri ($Base + 'FD-RECON-1_RELEASE.json')
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $X).Hash.ToLower() -ne '6758cf79219ce3513842bae545037529f58a4a81e4807277a79c487e8f426304') { throw 'READER MISMATCH - STOP' }
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $R).Hash.ToLower() -ne $Rel) { throw 'RELEASE MISMATCH - STOP' }
$C = @(Get-ChildItem -Path (Join-Path $env:USERPROFILE 'ofc*\start-rt04\P21_OPERATIONAL_CLOSURE.json') | Where-Object { (Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash.ToLower() -eq '8453cfd96b132ea11dcaa47ccc7f8fdc917cf51d6359537ba02b83a446a77b39' })
if ($C.Count -lt 1) { throw 'RT04 CLOSURE NOT FOUND - STOP' }
py -3.12 -I -B $X check $R $Rel $C[0].FullName
if ($LASTEXITCODE -ne 0) { throw 'CHECK FAILED - STOP' }
$k = $null; $s = $null; $M = [Runtime.InteropServices.Marshal]
try {
  $k = Read-Host 'APCA_API_KEY_ID (paper)' -AsSecureString; $s = Read-Host 'APCA_API_SECRET_KEY (paper)' -AsSecureString
  $b = $M::SecureStringToBSTR($k); try { $env:APCA_API_KEY_ID = $M::PtrToStringBSTR($b) } finally { $M::ZeroFreeBSTR($b) }
  $b = $M::SecureStringToBSTR($s); try { $env:APCA_API_SECRET_KEY = $M::PtrToStringBSTR($b) } finally { $M::ZeroFreeBSTR($b) }
  py -3.12 -I -B $X read $R $Rel $C[0].FullName
  Write-Host "READER EXIT CODE $LASTEXITCODE"
} finally { Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue; if ($k) { $k.Dispose() }; if ($s) { $s.Dispose() } }
}
```

Return the printed text. Exit 0 = complete; 3 = complete with STOP flags; 1 = refused, nothing sent; 2 = stopped, release used. Never rerun after 0, 2 or 3.
Do not send the private results folder.

## 6. After the read

| Read result | Next |
|---|---|
| Exit 0, both bounds met | Founder decision: RT04-X offline build, including the cash tolerance |
| Exit 0, a bound missed | Claude reports; founder decides whether RT04-X may still size from broker BTC |
| Exit 3 | HOLD: resolve the STOP flag first |
| Exit 1 or 2 | HOLD: Claude diagnoses; exit 2 needs a new release |

Then: Codex check of RT04-X, founder exit release by exact digest, one typed SELL approval. Flat is a completed, **uncertified** round trip.
Do not sell from the Alpaca dashboard except in an emergency. R17/R19/R20 and certification requirements are unchanged.
