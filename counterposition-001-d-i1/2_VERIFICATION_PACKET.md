# MARKET-COUNTERPOSITION-001-D-I1 | Codex implementation-verification packet

**Scope:** the code change from verified Version C to Version D. Offline and synthetic. No key, market request, historical price, pilot bar or holdout
access. **Activation NONE.**

## Pins

| Object | Commit or SHA-256 |
|---|---|
| Design and its PASS | `ca34294b8a78034ee31cbfafb89c95287995c785`, `f01ecfe0767fe67e347d45ae6deff251ac7d5aaa` |
| Version C code and its PASS | `682bc4b17c46a7968530b82c29240b43174fe6ba`, `7a19b3ff6b608603c3618420252ceb88d7bf7935` |
| Code identity, `FROZEN_CODE.sha256` | `93113197ba5ca40c61f914880e7ae03bcc7ea24075508e327b55de8d5566fb8b` |
| `run_counterposition.ps1` | `8dbf67e3bd32f6adff2391853a6954a8dedd88b1528f6408e8819591db80c871` |
| `src/cp_const.py` | `5ea6ab2cef13e0c847bb0d1104e353fefdc3c611d1c95c8486f2f920147ff078` |
| `src/cp_acquire.py` | `733e44ba83898410269bb5f90a1f63b46d46d623e21d5e99e2a78f249c177c60` |
| `1_CHANGE_LEDGER.md` | `b54b04e050ff8efc164f7ba5bdadcc9c2b0b36b0dff3409821f1c820913e28ef` |

## Commands (CPython 3.12, 64-bit, from this folder)

```
sha256sum -c SHA256SUMS && sha256sum -c FROZEN_CODE.sha256
git diff --exit-code 682bc4b17c46a7968530b82c29240b43174fe6ba HEAD -- ../counterposition-001-e1-c2     # expect no output
diff -r ../counterposition-001-e1-c2/src src                                                          # two files only
P=<python 3.12 with data/requirements.txt installed>
$P -I -B tests/test_quick.py; $P -I -B tests/test_c1.py; $P -I -B tests/test_c2.py                     # 76, 29 and 11 tests, about a minute
$P -I -B tests/differential.py ../counterposition-001-e1-c2                                            # every line identical
$P -I -B records/cross_version.py ../counterposition-001-e1-c2 .                                       # 0 unexpected
```

Optional: `tests/test_full.py` (about 2 minutes) and `tests/mutation.py` (about 26 minutes on two cores; 147 of 147 faults caught). Their recorded output is in `records/`.

## Questions. Answer each PASS, HOLD or FAIL

1. **Delta.** Are the ledger's production changes the only ones, and are the seven other source files byte-identical?
2. **Design match.** Do the dates, 2,246-session list and hash, split, 324 ceiling and pins match D-C1?
3. **The added window check.** It is not in the design ledger. Is it right, can it only refuse, and does it leave every valid request unaffected?
4. **Seal.** Can any path request data after 2025-01-01T04:59Z, or use a bar dated after 2024 in the evaluation?
5. **Ceiling.** Is request 324 allowed, request 325 never sent, and exhaustion A3 with no retry?
6. **Preservation.** Do A3, A4, single-use locks, custody and all statistics carry over unchanged?
7. **Version C.** Is accidental execution prevented well enough, given the known limit in the ledger?

## Return

One verdict, seven answers, any required correction. A PASS authorizes no setup, acquisition or evaluation. Those need separate founder dispatches.
