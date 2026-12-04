# OFC-042 Run 06 experimental evidence

This offline utility reads preserved artifacts from execution candidate
`feed27281feeb524b082d7e1fba2af626c9a34d3`. Claude's closure verifier
(`fac930ff703053d2515653ee74844f48be11188b`) owns normative acceptance.
Use this analysis after evidence capture. Its analytical labels do not change
the run milestone, authorize any action, or add a release gate.

## Windows PowerShell 5.1

From the repository, fetch the evidence branch and place it in a separate
worktree. This retrieval does not access Alpaca.

```powershell
git fetch origin refs/heads/codex/ofc-042-experimental-evidence
if ($LASTEXITCODE -ne 0) { throw 'STOP: evidence fetch failed' }
$EvidenceWorktree = Join-Path $HOME ('Sentinel-OFC042-' + [guid]::NewGuid().ToString('N'))
git worktree add --detach "$EvidenceWorktree" FETCH_HEAD
if ($LASTEXITCODE -ne 0) { throw 'STOP: evidence worktree failed' }
$EvidenceTool = Join-Path $EvidenceWorktree 'experiments\sl-pt-001\state_collector\EAR-0025\ofc042\ofc042_run_evidence.py'
```

Enter the two private local paths below. Run each prompt line separately.

```powershell
$Run06Folder = Read-Host 'Full path of the preserved Run 06 mode_a_run folder'
$Run06OriginalReport = Read-Host 'Full path of the original preflight report used by Run 06'
py -3.12 -B "$EvidenceTool" "$Run06Folder" --report "$Run06OriginalReport"
```

Omit `--report "$Run06OriginalReport"` if the original report is unavailable.
Supply `--binding-dir` with the private directory containing `authority.lock`
to add a read-only presence observation. An absent lock at inspection does
not establish historical lock release. Keep the JSON local unless it is
reviewed for disclosure. The utility writes only to standard output.

`null` means the artifact does not support the value. `0` is an observed
or computed zero. Approval-to-send latency uses the matching journal
`SEND_INTENT` timestamp, which precedes transmission. On refusal, refreshed
bid and quote age are available only if recorded in authorization-kill
evidence. Prices and quantities come from recorded fills. Realized fees
require explicit journal fee evidence and are never substituted with
proposal estimates. A successful run demonstrates behavior for the tested
paper conditions.

## Synthetic checks

From this directory, run `py -3.12 -B -m unittest -v`.
