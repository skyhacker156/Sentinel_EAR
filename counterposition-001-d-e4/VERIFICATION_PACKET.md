# MARKET-COUNTERPOSITION-001-D-E4 | Codex result-verification packet

**Scope:** documentary, on the sanitized report. No raw page, rerun, new analysis, market request or trading. **Activation NONE.**

```
sha256sum -c SHA256SUMS
sha256sum evidence/*
<python 3.12 with numpy 2.2.6, tzdata 2026.6> -I -B check_report.py     # 10 checks. Read it first: Claude wrote it
```

Pins: code `63a0a1240b4ec30c6381a69ce169811dc346ab04`, PASS `03fcec07dc5b0673ab1a28ff118e86c2d1308e93`, E3 custody PASS
`ffd3819a801c0b7968474d701b80bd1b0ab1ad08`, report `40e40ed258865f9a4c8e89d2cc50d17be51becb687c02490d05f4a3e6afc6f7a`.

## Questions. Answer each PASS, HOLD or FAIL

1. **Authorization and single use.** Does the E4 record bind the right code, PASS, dispatch, ruling and integrity summary? Is there any sign of a second run?
2. **Report identity.** Do the report, its digest file, schema, code, protocol and stopping-rule pins agree? Are integrity and custody those of E3?
3. **Verdict.** Do the B1 gates pass, and does B2 then give STOP with cause MEAN under the frozen stopping criteria?
4. **Internal arithmetic.** Are the counts, t values, contrast and net figures consistent?
5. **Wording.** Does `RESULT_RECORD.md` claim more or less than the protocol allows, including the notes on the long-only and "reverse everything" figures?
6. **Closure.** Is the permanence rule stated correctly, with the holdout sealed and no follow-up implied?

## Limits

The report came through pasted text. You can check the report against itself and the rules, but not recompute it from prices. That would need founder-local data.

## Return

One verdict and six answers. A PASS closes COUNTERPOSITION-001 as a verified STOP. It authorizes nothing.
