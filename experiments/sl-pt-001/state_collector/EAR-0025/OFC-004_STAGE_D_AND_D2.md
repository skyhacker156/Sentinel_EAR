# OFC-004 · Stage D Tier 2 Evidence Export and Unsigned D2 Record (Claude, operational lead)

**Activation: NONE.** Offline only, apart from a GitHub push. No broker connectivity, no orders.

**D2 needs your separate written adoption,** after Codex's independent reconstruction. **D15 and D13 are not authorized.**

## 1. Founder D11 return (recorded as reported)

| Item | Founder-reported value |
|---|---|
| Operational C0 | PASS |
| D11 | `PREFLIGHT_PASS`, source `LIVE_READ_ONLY_PAPER`, 14/14 PASS |
| Private account-binding receipt | RECORDED |
| Open orders | 0 |
| Proposed R20 | $15 |
| Proposed Mode A quantity | 0.000016803 BTC |
| Implementation | `1f157ece60dc231979ee00f596b97c7dc17f2cc7` |

These are **Founder-reported account observations.** Codex can only reconstruct what the whitelisted export contains: the digest, the policy fields, the Mode A size and reservation, the asset metadata, and the check names and results. The cash, positions, open-order rows, the private receipt and the account identity stay private by design. Codex must label them Founder-reported.

## 2. Material risk carried into D2: dynamic venue minimum (P1, live semantics UNVERIFIED)

**Alpaca's documentation:**
- The BTC/USD minimum order size is computed dynamically from a notional minimum and the **last close price**.
- Entry orders are subject to a minimum notional.

**What that means here:**
- **COMPUTED from your figure:** 0.000016803 BTC is the frozen minimum plus the 0.25% fee buffer. It implies a minimum near $1 of notional at the reference price.
- **INFERRED:** if the venue minimum rises, or the price falls, between D11 and D13, the BUY may be refused, or the post-fee holding may fall below the new minimum and be unsellable. Under the first-round rules that ends as `ROUND_TRIP_INCOMPLETE`, with a ~$1 residual held, never abandoned.
- A refusal code the engine does not recognise is held as AMBIGUOUS. That is fail-closed, but it stalls the journal until the venue answers.

**Bound (no code change):** run D11 → D15 → D13 **consecutively in one UTC day**. If that window is broken, repeat D11. A changed minimum produces a new digest and so requires a new D2, which the gate structure already enforces.

The risk is printed in the D2 record for your acknowledgement.

## 3. The Stage D procedure (Windows PowerShell 5.1)

**Which window to use:**
- **The same window as the OFC-003 D11 block** already holds `$ReportPath`, `$Report` and `$D11Root` (set with `$script:` scope at the prompt, so they persist). Block D-0 confirms them.
- **A new window:** D-0 asks you to paste the private report path. Use the accepted attempt's `check_*` folder.

**What each block does:**

| Block | Network | Broker | Writes |
|---|---|---|---|
| D-0 | none | none | nothing |
| D-1 | GitHub fetch | none | a temporary copy of the reviewed exporter |
| D-2 | none | none | two files in the repository working folder; the private report is **read only** |
| D-3 | GitHub push of those two files | none | `founder/ear-0025-d11-evidence` |

### D-0 · Session, pin and private report

```powershell
Set-Location -LiteralPath 'C:\Users\gosur\Sentinel_EAR'
$Impl = '1f157ece60dc231979ee00f596b97c7dc17f2cc7'; $Tree = '283626bfb2f04bbd3648a37afb39dcaf36adf388'
if ((git rev-parse HEAD) -ne $Impl -or (git rev-parse 'HEAD^{tree}') -ne $Tree -or (git status --porcelain)) { throw 'STOP: clean pinned checkout required.' }
if (-not $ReportPath -or -not (Test-Path -LiteralPath $ReportPath)) {
    $ReportPath = (Read-Host 'Path of the ACCEPTED private preflight_report.json').Trim('"')
}
if (-not (Test-Path -LiteralPath $ReportPath -PathType Leaf)) { throw 'STOP: report not found.' }
if ((Resolve-Path $ReportPath).Path.StartsWith((Get-Location).Path, [StringComparison]::OrdinalIgnoreCase)) { throw 'STOP: the private report must stay outside the repository.' }
"Report: $ReportPath"
```

### D-1 · Fetch and pin the reviewed exporter (byte-safe)

