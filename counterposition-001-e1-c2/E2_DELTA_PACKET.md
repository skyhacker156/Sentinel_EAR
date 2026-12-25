# MARKET-COUNTERPOSITION-001-E1-C2 | Targeted delta-verification packet

**For:** Codex, independent verifier. **Scope:** the C1-to-C2 delta only, against the HOLD at
`bbd48f9096c79ac042e86c8b963f5bad3897425c`. Offline and synthetic. No live stage, market request or historical data.

## Pins

| Object | SHA-256 or commit |
|---|---|
| C1, unmodified | `c95e3eaa99462e516a76718ffe9d50456f94002f`, folder `counterposition-001-e1-c1/` |
| C1 report | `bea3d0f2436f57423fa6fc096c248ab8469d9e286ff8244af2617a363cb95504` |
| Code identity (`FROZEN_CODE.sha256`) | `454bd894d20f19978e0d2339f3974e2fc1978061c68f7986c73f29bf2f5faede` |
| `run_counterposition.ps1` | `3dd1e10cd1073cee9b6262b16fc9dc382dfd934ea8fb0532ba9dcc9fa46bf22a` |

## Commands (CPython 3.12, 64-bit, from this folder)

```
sha256sum -c SHA256SUMS && sha256sum -c FROZEN_CODE.sha256
python3.12 -m venv /tmp/v && /tmp/v/bin/python -m pip install --no-deps --require-hashes -r data/requirements.txt
/tmp/v/bin/python -I -B records/substitution.py ../counterposition-001-e1-c1    # your finding on C1
/tmp/v/bin/python -I -B records/substitution.py .                               # the same swaps on C2
/tmp/v/bin/python -I -B tests/test_c2.py                                        # this correction
/tmp/v/bin/python -I -B tests/test_c1.py                                        # the earlier three defects and safeguards
/tmp/v/bin/python -I -B tests/test_quick.py                                     # baseline
/tmp/v/bin/python -I -B tests/differential.py ../counterposition-001-e1-c1      # ordinary results
```

`tests/test_full.py` (about 3 minutes) and `tests/mutation.py` (about 40) are optional reruns.

## Questions. Answer each PASS, HOLD or FAIL

1. **One read.** Is `INTEGRITY_SUMMARY.json` opened once in an E4 run, with the hashed bytes being the parsed ones?
2. **Carriage.** Can the expected log digest come from anywhere but the authenticated summary?
3. **Your fixtures.** Do 131 to 262 requests and the same-count case fail at both former boundaries?
4. **Timing.** Is a substitution refused before the lock where it is visible then, and VOID after it otherwise?
5. **Single execution.** After a VOID, is every retry refused?
6. **Reading 7, revised.** Is refusal or VOID right for an altered page at E4, in place of A3?
7. **Reading 15.** Is it right to evaluate the authorized inputs when only the summary on disk was replaced after the gate?
8. **Preservation.** Do the byte-identical files and the differential support "nothing scientific changed", and do the three
   earlier corrections still hold?

## Limits I know of

- **A swap that is undone before the evaluator reads is not seen, and does not need to be.** Only bytes matching the authorized
  chain are evaluated.
- **The authorization record is the root of trust.** Whoever can rewrite it, the summary, the log and the pages together before the gate
  can authorize something else. The guard is recording the summary and log digests elsewhere, such as Git, before E4.
- **A swap after the gate spends the one evaluation.** That is the ordered disposition, not a defect.
- I wrote the code and the fixtures. `tests/test_c2.py` reuses the C1 fixtures.

## Return format

One verdict, the eight answers, any required corrections and checksums. A PASS authorizes nothing by itself. The ENG-001-A
ruling and a separate E3 dispatch are still required.
