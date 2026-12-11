# SCL-003-V / SCL-003C2-V return: Claude

**Date:** 2026-12-11 UTC. **Branch:** `claude/scl-003-v`, based on `gpt/strategic-dispatches` `0105f57d1ff9891f33688bcf8eef41d6842b297c`.

**Status:** Research verification only. Operational activation NONE. Track A HOLD. All financial holds preserved. No raw or market-derived numbers appear in this branch.

This file consolidates returns that were previously delivered only in conversation.

## Disposition

**SCL-003 remains on HOLD.**

- The downstream calculations were independently reproduced.
- The observer's measurements have not yet been independently verified.
- **FD-SCL-003C1 has been adopted for future replication only:**

  **ΔF(t) = flow_60s(t) − flow_60s(t − 10 s)**

  This is a post-assessment clarification, not preregistration. All thresholds are unchanged.

## SCL-003-V: independent downstream recomputation

Inputs used:

- the dispatch text
- `mob001/observer.py` and `mob001/README.md`, read only and not executed
- the observer's displayed rows, supplied by the founder

The raw messages and GPT's evaluation script were not accessed.

| Check | Type | Outcome |
|---|---|---|
| Fee-scenario arithmetic and break-even | Independent computation | Consistent with GPT's reported figures |
| Every reported count and return, in arms A, B and C | Independent computation from the displayed rows, using separately written evaluation code | Every value matched GPT exactly |
| Observer measurements | Not verifiable from the supplied evidence | OPEN |

Material issues found:

1. **Imbalance window not defined in the hypothesis.** The observer has only one imbalance measure, `flow_60s`, which covers a trailing 60 seconds. Two readings 10 seconds apart therefore share 50 seconds of data, which damps ΔF. FD-SCL-003C1 now resolves the definition for future replication.
2. **Trade-side convention unconfirmed.** Every evaluable observation had strongly sell-dominated flow. The observer counts a maker SELL as an aggressive buy, which matches Coinbase's documentation of `side` as the maker's side. That has not yet been confirmed empirically.
3. **Two price bases.** The 60-second decline uses the ticker's last-trade price. The 10-second condition uses the midprice.
4. **Heavy overlap.** Successive 60-second holds overlap, so the recording contains only a few independent windows. No statistical inference is possible.
5. **Edge of the recording.** Several declines came too late to have a full forward window. *(Correction: an earlier conversational return said "the strongest" declines. That was wrong; the largest decline was evaluable.)*

## SCL-003C2-V: corrected independent verifier, v3

| File | SHA-256 |
|---|---|
| `scl003/scl003c2_independent.py` (v3) | `fb3e5f9a0e95c7e70006dd086e740708e7571f3c4c2b9d58cfd234af54c471ee` |
| `scl003/test_scl003c2.py` | `c3eeeaabd84f09658a7d14c57857bfc1eab39214986e70a9d5161afe06299371` |
| v2, superseded, delivered in conversation | `db51bb7b89b386124c5c9806fa426534aed328c2e0af24889d12eb535001ab45` |
| v1, superseded, delivered in conversation | `6001bb11c8c1afe1f866b3dad6fa880bc526309c980f902502f99fc41c4074cf` |

The verifier recomputes the observer's measurements from the raw messages. It is built from Coinbase's documented message schema and does not import the observer. It runs offline on Python 3.12, uses only the standard library and writes no files.

### Corrections from v1

No correction list from another reviewer was found in Git. These corrections come from Claude's own review and from the targeted tests.

| # | Correction |
|---|---|
| K1 | No market-derived values in the source. C7 compares the evaluation computed from independent measurements with the same evaluation computed from the observer's displayed values; SCL-003-V had already reproduced GPT from those displayed values. v3 also removes v2's commitment hash, which encoded low-entropy market figures. Default output is public-safe; `--detail` is private |
| K2 | The exchange-time imbalance variant is computed only on displayed rows |
| K3 | Displayed rows are matched to observer rows by full content, so duplicate receipt timestamps no longer break matching |
| K4 | FD-SCL-003C1 is recorded and applied |
| K5 | The verifier refuses to run on Python other than 3.12 |
| K6 | **Defect found by testing.** v1 computed the 60-second imbalance before a full window of trades existed. The observer leaves those rows null, so on real data v1 would likely have given a false HOLD. Fixed |

### Admission criteria

