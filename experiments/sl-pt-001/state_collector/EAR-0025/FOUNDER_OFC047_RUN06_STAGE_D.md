# OFC-047 — Run 06 D11R record and Stage D disclosure package

**READY FOR STAGE D RECONSTRUCTION** (after the separate disclosure authorization below). Activation NONE. No policy adoption, broker connectivity, order or Run 06 release.

## 1. D11R result — founder-observed, recorded

| Item | Value |
| --- | --- |
| Release | [FOUNDER OFC-045 / Run 06 D11R](FOUNDER_OFC045_RUN06_D11R_RELEASE.md), now **consumed** |
| Condition | GPT record published `e1bb341` at 2026-12-04T01:03:14Z, before the observation |
| Implementation | `feed27281feeb524b082d7e1fba2af626c9a34d3`, tree `4a9ce748666f0da507f6a5b9774bff2efe96a0ff` |
| Configuration | `--minimum-profile OFC-014-B --proposal-bid-headroom-bps 20` |
| Verdict | `PREFLIGHT_PASS`, source `LIVE_READ_ONLY_PAPER`, 14/14 PASS |
| Binding receipt | RECORDED |
| Observation folder timestamp | 2026-12-04T01:04:33Z (UTC day **2026-12-04**) |
| Private report SHA-256 | `8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842` |

**Not in the founder return:** the `RUN06 D11R SUMMARY` block (proposed digest, headroom field, exact flat). This is **not blocking**. The pinned exporter below independently rejects any report that is not exact flat (zero BTC, no other instruments, no open orders), any report whose bytes fail its private manifest, any report from outside the same UTC day, and any report whose proposed digest does not rebuild with the 20 bp field. The export prints the digest. The rest of the chain must complete by **23:00 UTC 2026-12-04 (18:00 US Eastern, Friday)**.

## 2. Stage D disclosure authorization — sign separately

The export publishes model fields **derived from account equity**, including verified equity itself inside `frozen_from`, the R7/R8/R12/R20 limits, the public BTC/USD bid and ask at observation, asset grid metadata and the modeled sizing. It contains no account number or ID, no credentials, no binding material and no raw report.

> **FOUNDER AUTHORIZATION — OFC-047 / Run 06 Stage D disclosure**
> I authorize one offline Stage D export from the Run 06 D11R report (private SHA-256 `8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842`) at implementation `feed27281feeb524b082d7e1fba2af626c9a34d3`, and publication of only `RUN03_D11_TIER2.json` and `SHA256SUMS_RUN03_D11.txt`, including the equity-derived policy fields and public quote, for independent reconstruction. The raw report, binding receipt, account identifiers and credentials stay private. No policy adoption, broker connectivity, D15R, Step F, D13, pre-START or order authority. Activation NONE.
> Signed: __________ UTC: __________

## 3. PowerShell 5.1: offline only, same window as D11R

### 3a. Export: after the signature

