# FOUNDER RELEASE — OFC-027 / D11R

I authorize the renewed D11 read-only preflight against Alpaca Paper.

Implementation:
f0dd74c6d1404c7d9e1f70a7e3cc1c810c1b2263

Policy profile:
OFC-014-B

Scope:

- Authenticated read-only account verification.
- BTC/USD venue metadata.
- Position and open-order verification.
- Fresh market data.
- Corrected Mode A sizing feasibility.
- Private account-binding receipt.

No order submission.
No policy adoption.
No recovery authority.
No automatic trading.

Activation: NONE.
D13: HOLD.

Codex shall publish the founder release and provide the immediate PowerShell execution block.

Center of gravity: RUN 03.

---

## Codex operational note

Recorded from the founder's OFC-027 message. This supplies the written D11R release. Final independent technical acceptance of the exact candidate remains required under OFC-023 and OFC-025. It was not present in the reviewed Codex or founder evidence branch tips at publication. Founder Windows and author suites are separate evidence. Do not run the broker-connected block before final independent acceptance has been verified. No further D11R release is required if this release still applies.

Once cleared, from the same Windows user and private domain, run the offline setup in [OFC-019](https://github.com/skyhacker156/Sentinel_EAR/blob/e5065aefb079d3220345877339c32ebd58b6cbd6/experiments/sl-pt-001/state_collector/EAR-0025/OFC-019_RUN03_RENEWAL.md). Require `RUN03 PIN VERIFIED` at tree `3f42399f5a4c89e6b871d669f3a98141f54fead8`. Then execute:

```powershell
if (-not (Get-Command Get-Run03Report -CommandType Function -ErrorAction SilentlyContinue)) {
    throw 'STOP: load the pinned OFC-019 offline setup first.'
}
$Run03Report = & {
    $ErrorActionPreference = 'Stop'
    Get-Run03Report
}
```

The helper invokes `preflight check --live-read-only --minimum-profile OFC-014-B`. Enter only intended Alpaca Paper credentials at the private prompts. Require PASS, LIVE_READ_ONLY_PAPER, all 14 checks and recorded private binding receipt. Verify locally that the account is exact flat with no open orders, and that the report SHA-256 matches its manifest. Preserve the exact report and manifest outside Git. Stage D disclosure, D2R, D15R, D13, and recovery remain separate. Codex made no broker connection.
