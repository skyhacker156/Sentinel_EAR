# OFC-072 — Founder P2 Windows validation (recorded) and Pathway A conditional records

## 1. Founder Windows validation: founder-observed (relayed in OFC-072)

P2 `ac66815bfd0bbabfdb71e8e62ded82db88502a6d`, tree `20a9b4007b95ec85dda1612abcf844608ffa4aa8`:
- `P2 DIFF SCOPE PASS`
- intraday **376/376** (20.071 s)
- legacy **214/214** (4.479 s)
- closure-verifier self-test **11/11**
- composite validation PASS
- the non-fatal fixture ResourceWarnings that appear in every run

This agrees with the Codex author results (`42333f4`) and Claude's non-author review (`e622e19`). Evidence classes: founder-observed (Windows), author-executed (Codex), non-author-executed (Claude).

**GPT exact-pin independent verification of P2: NOT YET PUBLISHED** at 2026-12-04T02:32Z. All branches were fetched. That verification gates R-2 and R-3 below.

## 2. Pathway A cutoff (unchanged)

The D11R report `8824b5cb…` (observed 2026-12-04T01:04:33Z) is eligible **only for UTC day 2026-12-04**. Every fresh feasibility check (Step F-07′, pre-START-07′ and the START re-check) must complete **before 23:00 UTC, i.e. 18:00 US Eastern Friday 2026-12-04**. Elapsed time is not extended by anything below. If the chain cannot finish by then, use Pathway B (fresh D11R from 19:00 US Eastern Friday).

## 3. Records: unsigned; sign in this order, each separately

**R-1 — 20 bp re-affirmation for P2** (may be signed now)
> **FOUNDER RE-AFFIRMATION — OFC-072 / P2 headroom**
> I re-affirm the OFC-045 selection of 20 basis points proposal-to-send bid headroom, with the separate 1% modeled EXIT stress unchanged, for implementation `ac66815bfd0bbabfdb71e8e62ded82db88502a6d` (tree `20a9b4007b95ec85dda1612abcf844608ffa4aa8`), profile OFC-014-B. It is a modeled engineering input, not an empirical estimate. No adoption, broker connectivity or order authority. Activation NONE.
> Signed: __________ UTC: __________

**R-2 — D11R carry-forward to P2** (sign only after the GPT P2 verification is **published**)
> **FOUNDER DECISION — OFC-072 / D11R carry-forward (Pathway A)**
> GPT's exact-pin independent verification of `ac66815bfd0bbabfdb71e8e62ded82db88502a6d` is published at `<GPT_P2_RECORD_COMMIT>`. `P2 DIFF SCOPE PASS` was founder-observed: relative to `feed27281feeb524b082d7e1fba2af626c9a34d3`, only `harness/sl_pt_001i/operational.py` and `harness/tests_i/test_ofc069_exit_alignment.py` changed, so the report-producing code (`preflight.py`, Policy derivation, `ofc018_run03_evidence.py`) is byte-identical. On that basis I carry forward the Run 06 D11R report (SHA-256 `8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842`, observed 2026-12-04T01:04:33Z) and its Stage D records (`e07c242`; reconstructions `f0055da`) to P2. Valid for UTC day 2026-12-04 only, with every fresh feasibility check before 23:00 UTC. No broker connectivity, order or release authority. Activation NONE.
> Signed: __________ UTC: __________

**R-3 — D2R-07′ adoption under P2** (after R-2)
> **FOUNDER D2R-07′ — OFC-072**
> I adopt policy digest `6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b` for **Run 07** at implementation `ac66815bfd0bbabfdb71e8e62ded82db88502a6d` (tree `20a9b4007b95ec85dda1612abcf844608ffa4aa8`), profile OFC-014-B, 20 bp headroom, separate 1% modeled EXIT stress. It is bound to D11R report `8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842` (carried forward under R-2) and Stage D `e07c242` / `f0055da`. The digest is unchanged by P2: the diff scope excludes every Policy field, and the engine route at P2 rebuilds it. This supersedes D2R-07 (OFC-059, which was bound to `feed272`). Valid for UTC day 2026-12-04 only, with fresh feasibility before 23:00 UTC. No broker connectivity, order, recovery, D15R, Step F, D13 or pre-START authority. Activation NONE.
> Signed: __________ UTC: __________

**R-3 binding (offline; same window, which now points at P2)**

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    if ($Run06Pin -cne 'ac66815bfd0bbabfdb71e8e62ded82db88502a6d') { throw 'STOP: session pin is not P2; rerun the OFC-070 section 3 block.' }
    if ($Run06Digest -cne '6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b' -or
        (Get-Content -Raw -LiteralPath $Run06Report | ConvertFrom-Json).proposed_policy.digest -cne $Run06Digest -or
        (Get-FileHash -LiteralPath $Run06Report -Algorithm SHA256).Hash.ToLowerInvariant() -cne '8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842') {
        throw 'STOP: D11R report or digest binding differs.'
    }
    if ([DateTime]::UtcNow.Date -ne [DateTime]'2026-12-04' -or [DateTime]::UtcNow.Hour -ge 23) { throw 'STOP: Pathway A window closed; use Pathway B.' }
    $Runs = @(Get-ChildItem -LiteralPath $Run06Root -Directory -Filter 'mode_a_*' | Sort-Object { $_.Name.Substring($_.Name.IndexOf('_2026') + 1) } | Select-Object -Last 1)
    if ($Runs[0].Name -cne 'mode_a_smoke_2026-12-04T015341Z_47ae11') { throw 'STOP: a mode_a invocation occurred after the feed272 D15R-07 smoke.' }
    'RUN07 P2 D2R DIGEST BOUND (Pathway A)'
}
```

## 4. After R-3

The D15R-07′, Step F-07′, D13-07′ and pre-START-07′ releases follow as in OFC-065 §2 (R-4 to R-7) with `<P2>` filled. The re-issued §4a prefix guard expects `mode_a_smoke_2026-12-04T015341Z_47ae11`. Claude issues those blocks with P2 values filled once R-3 is bound. No release is granted here.