`$Run06Report` must still be set from the D11R block. If the window was closed, see §5.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    if (-not $Run06Report -or -not (Test-Path -LiteralPath $Run06Report)) { throw 'STOP: $Run06Report not set; see section 5.' }
    if ((Get-FileHash -LiteralPath $Run06Report -Algorithm SHA256).Hash.ToLowerInvariant() -cne
        '8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842') { throw 'STOP: not the recorded D11R report.' }
}
$Run06Export = Join-Path $HOME ('EAR-RUN06-STAGED-' + [guid]::NewGuid().ToString('N'))
& {
    $ErrorActionPreference = 'Stop'
    & py -3.12 -I -B $Run06Tool $Run06Report --export $Run06Export
    if ($LASTEXITCODE -ne 0) { throw 'STOP: Stage D export failed.' }
    $T2 = Get-Content -Raw -LiteralPath (Join-Path $Run06Export 'RUN03_D11_TIER2.json') | ConvertFrom-Json
    if ($T2.policy_digest -cne '6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b' -or
        [string]$T2.policy_fields.proposal_bid_headroom_bps -cne '20' -or
        [string]$T2.modeled.quantity -cne '0.000192119' -or [string]$T2.modeled.reservation -cne '10.21') {
        throw 'STOP: export differs from the founder-observed D11R summary (OFC-048).'
    }
    Get-ChildItem -LiteralPath $Run06Export | Select-Object -ExpandProperty Name
    Get-Content -Raw -LiteralPath (Join-Path $Run06Export 'RUN03_D11_TIER2.json')
    Get-Content -LiteralPath (Join-Path $Run06Export 'SHA256SUMS_RUN03_D11.txt')
}
```

**Expected:**
```
RUN03 STAGE D EXPORT PASS
<64-hex proposed policy digest>
RUN03_D11_TIER2.json
SHA256SUMS_RUN03_D11.txt
{ ...Tier 2 JSON... }
<64-hex>  RUN03_D11_TIER2.json
```
The exporter keeps its pinned Run 03 labels. Those names do not identify the attempt.

**Inspect the JSON before publishing.** Check each of these:
- `"kind": "RUN03_D11_TIER2"` and `"source": "LIVE_READ_ONLY_PAPER"`;
- `observed_utc` is on 2026-12-04;
- `policy_fields.proposal_bid_headroom_bps` is `"20"` and `minimum_profile` is `"OFC-014-B"`;
- `policy_digest` equals the digest printed above;
- `flat_and_no_open_orders` and `private_report_manifest_verified` are both `true`;
- `modeled.reservation` is about 10.2 and does not exceed `max_buy_reservation`.

If any field shows an account number, ID or anything you did not expect, **STOP and do not publish.**

### 3b. Publish only the two files: separate worktree, never `main`

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $Pub = Join-Path $HOME 'Sentinel_EAR_run06_stage_d'
    if (Test-Path -LiteralPath $Pub) { throw 'STOP: publication worktree path already exists.' }
    git -C $Run06Clone fetch origin
    git -C $Run06Clone worktree add -b founder/ofc-047-run06-stage-d $Pub origin/main
    if ($LASTEXITCODE -ne 0) { throw 'STOP: publication worktree failed.' }
    $Dest = Join-Path $Pub 'experiments\sl-pt-001\state_collector\EAR-0025\ofc047_run06_stage_d'
    New-Item -ItemType Directory -Path $Dest | Out-Null
    foreach ($N in @('RUN03_D11_TIER2.json','SHA256SUMS_RUN03_D11.txt')) {
        Copy-Item -LiteralPath (Join-Path $Run06Export $N) -Destination (Join-Path $Dest $N)
    }
    $T = (Get-FileHash -LiteralPath (Join-Path $Dest 'RUN03_D11_TIER2.json') -Algorithm SHA256).Hash.ToLowerInvariant()
    if (@(Get-Content -LiteralPath (Join-Path $Dest 'SHA256SUMS_RUN03_D11.txt')) -notcontains "$T  RUN03_D11_TIER2.json") {
        throw 'STOP: copied Tier 2 bytes do not match the manifest.'
    }
    git -C $Pub add -- 'experiments/sl-pt-001/state_collector/EAR-0025/ofc047_run06_stage_d'
    $Staged = @(git -C $Pub diff --cached --name-only)
    if ($Staged.Count -ne 2) { throw "STOP: expected exactly 2 staged files, found $($Staged.Count)." }
    git -C $Pub commit -m 'OFC-047 Run 06 Stage D sanitized Tier 2 export (founder-authorized disclosure)'
    git -C $Pub push -u origin founder/ofc-047-run06-stage-d
    if ($LASTEXITCODE -ne 0) { throw 'STOP: push failed; files remain local only.' }
    "TIER2 SHA256: $T"
    "PUBLISHED COMMIT: $(git -C $Pub rev-parse HEAD)"
}
```

The pushed commit contains exactly those two files. The private report never enters any worktree.

