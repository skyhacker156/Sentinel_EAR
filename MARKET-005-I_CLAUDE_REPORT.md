# MARKET-005-I — Allocation policies A–D: implementation (Claude)

Sentinel Labs / Subutai / MARKET-005-I · 17 December 2026 · Bounded offline implementation of MARKET-005-B (`d6e96c7`).

- Synthetic tests only. No acquisition, credentials, broker access, optimization or financial execution. Activation NONE.
- The frozen files (`engine.py`, `fixtures.py`, `ledger.py`, `m001.py`, `report.py`, `hist.py`, `hist_run.py`) are **byte-unchanged**.
- **Tests:** 127/127 pass on Python 3.12.3 and 3.13.18 (23 new).
- **Frozen reference hashes:** synthetic Examples 1–3 reproduce exactly.

## Founder archive (as confirmed by the dispatch; not seen by me)

| Item | Value |
|---|---|
| Session | 17 December 2026, one real historical session |
| Records | 7,626,394 |
| Alerts | 126 |
| Complete selected/placebo pairs | 102 |
| Archive seal | `5960405711b100df8290310d11e7f31a77cc7886fe20fa816a9e7ccf30e45390` |
| Reference ledger SHA-256 | `0c3a9fc8a462e5b14085c0611c5a1dc8961a73ba882eb622103104ce585b93e8` |

Both hashes are hard-coded in `run_market005.ps1` and checked by the runner.

## What was built

**`market002/alloc.py` — `AllocReplay(Replay)`.** A re-implementation of the frozen `step`. The allocation rule is its only parameter: budget key, per-block limit, active second, and open cap. Scoring, eligibility, 15-second qualification, the 300-second cooldown, the frozen same-second placebo pool and seed, ℓ ∈ {30, 60}, outcomes, fees and NOTE handling are the frozen code paths.

| Policy | Rule | Slots per observer: full session | Slots: matched window |
|---|---|---|---|
| A | First-qualified; K = 6 per session-hour from 09:30; cap 5 (frozen) | 42 | 30 |
| B | One slot per 10-minute block from 09:30; first qualified; no carry-over; cap 5 | 36 | 30 |
| C | One **calendar** second per 10-minute block, drawn by `sha256(date|seed|C|block)` from the block's calendar seconds within 10:05:00–15:54:30. No market state enters the draw. At that second, the top-scored qualified, non-open, non-cooling symbol is selected; otherwise a `NO_OPPORTUNITY` record (with a reason, `redrawn: false`). | 36 | 30 |
| D | No budget, no cap; qualification and cooldown frozen. One alert per qualification episode. **Diagnostic only, never in a gate** | — | — |

The B, C and D ledgers start with a `POLICY` record. Policy A writes none, so its bytes match the frozen ledger.

**`market002/alloc_report.py`.** The analysis, per policy × observer × window (full session, matched [10:30, 15:30)) × ℓ.

**`market002/alloc_run.py`** and **`market002/run_market005.ps1`.** The founder-local interface.

## Mandatory corrections — where each is enforced

1. **Unequal budgets (A 42 vs B/C 36).**
   - Full-session diagnostics are kept.
   - A matched-budget window [10:30, 15:30) is reported: five complete session-hours, 30 slots each for A, B and C.
   - `utilization` is a separate block: alerts, slots, blocks, realized utilization, plus `NO_OPPORTUNITY` counts and reasons for C.
   - A's state entering 10:30 (open alerts, cooldowns) is inherited from 10:05–10:30. That is reported as is, not reset.

2. **Missingness tolerance.**
   - Gap = |placebo missing % − selected missing %|. An alert with no placebo (empty pool) counts as placebo-missing.
   - Gap > 5 pp makes the cell `DESCRIPTIVE_ONLY: … exceeds 5 pp`. Causes are tabulated per leg.
   - Percentile fills are labelled *"percentile-fill sensitivity … NOT mathematical bounds: M is unbounded above."* No field is named "bound" or "worst" (tested).
   - Cells that pass are `EXPLORATORY_NO_INFERENCE`: 7 session-hour clusters is fewer than 20, and it is a single session.

3. **Composition on both legs.**
   - Equal-weight mean over S*, the symbols present on **both** legs, of (mean M of selected legs with symbol s − mean M of placebo legs with symbol s).
   - Lists the unsupported symbols (`selected_only`, `placebo_only` or `neither`), every observed selected>placebo combination, and every **unsupported combination** with its count.
   - Leave-out variants: TSLA, NVDA, both.

