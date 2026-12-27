# Root cause and change ledger | 001-C-C2 to 001-C-C3

Base 8fb1c60. One Windows failure: `Authority.test_restart_and_race` returned `[0, 0, 0, 0]`, expected `[0, 1, 1, 1]`.

## Root cause: a real vulnerability in the production code

**On Windows, one grant could be accepted by several processes started at the same moment.** The test was right and its assertion is unchanged.

`consume()` claimed a grant by renaming its file from `issued` to `consumed`. I assumed only one rename could succeed. That holds on Linux, where I tested it. It does not hold on Windows:

1. Windows renames a file through an open handle. Several processes can each open the grant before any of them renames it.
2. The first rename succeeds. The other handles still point to the *same file*, now under its new name.
3. Microsoft's specification reports a name collision only if the target is a **different** file ([MS-FSA 2.1.5.15.12][fsa]). Renaming a file onto itself returns success.
4. The check after the rename could not help: for every process the old name was gone and the new one existed.

| Possible cause | Finding |
|---|---|
| Windows rename behavior | **Yes.** It matches the documented rule and the result |
| Actual concurrent authorization flaw | **Yes**, as a consequence |
| Subprocess exit codes | Unlikely. A child exits 0 only if `consume()` returned. An uncaught refusal gives 1 |
| Test harness | Unlikely. It starts the real function in four real processes and reads their exit codes |

**Confidence.** The mechanism is documented by Microsoft and explains the result, but I have not observed it on Windows. The founder's two-version test below settles it:
the same harness should fail on C2 and pass on C3.

**Exposure.** Reuse needed two or more `Run` commands within a fraction of a second. Later reuse was refused: the sequential replay tests passed on the founder's PC. No real grant exists, so none was misused.

## Correction

| Change | Where |
|---|---|
| The claim is now an **exclusive create** of the consumed record. Windows documents that this fails if the file exists ([CREATE_NEW][new]); Linux has the same rule. Only the winner then reads and removes the registration | `grant.py`, `consume` |
| If another program holds the registration, removal is retried for about 2 seconds, then **refused**. The grant is spent either way | same |
| Version label, and the PASS branch name now ends in `-c3-v` | `live.py`, `grant.py` |

No other production line changed. The collector, launcher, storage, duration and quote handling are as Codex reviewed them at 8fb1c60.

**Side effect:** a crash between the claim and the removal leaves the grant spent. That is the safe direction.

[fsa]: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-fsa/87f86c9b-6c2a-4803-84b7-131a74a434fa
[new]: https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew
