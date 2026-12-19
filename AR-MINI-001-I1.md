# AR-MINI-001-I1 — Implementation of AR-MINI-001-A-C1 (Claude)

Sentinel Labs / Subutai / AR-MINI-001-I1 · 19 December 2026.
- **Implements:** candidate `fc996b45067ba9b94b89cf56a6e87ce8028c9857`, protocol SHA-256 `9f6b513ad31a09840bce10004176ba2092677169bab727d35707518ba857040e`.
- **Scope:** implementation and fixture testing only. **The experimental seeds (prefix `ARMINI`) were not executed.** No external data or paid resources. All holds preserved. Activation NONE.

## Files (`armini/`)
| File | SHA-256 |
|---|---|
| `armini.py` | `ef6871fd37212a7654aebe3a879eb4a4a907736220be3d0b70f73cad43ed9212` |
| `test_armini.py` | `edfd82feaaee23244f71c412007086a6a169312d3a9d9075ff8d7eecb3b63722` |
| `run_armini.ps1` | `354b9f96422768d9565cd929080cb14d1387a5287eee5d269b83c86e929afcd0` |
| `requirements.txt` (`numpy==2.5.3`) | `5c12d85e7c08038d1dd9ffbf8119d12ce808885230a47e2bf65dcd9f114659d5` |

`.gitattributes` keeps the bytes exact. The launcher embeds the two Python hashes; verify the launcher's own hash against this table.

## Fidelity to the protocol
- **Preserved as specified:** constants, weights, sample sizes (7 × 200 × 100 × 50), seeds (SHA-256 prefix bytes, big-endian, `SeedSequence.spawn(4)`), latent draw order (always all draws), formulas for F2, F3, F4, N1 and N2, concealment (a read-only copy of a strict prefix; retention hashed before evaluation), ties broken by lowest id, the verdict order, the t = 10-only controls and the N2 Bonferroni test at 98.33%.
- **Rank displacement D:** computed as doubled midrank(v_{t−5}) − doubled midrank(v_t). This is twice the rank difference, which leaves the ordering of D unchanged, and is noted for audit.
- **Coverage is approximate:** percentile bootstrap over independent groups and Wilson score intervals. The result JSON states this.
- **Timing:** `time.process_time` for CPU consumption (in total and for the C score alone); `time.perf_counter` for elapsed time.

## Fixture verification (non-experimental prefix `FIXTURE`)
- **Tests:** 15 of 15 pass on Python 3.13.18 with NumPy 2.5.3:
  - seed bytes and stream alignment;
  - the formulas for every family against an independent recomputation;
  - noise models, including N1's exact identical prefix;
  - doubled midranks, tie resolution and the C-score formula;
  - concealment: future values are irrelevant, full arrays are refused and the prefix copy is read-only;
  - shared-index paired bootstrap, the bootstrap child order, and Wilson intervals;
  - all verdict branches, including the FE-breach precedence;
  - N1 PASS and INVALID, and N2 PASS and REJECTED;
  - an end-to-end fixture run, the CPU fields, the absence of verdicts at t = 20 and for N1, and single-use refusal.
- **Runtime:** a full-size run on `FIXTURE` seeds (timings only; outcomes not examined) took 1.83 s elapsed and 1.82 s CPU, of which the C score took 0.32 s. This is well under 60 s.
- **Not tested:** the Windows launcher (reviewed statically only).

## Single-use execution (only after founder authorizes E1)
In a normal (non-admin) Windows PowerShell 5.1 window:
```powershell
cd $env:USERPROFILE\SentinelRuns
git clone https://github.com/skyhacker156/Sentinel_EAR.git armini_src
cd armini_src
git checkout --detach <CODE_COMMIT from armini/PIN.txt on claude/ar-mini-001-i1>
cd armini
Get-FileHash -Algorithm SHA256 armini.py, test_armini.py, run_armini.ps1, requirements.txt | Format-Table Hash, Path
powershell -ExecutionPolicy Bypass -File .\run_armini.ps1
```
1. The launcher verifies the hashes and creates a local virtual environment with exactly `numpy==2.5.3`; this is the one network step, a pip install.
2. It runs the fixture tests, then runs once into a new folder `SentinelRuns\ARMINI001_<UTC stamp>`.
3. Share back `AR_MINI_001_RESULT.json` and its `.sha256`.
4. **No reruns.** An existing output directory is refused.
