# MARKET-COUNTERPOSITION-001-E1-C1 | Targeted implementation correction

Sentinel Labs / Subutai · Claude · 24 December 2026. **Disposition: CORRECTED, OFFLINE. READY FOR E2 DELTA VERIFICATION.**
E3 remains closed. Version C is unchanged. No market data was requested or seen. Activation NONE.

I agree with all three E2 findings. Each was reproduced on the E1 bytes before anything was changed.

## Before and after, same inputs

| Finding | E1 | C1 |
|---|---|---|
| Token T returned three times, then a 403 | 4 requests sent, 2 distinct | 2 sent. The repeat never leaves |
| Bare `NaN` in an unused volume field | 131 requests, integrity PASS | Stops at request 1, A3 |
| Three failures in one session | SE 1.14e-12, t 1.08e16 | SE and t undefined |
| Nonfinite return | Share above zero = 1.0 | Undefined, with mean win and mean loss |
| Page and log changed together | Reached B1 | Refused at the E4 gate, nothing spent |

## Ordinary results are unchanged

- **Differential:** on six synthetic samples of 5 to 2,721 sessions (about 69,000 events), events and every reported number are
  bit-identical between E1 and C1. They include a STOP at B2 and a supported result with cost row C3.
- **Full-size suite:** all 7 scenarios pass and every printed statistic equals E1's. In the end-to-end report only the version
  string and the new custody field differ.
- **Golden report:** E1's digest is reproduced once those two items are removed.

## Tests on the final frozen bytes (CPython 3.12.3, Linux)

| Check | Result |
|---|---|
| C1 regression suite | 29 of 29 |
| Baseline quick suite | 73 of 73 |
| Full-size suite | 7 of 7 |
| Mutation check | 126 deliberate faults. 125 caught in the full run; the last caught after one added test, rerun alone |
| Launcher, PowerShell 7.4.6 | 15 of 15 |
| Coverage of `src/`, lines and branches | 99% |

## Still open, not changed by this correction

1. **ENG-001-A holdout.** Version C needs 475 sealed sessions. The founder's ruling is required before E3.
2. **Windows PowerShell 5.1** and the Windows packages remain untested.
3. **Authorization fields are checked for form only.** The program cannot confirm that a commit or dispatch is genuine.
4. **Power loss or a killed process** may leave no final record. The lock remains: record it by hand and never rerun.
5. Four new readings and five points for challenge are in the matrix and `E2_DELTA_PACKET.md`.

## Identity

| Item | SHA-256 |
|---|---|
| `FROZEN_CODE.sha256` (the code identity) | `689a725885e1874617503485882a18dfe766057f2618485dc555c0cf85b6b596` |
| `run_counterposition.ps1` | `a2ceea7a14f246b1b82ee1e829b6ecb5214bffdf85359ffde9527a999f4a0985` |

## Governance

HFX-001 STOP preserved. ENG-001-A sealed. No E0 repeat, market request, historical data, parameter change, trade or spending. All
other activation NONE. **Next:** Codex delta verification.
