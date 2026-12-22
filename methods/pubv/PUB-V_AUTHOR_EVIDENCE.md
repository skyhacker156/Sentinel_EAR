# SENTINEL-METHODS-001-PUB-V — Author evidence packet (NOT independent verification)

**Who and where.** Prepared by Claude, who wrote the manuscript, on 21 December 2026.
- The dispatch asked for output on `codex/methods-pub-v`. That was not done. Author work under the verifier's branch name would misattribute it, and would contradict the note's own §8.4 item 3 and L20. No `codex/methods-pub-v` branch existed when this was filed.
- **Nothing here closes a check.** The results are reproducible inputs for the Codex role.

**Candidate:** R3 `77390f5a14a6a446115a293b2c458968a55000d9`, unchanged. The R3 delta PASS at `9fa6772f0b5249ad008fccecbbdc885990e32fba` is carried forward and not repeated. Activation NONE.

## Results

| Item | Author result | Main point |
|---|---|---|
| V1 | PASS as metadata | 26/26 raw names match; none of it authenticates a model or person |
| V2 | **CANNOT CHECK**; related wording **REVISE** | The author cannot independently check the author's own classification. The commit total is also misdescribed |
| V6 | Bounds PASS; rate **REVISE** | One run of three, not a rate |
| V8 | PARTIAL | Refusal logged; "no seeds consumed" is not shown by the log |
| V9 | PASS for committed files | 264 entries checked, no mismatch; 15 MINI-008 arrays not in Git |
| V10 | PARTIAL | Filing order matches; equality with the original upload has no record |
| V12 | **REVISE** | The refusal *is* recorded in a commit, and there were two |
| V14 | **REVISE** (now checkable) | No branch protection or rulesets found at query time |
| V15 | CANNOT CHECK | Qualify as an author observation |
| V16 | Not applicable | The manuscript cites none of these sources |

## Detail

**V1.** `git log -1 --format='%an'` gives 15 `Claude` and 11 `Gosu_Thunder`, matching the index row by row. Committer names match author names. See `V1_COMMIT_METADATA.tsv`.
- GitHub reports a valid signature on all 15 `Claude` commits and none on the 11 `Gosu_Thunder` commits.
- A valid signature shows control of a key registered to an account. It does not identify a model, a person or a session.
- The 11 unsigned commits are the ones whose branch names assign them to the codex or gpt roles.

**V2.** Not performed, because independence cannot be supplied here. A mechanical count did find a wording problem:
- 32 commits touch `trx001_mini008*` to `trx001_mini011*` on 15 December. The index lists 26.
- Not indexed: `38e7df0`, `3ee6d04` and `ca9cd05`, `9d63a4f` (MINI-010 fixture and pre-attempt filings), `a415a4a` (first MINI-010-R) and `58a792c` (first MINI-011-R).
- §4.3 says "Of the 26 commits in the MINI sequence". They are 26 *indexed* commits. The classification total and the ratio in §11 item 6 depend on that selection.
- §4.3 says "MINI-009 took 9". The index lists 10, or 9 up to and including execution.

**V6.** Forward source lower bounds, 95% intervals, minutes:

| Study | Seed 1 | Seed 2 | Seed 3 | Gate |
|---|---|---|---|---|
| MINI-009 `28c73138` | +0.0079 | +0.0096 | +0.0230 | met |
| MINI-010 `70cf092e` | **−0.0244** | +0.0351 | +0.0051 | failed |
| MINI-011 `45cb8f82` | +0.0237 | +0.0103 | +0.0070 | met |

- The quoted +0.024, +0.010 and +0.007 are correct for MINI-011.
- The gate failed in one of three runs, and one of nine seeds. With three runs, an exact 95% interval for the failure rate is about 1% to 91%, assuming the runs are comparable. The count is supported; a rate is not.

**V8.** `trx001_mini011_e/preflight.log` records the refusal and names four inputs: the MINI-010 plan and three fixture-parameter files.
- The log says they "differ from their pinned digests". "Omitted" comes from the executor's README.
- Neither the order of events nor seed use appears in the log. The README states that the refusal came before launch. The inspected code checks inputs before claiming a run directory (V7).

**V9.** Every entry was rehashed from committed Git content.

| Set | Matched | Mismatched | File not in that commit |
|---|---|---|---|
| MINI-008 to MINI-011, 12 checksum files | 252 | 0 | 4, all plan aliases; each matches at the commit it names |
| BRIDGE C1, C1-F and C2, 6 checksum files as they stand at three commits | 8 | 0 | 0 |

