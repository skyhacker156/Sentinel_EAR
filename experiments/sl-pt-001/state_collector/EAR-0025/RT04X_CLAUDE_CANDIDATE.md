# FD-RT04X-1: exit-only candidate (Claude return)


> **COMPLETED:** release used. Do not rerun. See `RT04X_CLAUDE_RESULT.md`.
Activation NONE. Track A HOLD. Built and tested offline under FD-RT04X-1. No broker access or order. **Not released.**

## Pins

| Item | Value |
|---|---|
| Candidate | `af3db1a80479e6d5c7b8bf6ae57e60f36a2437be`, branch `claude/rt04x-exit`, parent `760790b` |
| Tree | `a76c2b9cdaaabf4d38eec4098e97f5e3476ccae8` |
| `harness/sl_pt_001i/rt04x.py` | `75533ed6f541c1ed0dfde3aba4e4a33eda4033af9f29ab11edcf2b78c063b725` |
| `experiments/sl-pt-001/state_collector/EAR-0025/rt04x/test_rt04x.py` | `0da22d05ec7202e35d35ef8d96ab88de5b342fdef565ab0cf720f7ea1d81e6b0` |
| Release record commit | `e74fd0b01f778fe58bab6cd03ffd620bacdd423d`, `experiments/sl-pt-001/state_collector/EAR-0025/rt04x/FD-RT04X_RELEASE.json` |
| **Proposed release SHA-256** | **`a32477d0f3bfd1c7ecc9ede8b89a58eca6dfefebe5fdb4491a96c35a0726dacf`** (one run, expires 2026-12-08T05:00:00Z) |

One new production module; no existing production module changed.

## Two items for explicit notice

1. **Sell headroom: a founder choice in the release.** FD-RT04X-1 sets the floor but not the limit price. The proposed release uses **20 bp**: limit = bid x 0.998. The order should still fill at the
   bid or better, and can never fill below the limit; the most it can give up is about $0.02. At 0 bp, any dip in the bid while the founder types would mean no sale and a new release. The code accepts only 0 or 20.
2. **One existing guard test was edited.** `test_i4_execution.py` lists every module that can send orders. It now lists `rt04x.py` as the third.

## How FD-RT04X-1 is met

| Requirement | Implementation |
|---|---|
| Exact predecessor | RT04 closure digest, re-verified against the journal before release use and again under the locks; no trading record since |
| Start bounds | Cash difference under $0.01; broker BTC below ledger by 0 to 0.25% of the fill + 1e-9. Also refuses other positions, unavailable BTC, open or later orders |
| One sell | Typed approval; all admitted BTC, at most 0.000220568; at least $10.03. BUY refused structurally. Nothing can be sent again, under any release, once an intent exists |
| After the sell | BTC exactly 0 and the adopted cash bound, accepted once; otherwise UNRESOLVED. Balances may be re-read (GET only), never resent |
| Unattributed | All differences recorded UNATTRIBUTED; no fee record written |
| R17/R19/R20 | No session or entry record written; RT04's entry still counts; realized loss equals final broker cash less RT04's $3,000 opening |
| Linked closure | `RT04X_LINKED_CLOSURE.json`, re-derived from the journal over RT04 and RT04-X; always certified=no |

A declined or refused proposal sends nothing and uses the release; a new release record could reuse this code.

## Tests (author-run, Linux, Python 3.12, sockets refused)

- 41/41. RT04 is reproduced by the accepted START code against a fake venue with cent-rounded cash and a 25 bp BTC shortfall. It ends UNRESOLVED as in reality, then RT04-X closes it flat.
- 29/32 deliberate code breaks caught. The 3 survivors weaken checks that other rules also enforce: two start-BTC limits (the existing attributable-quantity rule) and the first EXIT-only check (structural BUY refusal and
  the single-send rule).
- Guard-test file 30/30. No broad regression.

Run from `harness/`, with E = the EAR-0025 folder: `PYTHONPATH=.:tests_i:$E/ofc164:$E/ofc199:$E/ofc218:$E/ofc237 python3.12 -B $E/rt04x/test_rt04x.py`

**Untested:** Windows; a real Alpaca SELL; real post-sell balances. If later fee postings move the balances outside the start bounds, RT04-X refuses and sells nothing.

## Codex targeted check

1. No path to a BUY, a second order, or a send without the typed token. 2. Start and post-sell bounds match FD-RT04X-1 exactly. 3. Predecessor continuity; RT04 closure unchanged. 4. Linked closure accounting; never certified; no fee
record. 5. R17/R19/R20 preserved. 6. Pins and release. 7. The two notice items.

## Founder decision, only after Codex PASS

> FD-RT04X-RUN: RELEASE ONE BOUNDED RT04-X PAPER EXIT UNDER EXACT RELEASE SHA-256 a32477d0f3bfd1c7ecc9ede8b89a58eca6dfefebe5fdb4491a96c35a0726dacf. ONE BTC/USD LIMIT IOC SELL WITH TYPED APPROVAL, 20 BP SELL HEADROOM. NO BUY, NO RETRY, NO LIVE CAPITAL. R17/R19/R20 AND CERTIFICATION REQUIREMENTS PRESERVED.