```powershell
git fetch --no-tags origin refs/heads/claude/ear-0025-bounded-closure
if ($LASTEXITCODE -ne 0) { throw 'STOP: fetch failed.' }
$Exporter = Join-Path ([IO.Path]::GetTempPath()) 'ofc004_stage_d_export.py'
cmd /c "git show origin/claude/ear-0025-bounded-closure:experiments/sl-pt-001/state_collector/EAR-0025/ofc004_stage_d_export.py > `"$Exporter`""
if ((Get-FileHash -LiteralPath $Exporter -Algorithm SHA256).Hash.ToLower() -ne '71d33833f7e011c2dc59d0193411b6be0d7f85b877519eb239421d0eb4041776') { throw 'STOP: exporter hash mismatch.' }
'exporter pinned'
```

### D-2 · Manifest verification, whitelisted export and unsigned D2 (offline)

```powershell
$Ev = Join-Path (Get-Location).Path 'experiments\sl-pt-001\state_collector\EAR-0025\founder_evidence'
if (Test-Path -LiteralPath $Ev) { throw 'STOP: founder_evidence already exists here; review before continuing.' }
$Before = (Get-FileHash -LiteralPath $ReportPath -Algorithm SHA256).Hash
py -3.12 -I $Exporter $ReportPath $Ev $Impl $Tree
if ($LASTEXITCODE -ne 0) { throw 'STOP: exporter refused (see the STOP line above). Nothing is published.' }
if ((Get-FileHash -LiteralPath $ReportPath -Algorithm SHA256).Hash -ne $Before) { throw 'STOP: the private report changed.' }
$Acct = Read-Host 'Paper account number (local check only; never saved)'
foreach ($F in Get-ChildItem -LiteralPath $Ev -File) {
    if (Select-String -LiteralPath $F.FullName -SimpleMatch -Pattern $Acct) { Remove-Variable Acct; Remove-Item -Recurse $Ev; throw 'STOP: identifier found; export deleted.' }
}
Remove-Variable Acct
Get-Content (Join-Path $Ev 'D11_TIER2_EXPORT.json')            # review: only pins, checks, policy, Mode A, asset
Get-Content (Join-Path $Ev 'D2_FOUNDER_DECISION_UNSIGNED.md')  # review: UNSIGNED
$Sums = foreach ($N in 'D11_TIER2_EXPORT.json', 'D2_FOUNDER_DECISION_UNSIGNED.md') { "{0}  {1}" -f (Get-FileHash -Algorithm SHA256 (Join-Path $Ev $N)).Hash.ToLower(), $N }
[IO.File]::WriteAllText((Join-Path $Ev 'SHA256SUMS.txt'), (($Sums -join "`n") + "`n"), (New-Object Text.UTF8Encoding $false))
```

**Expected D-2 console:**

```
founder-side digest recompute: True
PASS  R20 equals min(15, 3% of equity)
PASS  R7 equals min(150, 5% of equity)
PASS  R8 equals min(300, 10% of equity)
PASS  Mode A reservation <= R7
PASS  Mode A notional (< reservation) <= R8
PASS  Mode A q on the quantity grid
PASS  Mode A q >= venue minimum
PASS  post-fee holding still sellable (floor(q*(1-f)) >= minimum)
PASS  asset increments equal policy increments
digest <64 hex>
wrote D11_TIER2_EXPORT.json and D2_FOUNDER_DECISION_UNSIGNED.md
```

Then the two files are displayed for your review.

**What the exporter refuses (exit 2, nothing written or published):**
- a report that is not byte-identical to its D11 manifest;
- a verdict or source other than the accepted live D11, or anything other than exactly 14 PASS checks;
- policy fields other than the expected 21 keys;
- a digest that disagrees with the report;
- a failed constraint (Option B, R7, R8, grid, minimum, post-fee sellability, increments);
- any non-whitelisted text.

### D-3 · Publish (GitHub only), then return to the pin

```powershell
git switch -c founder/ear-0025-d11-evidence
if ($LASTEXITCODE -ne 0) { throw 'STOP: branch exists or switch failed.' }
git add -- 'experiments/sl-pt-001/state_collector/EAR-0025/founder_evidence'
git commit -m "SL-PT-001 OFC-004: Founder D11 Tier 2 whitelisted export and UNSIGNED D2 record. Activation: NONE"
git push -u origin founder/ear-0025-d11-evidence
if ($LASTEXITCODE -ne 0) { throw 'STOP: push failed.' }
$Pub = git rev-parse HEAD
if ((git ls-remote origin refs/heads/founder/ear-0025-d11-evidence).Split()[0] -ne $Pub) { throw 'STOP: remote does not show the commit.' }
"PUBLISHED founder/ear-0025-d11-evidence $Pub  (send this SHA to Codex)"
git switch --detach $Impl
```

**Return:** the `PUBLISHED … <sha>` line. Codex verifies the three-entry manifest and reconstructs the digest from `D11_TIER2_EXPORT.json` without the private report.

## 4. What the export contains

| Included | Excluded (stays private) |
|---|---|
| Implementation and tree pins; `observed_utc`; verdict; source; "manifest verified"; "receipt RECORDED (Founder-reported)" | Account number and id, cash, positions, open-order rows |
| The 14 check **names and results** | Check details, requests and responses, their hashes, request ids, clock data |
| Policy status, digest and the exact 21 policy fields, including `frozen_from`, which discloses the verified equity: this is Tier 2 | The raw report and its hash |
| Mode A `q_btc` and `reservation_usd_at_ask` | Quotes and bars |
| BTC/USD asset metadata (symbol, class, status, tradable, fractionable, min order size, minimum trade increment, price increment, exchange) | Every private binding artefact (key, HMAC value, registry, authority lock) |

**Provenance:**
- The exporter imports **no Sentinel code** and recomputes the digest independently on your machine.
- Codex then reconstructs it again from the published inputs on its own machine.
- These are two derivations from the same inputs. They are not a confirmation of the report by the code that wrote it.
- What neither can show: whether the inputs match the live account. That rests on the D11 checks and on your Founder-reported observations.

## 5. Path to D2 adoption

| # | Step | Owner |
|---|---|---|
| 1 | D-0 … D-3 → `PUBLISHED <sha>` | Founder |
| 2 | Independent reconstruction and disposition: **READY FOR FOUNDER D2 ADOPTION** or HOLD | Codex |
| 3 | Fill Codex's digest and commit into the record, sign, commit to `founder/ear-0025-d11-evidence` as `D2_FOUNDER_DECISION_SIGNED.md`, push. **Only this act adopts D2.** | Founder |
| 4 | D15 smoke and D13, each on its own written release, within the same UTC day as D11 (§2) | Founder |
