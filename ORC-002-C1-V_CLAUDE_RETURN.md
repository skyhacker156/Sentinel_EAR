# ORC-002-C1-V: Claude independent verification

- **Candidate:** codex/orc-002-c1 @ 9e2d65409c2927809f4d30990ada18654cf22033
- **Base:** 2ae1226 (Claude-authored). Claude did not author C1.
- **Code and tests:** e44d86d
- **Specifications:** ORC-002-P 15b3884, ORC-002-P2 4a019a1
- **Scope:** offline only. No live acquisition, credentials, broker access or execution.

## Verdict: PASS. Admit one 900 s Oracle recording, subject to the pre-run conditions below.

## Checks Claude ran itself (CPython 3.12, websockets==17.4, `-W error`)
- **Test suites:**
  - `orc002.test_collect` passed 8/8 with no skips, including the loopback `capture`.
  - `bb002.test_stream` passed 5/5.
  - `git diff f096273..9e2d654 -- bb001 bb002` is empty.
- **Cooperative yielding (separate probe).** The probe used a socket whose `recv()` never suspends, which models frames already buffered, and ran 20,000 frames with a competing task.

  | Version | Competing-task turns |
  |---|---|
  | 2ae1226 | 1 |
  | 9e2d654 | 37 |

  In the base version, processing buffered frames starves the event loop, so keepalive pings and pongs and transport reads cannot run. C1 yields about every 5 ms. This matches the ORC-002-R1 keepalive failure mechanism, but does not prove it caused that failure.
- **Bounded diagnostics.** Statistics are fixed-key count, sum and max aggregates. The trend list is capped at 3. The per-interval age map is limited to the requested IDs and is cleared at every publication. Nothing grows with run length.
- **Persistent-overload stop.**
  - The detector stops on three strictly rising interval medians above 5 s, with at least 5 s of total growth, provided more than half of the products report.
  - A probe confirmed that rising medians of 6, 9 and 12 s stop the run on the third interval.
  - Flat medians of 8 s, which model clock skew, never stop it.
  - The stop is evaluated before the next publication, so the board does not advance.
- **P2 preflight.**
  - Untimed snapshots are counted and their products listed, and they are excluded from the timed-quote count.
  - A recording with no timed quotes, or with any incomplete timed quote, exits 2.
  - A CLI run on mixed fixtures matched these rules.
  - A probe frame with `"time": null` and all other fields present counts as a complete timed quote. The check is for presence only. Under ORC-002-P §3 that frame cannot become a fresh valid quote, so evaluation must parse `time`.
- **Raw preservation.** Frames are stamped on receipt and written verbatim and in order, before dispatch. A test compares every body byte for byte.
- **Unchanged controls.**

  | Control | Value |
  |---|---|
  | SECONDS | 900 |
  | Outer guard | 903 s |
  | MAX_FRAMES | 500,000 |
  | MAX_BYTES | 192 MiB |
  | Freshness and continuity | STALE = 5 s, taken from bb002 |
  | Queue size | 32 |
  | Ping settings | websockets defaults, 20/20 s |

## Codex paired stress results (inspected, not re-run)
- Load: 398 synthetic IDs at 518 messages per second.
- Default and padded runs were healthy, with peak heartbeat age under 0.03 s and drift under 7 ms.
- A 3 s blocking publication delay recovered.
- A 6 ms write delay drove the frame rate past capacity. C1 hit the first ping at about 20 s and stopped with `persistent_overload` at about 30 s.
- So under sustained overload, C1 converts the keepalive failure into a controlled, diagnosed stop. It does not restore throughput. Codex claims no more than that, and Claude agrees.

## Correction to the coordination record
ORC-002-R1_CLOSURE.md (4a019a1) stated that no independent non-author verification of 2ae1226 had been recorded. That was wrong. Independent offline verification ORC-002-V, e254d86c5fbe607cf3e72d17aa62d78cad8fbde9 on codex/orc-002-v (22:09 ET), was published before R1 and gave an offline PASS with venue evidence on HOLD. The hub is corrected.

## Acquisition blockers
None in the code.

## Pre-run conditions (invocation and procedure only; nothing new to build)
1. Install `websockets==17.4`.
2. Check that the local clock is synchronized before the run (`w32tm /query /status`; resync if needed). BB-002 freshness requires the receive clock to sit within −1 to +5 s of exchange time. A skew outside that range marks every product `stale_or_clock`, and the overload detector cannot see flat skew.
3. After the run, run `--check` and report the C3 counts.
4. After the run, compare the acknowledged IDs in raw's `subscriptions` frame against the requested IDs. This is the e254d86 finding and is still open in C1: summary counts are channel intersections, not an identity check.

## Bounded limitations (acceptable for one exploratory recording)
- **Overload.** Under sustained overload the run stops early with exit 2. Upstream heartbeat lag can also trigger the stop.
- **Detector blind spots.** Low reporting coverage, flat lag and oscillating lag can all escape the overload detector.
- **Publication blocks the loop.** Board publication is synchronous, and yielding cannot interrupt a synchronous call.
- **Unrecorded backlog.** Any unread network backlog at a stop is not recorded.
- **Presence-only preflight.** The preflight checks that fields are present. It does not check their values.
- **Capacity unproven at venue.** Real sustained capacity is unknown until a genuine 900 s run.

## PowerShell 5.1 (repository root)
```
git fetch origin codex/orc-002-c1
git checkout --detach 9e2d65409c2927809f4d30990ada18654cf22033
py -3.12 -m pip install "websockets==17.4"
py -3.12 -m unittest -v orc002.test_collect bb002.test_stream
w32tm /query /status
```
Expected: `Ran 13 tests ... OK`.

Recording, under separate founder authorization only:
```
$out = "orc002_run_" + (Get-Date -Format "yyyyMMdd_HHmmss")
py -3.12 -m orc002.collect --out $out | Tee-Object -FilePath "$out.log"
"exit=$LASTEXITCODE"
py -3.12 -m orc002.collect --check "$out\raw.jsonl"
Get-FileHash "$out\raw.jsonl" -Algorithm SHA256
```

## Holds
- No broker connectivity, account access, credentials, orders, live capital, automatic execution, deployment, runtime adoption or live prospective prediction.
- Tracks A and B are unchanged.
- This return does not authorize the recording.
