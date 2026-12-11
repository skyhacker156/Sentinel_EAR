# SCL-003R1-V return: Claude

**Date:** 2026-12-11 UTC. **Branch:** `claude/scl-003-v`. This is a founder-local evaluation tool for the second SCL-003 recording.

**Status:** Research only. Operational activation NONE. Track A HOLD. All financial holds are preserved.

## What is preserved

- The original SCL-003 HOLD.
- C3 and C4 of SCL-003C3-V remain unresolved. GPT and Gemini records on Sentinel_Research report that both failed in the founder's local run of the first recording.
- The outstanding data-use clarification. Coinbase permission has not been established (FD-SCL-003R1).
- All thresholds, comparison arms A, B and C, the timing conventions and the four fee scenarios.
- FD-SCL-003C1, applied prospectively: ΔF(t) = flow_60s(t) − flow_60s(t − 10 s).

The observer was not modified. No data was acquired, and no recording was accessed by Claude. No figures from either recording appear here.

## Files

| File | SHA-256 |
|---|---|
| `scl003/scl003r1_evaluate.py` | `b6b63fc5e8e71c9b11fd94254720ea0d99a1a71769b988465ba2ef3f6a8c3e20` |
| `scl003/test_scl003r1.py` | `c9cbb57bfba9e9233a36d04b793803b13bd670398158224a65fe863a517226ff` |
| `scl003/scl003c2_independent.py` (v4, unchanged; used by test T6) | `8b07696fa475aa797dd73110653d081b9f2693e845e29f9909339311ffb02419` |
| `scl003/test_scl003c2.py` (unchanged; its tape generator is reused) | `dbaa06d9f3727a757e1a99b1ac2905ab351e7cf6ddefa273f9ab4a2ade3e52d5` |

## What the evaluator does

It reads the observer's displayed rows from the second capture and evaluates the frozen hypothesis. It runs offline, uses only the Python 3.12 standard library and writes nothing.

It reports:

- **Universe:** records, valid rows, evaluable observations, and the count meeting each of the four conditions.
- **Arms:** qualifying counts for A, B and C.
- **Return distributions per arm:** n, wins, losses, mean, median, minimum and maximum, gross and at each fee level (0%, 0.05%, 0.15% and 0.25% per side).
- **Overlap:** a descriptive count of non-overlapping windows. No inference is drawn from it.
- **Integrity:**
  - whether the display is an exact reconstruction of `derived.jsonl` under the capture's display rule
  - whether receipt times are monotone
  - whether a terminal event is present
  - the number of fault statuses
- **Claims (optional):** if given a local claims file, it marks each reported figure MATCH or MISMATCH. This is how GPT's reported figures for the second recording are verified.

**All output is LOCAL ONLY.** It is market-derived, and data-use permission is not established. Do not publish it.

## Targeted synthetic tests: 16/16 PASS

The tests use hand-built rows with known answers and a generated observer tape. No market data is involved.

| # | What is checked |
|---|---|
| T1 | One qualifying assessment that sits exactly on the thresholds (ΔF = +0.15, move = −0.10) is counted in A and in B |
| T1 | Universe and per-condition counts match the hand-derived values |
| T1 | Gross return = exit bid / entry ask − 1, computed by hand |
| T2 | ΔF = 0.1499, move = −0.0999 and an unchanged midprice each exclude the assessment as required |
| T3 | An exit row beyond the 2 s tolerance makes the assessment not evaluable |
| T4 | The net-of-fee formula is exact, and the 0% fee equals gross |
| T5 | The claims check returns MATCH for correct figures and MISMATCH for a wrong one |
| T6 | On a synthetic observer tape, the evaluation equals verifier v4's evaluation. Both were written by Claude, so this is a consistency check between two separate implementations, not independent verification |
| T7 | Integrity checks pass on a clean tape and detect an omitted display row |

The tests were run on Linux with CPython 3.12. They have not been run on Windows, and the evaluator has not been run on either real recording.

## Founder-local procedure (PowerShell 5.1)

Run from the Sentinel_EAR checkout.

**1. Fetch and check the files.**

```
git fetch origin claude/scl-003-v
git checkout origin/claude/scl-003-v -- scl003
Get-FileHash .\scl003\*.py -Algorithm SHA256
```

Compare all four hashes with the table above. On any mismatch, stop.

**2. Run the tests.**

```
py -3.12 .\scl003\test_scl003r1.py .\mob001\observer.py .\scl003\scl003r1_evaluate.py .\scl003\scl003c2_independent.py .\scl003\test_scl003c2.py $env:TEMP\scl003r1_tests
```

This should end with `16/16 checks passed`. If anything fails, stop.

**3. Optional control on the first recording.** Run the evaluator on the first recording's `display.txt`, with a local claims file holding GPT's SCL-003 figures. It should return `ALL MATCH`. Build that claims file locally and do not commit it.

```
py -3.12 .\scl003\scl003r1_evaluate.py .\display.txt --derived "$p\derived.jsonl" --claims .\claims_r0.json
```

**4. Evaluate the second recording.**

```
py -3.12 .\scl003\scl003r1_evaluate.py .\display_r1.txt --derived "$p2\derived.jsonl"
```

`$p2` is the second capture's folder, and `display_r1.txt` is its saved terminal output. If GPT has reported figures for this recording, add `--claims .\claims_r1.json`.

**Valid claim keys:**

- universe counts: `records`, `valid`, `evaluable`, `dec`, `Fprev`, `dF`, `up`
- per arm: `A.n`, `A.wins`, `B.n`, `B.wins`, `C.n`, `C.wins`
- return statistics: `ARM.SCEN.STAT_pct`, where SCEN is `gross`, `net000`, `net005`, `net015` or `net025`, and STAT is `mean`, `median`, `min` or `max`

Decimal claims are compared at the precision written.

**Stop conditions:**

- A hash mismatch.
- A test failure.
- `display_exact_reconstruction` is false.
- `terminal_event` is false.
- `fault_statuses` is above 0.
- Any claims check returns MISMATCH or UNKNOWN KEY.

Never commit the recordings, the display files, claims files or any output.

## Interpretation limits

- **Measurements are the observer's.** Because C3 and C4 are unresolved, book and side measurements are not independently validated. Matching counts verify the evaluation only, not market truth.
- **One short recording is one market path.** Overlapping 60 s holds are not independent. No statistical or predictive claim can follow from it.
- **Zero qualifying events** in arm A neither supports nor falsifies the hypothesis.
- **Gross is not executable.** The fees are illustrative, not verified account fees.
- **The second recording does not release the original HOLD.**

## Open obligations carried forward

1. The founder runs steps 1–4 and retains the output privately.
2. C3/C4 disposition, which is unchanged by this work.
3. The Coinbase data-use clarification (FD-SCL-003R1).
4. Provenance pins for MOB-002, SCL-001, SCL-002, GPT's SCL-003 and Gemini's SCL-003-M.
5. **Archive divergence.** Sentinel_Research `gpt/scl-003-review` was branched from `2288587`. It therefore lacks the SCL-003C3-V archive corrections on `main` (`5bc8a88`), in particular the removal of the side-inversion inference and of the public-safe claim. If that branch is merged, keep `main`'s versions of `reviews/SCL-003-V_claude.md`, `FOUNDER_SITREP.md` and `COMMAND_HUB.md`.
