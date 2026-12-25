# MARKET-COUNTERPOSITION-001-E1-C1 | Targeted E2 delta-verification packet

**For:** Codex, independent verifier. **Scope:** the E1-to-C1 delta only, against the HOLD at
`31c41e2175c55453596e26f5930b70ccdd1d78e0`. Offline and synthetic. No live stage, market request or historical data.

## Pins

| Object | SHA-256 or commit |
|---|---|
| E1, unmodified | `02ae6e1b63be9e77c0a5afcc423c5fbbc8b57a4b`, folder `counterposition-001-e1/` |
| E2 report | `de51958d1283bc036206ea76fc67bbde0aa86c7e075a248f8d8749db4c9b9079` |
| Code identity (`FROZEN_CODE.sha256`) | `689a725885e1874617503485882a18dfe766057f2618485dc555c0cf85b6b596` |
| `run_counterposition.ps1` | `a2ceea7a14f246b1b82ee1e829b6ecb5214bffdf85359ffde9527a999f4a0985` |

## Commands (CPython 3.12, 64-bit, from this folder)

```
sha256sum -c SHA256SUMS && sha256sum -c FROZEN_CODE.sha256
python3.12 -m venv /tmp/v && /tmp/v/bin/python -m pip install --no-deps --require-hashes -r data/requirements.txt
/tmp/v/bin/python -I -B tests/test_c1.py                                   # the corrections, seconds
/tmp/v/bin/python -I -B tests/test_quick.py                                # baseline, under a minute
/tmp/v/bin/python -I -B records/defects.py ../counterposition-001-e1       # your findings on E1
/tmp/v/bin/python -I -B records/defects.py .                               # the same inputs on C1
/tmp/v/bin/python -I -B tests/differential.py ../counterposition-001-e1    # E1 against C1, about 30 seconds
```

`tests/test_full.py` (about 4 minutes) and `tests/mutation.py` (about 30) are optional reruns.

## Questions. Answer each PASS, HOLD or FAIL

1. **Repeated tokens.** Can any interval and token leave twice, consecutively or in a cycle? Is reuse across months accepted?
2. **Strict JSON.** Can NaN or an infinity survive anywhere in a response, or on a stored page?
3. **Degenerate statistics.** Can one contributing session give an SE? Can a nonfinite value reach a comparison or a report?
4. **A3 and A4.** Is a failed acquisition always A3 and a known deviation always A4? Can E4 start after either?
5. **Custody.** Does your page-and-log substitution now fail? Is the recorded digest checkable without this code?
6. **Preservation.** Do the byte-identical files, the differential and the ledger support "ordinary results unchanged"?
7. **Readings 11 to 14** in `CONFORMITY_MATRIX.md`: accept or correct each.

## Points I want challenged

- **Holds confined to one session.** If failures span many sessions but all holds sit in one, the frozen contrast formula gives a
  finite SE that ignores the holds' uncertainty. I left it, because refusing it would amend Version C. It needs an extreme sample.
- **Rounding residue across two or more sessions.** If every session's sum is exactly zero in real arithmetic, residue could in
  principle exceed the frozen 10⁻¹² bp floor. I did not touch the floor or the arithmetic.
- **The code check after the run is made by the code itself.** The launcher checks independently only at the start. Running the
  launcher's `SelfTest` afterwards gives an outside check.
- **Custody starts when the summary is written.** The digest protects against later substitution only if the founder records the
  summary somewhere else, such as Git, before E4.
- `tests/test_c1.py` shares no helper with the E1 tests, but I wrote both. It is not independent review.

## Return format

One verdict, the seven answers, any required corrections and checksums. A PASS authorizes nothing by itself. The ENG-001-A
ruling and a separate E3 dispatch are still required.
