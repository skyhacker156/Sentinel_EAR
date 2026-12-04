# OFC-077 read-only BTC/USD completed-bar timing

Activation NONE. Run only after a separate written founder release. The probe is
standalone and imports the P2 bars acquisition/validation path unchanged. It uses
keyless GET only against the Alpaca crypto market-data host. No broker account
credentials or order client are required.

## PowerShell 5.1

From the Sentinel_EAR repository, prepare isolated worktrees locally. Git
retrieval accesses GitHub only. The final block alone contacts Alpaca.

```powershell
$Pin = 'ac66815bfd0bbabfdb71e8e62ded82db88502a6d'
$Tree = '20a9b4007b95ec85dda1612abcf844608ffa4aa8'
$Tag = [guid]::NewGuid().ToString('N')
$P2 = Join-Path $HOME ("Sentinel-OFC077-P2-" + $Tag)
$Tools = Join-Path $HOME ("Sentinel-OFC077-Probe-" + $Tag)
git fetch origin refs/heads/codex/ofc-077-publication-latency
if ($LASTEXITCODE -ne 0) { throw 'STOP: probe fetch failed' }
git worktree add --detach "$Tools" FETCH_HEAD
if ($LASTEXITCODE -ne 0) { throw 'STOP: probe checkout failed' }
git worktree add --detach "$P2" $Pin
if ($LASTEXITCODE -ne 0) { throw 'STOP: P2 checkout failed' }
$Probe = Join-Path $Tools 'experiments\sl-pt-001\state_collector\EAR-0025\ofc077\ofc077_bar_latency.py'
```

After written release, paste this block once:

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $Head = git -C "$P2" rev-parse HEAD
    if ($LASTEXITCODE -ne 0 -or $Head -cne $Pin) { throw 'STOP: wrong pin' }
    $ActualTree = git -C "$P2" rev-parse 'HEAD^{tree}'
    if ($LASTEXITCODE -ne 0 -or $ActualTree -cne $Tree) { throw 'STOP: wrong tree' }
    $Dirty = git -C "$P2" status --porcelain
    if ($LASTEXITCODE -ne 0 -or $Dirty) { throw 'STOP: clean P2 checkout required' }
    $ExpectedProbe = '7cbfb0252d7e16a18ca39546e09caef4597a2c3d06f61a5e26099ee6d2543f25'
    if ((Get-FileHash -LiteralPath $Probe -Algorithm SHA256).Hash -ine $ExpectedProbe) {
        throw 'STOP: probe hash mismatch'
    }
    if ((Read-Host 'Confirm written release by typing MEASURE RELEASED') -cne 'MEASURE RELEASED') { throw 'STOP: release not confirmed' }
    $Out = Join-Path $HOME ("EAR-OFC077-" + $Tag + ".jsonl")
    py -3.12 -I -B "$Probe" --harness (Join-Path $P2 'harness') --out "$Out" --released
    if ($LASTEXITCODE -ne 0) { throw 'STOP: preserve any partial log' }
    Get-FileHash -LiteralPath $Out -Algorithm SHA256
}
```

Use a synchronized Windows clock. Sample 12 consecutive UTC minute
boundaries at +3, +5, +8, +12 and +20 seconds. Each minute seeks the bar that
started one minute before the boundary. Stop probing that boundary after the
first validated observation. One request at a time, at most five per minute.
Missed slots are recorded and never caught up. Stop the run on 401, 403, 429,
a Retry-After header or a reported rate-limit reserve of three or fewer.
Return the original JSONL and SHA-256 including partial or censored results.
A normal full run takes about 12–13 minutes.

The JSONL separates UTC request/response timestamps from monotonic request
duration. First observed valid response relative to the boundary is a
client-side availability upper observation, not the server publication
timestamp. A prior valid missing response documents a negative observation
at its request; its response timestamp is not a strict publication lower
bound. Transport or validation errors, missed slots and unobserved boundaries
remain distinct. Report count, median, maximum, range and sample standard
deviation for observed responses only, with the unobserved count beside
them. Compare completion by +5 seconds with success of the +5 scheduled
probe; those are different. The sample supports a bounded local comparison,
not a venue-wide latency guarantee.

P2 caps requested sleep below 990 seconds, with no monotonic elapsed
deadline. I/O and scheduling can extend elapsed time, and a position can
outlast incident closure. The probe cannot resolve that operational policy
question and does not authorize a run.

The archived GPT OFC-075 evidence ZIP is retained byte for byte with SHA-256
`d58a288bf93787a441bf9f8223e2879476e74327137364838ce0ebcfd08066e1`.
Its internal member manifest was verified. The record explicitly leaves
independent closure verifier execution pending.
