# MVA-001: the three surviving mutations

Hub `748974f3b7bb1338306a47b4b76986947b68d672`. **All three original edits were recovered from the script that ran them.** Nothing was rerun and the candidate is unchanged.

- **Run against:** production code of `5416ce30df3f54484d81a80cfabf11dd58ba4db0`, before C1 and C2. Result: 20 of 23 caught, after two added tests caught two more.
- **Patches apply to:** current candidate `547fe3394df21fb812af53ad06461b14af7726aa`. Each edited line is the same in both; only line numbers differ.
- **Full list:** `original_mutants.py.txt`, the recovered script. Some other entries no longer match the code after C1 and C2.

| Patch | Edit | Protects |
|---|---|---|
| `M1.patch` | `reality.py`, `delayed()`: drop `not e.fills` | Re-read only after a fill |
| `M2.patch` | `p21_paper.py`, `check_predecessor()`: drop `not unresolved` | No trip after an unresolved order or halt |
| `M3.patch` | `p21_paper.py`, `dispose()`: drop `require(not unresolved, …)` | No disposition of an unresolved order or halt |

## Why each survived

By reading only, not by running:

- **M1: no change in behavior.** With no fills, the expected balance is the starting balance, so the substitution changes nothing and the same breach results.
- **M2: backed up by M3's line.** An unresolved order or halt is never classed as closed, so it could pass only as disposed of, and `dispose()` refuses it.
- **M3: backed up by the engine.** On startup it refuses any order without a final record and any ledger halt, before `dispose()` runs. **This is the one to check.** My earlier "backed up by another check" is weaker here: the closure also lists `FILLS_INVALID` and `FILLS_UNVERIFIED`, which the engine does not check directly. I believe such an order never gets a final record, so the engine still refuses it, but I have not tested that.

**M2 and M3 back each other up, so also try both together.** The line each one removes is present in the candidate; what is missing is a test that isolates it.
