# OFC-031 Run 03 offline closure and Run 04 renewal

**HOLD — founder offline artifact return pending. Activation NONE.** Run 03 release consumed. No rerun or broker connectivity under this dispatch. Candidate `f0dd74c6d1404c7d9e1f70a7e3cc1c810c1b2263`, adopted digest `e7eb4458530098207099b610b392b08a0df2e630c0b6a2dfebf8ffea53cc5fab`. The founder's console reports NO_ENTRY following a token mismatch. The pinned guard declines before submit. Confirm zero transmissions by combining that reviewed source path with verification that the actual journal delta contains no authorization or durable send intent. No complete broker capture is available.

## Exact offline founder commands

Paste the entire block in the existing PowerShell 5.1 window. It takes no credentials, checks the candidate, reads preserved local artifacts, verifies the chain without writing, and reports only sanitized outcomes. The Python body passed syntax compilation; private-artifact and Windows execution are pending.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run03Pin
    $Harness = Join-Path $Run03Repo 'harness'
    $Code = @'
import hashlib
import json
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, sys.argv[1])
from sl_pt_001i.journal import Journal

root = Path(sys.argv[2])
report = Path(sys.argv[3])
run = root / "mode_a_run_2026-12-03T033652Z_477526"
smoke = root / "mode_a_smoke_2026-12-03T032921Z_92226c"
expected = {
    "run_result.json": "635f05103694f81c3d0edd7edcfadf5920ed4f3cece1d150e04ca9f50f6d4101",
    "run_terminal.txt": "eec41ac70486b203260c80cefe8cce4104175e27d1027caaec1a4a79973e388a",
    "journal_snapshot.jsonl": "7cdd94538b4f05b0d4b40a5f6acf263db6389b46f46aa36db486f12f5164c302",
}

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify():
    manifest = (run / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    require(len(manifest) == len(expected) and set(manifest) == {f"{h}  {n}" for n, h in expected.items()},
            "Run 03 manifest mismatch")
    require(all(sha(run / n) == h for n, h in expected.items()), "Run 03 artifact SHA-256 mismatch")
    snap = run / "journal_snapshot.jsonl"
    before = smoke / "journal_snapshot.jsonl"
    require(sha(before) == "28cb3c1ef8748272242fd5c16635041ddf5ea8cf58c827f9708e613bb288eea5",
            "D15R snapshot mismatch")
    live = root / "sl_pt_001i_state_paper" / "journal.jsonl"
    raw = snap.read_bytes()
    require(raw.startswith(before.read_bytes()) and raw == live.read_bytes(), "journal continuity mismatch")
    baseline, journal = Journal(str(before)), Journal(str(snap))
    delta = journal.records[len(baseline.records):]
    types = [r["type"] for r in delta]
    forbidden = {"AUTHORIZATION", "SEND_INTENT", "ORDER_ACK", "TERMINAL", "FILL", "REJECTED", "AMBIGUOUS"}
    require(not forbidden.intersection(types), "order authority or activity present in Run 03 delta")
    require(all(types.count(t) == 1 for t in ("ENGINE_START", "ACCOUNT_BINDING_CHECK", "CONTINUITY",
                                             "PROPOSAL", "DECLINED", "RECONCILE", "CLOSURE")),
            "unexpected Run 03 event counts")
    only = {r["type"]: r for r in delta}
    require(only["PROPOSAL"]["seq"] < only["DECLINED"]["seq"] and
            only["PROPOSAL"]["body"]["proposal_id"] == only["DECLINED"]["body"]["proposal_id"],
            "proposal and decline do not match")
    require(only["ACCOUNT_BINDING_CHECK"]["body"]["outcome"] == "PASS"
            and only["RECONCILE"]["body"]["ok"] == "yes", "binding or reconciliation failed")
    result = json.loads((run / "run_result.json").read_bytes())
    require(result["journal_verified"] is True and result["journal_types"] == [r["type"] for r in journal.records],
            "result journal mismatch")
    require(result["milestone"] == "NO_ENTRY" and Fraction(result["filled_buy_btc"]) == 0
            and Fraction(result["filled_exit_btc"]) == 0, "unexpected outcome or fills")
    c = result["closure"]
    require(c["exposure_state"] == "FLAT" and c["operationally_closed"] == "yes"
            and not c["reconciliation_failures"] and not c["ambiguous"], "result not reconciled flat")
    require(result["preflight_report_sha256"] == sha(report) ==
            "44e0efbecdf5b602ccbfba471566130a24286255938e6c14fdfbd7116e989974",
            "original D11R report hash mismatch")
    require(result["policy_digest"] == "e7eb4458530098207099b610b392b08a0df2e630c0b6a2dfebf8ffea53cc5fab",
            "adopted digest mismatch")
    print("RUN03 ARTIFACTS VERIFIED: 3/3 hashes; both chains valid; continuous; matched decline; zero new intents or order records; zero fills; flat; D11R and D2R match")

try:
    verify()
except (OSError, ValueError, KeyError, TypeError) as exc:
    if type(exc) is ValueError:
        raise SystemExit("STOP: " + str(exc)) from None
    raise SystemExit("STOP: offline verification could not validate the artifacts") from None
'@
    $Code | & py -3.12 -I -B - $Harness $Run03Root $Run03Report
    if ($LASTEXITCODE -ne 0) { throw 'STOP: offline Run 03 verification failed.' }

    Push-Location -LiteralPath $Harness
    try {
        $Status = @(& py -3.12 -B -m sl_pt_001i.binding status)
        if ($LASTEXITCODE -ne 0 -or -not ($Status -match 'authority held: no') -or
            -not ($Status -match ('registered root: ' + [regex]::Escape($Run03Root) + ';'))) {
            throw 'STOP: account-bound root or authority lock release unverified.'
        }
    } finally { Pop-Location }
    'RUN03 OFFLINE VERIFIED: correct bound root; authority lock released'
}
```

Return both verification lines, or the first STOP. Preserve the private originals. The verifier does not replace independent evidence adjudication. Codex will publish final closure after evaluating the return.

## Shortest compliant Run 04 renewal

| Gate | Treatment |
| --- | --- |
| Candidate independent verification, Path B and residual choice, C0 | Carry forward for unchanged pin, policy assumptions and protected bound root. |
| D11R, Stage D and signed D2R | Carry forward only while the original receipt-backed report is eligible on the same UTC day and the fresh feasibility report reconstructs the identical digest. Expiry or changed policy inputs require renewed D11R and the relevant export, reconstruction and adoption. |
| D15R | Carry forward only after the offline delta confirms Run 03 did not introduce new authorization, intent or unresolved state, and the rehearsal still matches the original report, policy and bound root. Repeat if those inputs change. |
| Run 03 closure | Required first. Hashes, chain, refusal, no transmission evidence and lock release must verify. |
| Step F and immediate pre-START | Earlier feasibility is historical evidence. Require a separately authorized fresh Run 04 read-only feasibility check and a pass immediately before START, with freshness rechecked at START. No carryover of either prior read-only release. |
| D13 | Run 03 release consumed. New one-attempt written release. Updated run-folder guard must account for the verified Run 03 folder before reusing the pinned operator procedure. No rerun, recovery or subsequent entry granted. |

### Unsigned Run 04 release draft

“I authorize one attended Run 04 BTC/USD Alpaca Paper long-only limit IOC round-trip attempt on the accepted candidate and adopted digest, after verified Run 03 closure and a separately authorized immediate pre-START read-only check that passes. Retain the original eligible D11R report and same private account-bound root. Require separate current manual BUY and EXIT approvals. No top-ups, subsequent entry, automatic order submission or recovery. Stop after one round trip or an unresolved incident. No exact-flat claim while residual exposure remains.”

## Live operator correction

No sample token. At the matching `approve BUY? >` or `approve EXIT? >` prompt, copy only the text between the quotes following **type** on that proposal's current `[CONTROLS]` line. It begins with the word APPROVE, a space, and that proposal's 12 characters. Paste without quotes and press Enter once only if the terms and timing are acceptable. EXIT has its own token. Blank Enter declines. The runbook's old example was removed from the current operator sheet. Historical pins remain intact.
