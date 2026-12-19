# AR-MINI-001-I1-C1 — Corrected implementation candidate (Claude)

Sentinel Labs / Subutai / AR-MINI-001-I1-C1 · 19 December 2026.
- **Correction dispatch:** `7b15d60802ec6a7c8b9a77650e823bf1acc5757c`. **Review:** `cb0faf2` (AR-MINI-001-V).
- **Base:** code `58fd1d3e…` and pin `a55f4ec…`. **Protocol:** `fc996b45…`, SHA-256 `9f6b513a…040e` (unchanged).
- **Scope:** the specified corrections only. Fixture seeds only. **No E1**, no experimental seeds and no outcome access. Holds preserved. Activation NONE.
- **Returned for independent Codex verification** (AR-MINI-001-I1-C1-V).

## Delta
1. **N1 first, and deterministic.**
   - `run` evaluates primary N1 before any other family.
   - `check_n1(rows, required)` checks the B and C lists **each, independently** against ids 0–19 and requires gain == 0.0 exactly. It rejects missing, duplicate, shifted and unequal ids, any nonzero gain, and empty or incomplete runs. The E1 default requires exactly 200 rows.
   - **On failure** the run halts before generating any other family and returns `INVALID_PIPELINE` with N1 detail counts only (no F verdicts, no N2). `main` writes and hashes that record as usual.
   - The bootstrap child is still selected by the **original family index** (N1 = 5).
2. **Single-execution marker.**
   - `reserve_marker` creates a fixed per-user, protocol-specific file, `~/.sentinel_markers/AR-MINI-001_<protocol[:16]>_I1-C1.marker`, atomically (`O_CREAT|O_EXCL`).
   - `main` reserves it **after** the existing output-path refusal and **before** any experimental generation. It is kept after both success and failure.
   - The launcher calls the same `main`, so the launcher and direct CLI share one guard whatever the output destination.
   - **Scope is local:** one user account on one machine. The founder's no-rerun rule still governs other machines and accounts.
   - The tests redirect the marker to temporary state at import and never touch the real path.
3. **Reporting.**
   - Every summary adds single-arm FE Wilson intervals, `FE_B_wilson95` and `FE_C_wilson95`, at **nominal 95%. This is a proposed reporting convention and is flagged for verification.**
   - N2 validity now uses the protocol's literal constants: bootstrap quantiles **0.00833 and 0.99167**, Wilson α **0.0167**.
   - The approximate-coverage wording is preserved.
   - **Timing:** the C score is timed alone, after the prefix copy, with `perf_counter` (`cscore_t10_elapsed_s_perf_counter`) and `process_time` (`cscore_t10_cpu_s_process_time`). Totals are labelled `elapsed_s_perf_counter` and `cpu_s_process_time_total`.
4. **Tests.**
   - Explicit fixture seeds throughout: prefix `FIXTURE` and bootstrap seed `718`.
   - The default experimental-seed comparison is removed, and `run` takes a `boot_seed` argument so the tests never use 20261218.
   - Unchanged: seed derivation, generators, ranking, concealment, paired sampling, thresholds, verdict precedence, the descriptive-only epoch 20 and the `numpy==2.5.3` pin.

## Fixture results
- **Tests:** **21/21 pass** on Python 3.13.18 with NumPy **2.5.3**, matching the pin. The new tests cover:
  - the reviewer's stub ranker returning ids 1–20 for both arms is rejected, and the run halts after N1 with only N1 generated;
  - missing, duplicate, unequal and nonzero-gain rows, empty and incomplete runs, and the 200-row E1 requirement;
  - the bootstrap child mapping;
  - the literal N2 constants;
  - the Wilson fields and the timing labels;
  - marker behaviour: two destinations allow one entry, the marker survives a simulated failure, an existing output path is refused without reserving the marker, and the real path is untouched.
- **No real marker was created** (`~/.sentinel_markers` is absent).
- **Limitations:** the Windows launcher is reviewed statically only. Marker atomicity relies on OS `O_EXCL` semantics on the local filesystem.

## Files (`armini/`)
| File | SHA-256 |
|---|---|
| `armini.py` | `cdc840a0181080ae58b7a0c7ced40d4651cceec5b16c4afeec520fcf6c65c30a` |
| `test_armini.py` | `6b46c4ad9981edc170402e784676bb662ae5b52a0dad8dccb783d3a68299fbb5` |
| `run_armini.ps1` | `3ee893fc1ab460b23f4a97540a57cf32699b21efe5e13dae29eb56f517db2094` |
| `requirements.txt` | `5c12d85e7c08038d1dd9ffbf8119d12ce808885230a47e2bf65dcd9f114659d5` |

The launcher embeds the two Python hashes, and `SHA256SUMS.txt` has been refreshed. The code commit is recorded in `armini/PIN.txt`, a follow-up commit. Execution instructions are unchanged from AR-MINI-001-I1; check out the new `PIN.txt` code commit. **E1 is not authorized.**
