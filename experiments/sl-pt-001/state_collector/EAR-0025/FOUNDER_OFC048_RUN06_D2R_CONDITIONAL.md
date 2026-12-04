# OFC-048/049 — Run 06 D2R adoption record (READY FOR FOUNDER SIGNATURE; NOT yet adopted)

**Status: DRAFT.** Signable only after **all** of these exist:
1. The founder-signed Stage D disclosure authorization ([OFC-047 §2](FOUNDER_OFC047_RUN06_STAGE_D.md)).
2. The published Tier 2 export (published at `e07c242` on `codex/ofc-044-stage-d`, in place of the founder branch). Its SHA-256 must match its manifest, and it must reproduce digest `6e7a6204…da6b`, 20 bp, 0.000192119 BTC and $10.21.
3. **Independent reconstruction by Codex** (`ofc044/reconstruct_run06_stage_d.py`) that rebuilds the digest from the exported bytes, not from the reported digest.
4. **Independent GPT reconciliation** of the digest and the sizing arithmetic.
5. **Both** reconstructed digests are identical to the D11R proposed digest. Any discrepancy means HOLD: no D2R, and no "majority" adoption.

Model agreement without published, attributable reconstruction records does not satisfy items 3 and 4.

## Record to sign: fill the bracketed values only from the published records

> **FOUNDER D2R — OFC-048 / Run 06 policy adoption**
> I adopt policy digest `6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b` for Run 06 only, at implementation `feed27281feeb524b082d7e1fba2af626c9a34d3` (tree `4a9ce748666f0da507f6a5b9774bff2efe96a0ff`), profile OFC-014-B, proposal-to-send bid headroom 20 bp with the separate 1% modeled EXIT stress. It is bound to the Run 06 D11R report observed 2026-12-04T01:04:33Z, private SHA-256 `8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842`, Tier 2 export SHA-256 `e84e9e8c63474daca197d1e2941d11a153bdb6bf333ac9f63d74a97d455e9249` at commit `e07c242a195f9aefcceaf51217723a14d6ddbd61`.
> Independently reconstructed by Codex (`ofc044/OFC049_CODEX_STAGE_D_RECONSTRUCTION.md` at `f0055da`) and by GPT (`ofc044/OFC049_GPT_INDEPENDENT_RETURN.md` at `f0055da`), both yielding the digest above.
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

## OFC-049 status (2026-12-04T01:22Z)

| Condition | State |
| --- | --- |
| 1. Disclosure authorization | **Met.** [Recorded verbatim](FOUNDER_OFC047_RUN06_STAGE_D_AUTHORIZATION.md) |
| 2. Published Tier 2 export | **Met.** `e07c242`, exactly two files. Claude verified SHA-256 `e84e9e8c…9249` against the manifest. Only the authorized fields are present; there are no account identifiers |
| 3. Codex independent reconstruction record | **NOT YET PUBLISHED.** Only the evidence pair is on `codex/ofc-044-stage-d` |
| 4. GPT reconciliation | **Met (relayed).** STAGE D RECONSTRUCTION PASS: digest `6e7a6204…da6b`, 27 fields, exact arithmetic. Codex is to preserve the original return |
| 5. Digests identical | GPT matches. Codex is pending |

**Claude cross-checks (non-author; not substitutes for condition 3):**
- **Pinned tool on the published bytes:** `ofc044/reconstruct_run06_stage_d.py` rebuilt digest `6e7a6204…da6b`, exit 0. Its values: minimum send bid 52867.18374, net 0.000191638, EXIT notional $10.0300477439904588.
- **Engine route, independent of both tools:** the execution engine's own code at `feed272` (`freeze_policy_from_account` + `HeadroomPolicy` + `marketable_limit` + `first_contact_quantity`), fed the Tier 2 inputs, reproduces:
  - the digest and all 27 fields;
  - BUY limit 52984.305, q 0.000192119, reservation $10.21;
  - stressed EXIT limit 52338.5119026;
  - net-quantity EXIT notional of $10.0300477… (passes) and, one tick lower, $10.0299954… (fails the floor).

  R7, R8, the BUY floor and the R5 band all pass.

Once condition 3 is published and matches, the only remaining field is the GPT reference (`[GPT_RECORD_REF]`: the preserved GPT return) and the Codex commit. The record is then ready for signature.

## Finalized — 2026-12-04T01:23Z

**All five conditions are MET. STAGE D VERIFIED. READY FOR FOUNDER D2R ADOPTION.**

- **Condition 3:** the Codex record `f0055da` reconstructs `6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b` from the published bytes `e84e9e8c…9249`, without importing Sentinel. Codex states it was completed before it received the GPT return.
- **Condition 4:** the GPT return is preserved verbatim at `f0055da`.
- **Condition 5:** the Codex, GPT and D11R-report digests are identical, and every arithmetic value agrees: minimum send bid 52867.18374, EXIT limit 52338.5119026, BUY limit 52984.305, q 0.000192119, net 0.000191638, $10.21, EXIT notional 10.0300477439904588; one tick lower fails.
- **Claude's non-author engine-route rebuild agrees.**

The evidence classes stay distinct:
- **Founder-attested:** the account observations, flatness, private manifest check and binding receipt.
- **Independently executed:** the Codex and GPT reconstructions of the sanitized export.
- **Non-author:** Claude's engine route.
- **Conditional:** Path B (cost basis, venue floors, fee model). No fill or liquidation guarantee follows from any of this.

The signature makes the adoption. Then run the binding block above. D15R ([OFC-049](FOUNDER_OFC049_RUN06_D15R.md)) needs its own release.
