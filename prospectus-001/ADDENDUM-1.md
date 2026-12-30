# Prospectus 001, addendum 1: what a second look can advance

Claude, 29 December 2026. Discussion only, not a dispatch. Not reviewed by Codex or GPT. No STOP or HOLD is changed; those decisions are the founder's. Activation NONE.

## 1. etcd Raft: two real stale-read bugs exist in the version we tested
**Background.** Case Study 3 ran 3,000 clean trials on etcd Raft v3.7.0 (11 and 12 October) and called them inconclusive. On 18 and 19 October the project merged fixes for two other stale-read bugs in the same feature, ReadIndex.

| Bug | Upstream fix | v3.7.0 (latest release) | `release-3.7` branch, `fe70b51` |
|---|---|---|---|
| New leader that is now the only voter answers too early | [#535](https://github.com/etcd-io/raft/pull/535) | **Fails** (index 2, needs 3) | **Still fails** |
| Leader that removed itself still answers | [#536](https://github.com/etcd-io/raft/pull/536) | **Fails** (index 2, needs 4) | Passes; backported in #542 |

**How checked.** Claude applied the project's own two tests to each version and ran them. By source reading, v3.6.0 has the same unguarded code and `release-3.6` (`bd89f56`) has only the second fix. The two tests were not run on 3.6 or on `main`.

**Why our study missed them.** It used three fixed voters and listed membership changes as out of scope. No number of extra trials would have reached either bug. The "inconclusive" label was right.

**What can be done now**
1. Extend the existing harness with membership changes. Require it to find both bugs on v3.7.0 before any clean run counts. This makes prospectus item 2 a much stronger example.
2. Ask the maintainers whether leaving #535 off the release branches is intended. No backport was found among pull requests up to #572. **A public message needs founder approval.**

## 2. Evasiveness on 10 vertices (AKR-10): our HOLD is out of date
**New result.** Peiwei Wu and Qian Peng, 10 to 11 December 2026, [preprint and data](https://doi.org/10.5281/zenodo.25068270). Not peer reviewed. They state that of the five open types I₂, I₄, I₅, I₆ and I₈, **only I₅ remains**, and that the full 10-vertex case is still open. AKR-10-LIT-004 (26 December) did not find it.

**Independent check.** `akr10_check.py` rebuilds the deciding step without their code: four group equations plus subgraph containment, solved exactly.
- A property accepting K₅,₅ without 2K₅ is **impossible**. That removes I₂, I₄, I₆ and I₈.
- Drop any one of the four equations and the proof fails.
- It relies on Oliver's theorem and on the type list as recorded in AKR-10-LIT-002 and 003.

**What we had missed.** Our proposition used group actions on the whole property only. Two of the four equations come from fixing one edge first.

**What it means.** The missing 2019 journal article no longer blocks progress. But the authors are ahead, and they show that all their tests with up to 14 orbits cannot finish the case. Fresh entry points are narrow: extend the independent check to their larger claims, or look for conditions beyond fixed-point tests. Resolving the case is unlikely.

## 3. FoundationDB shared-corruption test: blocked by hardware, not by ideas
F-3 asks whether the consistency check accepts the same wrong value on every replica. It was never run because the build needed more than 1 core and about 3.8 GB of memory. A larger machine removes that reason. The likely answer (yes) follows from the design, so the value is a demonstration, not a surprise.

## 4. Checked and still not promising
- **Antihydra:** still open; nothing found that changes our STOP.
- **Raft trace coverage (RA-003):** others are now extending the formal model, and maintainers say they lack reviewers. Low odds of adoption.
- **Earthquake magnitudes (Q-SEIS):** the STOP stands. It needs weeks of new data for a modest result.
- **Early trading "coherence" score:** still not promising. **Corrected 30 December 2026 (UTC):** the first version of this line gave only the result for one column, `regime` (40.26% wins against a 43.56% baseline). The file then switched to another column, `pressure`, which did better than baseline. See `ADDENDUM-2.md`, section 4.

## Suggested order
1. etcd harness extension. 2. AKR-10 check of the larger claims. 3. The Mirror Test literature search from the prospectus.
