# AR-001-L0 — Benchmark eligibility assessment (Claude)

Sentinel Labs / Subutai / AR-001-L0 · 18 December 2026. Documentary only: no acquisition, implementation or outcome inspection. The corrected design `908143d822fbab20b3f2beccc81aa540d9e1625b` (AR-001-B-C1) is preserved unchanged. Statistical controls are **not** relaxed. Existing holds preserved. Activation NONE.

## Criteria (from the dispatch)
1. Explicit research-use permission.
2. Complete per-epoch trajectories.
3. Validation and test metrics that can each be identified independently.
4. Sufficient independent tasks. Under the frozen design that means **35** (10 development + 25 held-out), with no relaxation.
5. Compatible with concealed-future replay.
6. Manageable local resources.

## Assessment
| Criterion | LCBench (`data_2k_lw`) | NAS-Bench-201 | PD1 (HyperBO) |
|---|---|---|---|
| 1. Permission | **FAIL.** The Figshare article 11662422 record has licence = null. The repository README states no data licence or terms; Apache-2.0 appears only as the repository's code licence. | **UNVERIFIED.** The API package is MIT; no explicit licence for the benchmark data file was found. | **PASS.** The repository states that the data is licensed under CC-BY 4.0. |
| 2. Per-epoch trajectories | Yes: 2,000 configurations × 35 datasets × 50 epochs. **Authoritative indexing unresolved.** The README does not say whether index 0 precedes training, nor how the query API lays out its return. Converter evidence only (Syne Tune `[1:-1]`). | Yes: train and test accuracy and loss after every epoch, with per-epoch validation queryable (`get_eval('x-valid', epoch)`). | Learning curves at evaluation steps. Uniform per-epoch replay for the design's 50-epoch grid is unverified, so it would need its own index mapping. |
| 3. Validation vs test | Logged per epoch per the README. **Tag names not documented in the README**; they come from converter evidence only. | Yes: validation and test are separate. | Validation error rate documented; test-metric coverage across tasks unverified. |
| 4. Tasks | **35**, exactly meets the requirement. | **3** (CIFAR-10, CIFAR-100, ImageNet16-120), highly intercorrelated. **FAIL.** | **24** tasks. **FAIL** against 35 (and against 25 held-out alone after any development split). |
| 5. Concealed replay | Compatible (static tables). | Compatible. | Compatible. |
| 6. Resources | 339 MB zipped (Figshare record). | Benchmark file around GB scale; the full archive is about 226 GB but unnecessary. Manageable. | Manageable (single tarball). |
| **Verdict** | **STOP (criterion 1; indexing authority open).** Remains the only design-compatible candidate if the licence and indexing are resolved in writing. | **STOP (criterion 4).** | **STOP (criterion 4).** |

**Strongest candidate: LCBench**, conditional. It is the only one that meets the 35-task requirement without changing the design. It is **not eligible now**.

## Necessary amendments before any outcome access (none statistical)
1. **L0-R (founder):** request written research-use terms for the `data_2k_lw` file (and confirmation of the epoch index and the metric tag names) from the LCBench producers (AutoML Freiburg/Hannover; the corresponding authors of Zimmer, Lindauer and Hutter 2021). Record the reply by its hash. With no permission, AR-001 stays at STOP.
2. **I0 additions (if permission is granted):** the producer's written answer, or the pinned producer code (`api.py` at a fixed commit), must establish:
   - the index-to-epoch mapping;
   - the exact validation and test tag names;
   - the accuracy scale.

   Converter evidence is not sufficient on its own.
3. **No substitution.** NAS-Bench-201 and PD1 cannot be adopted by shrinking the held-out set, pooling tasks or reusing development tasks. Any other benchmark must independently meet all six criteria, with at least 35 tasks, before a new design review.

## Overall
**No ADMIT.** AR-001 remains at HOLD pending L0-R. The design is unchanged.
