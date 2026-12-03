# OFC-018 final technical review

**READY FOR INDEPENDENT FINAL ACCEPTANCE. Activation NONE. D13 HOLD.** Codex AUTHOR. Gemini reviews only the residual and authority scope. GPT independently reviews this pin without relying on the author test counts.

Candidate `f0dd74c6d1404c7d9e1f70a7e3cc1c810c1b2263`, tree `3f42399f5a4c89e6b871d669f3a98141f54fead8`. [OFC-017 to candidate diff](https://github.com/skyhacker156/Sentinel_EAR/compare/5d4ef0412b2b25632d245c857d547330a2c29b4d...f0dd74c6d1404c7d9e1f70a7e3cc1c810c1b2263). [Accepted baseline to candidate diff](https://github.com/skyhacker156/Sentinel_EAR/compare/1f157ece60dc231979ee00f596b97c7dc17f2cc7...f0dd74c6d1404c7d9e1f70a7e3cc1c810c1b2263). The original OFC-017 branch retains its earlier evidence. The new review branch is `codex/ofc-018-final-closure`.

## Closure assertions

- **GPT-017-01:** Recovery uses the same validation as the settlement path for client order ID, venue ID, BTC/USD, side, qty, limit, order type and TIF. A known venue ID must match the durable anchor. Without an anchor, one matching order-history record must corroborate the ID and immutable terms. Invalid quantities/status do not establish a terminal outcome. Restart still requires positive terminal order and matching fill evidence. Journaled prior intents remain unresolved across restart, even though reservation objects are in-memory.
- **GPT-017-02:** A malformed or incompatible HTTP 200 leaves ambiguity and its reservation held without a FOUND record. A validated positive read is reused for initial settlement. Bounded same-COID polling and settlement never resubmit the original request.
- **GPT-017-03:** Ordinary run refuses unresolved prior intents before COID recovery, and refuses existing BTC before mode entry. Recovery is a separate live-only `recover` command with `--paper-recovery-authorized`, representing a separate written founder release. The flag is operator attestation; it does not cryptographically verify a founder signature. It cannot combine with ordinary order authorization or a new session. Positive existing BTC must be bounded by journal-attributable net fills. Recovery never prompts for BUY and BUY also fails within the engine. Eligible EXIT needs a fresh individual approval. Do not execute recovery on unexplained broker drift. Residual still open means stop, preserve evidence and obtain separately scoped read-only or EXIT recovery authority.

Changed since OFC-017: `lifecycle.py` (shared immutable order validator and recovery gate), `operational.py` (run/recovery separation), `mode_a.py` (CLI scope), targeted tests and `ofc018_run03_evidence.py` (standard library only, offline). Existing exposure limits, partial-fill accounting and unverified Path B model remain in scope.

## Exact offline Windows verification

Use Windows PowerShell 5.1 from the Sentinel_EAR repository. GitHub fetch is the only external step. Run with no Alpaca credentials.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $Pin = 'f0dd74c6d1404c7d9e1f70a7e3cc1c810c1b2263'
    $Tree = '3f42399f5a4c89e6b871d669f3a98141f54fead8'
    git fetch origin refs/heads/codex/ofc-018-final-closure
    if ($LASTEXITCODE -ne 0) { throw 'STOP: fetch failed' }
    $Review = Join-Path $HOME ('Sentinel-OFC018-' + [guid]::NewGuid().ToString('N'))
    git worktree add --detach $Review $Pin
    if ($LASTEXITCODE -ne 0) { throw 'STOP: worktree failed' }
    if ((git -C $Review rev-parse HEAD) -ne $Pin -or
        (git -C $Review rev-parse 'HEAD^{tree}') -ne $Tree -or
        (git -C $Review status --porcelain)) { throw 'STOP: candidate pin or cleanliness mismatch' }
    Push-Location -LiteralPath (Join-Path $Review 'harness')
    try {
        py -3.12 -B -m unittest discover -s tests_i -p test_ofc017_first_contact.py
        if ($LASTEXITCODE -ne 0) { throw 'STOP: targeted tests failed' }
        py -3.12 -B -m unittest discover -s tests_i
        if ($LASTEXITCODE -ne 0) { throw 'STOP: intraday tests failed' }
        py -3.12 -B -m unittest discover -s tests
        if ($LASTEXITCODE -ne 0) { throw 'STOP: legacy tests failed' }
    } finally { Pop-Location }
    'OFC-018 offline tests PASS'
}
```

Expected: **12 targeted**, **366 intraday including the 12**, **214 legacy**. Codex Linux Python 3.12.16 AUTHOR results passed, including mismatches in both paths, positive unanchored corroboration, bounded polling, ordinary refusal and fresh manual recovery EXIT approval. Existing fixture warnings remain. Windows wrapper was reviewed statically.

## Run 03 tools and gates

- After independent acceptance, explicit pathway/residual sign-off and a separate D11R read-only release, obtain a clean candidate report using the existing C0 and private receipt workflow with `--minimum-profile OFC-014-B`. Confirm the separate private receipt line and preserve exact report bytes. Report validation alone cannot authenticate the private receipt.
- **Stage D (offline):** after explicit Tier 2 disclosure approval, from the candidate root use `py -3.12 -I -B .\experiments\sl-pt-001\state_collector\EAR-0025\ofc018_run03_evidence.py <private-report-path> --export <new-output-directory>`. Expected `RUN03 STAGE D EXPORT PASS` and exact digest, with `RUN03_D11_TIER2.json` and `SHA256SUMS_RUN03_D11.txt`. Whitelist includes verified equity in the policy and the D11 public quote. Inspect output before publication. GPT should independently rebuild the digest from the exported inputs. Founder alone adopts D2R.
- **Feasibility (offline checker):** run the same script against the fresh, separately authorized GET-only preflight report with `--adopted-digest <signed-D2-digest>` instead of `--export`. Expected `RUN03 FEASIBILITY PASS` and that digest. It validates exact manifest, same UTC day, flatness, no open orders, compatible asset increments, both modeled legs, caps, pre-23:00Z cut-off, and at most 15 seconds under a conservative combined report and quote age bound. It does not contact the broker, prove current fills or verify actual venue minima. Repeat with a fresh approved read-only report immediately before START. If timing fails, stop and preserve evidence. Use the original receipt-backed adopted report for the account-bound run and require fresh displayed terms and separate per-leg manual approval.
- D15R rehearsal and independent acceptance, feasibility release, signed D13 release, and separate any recovery authority all remain in force. No gate is released here. Below-floor or uncertain exposure remains open, with no automatic top-ups or subsequent entry. Real Paper acceptance and fee behavior are still unverified. Tests use synthetic venues only.
