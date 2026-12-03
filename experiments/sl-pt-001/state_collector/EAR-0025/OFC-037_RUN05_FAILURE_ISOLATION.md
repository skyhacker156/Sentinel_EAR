# OFC-037 Run 05 failure isolation

**HOLD pending offline evidence. Activation NONE. No identical rerun.**

Founder reported NO_ENTRY with the early-minute timing adjustment. The preserved refusal is required before attributing the run to R21, R4 or another guard. The block compares all three immutable artifact hashes against both the founder return and original run manifest. It verifies the Run 04 prefix, both chains, exact refusal and order activity from the Run 05 delta, original report/digest and bound-root lock status. Python body passed syntax compilation. Private artifact execution is pending.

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
before = root / "mode_a_run_2026-12-03T034954Z_b5ef43" / "journal_snapshot.jsonl"
run = root / "mode_a_run_2026-12-03T040008Z_9d8c1d"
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
    need(hashes == {"run_result.json": "88f90b7c5161af1f5f1e7569f4028ce79b504b71d27315246e071906dcc8492a",
                    "run_terminal.txt": "087960dbe01b3cb608e1e48641cad83570725c50bae3e0958d74f3f4934badee",
                    "journal_snapshot.jsonl": "0542d4302999b64933f0084ec9ca7c53b9ff8bfe19f62a86a5e9da915b3ab69c"},
         "hashes differ from founder console")
    manifest = (run / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    need(len(manifest) == 3 and set(manifest) == {f"{h}  {n}" for n, h in hashes.items()},
         "Run 05 manifest mismatch")
    need(sha(before) == "351a6df098db120231e9e7d63f993514b514f667a97f1a0e0cf2d6391f486ffc",
         "Run 04 prefix hash mismatch")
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
    print("RUN05 hashes:", json.dumps(hashes, sort_keys=True))
    print("RUN05 evidence:", json.dumps({"generated_utc": [utc(p["created_ns"]) for p in proposal],
          "decision_bar_utc": [utc(p["bar_t_ns"]) for p in proposal],
          "approved_utc": [utc(a["approved_ns"]) for a in auth],
          "deadline_utc": [utc(a["deadline_ns"]) for a in auth],
          "authorization_killed": [r["failures"] for r in killed],
          "approval_refused": [r["why"] for r in refused],
          "definitive_outcomes": [r["type"] for r in delta if r["type"] in
                                  ("NOT_SENT","REJECTED","ORDER_ACK","TERMINAL","AMBIGUOUS")],
          "operational_log": result.get("log"), "filled_buy_btc": result.get("filled_buy_btc"),
          "filled_exit_btc": result.get("filled_exit_btc"), "send_intents": intents, "milestone": result["milestone"]}, sort_keys=True))
    need(len(proposal) == 1 and len(auth) == 1 and len(killed) == 1 and not refused
         and proposal[0]["proposal_id"] == auth[0]["proposal_id"] == killed[0]["proposal_id"]
         and auth[0]["auth_id"] == killed[0]["auth_id"], "cannot establish one matched authorization refusal")
    need(intents == 0 and not any(rows(t) for t in ("ORDER_ACK","REJECTED","TERMINAL","AMBIGUOUS","FILL")),
         "intent or order activity requires separate transmission diagnosis")
    need(all(float(result[k]) == 0 for k in ("filled_buy_btc","filled_exit_btc")), "nonzero reported fills")
    c = result["closure"]
    need(result["milestone"] == "NO_ENTRY" and c["exposure_state"] == "FLAT"
         and c["operationally_closed"] == "yes" and not c["ambiguous"]
         and not c["reconciliation_failures"] and [r["outcome"] for r in rows("ACCOUNT_BINDING_CHECK")] == ["PASS"],
         "closure or binding mismatch")
    print("RUN05 ARTIFACTS VERIFIED: 3/3 hashes; journal chains continuous; exact matched refusal; zero intents; flat; D11R and D2R match")
except (OSError, ValueError, KeyError, TypeError):
    raise SystemExit("STOP: Run 05 diagnostic did not prove clean refusal; preserve output and artifacts") from None
'@
    $Code | & py -3.12 -I -B - $Harness $Run03Root $Run03Report
    if ($LASTEXITCODE -ne 0) { throw 'STOP: Run 05 offline check incomplete.' }
    Push-Location -LiteralPath $Harness
    try {
        $Status = @(& py -3.12 -B -m sl_pt_001i.binding status)
        if ($LASTEXITCODE -ne 0 -or -not ($Status -match 'authority held: no') -or
            -not ($Status -match ('registered root: ' + [regex]::Escape($Run03Root) + ';'))) {
            throw 'STOP: bound root or authority-lock release unverified.'
        }
    } finally { Pop-Location }
    'RUN05 OFFLINE VERIFIED: correct bound root; authority lock released'
}
```

Return the RUN05 evidence, artifact verification and lock verification lines, or any evidence line followed by STOP. Keep private artifacts local. Review diagnostic text for any private identifiers before relaying it.

## Pinned source findings

At proposal, `run_mode_a` reads a quote, calls `market.bar_t()`, and then timestamps the proposal. At execution, the engine checks account, refreshes the quote, and calls the same `market.bar_t` function via `latest_bar_t`. Each call uses its own current wall clock to query a ten-minute window and selects the largest returned bar start with start + 60 seconds no greater than that call's clock. V1, V2 and response availability are checked. This is one selection path at two times. There is no demonstrated difference in filtering code. Changes in returned completed bars, even within a UTC minute, are possible.

If the matched failure list contains a detailed decision-bar-unavailable message, the refresh threw and the reason can be classified from that message. If the only reason is the generic R21 line, pinned LiveMarket either returns a timestamp or throws, so a different completed-bar timestamp was returned. The run artifact does not record that second timestamp or the raw response. A change inside the same minute is compatible with delayed/asynchronous visibility or differing data responses, but does not establish which. R4 would be recorded separately. Zero SEND_INTENT under a pre-intent refusal rules out an order POST in the reviewed path.

## Correction criteria

Keep R21/R4. After reading the exact failure and times, reproduce the candidate mechanism offline. If same-minute replacement is supported, the smallest execution change to evaluate is a bounded pre-proposal readiness check requiring the newest expected completed UTC bar and enough time in the minute for manual approval. If readiness is absent, withhold the proposal and report why. Keep the send-time R21 and R4 checks. Test delayed publication, missing bar, minute rollover, quote staleness and zero POST on failure before considering a new pin. If only retrieval failure is established, diagnose that specific failure rather than changing issuance. No correction implemented, venue research, broker connectivity, orders, recovery or rerun.
