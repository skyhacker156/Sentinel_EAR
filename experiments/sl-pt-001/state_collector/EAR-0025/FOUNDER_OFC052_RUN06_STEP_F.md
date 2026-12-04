# OFC-052 — Run 06 Step F: read-only feasibility refresh (prepared)

**Prerequisites:**
1. D15R PASS (recorded).
2. GPT D15R closure on the sanitized return.
3. The Step F release below, signed separately.

Same window. UTC day 2026-12-04, before 23:00 UTC (18:00 US Eastern).

Step F makes one fresh GET-only preflight with the same profile and 20 bp. It checks that report immediately against the **adopted** digest, using the pinned checker. The original D11R report is kept unchanged and stays the report Run 06 uses.

## 1. Step F release — sign separately

> **FOUNDER RELEASE — OFC-052 / Run 06 Step F**
> I authorize one Run 06 Step F authenticated read-only Alpaca Paper feasibility refresh for BTC/USD at implementation `feed27281feeb524b082d7e1fba2af626c9a34d3` with `--minimum-profile OFC-014-B --proposal-bid-headroom-bps 20`, checked against adopted digest `6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b`. Preserve the D11R report (SHA-256 `8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842`) and the account-bound journal. GET requests only. No orders, recovery, D13 or pre-START authority. Activation NONE.
> Signed: __________ UTC: __________

## 2. PowerShell 5.1: same window

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    if ($Run06Digest -cne '6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b') { throw 'STOP: adopted digest not bound in this window.' }
    if ((Get-FileHash -LiteralPath $Run06Report -Algorithm SHA256).Hash.ToLowerInvariant() -cne
        '8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842') { throw 'STOP: D11R report changed.' }
    if ([DateTime]::UtcNow.Date -ne [DateTime]'2026-12-04' -or [DateTime]::UtcNow.Hour -ge 23) { throw 'STOP: outside the D11R UTC day window.' }
    $Fresh = Get-Run06Report 'STEPF'
    & py -3.12 -I -B $Run06Tool $Fresh --adopted-digest $Run06Digest
    if ($LASTEXITCODE -ne 0) { throw 'STOP: Run 06 Step F feasibility failed.' }
    'RUN06 STEP F PASS - D11R report unchanged; keep this window open'
}
```

The pinned checker requires all of the following, or it prints `STOP: Run 03 report integrity, profile, eligibility or output check failed`:
- the fresh report checked within **15 s** of its observation (the block runs it immediately);
- the same UTC day, before 23:00 UTC;
- exact flat and no open orders;
- the fresh policy rebuilding to the **adopted** digest.

That last check means equity and asset metadata must be unchanged.

## 3. Expected output

```
(two masked credential prompts)
PREFLIGHT_PASS  source=LIVE_READ_ONLY_PAPER  folder=C:\Users\<you>\EAR-RUN06-STEPF-<guid>\check_<UTC>_<hex>
  PASS account
  ... (14 PASS lines, same names and order as D11R)
  <sha256>  preflight_report.json
  account binding receipt: RECORDED (private domain; outcome only)
RUN03 FEASIBILITY PASS
6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b
RUN06 STEP F PASS - D11R report unchanged; keep this window open
```

`RUN03 FEASIBILITY PASS` is the checker's pinned label.

## 4. Stop conditions

Any of these is a STOP. Preserve everything, do not repeat under this release, and return the first STOP line.
- Any `STOP:` line.
- A non-PASS check, or a receipt other than RECORDED.
- A printed digest other than `6e7a6204…da6b`.
- A delay between the credential prompts and the checker. The 15-second rule may then fail; that is a STOP, not a retry.

**A changed digest is not something to adopt here.** It means the equity, asset metadata or profile changed, and D2R would have to be renewed.

## 5. Return

The signed Step F release with its UTC time; the 14 PASS lines and the receipt line; `RUN03 FEASIBILITY PASS`; the digest line; and `RUN06 STEP F PASS`. Then come the separate D13 and pre-START releases and the Run 06 block ([OFC-041 E6](OFC-041_RUN06_RENEWAL_PATHWAY.md)).