4. **Random timing.** Calendar-only draws, the same for all observers. The test shows draws are identical across different market content and unchanged by a feed gap. A gap at the drawn second records `NO_OPPORTUNITY(none_qualified)` for every observer, with no later alert in that block. Each observer has exactly one decision record per block.

5. **Same-symbol control.**
   - Same symbol, one calendar second in the same session-hour within the decision window, |t − p| > 300 s.
   - If the symbol is ineligible there, or the outcome is not due, the match is `UNAVAILABLE` with a reason. No outcome is computed and nothing is substituted (tested with a stub that fails if any outcome is computed).
   - Design correction: MARKET-005-B placed this window in the same 10-minute block. With ±300 s excluded, that window is |x − 300| seconds long and empty at mid-block, so it was widened to the session-hour.

6. **Spread restrictions.**
   - The 2, 5, 10, 20 and 50 bp cutoffs are labelled `RETROSPECTIVE_DIAGNOSTIC`. Each is reported for both legs ≤ cutoff, selected ≤ cutoff, and placebo ≤ cutoff, because which leg the original restriction applied to was not specified.
   - These replace the 005-B tertiles.

7. **Arm A reproduction gate.** `alloc_run`:
   1. Verifies the archive's digests and that the seal equals the expected seal.
   2. Replays A through the policy-parameterized step and requires SHA-256(ledger) to equal the reference.
   3. On any failure, writes only `GATE.json` (status STOP) and exits with code 3. B, C and D are **never run**.

   Synthetically, A equals the frozen engine byte for byte on Examples 1–3, on the long rotation fixture, and through the full archive → runner path.

**Also reported:**
- placebo reseeds (1,000 by default; a reference distribution, not p-values), plus a check that recomputing each actual placebo's outcome after the run gives the ledger's value;
- Δ by minutes since renewal (0–5, 5–30, 30–60);
- overlap: maximum alerts in the same second, and maximum concurrent outcome windows;
- for D, qualification supply by symbol, session-hour and renewal minute, plus eligibility share by symbol (the B1 question).

## Founder-local execution (Windows PowerShell 5.1, Python 3.12)

From the repository root, on branch `claude/market-005-i`:

```powershell
powershell -ExecutionPolicy Bypass -File market002\run_market005.ps1 -Archive D:\path\to\sealed_archive_20261217 -Out D:\path\to\m005i_out
```

Or directly:

```powershell
py -3.12 -m market002.alloc_run run --archive D:\path\to\sealed_archive_20261217 --out D:\path\to\m005i_out `
  --expect-seal 5960405711b100df8290310d11e7f31a77cc7886fe20fa816a9e7ccf30e45390 `
  --expect-ledger 0c3a9fc8a462e5b14085c0611c5a1dc8961a73ba882eb622103104ce585b93e8
```

**Script parameters:** `-Python` (default `py`), `-PythonVersionArg` (default `-3.12`; pass `""` when `-Python` is a full path to python.exe), `-Reseeds` (default 1000).

**Behaviour:**
- `--out` must be new or empty.
- The runner makes no network calls.
- Exit codes: 0 means PASS and results written; 3 means STOP.

**Outputs:**
- `GATE.json`;
- `ledger_A.jsonl` (identical to the reference);
- `ledger_B|C|D.jsonl`;
- `results.json` (full detail);
- `RESULTS.md` (summary tables at ℓ = 30, outcome M).

The ledgers contain quote prices, so **keep them local**, as with raw data. `GATE.json`, `RESULTS.md` and `results.json` contain only aggregates and can be relayed for review.

**Expected cost:**
- Four sequential replays (A, B, C, D) on one loaded fixture, so roughly 4× the MARKET-004-E replay time plus the analysis.
- Peak memory is about one replay plus the loaded fixture: replays run sequentially and each is freed after analysis.
- Synthetic run: 69,704 records, 8.2 s, 256 MB.

## Limitations

- **Not run on Windows here.** No PowerShell is available in this workspace, so `run_market005.ps1` is unexecuted. It avoids constructs newer than PowerShell 5.1 (`&&`, ternary, `??`).
- **Real archive not run by me.** The founder's run is the first time the real gate is checked.
- **Possible metric mismatch with the independent 004-E audit.** The audit's missingness-gap definition may differ from mine (for example, treating an empty placebo pool as missing). Both components are reported, so the audit figure can be reconciled.
- **Matched window is not fully matched for A.** A in the matched window carries history from 10:05–10:30. B and C's 10:00–10:10 block is partial. Neither is adjusted.
- **No inference.** Seven clusters in one session means every cell is descriptive or exploratory. Reseed intervals are a reference only.
- **Composition contrast is unpaired.** It compares within symbol across pairs. Symbols outside S* contribute nothing and are listed.
