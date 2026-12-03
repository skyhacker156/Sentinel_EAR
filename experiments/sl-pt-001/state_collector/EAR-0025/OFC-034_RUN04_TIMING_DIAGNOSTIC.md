# OFC-034 Run 04 timing diagnosis

**HOLD pending offline evidence. Activation NONE.** Founder reports correct proposal-specific input, NO_ENTRY and final flat exposure. No operator error assumed. Closure at 03:50:47Z is not approval time. At proposal 03:49:55Z about five seconds remained before the next UTC minute. That could be too short even with a nominal expiry at 03:51:25Z, depending on current bar availability. R21 compares the live completed bar at execution against the proposal bar. R4 checks the refreshed send-time quote; proposal age alone cannot diagnose R4. Exact disposition requires the matched journaled why/failures and SEND_INTENT delta.

Paste the entire offline PowerShell block in the existing session. It does not connect to the broker. It uses the pinned journal verifier and preserves raw artifacts. If all checks pass it prints sanitized hashes and event summaries, then verifies authority lock release. Findings are not treated as clean NO_ENTRY if any send intent is found.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run03Pin
    $Harness = Join-Path $Run03Repo 'harness'
    $Code = @'
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import sys

sys.path.insert(0, sys.argv[1])
from sl_pt_001i.journal import Journal

root, report = map(Path, sys.argv[2:])
before = root / "mode_a_run_2026-12-03T033652Z_477526" / "journal_snapshot.jsonl"
run = root / "mode_a_run_2026-12-03T034954Z_b5ef43"
names = ("run_result.json", "run_terminal.txt", "journal_snapshot.jsonl")

def need(ok, reason):
    if not ok:
        raise ValueError(reason)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def utc(ns):
    return datetime.fromtimestamp(int(ns) / 10**9, timezone.utc).isoformat(timespec="milliseconds")

try:
    hashes = {name: sha(run / name) for name in names}
    manifest = (run / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    need(len(manifest) == 3 and set(manifest) == {f"{h}  {n}" for n, h in hashes.items()},
         "Run 04 manifest mismatch")
    need(sha(before) == "7cdd94538b4f05b0d4b40a5f6acf263db6389b46f46aa36db486f12f5164c302",
         "Run 03 prefix hash mismatch")
    snapshot = run / "journal_snapshot.jsonl"
    raw = snapshot.read_bytes()
    live = root / "sl_pt_001i_state_paper" / "journal.jsonl"
    need(raw.startswith(before.read_bytes()) and raw == live.read_bytes(), "journal continuity mismatch")
    prior, journal = Journal(str(before)), Journal(str(snapshot))
    delta = journal.records[len(prior.records):]
    result = json.loads((run / "run_result.json").read_bytes())
    need(result["journal_verified"] is True and result["journal_types"] == [r["type"] for r in journal.records],
         "result journal mismatch")
    digest = "e7eb4458530098207099b610b392b08a0df2e630c0b6a2dfebf8ffea53cc5fab"
    need(result["policy_digest"] == digest and result["preflight_report_sha256"] == sha(report) ==
         "44e0efbecdf5b602ccbfba471566130a24286255938e6c14fdfbd7116e989974", "D11R or D2R mismatch")
    def rows(kind):
        return [r["body"] for r in delta if r["type"] == kind]
    proposal, auth, killed = rows("PROPOSAL"), rows("AUTHORIZATION"), rows("AUTHORIZATION_KILLED")
    refused = rows("APPROVAL_REFUSED")
    intents = len(rows("SEND_INTENT"))
    print("RUN04 hashes:", json.dumps(hashes, sort_keys=True))
    print("RUN04 evidence:", json.dumps({"generated_utc": [utc(p["created_ns"]) for p in proposal],
          "decision_bar_utc": [utc(p["bar_t_ns"]) for p in proposal],
          "approved_utc": [utc(a["approved_ns"]) for a in auth],
          "deadline_utc": [utc(a["deadline_ns"]) for a in auth],
          "authorization_killed": [r["failures"] for r in killed],
          "approval_refused": [r["why"] for r in refused],
          "definitive_outcomes": [r["type"] for r in delta if r["type"] in
                                  ("NOT_SENT","REJECTED","ORDER_ACK","TERMINAL","AMBIGUOUS")],
          "send_intents": intents, "milestone": result["milestone"]}, sort_keys=True))
    need(len(proposal) == 1 and len(auth) == 1 and len(killed) == 1 and not refused
         and proposal[0]["proposal_id"] == auth[0]["proposal_id"] == killed[0]["proposal_id"]
         and auth[0]["auth_id"] == killed[0]["auth_id"], "cannot establish one matched authorization refusal")
    need(intents == 0 and not any(rows(t) for t in ("ORDER_ACK","REJECTED","TERMINAL","AMBIGUOUS","FILL")),
         "intent or order activity requires separate transmission diagnosis")
    c = result["closure"]
    need(result["milestone"] == "NO_ENTRY" and c["exposure_state"] == "FLAT"
         and c["operationally_closed"] == "yes" and not c["ambiguous"]
         and not c["reconciliation_failures"] and [r["outcome"] for r in rows("ACCOUNT_BINDING_CHECK")] == ["PASS"],
         "closure or binding mismatch")
    print("RUN04 ARTIFACTS VERIFIED: 3/3 hashes; journal chains continuous; exact matched refusal; zero intents; flat; D11R and D2R match")
except (OSError, ValueError, KeyError, TypeError):
    raise SystemExit("STOP: Run 04 diagnostic did not prove clean refusal; preserve output and artifacts") from None
'@
    $Code | & py -3.12 -I -B - $Harness $Run03Root $Run03Report
    if ($LASTEXITCODE -ne 0) { throw 'STOP: Run 04 offline check incomplete.' }
    Push-Location -LiteralPath $Harness
    try {
        $Status = @(& py -3.12 -B -m sl_pt_001i.binding status)
        if ($LASTEXITCODE -ne 0 -or -not ($Status -match 'authority held: no') -or
            -not ($Status -match ('registered root: ' + [regex]::Escape($Run03Root) + ';'))) {
            throw 'STOP: bound root or authority-lock release unverified.'
        }
    } finally { Pop-Location }
    'RUN04 OFFLINE VERIFIED: correct bound root; authority lock released'
}
```

Return only RUN04 hashes, RUN04 evidence, both verification lines, or the first STOP. Keep private artifacts local. After a verified clean refusal, retain eligible pin, D11R, digest and D15R, and require fresh separately authorized feasibility and a new written D13 for a new attempt. If R21 is confirmed, plan startup early in a fresh UTC minute, allowing for broker startup latency and completed-bar availability, and have the operator focused on the live terminal before the proposal. If issuance still lands near the next rollover, decline rather than rush. Keep R21, R4 and nominal expiry unchanged. No new releases or orders.
