# OFC-044 Run 06 Stage D reconstruction

Activation NONE. Preparation only. The execution candidate is
`feed27281feeb524b082d7e1fba2af626c9a34d3` with tree
`4a9ce748666f0da507f6a5b9774bff2efe96a0ff`.
The proposed `OFC-014-B` profile uses 20 bp of proposal-to-send bid
headroom and a separate 1% modeled EXIT stress. Neither is an empirical
estimate. Founder parameter selection and D11R release are separate.

## Evidence to use after the authorized D11R

Use the original renewed report locally with the pinned
`ofc018_run03_evidence.py --export` procedure from the operational handoff.
The exporter retains its existing Run 03 file names. The names do not
identify the execution attempt. Return only the authorized sanitized
`RUN03_D11_TIER2.json` and `SHA256SUMS_RUN03_D11.txt`, along with the
founder-reported D11R outcome, binding receipt status, and immutable evidence
reference. Keep the raw report, account identifiers, private binding material,
credentials, and raw journal local.

## Independent reconstruction

From this directory in Windows PowerShell 5.1, run each prompt line separately.

```powershell
$Tier2Folder = Read-Host 'Full path of the sanitized Stage D export folder'
py -3.12 -B .\reconstruct_run06_stage_d.py (Join-Path $Tier2Folder 'RUN03_D11_TIER2.json') (Join-Path $Tier2Folder 'SHA256SUMS_RUN03_D11.txt')
if ($LASTEXITCODE -ne 0) { throw 'HOLD: Stage D reconstruction discrepant or incomplete' }
```

The standalone verifier hashes the exact export bytes and independently builds
the full sorted compact UTF-8 policy object with 20 bp included. It checks
R7, R8, R12 and R20 Option B, the quantity and price grids, and the fee-adjusted
sellable quantity. The EXIT model uses the proposal bid multiplied by
0.998 and then by 0.99, with the stressed limit rounded down. The BUY
limit is rounded up. The modeled reservation is rounded up to cents.

Record the export SHA-256, rebuilt digest, observed UTC, modeled sizing,
assumptions and exact reviewed evidence reference. Treat paper account and
flat/no-open-orders observations, receipt status, private manifest verification,
and cash checks as founder evidence. The manifest binds the export bytes
and gives no independent authentication of the underlying account observations.
Path B's cost basis, venue floors and fee model remain conditional. The
reconstruction does not establish fill or liquidation guarantees.

## Review provenance

The supplied Gemini OFC-041 acknowledgment expressly limits exposure to the
dispatch and prior context. Its conclusion is methodological. The prior
dispatch reports favorable GPT source-level assessment for the final pin and
states that independent execution was pending. No exact final-pin GPT return,
logs or newly executed results were supplied with OFC-044. Attach the
original attributable GPT return and any additional original Gemini returns
when available. Keep source inspection, independent execution and founder
observations distinct.

The OFC-042 utility remains on its separate evidence branch at
`b3a0283c5dbec26ddfb72ba6a945f1ef020bd206` and is outside release decisions.
