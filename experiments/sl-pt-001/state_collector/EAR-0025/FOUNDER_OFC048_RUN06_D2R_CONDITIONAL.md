# OFC-048 — Run 06 D2R adoption record (conditional draft, NOT signed, NOT adopted)

**Status: DRAFT.** Signable only after **all** of these exist:
1. The founder-signed Stage D disclosure authorization ([OFC-047 §2](FOUNDER_OFC047_RUN06_STAGE_D.md)).
2. The published Tier 2 export on `founder/ofc-047-run06-stage-d`. Its SHA-256 must match its manifest, and it must reproduce digest `6e7a6204…da6b`, 20 bp, 0.000192119 BTC and $10.21.
3. **Independent reconstruction by Codex** (`ofc044/reconstruct_run06_stage_d.py`) that rebuilds the digest from the exported bytes, not from the reported digest.
4. **Independent GPT reconciliation** of the digest and the sizing arithmetic.
5. **Both** reconstructed digests are identical to the D11R proposed digest. Any discrepancy means HOLD: no D2R, and no "majority" adoption.

Model agreement without published, attributable reconstruction records does not satisfy items 3 and 4.

## Record to sign: fill the bracketed values only from the published records

> **FOUNDER D2R — OFC-048 / Run 06 policy adoption**
> I adopt policy digest `6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b` for Run 06 only, at implementation `feed27281feeb524b082d7e1fba2af626c9a34d3` (tree `4a9ce748666f0da507f6a5b9774bff2efe96a0ff`), profile OFC-014-B, proposal-to-send bid headroom 20 bp with the separate 1% modeled EXIT stress. It is bound to the Run 06 D11R report observed 2026-12-04T01:04:33Z, private SHA-256 `8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842`, Tier 2 export SHA-256 `[TIER2_SHA256]` at commit `[PUBLISHED_COMMIT]`.
> Independently reconstructed by Codex at `[CODEX_RECORD_COMMIT]` and reconciled by GPT at `[GPT_RECORD_REF]`, both yielding the digest above.
> Adoption grants **no** order, broker connectivity, recovery, D15R, Step F, D13, pre-START or Run 06 authority. Each remains a separate written release. The policy is valid only for this report's UTC day (2026-12-04); fresh feasibility checks must complete before 23:00 UTC.
> Signed: __________ UTC: __________

## PowerShell 5.1: bind the signed digest in the same window (offline)

Run this only after signing. It refuses anything but the D11R report's own digest.

```powershell
$Run06Digest = (Read-Host 'Exact founder-signed Run 06 D2R digest').Trim()
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    if ($Run06Digest -cnotmatch '^[0-9a-f]{64}$' -or
        $Run06Digest -cne '6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b' -or
        (Get-Content -Raw -LiteralPath $Run06Report | ConvertFrom-Json).proposed_policy.digest -cne $Run06Digest -or
        (Get-FileHash -LiteralPath $Run06Report -Algorithm SHA256).Hash.ToLowerInvariant() -cne
            '8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842') {
        throw 'STOP: signed digest differs from the Run 06 D11R report.'
    }
    if ([DateTime]::UtcNow.Date -ne [DateTime]'2026-12-04') { throw 'STOP: past the D11R UTC day; renew D11R.' }
    'RUN06 D2R DIGEST BOUND'
}
```

**Expected:** `RUN06 D2R DIGEST BOUND`. Return that line and the signed D2R with its UTC time.

## Next (each separate, same UTC day)

D15R release and deliberate-decline smoke ([OFC-041 E4](OFC-041_RUN06_RENEWAL_PATHWAY.md)), then GPT closure, then the Step F release (E5), then the D13 and pre-START releases (E6) before 23:00 UTC, then Run 06, then offline closure (§H).
