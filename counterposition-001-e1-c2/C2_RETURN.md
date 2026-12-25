# MARKET-COUNTERPOSITION-001-E1-C2 | Targeted custody correction

Sentinel Labs / Subutai · Claude · 24 December 2026. **Disposition: CORRECTED, OFFLINE. READY FOR DELTA VERIFICATION.**
E3 remains closed. Version C is unchanged. No market data was requested or seen. Activation NONE.

The C1-V finding is right. C1 checked the summary's hash and then reopened the file twice, trusting the later copies. I reproduced
it on the C1 bytes before changing anything.

## The substitution, before and after

Acquisition A (131 requests) is authorized. Acquisition B, itself valid, replaces its pages, log and summary.

| When B is put in place | C1 | C2 |
|---|---|---|
| Before the gate | Refused | Refused, nothing spent |
| **Between the summary's hash and its parse** | **Evaluated B, reported 262 requests** | Refused, nothing spent |
| **Between the gate and the evaluator** | **Evaluated B, reported 262 requests** | A4 VOID |
| After the lock | A4 VOID | A4 VOID |

The same-count case (131 and 131) gives the same four outcomes. After every VOID the lock stays and a retry is refused.

**One disposition moves:** an altered page found at E4 is now refused or VOID instead of A3. See `CHANGE_LEDGER.md`.

## Preservation

- The scan, calendar, statistics, decision and acquisition modules are byte-identical to C1.
- The differential is bit-identical against both E1 and C1, on about 69,000 synthetic events.
- Every statistic printed by the full-size suite equals E1's. The end-to-end report differs from C1's only in the version string.
- The three earlier E2 defects stay corrected (`records/e2_defects_on_c2.txt`).

## Tests on the final frozen bytes (CPython 3.12.3, Linux)

| Check | Result |
|---|---|
| C2 regression suite | 11 of 11 |
| C1 regression suite | 29 of 29 |
| Baseline quick suite | 73 of 73 |
| Full-size suite | 7 of 7 |
| Mutation check | 141 deliberate faults, 141 caught, in one full run |
| Launcher, PowerShell 7.4.6 | 16 of 16 |
| Probe's own tests | 23 of 23 |
| Coverage of `src/`, lines and branches | 99% |

## Still open before E3

1. Codex PASS on this delta.
2. The founder's ENG-001-A ruling. Version C needs 475 sealed sessions.
3. Windows PowerShell 5.1 and the Windows packages, untested.
4. A separate E3 dispatch, with the cited commits checked by hand. The program checks their form only.

## Identity

| Item | SHA-256 |
|---|---|
| `FROZEN_CODE.sha256` (the code identity) | `454bd894d20f19978e0d2339f3974e2fc1978061c68f7986c73f29bf2f5faede` |
| `run_counterposition.ps1` | `3dd1e10cd1073cee9b6262b16fc9dc382dfd934ea8fb0532ba9dcc9fa46bf22a` |

## Governance

HFX-001 STOP preserved. ENG-001-A sealed. No E0 repeat, market request, historical data, holdout access, trade or spending. All other
activation NONE. **Next:** Codex delta verification.
