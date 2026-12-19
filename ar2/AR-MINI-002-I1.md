# AR-MINI-002-I1 — Implementation report (Claude)

Protocol adopted: candidate `566e725d6bf4c3f8d4e3b4b3c8b74f95f090988c`, protocol SHA-256 `5397c223b87e8bbec2d9e76ae093aabd85f5b3d905a7fda1174268c1ade49431` (verified before work began).
Status: implemented, fixture-tested. **No experimental seed executed** (AR2DEV, AR2CONF, AR2CTRL, AR2HOLD untouched). No calibration, no outcome inspection, no data acquisition, no paid resources. AR-MINI-001-E1 and `armini/` unchanged. Activation NONE.

## Files (`ar2/`)
| File | Role |
|---|---|
| `ar2.py` | Generators F1–F5 (verbatim AR-MINI-001 logic), H1, N1_30, N2_30; arms B/C/D; CAL and E1 paths; statistics; markers |
| `test_ar2.py` | 33 regression tests (C1), AR2FIX prefixes and fixture boot seeds 7101–7103 only |
| `requirements.txt` | `numpy==2.5.3`; Python 3.13.x |
| `run_ar2.ps1` | PowerShell 5.1 launcher, embedded hashes, `-Mode cal` / `-Mode e1` |
| `SHA256SUMS.txt` | checksums |

## Protocol enforcement map
| Requirement | Where |
|---|---|
| Separate CAL and E1 paths | `cmd_cal` / `cmd_e1`; separate CLI verbs; CAL touches AR2DEV only, E1 touches AR2CTRL/AR2CONF/AR2HOLD only |
| Durable single-use markers | `reserve()`: atomic `O_CREAT\|O_EXCL` under `~/.sentinel_markers/AR-MINI-002_5397c223b87e8bbe_{CAL,E1}.marker`; kept on success and failure; reserved only after environment, seal and output-path checks pass. Local scope; the cross-machine no-rerun rule still binds the founder |
| External calibration digest | `load_seal`: file SHA-256 must equal the digest passed on the command line (the one committed to Git); seal's protocol SHA and `code_sha256` must equal the running `ar2.py`; 7 weights, all in grid |
| Concealed future observations | `evaluate_group`: every retention list for all 7 checkpoints computed from read-only prefix copies and hashed before `v_50`/test are read; `ranker` rejects non-prefix input |
| Confirmation sealed before H1 | `AR2_CONFIRMATION.json` + `.sha256` written before `transfer()` generates any H1 group; H1 only after CROSSOVER or DECLINE with controls passed |
| N1-30 first, halt | `confirm` runs N1_30 first; any non-exact retention/gain → `INVALID_PIPELINE`, nothing else generated |
| N2-30 | 99.375 % bootstrap (seed 20261221) for C and D gains at t=10, 20 (D passes by identity when w=∞); exact minlike binomial vs 0.80, α=0.00625, for B and C FE; failure → `CONTROL_REJECTED`, decision marked descriptive only |
| Bootstrap | `strat_indices(20261219)` shape (10000,5,200), shared by all arms/checkpoints/FE; equal family weights; linear quantiles; degenerate → UNRESOLVED; T4 at w20=3 → STRUCTURAL |
| Decision precedence, FE gate, SMALL_CHANGE_MARGIN, attribution | `decide`, `gate`, `attribution`; D20 FE has its own gate |
| CAL | dev mean of test(D)−test(B) pooled equally over F1–F5 per checkpoint, ties → larger w; seal holds weights, table, code SHA, protocol SHA, dev manifest hash |
| Overhead | `perf_counter` and `process_time` recorded in seal and confirmation |
| Pins | `env_ok` refuses unless Python 3.13.x and numpy 2.5.3 |

## Tests (21/21 pass; Python 3.13.18, numpy 2.5.3)
Generator identity with `armini` for F1–F5; spawn(5)[:4] = spawn(4); H1 and control formulas element by element; N2 tie stream = child 4 permutation; w=3 score = armini C, w=∞ = B; lowest-id and permutation tie rules; concealment (future overwrite leaves retention unchanged, full array rejected); stratified bootstrap index call and means; binomial p-values; degenerate/structural tests; decision precedence; attribution; N1 pass and stub failure halting before any other family; CAL tie → larger w; CAL single use; E1 refusing wrong digest, missing seal, wrong code SHA without consuming the marker; E1 single use; confirmation file present before H1; H1 skipped when not qualified; small end-to-end fixture. Markers redirected to a temp dir; `~/.sentinel_markers` not created.

Fixture timing at full size (AR2FIX prefixes, this sandbox): CAL ≈ 10 s, confirmation ≈ 9 s, H1 ≈ 1 s.

## Founder-local instructions (PowerShell 5.1)
1. Check out `claude/ar-mini-002-i1` at the PIN commit; `cd ar2`. Requires `py -3.13`. First run creates `.venv` and installs numpy 2.5.3 (only network step).
2. `powershell -ExecutionPolicy Bypass -File .\run_ar2.ps1 -Mode cal` — prints `CAL SEAL SHA256 <digest>`. Output in `%USERPROFILE%\SentinelRuns\AR2_CAL_<stamp>\`.
3. **Commit the seal digest to Git and get it acknowledged before step 4.** Do not open or alter the seal file.
4. `.\run_ar2.ps1 -Mode e1 -Seal <...\AR2_CAL_SEAL.json> -SealSha256 <digest>` — writes `AR2_CONFIRMATION.json` (+sha256), then `AR2_H1_TRANSFER.json` if qualified.
5. Return the JSON files and their digests. Each mode is single use; on any failure, report it — do not rerun.

## Limits
Coverage is approximate (percentile bootstrap). Markers prevent reruns only on one machine and user profile. `ar2.py` hash is part of the seal; any edit invalidates a seal.
