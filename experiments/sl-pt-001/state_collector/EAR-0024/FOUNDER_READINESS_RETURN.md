# EAR-0024-FR founder readiness return

Activation **NONE**. **D13 HOLD.** Codex independently reproduced five blocking or material counterexamples at Claude's published closure candidate. The offline sequence below reproduces that result. The connected evidence stages await a new accepted pin and separate authorizations.

## Independent review and exact pins

| Artifact | Commit |
| --- | --- |
| Original execution baseline | `9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65` |
| Claude EAR-0023 decision/evidence return | `5d5bea7099a0a7f3c713b3823011c7d8a896876b` |
| Codex EAR-0023 verification | `8fad951904959d7458b53e9de8e7109d6c54f4bb` |
| Codex EAR-0024 independent baseline checks | `152cc0130301daeb89fd04e238bcfac265a91db1` |
| Claude EAR-0024 candidate independently inspected | `5b36b845f95f4130dc9e0bcea7f4fa007982326d` |
| Candidate Git tree | `adaf53992bbe8339be6e1b3056a007c983f3bd59` |

Cloud/Linux Python 3.12.14 and 3.13.5 each reproduced 214/214 legacy and 328/328 intraday tests on the candidate, plus all ten original strict checks and five synthetic controls. The original baseline had 214/214 and 307/307 per version, ten expected defects and the same five controls. The stricter follow-up reproduced all five findings below on both Python versions. The first checks for GENESIS and competing roots can pass when invocation refuses before reaching the disputed boundary. The new cases reach GENESIS with a passing, attested report, or establish a functioning first root before testing its rival. All evidence here came from socket-disabled offline suites or synthetic transports. Windows execution and actual paper behavior are unverified. [Independent baseline evidence](https://github.com/skyhacker156/Sentinel_EAR/tree/152cc0130301daeb89fd04e238bcfac265a91db1/experiments/sl-pt-001/state_collector/EAR-0024) · [Candidate](https://github.com/skyhacker156/Sentinel_EAR/commit/5b36b845f95f4130dc9e0bcea7f4fa007982326d)

| Decision | Independently reproduced behavior | Smallest correction supported by the evidence |
| --- | --- | --- |
| **CX-01 P0 OPEN** | A controlled delay inside CPython's request serialization advances the clock beyond expiry before the first socket `sendall`. A synthetic socket then receives POST bytes. The post-connect check does stop the original slow-connect case. | Move the final gate to the first actual application-byte write, after serialization. Keep a zero-byte refusal `NOT_SENT` with approval consumed and reservation released. After any write can have begun, preserve ambiguity on transport failure. [Transport](https://github.com/skyhacker156/Sentinel_EAR/blob/5b36b845f95f4130dc9e0bcea7f4fa007982326d/harness/sl_pt_001i/order_transport.py#L66-L86) |
| **CX-02 P0 OPEN** | With equal balances, independently attested account B gains GENESIS under account A's passing preflight. Authenticated normal startup grants authority to root one and refuses an ordinary competing root. Explicit re-registration then grants root two authority while both per-root locks remain held. The original positive recovery anchor check passes. | Bind the accepted D11 report to the authenticated account at GENESIS and recovery. Enforce a common exclusive registry/active-invocation lock and a fail-closed handover; keep any private binding out of exported artifacts. [Preflight attestation](https://github.com/skyhacker156/Sentinel_EAR/blob/5b36b845f95f4130dc9e0bcea7f4fa007982326d/harness/sl_pt_001i/preflight.py#L99-L115) · [Root registration](https://github.com/skyhacker156/Sentinel_EAR/blob/5b36b845f95f4130dc9e0bcea7f4fa007982326d/harness/sl_pt_001i/mode_a.py#L37-L64) · [GENESIS](https://github.com/skyhacker156/Sentinel_EAR/blob/5b36b845f95f4130dc9e0bcea7f4fa007982326d/harness/sl_pt_001i/mode_a.py#L175-L203) |
| **CX-03 P0 OPEN** | After a positive two-leg control, a synthetic HTTP 200 order history lists just one of the two known acknowledgments. Final closure still reports operationally closed. The original unavailable and capped-list cases now refuse. | Validate listing records and require each known acknowledgment/recovered anchor to appear with matching identity at final L3 reconciliation. Refuse successful reconciliation on missing, invalid or incomplete history. [L3 reconciliation](https://github.com/skyhacker156/Sentinel_EAR/blob/5b36b845f95f4130dc9e0bcea7f4fa007982326d/harness/sl_pt_001i/lifecycle.py#L731-L752) |
| **CX-04 P1 CLOSED for the reproduced cases** | Declined proposal reuse and unused prior-invocation approval both refused. Wrong and expired inputs remain separately evidenced, and the positive control still works. | Preserve both controls in the next pin. [Restore and approval](https://github.com/skyhacker156/Sentinel_EAR/blob/5b36b845f95f4130dc9e0bcea7f4fa007982326d/harness/sl_pt_001i/lifecycle.py#L229-L242) · [Approval](https://github.com/skyhacker156/Sentinel_EAR/blob/5b36b845f95f4130dc9e0bcea7f4fa007982326d/harness/sl_pt_001i/lifecycle.py#L447-L482) |
| **CX-05 P1 OPEN in recovery** | An accepted order loses its acknowledgment. On restart, two copies of one half-quantity fill satisfy the reported full cumulative quantity and the engine restores authority. The original failed-fill-read and off-grid-size cases pass. | Apply consistent fill evidence validation and deduplication by activity identity across recovery and normal settlement. Preserve unresolved status until the unique validated cumulative quantity matches. [Recovery fill summation](https://github.com/skyhacker156/Sentinel_EAR/blob/5b36b845f95f4130dc9e0bcea7f4fa007982326d/harness/sl_pt_001i/lifecycle.py#L334-L358) |
| **CX-06 FOUNDER DECISION** | The reviewed freeze path still uses 3% of equity. | Record the choice in [FOUNDER_DECISIONS.md](FOUNDER_DECISIONS.md). |
| **CX-07 P2** | The candidate has a descriptive mutation-reporting change. This review leaves closure of that backlog outside its scope. | Preserve the report and keep the execution verdict tied to the reproduced invariants. |

Paper-only rejection and D15's GET-only adapter isolation reproduced. D15 rejects an attempted non-GET before its read-only transport. The synthetic refusal record covers deliberate decline, incorrect and expired tokens, an exit decline after the hold, and an exactly-once two-leg positive control. This establishes the tested refusal behaviors within the founder-stated F-04 scope; the original Gemini return and real brokerage behavior were outside Codex's exposure. [D15 construction](https://github.com/skyhacker156/Sentinel_EAR/blob/5b36b845f95f4130dc9e0bcea7f4fa007982326d/harness/sl_pt_001i/mode_a.py#L112-L139) · [D15 CLI](https://github.com/skyhacker156/Sentinel_EAR/blob/5b36b845f95f4130dc9e0bcea7f4fa007982326d/harness/sl_pt_001i/mode_a.py#L225-L274)

## Windows PowerShell, offline verification only

Use the existing checkout and the exact readiness commit in the publication receipt. Git fetch is GitHub-only. Each Python runner is offline and uses no paper credentials. The sequence creates a temporary source checkout from the candidate archive and leaves the active checkout and any existing paper state alone. PowerShell syntax and path handling were reviewed. The archive/hash workflow and Python invocations were exercised in Linux, and this exact sequence awaits Windows reproduction.

```powershell
$ErrorActionPreference = 'Stop'
$Repo = Join-Path $HOME 'Sentinel_EAR'
$Candidate = '5b36b845f95f4130dc9e0bcea7f4fa007982326d'
$Readiness = Read-Host 'Exact EAR-0024-FR commit from the publication receipt'
if ($Readiness -notmatch '^[0-9a-fA-F]{40}$') { throw 'Full readiness commit required.' }

git -C $Repo fetch --no-tags origin refs/heads/claude/ear-0024-closure refs/heads/codex/ear-0024-founder-readiness
if ($LASTEXITCODE -ne 0) { throw 'GitHub fetch failed.' }

$Tmp = Join-Path ([IO.Path]::GetTempPath()) ('EAR-0024-FR-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $Tmp | Out-Null
$State = 'experiments/sl-pt-001/state_collector'
$Run = Join-Path $Tmp 'candidate'
$Evidence = Join-Path $Tmp 'evidence'
$CandidateZip = Join-Path $Tmp 'candidate.zip'
$EvidenceZip = Join-Path $Tmp 'evidence.zip'

git -C $Repo archive --format=zip "--output=$CandidateZip" $Candidate
if ($LASTEXITCODE -ne 0) { throw 'Candidate archive failed.' }
git -C $Repo archive --format=zip "--output=$EvidenceZip" $Readiness -- "$State/EAR-0024" "$State/EAR-0023/codex_reproduce_baseline.py"
if ($LASTEXITCODE -ne 0) { throw 'Readiness archive failed.' }
Expand-Archive -LiteralPath $CandidateZip -DestinationPath $Run
Expand-Archive -LiteralPath $EvidenceZip -DestinationPath $Evidence

$Package = Join-Path $Evidence "$State/EAR-0024"
foreach ($Line in (Get-Content -LiteralPath (Join-Path $Package 'SHA256SUMS.txt'))) {
    if ($Line -notmatch '^([0-9a-f]{64})  (.+)$') { throw 'Unexpected manifest line.' }
    $Want = $Matches[1]
    $Path = Join-Path $Package $Matches[2]
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash -ne $Want) {
        throw "Evidence checksum mismatch for $Path"
    }
}
$Tree = git -C $Repo rev-parse "${Candidate}^{tree}"
if ($LASTEXITCODE -ne 0 -or $Tree -ne 'adaf53992bbe8339be6e1b3056a007c983f3bd59') {
    throw 'Candidate tree mismatch.'
}

py -3.12 -B (Join-Path $Evidence "$State/EAR-0023/codex_reproduce_baseline.py") $Run --suites
if ($LASTEXITCODE -ne 0) { throw 'Candidate suite failure.' }
py -3.12 -B (Join-Path $Package 'codex_closure_checks.py') $Run
if ($LASTEXITCODE -ne 0) { throw 'Original closure/control check failure.' }
py -3.12 -B (Join-Path $Package 'ear0024_fr_regressions.py') $Run --expect-reviewed
if ($LASTEXITCODE -ne 0) { throw 'Candidate result differed from the independent review.' }
'HOLD — five expected counterexamples reproduced. End of offline verification.'
```

Expected return is 214 legacy and 328 intraday passes, 15 original strict/positive and refusal results, and five `REPRODUCED` lines. Return the implementation and readiness pins, Python version, counts, and the five named outcomes to GPT. An unexpected test outcome goes to review. The declared HOLD also applies when reproduction succeeds.

## Founder stage gates

| Stage and operation | Minimum founder actions and stop |
| --- | --- |
| A. Offline verification | One fetch, one exact accepted checkout, one suite pass and both independent check sets. After a replacement pin is accepted, run the new cases in strict mode. Stop on a mismatch, any unclosed invariant, or a missing exact pin. |
| B. D11 paper read-only | After the new pin is accepted and D11 is separately authorized, run one fresh GET-only preflight from the agreed private account/root context under the selected R20 formula. Verify the original private manifest and `PREFLIGHT_PASS`. Stop on any missing basis, account/continuity mismatch or failed check. |
| C. D2 offline decision | Independently recompute the digest once using the exact private D11 inputs. Adopt only through the explicit founder record after the digest agrees and the D16/D18/D8 decisions are entered. Stop on any input or digest discrepancy. |
| D. D15 paper read-only | After D2 and a distinct D15 authorization, use the accepted pin and the future D13 root. Confirm the intentional decline, zero new intents, zero POSTs and valid private artifacts. Stop on a different result or a change in account, pin, policy or state. |
| E. D13 order-capable | After D15 review and a distinct D13 authorization, perform one attended round trip from the same pin/account/root and under the signed incident procedure. Stop on authority, scope, state, timing or evidence discrepancy. Open exposure remains visible for the approved incident procedure. Review the terminal artifact set and independently reconstruct before claiming reconciliation. |

The connected invocations belong to the release for a replacement, verified pin. A fresh, accepted D11 can serve both D2 and the subsequent D15/D13 stages while the verified scope and freshness still hold. Reuse one registered state root; the D15 and D13 actions and their approvals stay separate. Use one independently checked digest and one approved evidence export. Separate GitHub synchronization, the offline decision record, read-only broker authorization and order authority in the founder relay.
