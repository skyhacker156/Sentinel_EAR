# Subutai | CCR-001-D-V | Claude independent verification of driver ee1caab | PASS for separately authorized historical execution

- **Driver:** `codex/ccr-001-d` @ ee1caab2f587159eaedb29fedc5bfa4efecec82f.
- **Verified implementation:** 8e428be0e62b65e369cb9e8d60d5cda9ffed4942.
- **Protocol:** CCR-001-B-C2.
- **Scope:** synthetic only. No historical access, no acquisition. HFX-001 economic STOP preserved. Activation NONE.
- **This PASS does not authorize the run.** The founder authorizes the run separately.

## Binding to verified code
- **Changes since 8e428be:** only `driver.py`, `test_driver.py` and `CCR-001-D.md` were added, plus Claude's I-V files, which are unchanged from 35c7664. `analysis.py`, `integrity.py`, `acquire.py` and the protocol are byte-identical.
- **Checksums:** `CCR-001-D.sha256` 3/3, `SHA256SUMS.txt` 7/7, `CCR-001-I-V.sha256` 2/2 and `CCR-001-B-C2.sha256` 1/1 all verified.
- **Pins in `run.json`:** candidate 8e428be, verification 35c7664, the protocol, the driver's own SHA-256, Python and NumPy versions, and the external seal.

## Executed by Claude (Python 3.13.18, NumPy 2.5.3)
- **Supplied suite:** `test_driver.py` passes 7/7.
- **Independent controls:** `ccr001/verify_driver_claude.py` passes **14/14**. It uses a realistic synthetic archive: a heavy-tailed random walk over the full 1,063-window, 318,628-candle plan, built by `acquire.run` and sealed.

| ID | Control | Result |
|---|---|---|
| D1 | End to end through the real `inspect_archive` → `analyze` | exactly **one** `analyze` call; `integrity.json` on disk before it, `results.json` absent until after |
| D1b | Exit code consistent with status; pins and holds recorded | COMPLETE, exit 0. Synthetic label INCONCLUSIVE, which is meaningless here and expected for a random walk |
| D1c | `SHA256SUMS.txt` written last, covering exactly integrity, results, p_display and run | verified; no other files |
| D1d | `integrity.json` equals an independent `inspect_archive` | equal |
| D1e | `results.json` equals an independent rerun of the frozen `analyze` | identical (deterministic). The real COMPLETE return serializes under `allow_nan=False` |
| D1f | `p_display.json` | all 95 p fields listed once, in order; raw unchanged; bounded = min(1, raw); null preserved |
| D1g | Outputs are aggregates only | sanity check (results under 2 MB). No raw candles are copied, by construction |
| D2 | Wrong external seal | integrity STOP, `analyze` never called, no `results.json`, STOP `integrity.json`, exit 2, checksums valid |
| D3 | Frozen analysis STOP | propagated (stage analysis, reason kept), partial report preserved, exit 2 |
| D4 | Unexpected exception whose text contains a price | only the type name recorded (`KeyError`), no leak, no results, exit 2 |
| D5 | Raw p = 2.0 | kept raw in `results.json`; `p_display` shows bounded 1.0; null kept |
| D6 | Existing output folder (CLI) | refused with exit 2; existing file untouched; no analysis |
| D7 | Output inside archive (CLI) | refused before creation, exit 2 |
| D8 | Non-serializable return after the single call (probe) | fails closed: STOP at stage reporting, no `results.json`, `run.json` and checksums still written |

## Review findings
**Material blockers: none.**

Verified by reading:
- **Ordering:** the external-digest format is checked, then integrity runs; `integrity.json` is synced before `analyze` runs.
- **Exit codes:** COMPLETE → 0; STOP → 2; usage or IO errors → 2, with partial outputs preserved.
- **No retries:** the driver never retries.
- **Exclusive output:** the output directory is created exclusively, with an exclusive write per file and fsync.
- **Output isolation:** the output must be outside the archive and vice versa.
- **Message handling:** only controlled `Stop` text reaches the outputs. The coverage STOP text holds counts, not prices.

## Limitations and recommendations (non-blocking)
- **L1 (D8):** if the frozen return ever failed to serialize, the single analysis would be consumed without `results.json`. It fails closed and does not violate validity. D1e shows that the real COMPLETE return serializes cleanly, so the risk is residual. No change required.
- **L2, Python environment:** `py -3.12 -IB` ignores the user site-packages, so a NumPy installed with `pip --user`, the usual case on Windows without admin rights, will not import. The synthetic test step would fail first and safely. Recommendation: use a dedicated virtual environment with the author's version:
  `py -3.12 -m venv C:\SentinelData\ccr-venv; C:\SentinelData\ccr-venv\Scripts\python -m pip install numpy==2.3.5`
  Then substitute `C:\SentinelData\ccr-venv\Scripts\python.exe -IB` for `py -3.12 -IB` in both blocks. `run.json` records the version used either way.
- **L3, shell:** run the commands in the Windows PowerShell console (`powershell.exe`), not the ISE. With `$ErrorActionPreference = 'Stop'`, the ISE can treat native stderr (git progress, Python warnings) as terminating.
- **L4, seal custody:** the commands correctly require a *previously recorded* SEAL digest. Record it immediately after acquisition with `(Get-FileHash -LiteralPath C:\SentinelData\CCR001-candles\SEAL.sha256 -Algorithm SHA256).Hash.ToLower()`, and store it outside the archive; publishing the digest is safe. The archive must come from the C2 acquisition script (CCR-001-I-V condition 1).
- **L5, PowerShell logic checked by reading** (not executed; no Windows host here):
  - the pin is matched against FETCH_HEAD;
  - the worktree is created with `core.autocrlf=false`, so LF hashes match;
  - `Test-CcrManifest` compares hashes case-insensitively and resolves relative paths;
  - the worktree cleanliness guard is compatible with the tests, which write only to temporary directories, and with `-B`;
  - the run block refuses an existing output and verifies the derived checksums before showing `run.json`.

## Verdict
**PASS.** Driver ee1caab, on verified implementation 8e428be, is cleared for a **separately authorized** single historical execution under CCR-001-B-C2. It is subject to L2 to L4 and to the C2-acquired archive condition. Nothing operational is authorized. The HFX-001 economic STOP stands, and Part II remains descriptive.
