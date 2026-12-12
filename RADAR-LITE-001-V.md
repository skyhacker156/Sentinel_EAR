# RADAR-LITE-001-V | HOLD

Candidate bf24a9751e74a55ce43854cb46c89a64ded8498b on C3 26363549fb2260264aa638bbcb7cca2a6064a84c. Handoff 5fef93f9e9a98d8db1895f3f6ced44dfc823c541 adds only the founder text and return. Activation NONE. Preserve every hold including FD-LTC-EXT-1. No market, broker or order activity. No implementation change.

## Independent offline results

Python 3.12.16 Linux, websockets 17.4, ResourceWarning as error, 59/59 passed (lite 11, terminal 31, adapter 13, PD2X 4). Matched 42 local source/data files to the candidate. Synthetic fixtures only. Windows and venue behavior unverified.

Default demo at refresh 10 produced 12 refreshes and STOP, six screened initially, zero plans by design. Injected prices exercise Alpaca repricing, identity, age and friction refusals and up to five plans. Non-flat positions are disclosed as external. Inspect lite.jsonl for history. latest.json is overwritten by FOCUS or STOP. start.json contains run inputs. The raw feed is live-mode only.

Account path uses GET on Paper crypto assets, positions and account only (lite.py 156-178, 363, transport.py 141). No reachable order submission in Lite. Contrary to the handoff, importing Lite loads sl_pt_001i.broker transitively via shared helpers. The test checks order and p21_paper module names and direct source strings, not the entire import graph. No order transport or hosted engine instantiated.

## Attended operation blockers

1. Authorization (lite.py 206-215, 349-365). A denied record containing the expected substring, wrong commit, scope none and future expiry returned a hash. No running pin, exact grant, limits or continuing expiry enforcement. Noninteractive --demo --live-read reached all three injected GET paths with dummy values. TTY check covers --live only. Require exact applicable grants and attended mode before access, enforce expiry throughout. Do not create standing records from this handoff.
2. Freshness (126, 187, 237-264). Clock sampled before account and serial quote calls. Simulated 7 s account delay accepted five 11 s quotes as 4 s and refused 1 s quotes as negative age. Position watch uses 15 s. Check at receipt and publication. Serial reads also suspend feed draining and keyboard polling. No observed live latency claimed.
3. Bounds (68-105, 381-401). Public.get writes inventory before the WebSocket counter starts at zero. Reduced-limit fixture wrote 258 bytes with a 100-byte cap including a 200-byte inventory. Duration checked between receives only, excluding initial discovery and unable to interrupt serial GETs. Feed construction precedes the STOP handler. Enforce shared byte and wall limits and terminal evidence through startup and refresh.
4. Controls (287-299, 390). At refresh 10 the wait loop runs zero iterations. An always-Q probe was called zero times across 12 refreshes. At 30 it quit after one. Use 30 for rehearsal. At 10 focus is also unavailable.

## Deferred

Heuristic label and null validated_probability confirmed. Arithmetic break-even is no forecast. Advisory grids assume IOC and modeled floors. Latency, fee estimates, account eligibility and calibration remain unverified. Failed account reads can fall back to planning cash 3000 and no displayed positions. Never infer flatness from missing data.

## PowerShell 5.1 from repository root

```powershell
git fetch origin codex/radar-lite-001-v
git worktree add --detach ..\Sentinel_Lite_V bf24a9751e74a55ce43854cb46c89a64ded8498b
Set-Location ..\Sentinel_Lite_V
py -3.12 -W error::ResourceWarning -m unittest radar001.test_lite radar001.test_terminal radar001.test_adapter radar001.test_pd2x
py -3.12 -m radar001.lite --demo --risk 0.10 --refresh 30
```

Demo uses simulated time and can finish before keyboard input. No package install required for demo. Only after corrected pin verification and separate standing grants, use the following invocation shape on the accepted successor with websockets 17.4 and a dedicated interactive shell with Paper environment values already supplied. Close the shell afterwards. Keep evidence outside the repo. Omit placeholder LTC levels. Do not use the handoff's unconditional authorization file writes, plaintext key prompt or unfreed BSTR.

```powershell
$FD = "$env:USERPROFILE\SentinelEvidence\RADAR001"
py -3.12 -m radar001.lite --live --live-read --risk 0.10 --minutes 60 --refresh 30 --recon-auth "$FD\FD-RECON-STANDING.txt" --read-auth "$FD\FD-READ-STANDING.txt"
```
