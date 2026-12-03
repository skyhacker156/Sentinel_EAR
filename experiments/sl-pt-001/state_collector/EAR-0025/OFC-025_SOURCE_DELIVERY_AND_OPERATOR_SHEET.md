# OFC-025 source delivery, D11R and Run 03 operator sheet

**Activation NONE. Run 03 HOLD.** Founder Path B and residual decisions are recorded. Exact candidate `f0dd74c6d1404c7d9e1f70a7e3cc1c810c1b2263`, tree `3f42399f5a4c89e6b871d669f3a98141f54fead8`. All releases remain separate. No broker contact for source verification.

## Source package for GPT

`Sentinel_EAR-f0dd74c.zip`, SHA-256 `b8415606b6f40fd77136d10fabcf59c5719f4c06f41ec3f034fc6720a55617f0`. This is a Git archive without history. Codex verified all 728 archived files against the Git tree's blob IDs and verified the ZIP comment against the exact commit. Upload it together with `SHA256SUMS-OFC025.txt`. Ask GPT to verify the digest, perform offline replay, and distinguish source inspection, tests actually reproduced, and author/founder reported results. Expected counts are 12 targeted, 366 intraday including targeted, and 214 legacy. [Acceptance cases](https://github.com/skyhacker156/Sentinel_EAR/blob/5d7945079a27a0754f06a2557954d2adf075ca77/experiments/sl-pt-001/state_collector/EAR-0025/GPT_REVIEW_OFC018.md)

**PowerShell 5.1 GitHub retrieval fallback.** From the Sentinel_EAR Git checkout, paste the whole block. It does not switch the current checkout. It produces the same uncompressed Git archive when Git's ZIP representation matches, and fails closed on a byte mismatch. If it reports a mismatch, use the supplied downloadable archive and manifest.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $Pin = 'f0dd74c6d1404c7d9e1f70a7e3cc1c810c1b2263'
    $Tree = '3f42399f5a4c89e6b871d669f3a98141f54fead8'
    $Expected = 'b8415606b6f40fd77136d10fabcf59c5719f4c06f41ec3f034fc6720a55617f0'
    git fetch origin refs/heads/codex/ofc-018-final-closure
    if ($LASTEXITCODE -ne 0) { throw 'STOP: fetch failed.' }
    $ResolvedTree = git rev-parse "$Pin^{tree}"
    if ($LASTEXITCODE -ne 0 -or $ResolvedTree -cne $Tree) { throw 'STOP: candidate tree mismatch.' }
    $Out = Join-Path $HOME ('OFC025-source-' + [guid]::NewGuid().ToString('N'))
    New-Item -Path $Out -ItemType Directory | Out-Null
    $Zip = Join-Path $Out 'Sentinel_EAR-f0dd74c.zip'
    git archive --format=zip -0 --prefix=Sentinel_EAR-f0dd74c/ "--output=$Zip" $Pin
    if ($LASTEXITCODE -ne 0) { throw 'STOP: archive failed.' }
    $Hash = (Get-FileHash -LiteralPath $Zip -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($Hash -cne $Expected) { throw 'STOP: archive bytes differ; use the supplied download.' }
    $Manifest = Join-Path $Out 'SHA256SUMS-OFC025.txt'
    [IO.File]::WriteAllText($Manifest, "$Hash  Sentinel_EAR-f0dd74c.zip" + "`n", [Text.Encoding]::ASCII)
    'OFC-025 source package verified. Upload both files from:'
    $Out
}
```

For the supplied download, run `(Get-FileHash -LiteralPath "$HOME\Downloads\Sentinel_EAR-f0dd74c.zip" -Algorithm SHA256).Hash.ToLowerInvariant()` and compare the output with the manifest and value above. Adjust the literal path if the download is elsewhere. The Windows wrapper was statically reviewed; archive creation and byte verification ran on Linux.

## Immediate D11R, once separately released

1. Obtain GPT's independently reproduced exact-pin disposition. There is no clearance inferred from the founder Windows pass.
2. Under a separate written **read-only D11R release**, use the same Windows account and C0-protected binding domain. In PowerShell 5.1 use only the setup and D11R step of the [pinned OFC-019 runbook](https://github.com/skyhacker156/Sentinel_EAR/blob/e5065aefb079d3220345877339c32ebd58b6cbd6/experiments/sl-pt-001/state_collector/EAR-0025/OFC-019_RUN03_RENEWAL.md). Point setup at the clean candidate worktree, and require `RUN03 PIN VERIFIED`. Run:
   ```powershell
   $Run03Report = Get-Run03Report
   ```
   The helper runs `sl_pt_001i.preflight check --live-read-only --minimum-profile OFC-014-B`. Use only the intended Paper keys at its private prompts. Require `PREFLIGHT_PASS`, `LIVE_READ_ONLY_PAPER`, 14/14 checks and `account binding receipt: RECORDED`. Verify exact flatness, no open orders and manifest integrity locally. Preserve the original private report and manifest. If any check fails, stop and preserve evidence.
3. Preserve the separation of Stage D disclosure, independent digest reconstruction, signed D2R, separately authorized and independently accepted D15R, Step F, written D13 release and read-only recheck before START. This sheet authorizes none of those stages.

## Run 03 operator sheet — only after authorized START

- **Locate the token:** in the terminal, read the current proposal and the line beginning `[CONTROLS]`. It displays `type 'APPROVE <12 hex>' to approve; anything else declines`. Wait for the matching `approve BUY? >` or `approve EXIT? >` prompt.
- **What to type:** if you independently choose to approve the displayed terms, paste or type **`APPROVE ` followed by the 12 hexadecimal characters from that proposal**, without the surrounding quotes. Example syntax only: `APPROVE a1b2c3d4e5f6`. Use the actual token on your screen. Do not enter BUY, SELL, EXIT, or YES alone. Do not use the token from an earlier proposal.
- **When to press Enter:** after verifying side, BTC/USD, quantity, limit, adopted digest and current expiry, press Enter once while that proposal is still current. The policy window is up to **90 seconds from proposal creation**, and a superseded decision bar can invalidate it earlier. Read the `[EXPIRY]` line, treat a UTC minute rollover as a reason to recheck the decision bar, and decline if timing is unclear. Send-time quote freshness is 15 seconds. Expiry or stale terms can still cause refusal after typing a correct token.
- **Separate legs:** the BUY token never authorizes an EXIT. Wait for a fresh EXIT proposal and use its own current token only after confirming the actual eligible quantity, limit and scope. A release or START confirmation is separate from both tokens.
- **Decline or stop:** press Enter on a blank line at a proposal prompt to decline. If the terminal reports refusal, ambiguity, partial/ineligible exposure or an unexpected prompt, withhold further approval. Preserve the artifacts and let any in-flight order reach a reported outcome. Do not interrupt an in-flight order or rerun to compensate. Preserve the original COID and follow separately released recovery only. Stop after the first round trip. No top-up, new entry or exact-flat claim with residual BTC.