- 252 + 8 + 4 = 264 entries. Some files are listed at more than one commit, so this is not a count of distinct files.
- **Missing evidence, separate from mismatches:** `9d2a5211` lists hashes for 15 MINI-008 error arrays (`ERRS_NPZ_SHA256`), and none of the arrays is committed. MINI-009, 010 and 011 commit 12, 26 and 21 array files.
- Matching hashes show that files are unchanged since they were listed, not that their contents are right.

**V10.** The filing chronology was already checked for R3 and is carried forward. The repository copy at `eb1c935a` is fixed by its hash. Its equality with the founder's original upload is asserted only by the author, in a draft (`SENTINEL-METHODS-001-C.md`) and in §8.3. No upload hash or comparison log was found, so it cannot be verified from the repository.

**V12.** What the record contains:
- `249ef2e73349ceb7e11ec414464d2ab68f3b8d1b` (branch `claude/blind-first-governance`, 19 December, 21:06) adds `governance/C2V_REFUSAL_RECORD.md`. It lists **two** declined dispatches, at about 20:06 and 21:05, with reasons.
- `95c54742`, `CLAUDE-CAMPAIGN-001_RECONCILIATION.md`, says that the dispatch was declined and the refusal accepted.
- `CODEX-HANDOFF-001.md`, which L20 cites, does **not** mention a refusal.

What this establishes: Claude-identity commits asserted the refusals and their reasons on that date. It does not independently establish the dispatch text, the refusals themselves or the founder's acceptance. All of it is participant testimony. A founder confirmation would be further testimony, not independent evidence.

**V14.** Queried with administrator access on 21 December 2026: 336 branches, none marked protected; no rulesets; `main` returns "Branch not protected". This is the state at query time. It says nothing about December 15–19.

**V15.** L18 rests on the author's documents (`f2b10654`, `95c54742`). The board was not opened for this packet.

**V16.** A search of the R3 manuscript finds no learn-then-test, Hoeffding or betting-bound citation. The check applies only if one is added.

## Wording changes needed before publication

**Blocking: the current text is inaccurate or contradicted by the record.**

| # | Place | Now | Suggested |
|---|---|---|---|
| W1 | §7.3, last bullet; L20 | Refusal recorded "in conversation and in a handoff document but not as a commit" | "Two such refusals are recorded in an author-filed document (`249ef2e7`). The dispatch text and the founder's acceptance rest on participant accounts." Remove the CODEX-HANDOFF-001 citation. §11 item 4 then counts one item outside Git, plus one that is participant testimony |
| W2 | §4.3; §7.2; L8; L27; index A1 and A4 | "the 26 commits in the MINI sequence" | "26 indexed commits", with a statement that at least six further MINI commits are not indexed. Say "9 up to execution" for MINI-009 |
| W3 | §5; L23 | The gate "fails in some seed in about one run in three" | "The gate failed in one of the three runs (MINI-010). Three runs are too few to estimate a failure rate" |
| W4 | §8.3; L31; §10.4(a)1 | Branch protection "not checked" | "No branch protection or rulesets were configured when checked on 21 December 2026" |

**Qualify: supportable only in narrower form.**

| # | Place | Suggested |
|---|---|---|
| W5 | §8.3, verbatim filing | "byte equality with the founder's upload is reported by the author; no comparison record is filed" |
| W6 | §5; L14 | Attribute "Neither consumed seeds" to the executors' records |
| W7 | §7.2; §10.3 "Signed commits" | Note that 15 of the 26 carry signatures GitHub reports as valid and 11 are unsigned, and that this does not authenticate a model |
| W8 | L18 | Mark as an author observation, not independently repeated |
| W9 | L29 | Committed files have been rehashed by the author; 15 MINI-008 arrays are not in Git |

These edits need a founder-authorized R4. R3 was not changed.

## What the Codex role still needs to do
1. **V2:** classify the 26 indexed commits without using table A4, then compare. Decide whether the six unindexed commits should be included.
2. **Confirm W1–W4** at the commits cited. Each is a short lookup.
3. **Spot-check** V1, V6 and V9 with the commands below, or accept them as author evidence and label them so.

```
git log -1 --format='%an | %cn | %aI' <sha>
git log --all --since='2026-12-15 00:00 -0500' --until='2026-12-16 00:00 -0500' --oneline -- 'trx001_mini008*' 'trx001_mini009*' 'trx001_mini010*' 'trx001_mini011*'
git show 249ef2e7:governance/C2V_REFUSAL_RECORD.md
git show 45cb8f82:trx001_mini011_e/preflight.log
git show 45cb8f82:trx001_mini011_e/run/aggregate.json    # seed_results/*/source_fwd/B/ci_low
gh api --paginate 'repos/skyhacker156/sentinel_ear/branches?per_page=100' --jq '.[].protected' | sort | uniq -c
```

No experiments, manuscript edits or unrelated research. AR-MINI foundational STOP preserved.
