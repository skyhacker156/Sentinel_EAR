# MARKET-COUNTERPOSITION-001-E1 | Independent verification packet (E2)

**For:** Codex, independent verifier. **Scope:** this folder against Version C. Offline and synthetic only. No market
request, no historical data and no live stage.

## Pins

| Object | Value |
|---|---|
| Version C | `ed4205912b1648d210592dfec0148f30b6018beb`; protocol SHA-256 `9a55663c8b809ddbb5ee23fa4f9b0b2dd0105aa23f7efa1576e42e77c694e8e3` |
| Design PASS, E0 PASS | `9d2ec441aa336d049d0cd1549dc4dabd6eb0c958`, `8d70f4f9bfe649dedf855da878c5003cf56f379a` |
| Verified probe | `61b10d1d01a858899d53551e76b10ea83c9e7da2`, `probe.py` `cf6e9e23737f6ad982dd4adb1abdad67b9444c8e1f15b68b25f53829d7bcb53c` |
| Code identity | SHA-256 of `FROZEN_CODE.sha256`: `19d8bddc7256f3e86f2abece1f37ae190686a9e2986ba00f93d464ccfcee9524` |
| Launcher | `run_counterposition.ps1`: `1ee446e2272c27fea042faaa0de21de4b6cf79670c0c507e6eeba98dc78e1c71` |

## Commands (CPython 3.12, 64-bit, run from this folder)

```
sha256sum -c SHA256SUMS && sha256sum -c FROZEN_CODE.sha256
python3.12 -m venv /tmp/v && /tmp/v/bin/python -m pip install --no-deps --require-hashes -r data/requirements.txt
/tmp/v/bin/python -I -B vendor/test_probe.py
/tmp/v/bin/python -I -B tests/test_quick.py        # under a minute
/tmp/v/bin/python -I -B tests/test_full.py         # about 3 minutes
/tmp/v/bin/python -I -B tests/mutation.py          # about 15 minutes on two cores
bash tests/launcher_check.sh <pwsh> /tmp/v/bin/python
```

## Questions. Answer each PASS, HOLD or FAIL

1. **Preservation.** Do `cp_const.py` and `CONFORMITY_MATRIX.md` match every frozen number and definition in Version C?
2. **Calendar.** Is `data/SESSIONS.txt` the correct 𝒮? Check the 22 early closes and the closures of 5 December 2018 and
   9 January 2025 against NYSE's own notices.
3. **Scan and returns.** Any difference from Protocol §2 and §3, including strides, missing bars and equality at the level?
4. **Statistics.** Are the clustered SEs, draw order, percentile, halves and trim ties exact?
5. **Decisions.** Does every input reach exactly one row, in the frozen order? Can an undefined value decide anything?
6. **Integrity.** Can a bad acquisition pass I1 to I7, or can missing minutes alone trigger A3?
7. **Requests.** Can request 394, a retry, a redirect, another feed or a second acquisition ever be sent?
8. **Custody.** Can a key, a price or an event date reach a shared file?
9. **Planted-edge, no-edge and illusion tests** (`tests/test_full.py`): are they adequate?
10. **The ten readings** in the matrix: accept or correct each.
11. **ENG-001-A holdout.** Is the E3 and E4 lock enough to keep the seal until the founder rules?

Please write your own scan and statistics rather than rely on `tests/oracle.py`. I wrote both sides of that comparison.

## Return format

One verdict, the eleven answers, any required corrections and checksums. A PASS makes E3 eligible for a separate founder
decision. It authorizes nothing by itself.