## 4. Stop conditions

- The report hash differs from `8824b5cb…2842`, or the pin or tree is not clean.
- The exporter prints `STOP: Run 03 report integrity, profile, eligibility or output check failed`. It covers manifest, flatness, open orders, the same UTC day, profile, headroom and digest rebuild. **Do not run a new D11R under the consumed release.** Return the STOP line.
- The Tier 2 JSON contains anything identifying, or any field in the §3a checklist is wrong.
- Anything other than exactly two files is staged, or the copied bytes do not match the manifest.

On any STOP, preserve everything locally and return the line. Nothing is published.

## 5. If the D11R PowerShell window was closed

Reload the §3a setup from the [OFC-044 package](FOUNDER_OFC044_RUN06_SELECTION_AND_D11R.md). **Do not rerun the D11R block (§3b of that package); the release is consumed.** Then point at the existing report:

```powershell
$Run06Report = @(Get-ChildItem -LiteralPath $HOME -Directory -Filter 'EAR-RUN06-D11R-*' |
    ForEach-Object { Get-ChildItem -LiteralPath $_.FullName -Directory -Filter 'check_*' } |
    ForEach-Object { Join-Path $_.FullName 'preflight_report.json' } |
    Where-Object { (Get-FileHash -LiteralPath $_ -Algorithm SHA256).Hash.ToLowerInvariant() -ceq
                   '8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842' })
if ($Run06Report.Count -ne 1) { throw 'STOP: recorded D11R report not uniquely found.' }
$Run06Report = $Run06Report[0]
```

That setup also reruns the offline suites, which is harmless.

## 6. What to return

1. The signed disclosure authorization with its UTC time.
2. `RUN03 STAGE D EXPORT PASS` and the digest line.
3. `TIER2 SHA256:` and `PUBLISHED COMMIT:` from §3b.
4. Or the first STOP line.

Codex and GPT reconstruct from the published branch `founder/ofc-047-run06-stage-d` using `ofc044/reconstruct_run06_stage_d.py`. D2R comes next as a separate founder signature naming the **reconstructed** digest. It is not taken from this export alone.

## Dry run (Claude, offline fixture, no live data)

At `feed272`, Claude took the offline-fixture preflight report (20 bp, OFC-014-B), marked it live-sourced for a dry run only, re-manifested it and exported it. The result was `RUN03 STAGE D EXPORT PASS`, the two expected files, and digest `fe2ee6b98221422919f9f15d18ca0194fe7f057c1d24ac8a281fdcc669a362e8`, which equals the preflight's proposed digest. Codex's `ofc044/reconstruct_run06_stage_d.py` (branch `codex/ofc-044-stage-d`) then rebuilt the same digest from the exported bytes, with exit 0. So the export → independent reconstruction path is compatible end to end. Fixture values (reservation 27.13 on a 0.0001 grid) are not the live values. This is a tooling check, not evidence about the D11R report.

## OFC-048 addendum: founder D11R sanitized summary received

The founder-observed `RUN06 D11R SUMMARY` returned PASS. The values are:
- observed 2026-12-04T01:04:33Z;
- report SHA-256 `8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842`;
- proposed digest `6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b`;
- OFC-014-B, 20 bp;
- modeled BUY 0.000192119 BTC, reservation $10.21;
- 14/14 PASS, receipt RECORDED.

This closes the §1 gap. §3a now **stops** unless the export reproduces exactly that digest, 20 bp, quantity and reservation.

Claude ran an arithmetic plausibility check on the relayed values only; it is not reconstruction. The values are consistent with 20 bp sizing:
- exit-floor sizing dominates the $10.03 BUY floor;
- q = 0.000192119 implies a proposal bid of about $52,972.9–52,974.2, with the exact range depending on the price tick;
- a $10.21 reservation implies a BUY limit in ($52,959.7, $53,011.6].

Codex and GPT reconstruct exactly from the published Tier 2 bytes.
