# MARKET-COUNTERPOSITION-001-E1 | Implementation return

Sentinel Labs / Subutai · Claude · 24 December 2026. **Disposition: E1 COMPLETE, OFFLINE. READY FOR E2.**
Version C is implemented without amendment. No market data was requested, seen or evaluated. Activation NONE.

## Must be settled before E3

1. **The ENG-001-A holdout blocks this study as frozen.** The seal covers SPY from 2 January 2025 to 30 November 2026,
   which is **475 of the 2,721 sessions (17%)**. Version C needs all of them: integrity check I6 fails if one is absent.
   Shortening the sample would need a new version. The choice is the founder's: release the holdout for this study, or
   do not run Version C. **Both live stages stay locked until a record names that ruling.**
2. **Windows PowerShell 5.1 is untested.** I had only PowerShell 7.4.6 on Linux. The launcher uses 5.1 syntax, and 13
   branch checks pass. The founder's offline `Setup` and `SelfTest` on Windows would settle this. Neither is authorized by E1.

## What was built

| Part | Content |
|---|---|
| `src/` | Calendar, integrity, scan, statistics, decisions, report, acquisition, entry point |
| `vendor/` | The verified MARKET-014-A-C2 probe, byte-identical |
| `data/` | Pinned session list, closures with sources, output schema, package hashes |
| `run_counterposition.ps1` | `Setup`, `SelfTest`, `Acquire` (E3), `Evaluate` (E4) |
| `tests/` | Quick suite, full-size suite, second implementation, mutation check, launcher check |

## Synthetic test results (CPython 3.12.3, NumPy 2.2.6, Linux)

| Check | Result |
|---|---|
| Quick suite | 73 of 73 pass. 99% line and branch coverage of `src/` |
| Decision table | 46,656 symbolic states match a separately written table |
| Full size, 2,721 sessions | 7 of 7 pass (`records/full_suite.txt`) |
| Planted edge of 0.8, 1.7 and 3.0 bp | P supported, with cost rows C1, C2 and C3 |
| No edge, three seeds | STOP at B2 each time |
| Illusion | On pure noise, the return from the signal close shows about +5.4 bp and from the extreme +6.9 bp. The real test shows about 0 |
| Edge in both groups; edge in one half | STOP at B3; STOP at B5 |
| Usable-session limit | 54 bad sessions are evaluated; 55 give NO CONCLUSION at B1 |
| End to end through a fake venue | 262 requests, integrity PASS, report reproduced byte for byte |
| Calibration, 80 no-edge samples of 700 sessions | t(C) mean 0.14, SD 1.07; t(C − H) mean 0.05, SD 1.04 |
| Mutation check | 100 deliberate faults, 100 detected. One further change (int32 draws) gives an identical stream and is left out |
| Launcher, PowerShell 7.4.6 | 13 of 13 pass |
| Probe's own tests | Pass |

These show that the code follows the protocol on made-up data. They say nothing about SPY.

## Safeguards

- **Requests:** each is logged before it is sent. Request 394 is never sent. Anything but HTTP 200 ends the run, and a
  403 does so on any request, including the first. There is no retry path.
- **One run each:** a permanent lock is written before the first request and before any outcome. An interrupted
  acquisition is A3 and an interrupted evaluation is VOID.
- **Locked by default:** E3 and E4 each need a founder-written record naming the code hash, the E2 PASS, the dispatch and
  the holdout ruling. E4 must also name the integrity result.
- **Output:** every shared file must match a strict schema. Prices, event dates and keys have no field to sit in.

## Limits

- **The locks stop mistakes, not intent.** Deleting the run folder or using another computer would defeat them. The
  authorization record is not a signature.
- **I wrote the code, the tests and the second implementation.** They are not independent. E2 should write its own.
- **B4-V, C0 and "stress not evaluable"** cannot be reached from valid prices, so they are tested on direct inputs only.
- **Ten readings of Version C** are listed in `CONFORMITY_MATRIX.md` for challenge.
- **Only the probe-day entitlement is known.** Access to the full 2016 to 2026 history remains untested.

## Network use during E1

No market-data host was contacted. I used web search for NYSE's published calendars, PyPI for packages and two calendar
libraries, and GitHub for PowerShell. The session list matches both libraries. The search showed excerpts of NYSE's
notices, not every page in full, so E2 should check the closures against the originals.

## Environment

CPython 3.12, 64-bit; `numpy` 2.2.6; `tzdata` 2026.6, both pinned by hash. The program refuses anything else, and it checks the
random stream and time-zone offsets before each stage.

## Identity

| Item | SHA-256 |
|---|---|
| `FROZEN_CODE.sha256` (the code identity) | `19d8bddc7256f3e86f2abece1f37ae190686a9e2986ba00f93d464ccfcee9524` |
| `run_counterposition.ps1` | `1ee446e2272c27fea042faaa0de21de4b6cf79670c0c507e6eeba98dc78e1c71` |
| `data/SESSIONS.txt` | `8748c5a6da33bf7f3762388877f055add088b54733da34750c1479c15df213c3` |

`SHA256SUMS` covers every file here. **Next:** independent E2 review, from `E2_VERIFICATION_PACKET.md`.

## Governance

HFX-001 STOP preserved. ENG-001-A holdout sealed. No repeat of E0, no acquisition, no historical evaluation, no parameter
search, no trading and no spending. All other activation NONE.
