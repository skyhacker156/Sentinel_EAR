# AR-MINI-002-I1-C5 — Single publication assessment (Claude)

- Base candidate `0958bf972fa6fef156a31497e56581afc68d3ed2`; independent HOLD `3aba51db8492f6831a8897a9e6cb33fda48a219e` (AR-MINI-002-I1-C4-V).
- Adopted protocol B-C2, SHA-256 `a0233d15105a8ea57ef91636dde4d9741f4955bdb5b3b268e982b6bc358315d3`, byte-identical.
- AR2FIX fixtures and stubs only. No CAL, E1, experimental seeds or acquisition. Activation NONE.
- Status: author-tested; independent verification pending.

## Defect
The completion decision and the terminal record each sampled publication status. If the first reread was denied and the second succeeded, a run was recorded as EXECUTION_FAILURE while its declared terminal file was listed as published and rechecked.

## Correction
`run_reserved` takes one assessment of the stage's files. It decides the disposition, and the same object is passed to `fail_terminal` and `terminal_record`, which no longer sample status.
- EXECUTION_FAILURE is reached only when that assessment does not show the declared terminal file as published. The record therefore cannot also claim its completion.
- The first assessment governs. There is no second reread that could upgrade INDETERMINATE.

## Results
Python 3.13.18, NumPy 2.5.3, Linux: **80/80 pass**; 77 carried forward unmodified, 3 new (`C5SingleAssessment`).

| Fixture | Result |
|---|---|
| Interrupt just after the final rename, first reread denied: CAL seal, invalidation, H1 after CROSSOVER, H1 after INCONCLUSIVE | Exit 3; INDETERMINATE in every field; digest kept; file intact; one reread; no retry |
| Same interrupt, first reread succeeds, later ones denied | Exit 0, complete, no failure record |
| H1 fails, one-shot denial on the sealed confirmation | "STANDS AS SEALED - RECHECK UNAVAILABLE", digest kept |

- On the C4 code the first fixture fails in all four cases, because the file is sampled twice.
- A syntax-tree comparison with C4 shows three changed definitions: `run_reserved`, `fail_terminal` and `terminal_record`. Every other function and class is identical, including all scientific functions, `Run`, `publish`, `write_json` and `reserve`.
- The real marker folder was not created.

## Limits
- After a transient denial, a file that is in fact complete can be recorded as INDETERMINATE. This is deliberate. Quarantine that run even if its file later verifies, and never retry.
- Only a clearly successful CAL, with matching seal and sidecar and no terminal record, is eligible for digest commitment. `load_seal` does not enforce this; it is a founder control.
- Limits stated in protocol §9 and in the C4 report are unchanged. Nothing has been run on Windows.

## Use
Windows preflight, fixtures only: from `ar2/`, with Python 3.13 and NumPy 2.5.3, run `python -I test_ar2.py`. Do not use `run_ar2.ps1` for preflight, because it continues into the selected stage. CAL and E1 each remain separately authorized.
