# PRED-002-I-C5 — pre-campaign readiness (delta vs `780aead`)

Branch `claude/pred-002-i-c5`, built on `780aead3464798b8ebbaef96f152f941ea97daf7`.
**C5 candidate digest: `454a66707f8021d12c423934cfb192aae299ee47f5308425adec973fe76079f0`.**
Offline only. No acquisition, predictive evaluation, broker access, execution or optimization. The 15-minute sessions, primary hypothesis, features, baseline, 30 s horizon and acceptance thresholds are unchanged. All other holds, including the PRED-001A STOP, are preserved.

## 1. HOLD-TS1 resolved: exclusive receipt-time cutoff adopted

- **Code unchanged.** The existing behaviour is the adopted convention: a snapshot at t contains frames with `utc_ns < t`.
- **Protocol section 3 aligned.** The information set is "strictly before t". The lookback is [t−30 s, t) and the outcome interval is [t, t+30 s), both in receipt time, with mid_x built from frames received before x.
- `evaluate.PRE_EVALUATION_HOLDS = ()`. The hold mechanism (`refuse_if_held`) is kept for any future hold.
- The `replay.py` docstring line "utc_ns <= t" is declared superseded by protocol section 3. It was deliberately not edited, so that `replay.py` stays byte-identical to the code SZ-2 ran under.

## 2. SZ-2 sizing evidence compatibility

The founder reported SZ-2 as PASS on all 11 checks: 46,549 frames; 26,742,136 bytes; 84 eligible rows; 100% book validity on 10 s snapshots; zero trade-continuity faults; raw SHA-256 `e12b5c3a8c68fb71f839f31c916c9e3451ae7b6ad0f7be549d53f2ce2df6a9ff`. These figures are founder-reported; Claude has not seen the archive. SZ-2 ran under C4 digest `4eb39e69…0f2f`.

**Assessment: compatible. No new sizing acquisition is materially necessary.**
- C5 leaves `capture.py` (`5c635c24…7788`) and `replay.py` (`d9b8e623…96c7`) byte-identical to C4. Acquisition behaviour is unchanged, and so is every quantity the gate measures (frames, bytes, acknowledgements, book validity, continuity, lag, eligible rows).
- The C5 changes (evaluation hold list, sizing-evidence admission, slot gate, documents) touch neither the bytes SZ-2 captured nor how they are measured.

**Mechanism:**
- `admission.COMPATIBLE_SIZING` pins the C4 digest to the two file hashes.
- `check_authorization(..., sizing_evidence=True)` accepts a **sizing** authorization bound to that digest only while both files still match. It is used only by `sizing-check`.
- New captures and **every evaluation authorization** still require the C5 digest.
- `campaign slot` now refuses to start unless `ROOT/sizing_check.json` shows a pass for the exact raw archive in `ROOT/sizing`. The founder re-runs `sizing-check` under C5 offline.
- If `capture.py` or `replay.py` ever changes, compatibility lapses automatically, and a new sizing trial would be needed.

## 3. Founder-local readiness

Protocol section 8 gives step-by-step PowerShell instructions:
- **A.** Pin the candidate and check the digest.
- **B.** Verify the SZ-2 raw hash and run `sizing-check` under C5.
- **C.** Write and publish the 50-slot schedule before slot 1.
- **D.** Run each slot in order (clock check, `slot`, `progress`, push), with a `missed` marker for any unused window.
- **E.** Evaluate once, only after slot 50 and under a separate authorization.

## Tests (executed by Claude; affected suite only)

- `python -m unittest pred002.test_pred002`: **56/56 OK** (C4 had 51).
- **New tests:**
  - No hold open.
  - Exclusive cutoff at the boundary: a frame received at exactly T0 is absent from the T0 snapshot and present at T0+10 s.
  - The C4 pins match this candidate.
  - A C4-bound sizing authorization is accepted for sizing evidence only; it is refused for capture admission, for evaluation, and for unknown digests.
  - A pin mismatch revokes compatibility.
  - `sizing-check` passes a C4-bound synthetic sizing session.
  - `slot` is refused without a check, with a failed check, or with a check for a different raw archive.
- **Mutation:** 3 of 3 killed: compatibility not limited to sizing; file pins ignored; slot gate raw hash unchecked.
- **Not executed:** the ORC/BB suites; any live connection; SZ-2's archive itself (not in the repo).