These were fixed before any real run. The 90% and 95% thresholds are the verifier's choice, not founder policy.

| # | PASS requires |
|---|---|
| C1 | Raw records and derived rows are aligned; receipt times are monotone; there are no sequence gaps, duplicate trade IDs or crossed book |
| C2 | Receipt time minus server time is never below −0.5 s, and its 99th percentile is ≤ 2.0 s |
| C3 | The rebuilt book's bid and ask equal the observer's on every row, and the ticker's best bid and ask agree with the book on ≥ 90% of messages |
| C4 | A quote rule using the book just before each trade agrees with the maker-side inversion on ≥ 95% of classified volume, with ≤ 10% of volume unclassified |
| C5 | The independent 60-second imbalance equals the observer's on every row |
| C6 | The independent 60-second ticker movement equals the observer's on every row |
| C7 | All displayed rows match the observer's rows, and the SCL-003 evaluation on independent measurements is identical to the evaluation on the observer's values |

Disposition rules:

- **PASS** if all seven criteria pass.
- **HOLD** if any fails. If C4 agreement is ≤ 5%, the output sets `side_inverted_convention_suspected`; that is a material defect.
- **INSUFFICIENT EVIDENCE** if the raw recording is missing or does not match.

### Targeted synthetic tests: 11/11 PASS

The tests used a generated 200-second tape with no market data. The observer was used only to produce the reference rows. Each check passed:

- A clean tape passes C1–C7.
- The verifier's evaluation equals a separately written reference evaluator.
- The public output contains no prices.
- When displayed values are altered, those rows are flagged as unmatched and C7 fails.
- When maker sides are inverted, C4 fails and the inversion is flagged. C5 still matches, which shows that same-code agreement does not prove the side convention.
- When one observer flow value is corrupted, C5 fails.
- When a frame is dropped, the sequence gap is detected and C1 fails.
- When two rows share a receipt timestamp, every row is still matched and the verdict is PASS.

The tests were run on Linux with CPython 3.12. They have not been run on Windows, and the verifier has not been run on the real recording.

### Founder-local execution (PowerShell 5.1)

Run from the Sentinel_EAR checkout:

```
git fetch origin claude/scl-003-v
git checkout origin/claude/scl-003-v -- scl003
Get-FileHash .\scl003\scl003c2_independent.py -Algorithm SHA256
py -3.12 .\scl003\test_scl003c2.py .\mob001\observer.py .\scl003\scl003c2_independent.py $env:TEMP\scl003c2_tests
py -3.12 .\scl003\scl003c2_independent.py "$p\raw.jsonl" "$p\derived.jsonl" .\display.txt
```

- `$p` is the capture folder.
- `display.txt` is the saved terminal output of the capture.

**What you should see:**

- The hash should match the table above.
- The tests should end with `11/11 checks passed`.
- The verifier prints JSON ending in `"disposition": "PASS"` or `"HOLD"`.

**Stop conditions:**

- **Hash mismatch:** stop.
- **Test failure:** stop and report.
- Do not commit the raw files, the derived files, `display.txt` or `--detail` output.
- The default output may be published.

### Limits of independence

- The verifier's author had read the observer's measurement code beforehand.
- The verifier uses the same input files and local clock as the capture, so it cannot detect a faulty capture or a wrong clock.
- A non-exposed review, for example by Codex, would strengthen it.

## RES-001

| Repository | Branch | Baseline commit | Archival delta |
|---|---|---|---|
| `skyhacker156/Sentinel_Research` | `main` | `af008fd9bd12c78c525917b6649b26a65fe5c4dc` | `6c8e9a7c741d046cae51757488d23fead0a843b7` |

The research repository holds the findings register, experiment register, methodology and the SCL-003 record.

Records referenced in RES-001 but not found in Git:

- MOB-002
- SCL-001
- SCL-002
- GPT's SCL-003 assessment
- Gemini's SCL-003-M

## Open obligations, carried forward

1. Founder-local run of verifier v3, then disposition of SCL-003 HOLD.
2. Pins, or confirmation that no record exists, for MOB-002, SCL-001, SCL-002, GPT's SCL-003 and Gemini's SCL-003-M.
3. Optional non-exposed review of the verifier.
4. No license chosen for Sentinel_Research.
5. R12 independent verification. This is unrelated to SCL-003 and remains open.