## Run block (ONLY after Codex PASS and FD-RT04X-RUN)

Windows PowerShell 5.1, new window, RT04 PC. Untested on Windows.

```powershell
& {
$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$Rel = (Read-Host 'FD-RT04X-RUN release SHA-256').Trim().ToLower()
$Cand = 'af3db1a80479e6d5c7b8bf6ae57e60f36a2437be'; $Tree = 'a76c2b9cdaaabf4d38eec4098e97f5e3476ccae8'
$Root = Join-Path $env:USERPROFILE ('rt04x-' + (Get-Date -Format 'yyyyMMddHHmmss')); $Repo = Join-Path $Root 'repo'; $Out = Join-Path $Root 'exit'
New-Item -ItemType Directory -Path $Root | Out-Null
function G { $ErrorActionPreference = 'Continue'; $o = & git @args 2>$null; if ($LASTEXITCODE -ne 0) { throw "git failed ($LASTEXITCODE) - STOP" }; $o }
G -c core.autocrlf=false clone --no-checkout https://github.com/skyhacker156/Sentinel_EAR.git $Repo | Out-Null
G -C $Repo config core.autocrlf false | Out-Null
G -C $Repo fetch --no-tags origin $Cand | Out-Null
G -C $Repo checkout --detach $Cand | Out-Null
if ((G -C $Repo rev-parse 'HEAD^{tree}') -ne $Tree) { throw 'TREE MISMATCH - STOP' }
$R = Join-Path $Root 'FD-RT04X_RELEASE.json'
Invoke-WebRequest -UseBasicParsing -OutFile $R -Uri 'https://raw.githubusercontent.com/skyhacker156/Sentinel_EAR/e74fd0b01f778fe58bab6cd03ffd620bacdd423d/experiments/sl-pt-001/state_collector/EAR-0025/rt04x/FD-RT04X_RELEASE.json'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $R).Hash.ToLower() -ne $Rel) { throw 'RELEASE MISMATCH - STOP' }
$C = @(Get-ChildItem -Path (Join-Path $env:USERPROFILE 'ofc*\start-rt04\P21_OPERATIONAL_CLOSURE.json') | Where-Object { (Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash.ToLower() -eq '8453cfd96b132ea11dcaa47ccc7f8fdc917cf51d6359537ba02b83a446a77b39' })
if ($C.Count -lt 1) { throw 'RT04 CLOSURE NOT FOUND - STOP' }
$D = @(Get-ChildItem -LiteralPath (Join-Path $env:TEMP 'ofc153-8344e97c76654965ab899edae0f2fa8f\evidence\check_2026-12-05T194744Z_e8d998') -Recurse -File -Filter 'preflight_report.json' | Where-Object { (Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash.ToLower() -eq '988d235f493d714cb9ac3b29f39bdce1cf2c5b14bd43f155c902d77cdf0a2997' })
if ($D.Count -lt 1) { throw 'D11R REPORT NOT FOUND - STOP' }
$S = (Get-Content -Raw -LiteralPath (Join-Path $env:LOCALAPPDATA 'SentinelEAR\registry\registry.json') | ConvertFrom-Json).paper.root
$A = @('--release-record', $R, '--release-sha256', $Rel, '--d11r-report', $D[0].FullName, '--journal-dir', $S, '--rt04-closure', $C[0].DirectoryName, '--out', $Out)
$k = $null; $x = $null; $M = [Runtime.InteropServices.Marshal]
Push-Location (Join-Path $Repo 'harness')
try {
  py -3.12 -B -E -s -u -m sl_pt_001i.rt04x check @A
  if ($LASTEXITCODE -ne 0) { throw 'CHECK FAILED - STOP' }
  $k = Read-Host 'APCA_API_KEY_ID (paper)' -AsSecureString; $x = Read-Host 'APCA_API_SECRET_KEY (paper)' -AsSecureString
  $b = $M::SecureStringToBSTR($k); try { $env:APCA_API_KEY_ID = $M::PtrToStringBSTR($b) } finally { $M::ZeroFreeBSTR($b) }
  $b = $M::SecureStringToBSTR($x); try { $env:APCA_API_SECRET_KEY = $M::PtrToStringBSTR($b) } finally { $M::ZeroFreeBSTR($b) }
  py -3.12 -B -E -s -u -m sl_pt_001i.rt04x exit @A
  Write-Host "RT04X EXIT CODE $LASTEXITCODE"
} finally { Pop-Location; Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue; if ($k) { $k.Dispose() }; if ($x) { $x.Dispose() } }
}
```

Press Enter when ready; a proposal appears just after the next minute starts. Copy the `APPROVE ...` text it shows and paste it back within about 45 seconds. Exit 0 = completed flat; 3 = anything else after the release is used. Never rerun.
