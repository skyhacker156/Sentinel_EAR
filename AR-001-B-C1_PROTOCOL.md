# AR-001-B-C1 — Corrected protocol candidate: early-trajectory selection on LCBench (Claude)

Sentinel Labs / Subutai / AR-001-B-C1 · 18 December 2026. **Documentary correction only.** No acquisition, implementation, outcome inspection or execution. Existing holds and STOPs preserved. Activation NONE.

- **Corrects:** candidate `5ca7438` against verification `9f852f13cdbe671c747bc4593db535a4095b61c8` (AR-001-B-V, findings 1–5). This version supersedes AR-001-B.
- **Freeze:** at founder adoption, the SHA-256 of this file becomes the protocol pin.
- **Founder decision required:** adopt the absolute false-exclusion ceiling **a = 0.10**.

## 0. Estimand (finding 2)
**Selection quality at matched nominal budgets.** Arms B and C each cost 100·t + 20·(50 − t) epochs: 1,800 at t = 10 and 2,600 at t = 20. Against A's 5,000 epochs, that saves 64% and 48% by construction.
- C's **incremental** epoch saving over B is **zero**.
- The study measures whether C chooses better than B at the same cost.
- It does **not** show that C matches A, nor any wall-clock acceleration.
- Runtime is descriptive only. If a time field exists, cumulative times are differenced into per-epoch times before costs are summed.

## 1. Release, licence, indexing and metrics (finding 3)
**Release record (documentary, retrieved through the Figshare API on 2026-12-18):**

| Field | Value |
|---|---|
| Project | LCBench, Figshare project 74151 (6 articles) |
| Article | 11662422, "data_2k_lw.zip", version 1, DOI 10.6084/m9.figshare.11662422.v1, published 2020-01-20 |
| File | id 21188598, `data_2k_lw.zip`, 339,058,687 bytes, provider MD5 `26c8493006358a15ce12041c0bfc12a2` |
| **Data licence** | **null in the article record** (name and URL empty) |

**Licence gate. This runs before any acquisition.**
- The article record names no licence, and the repository's Apache-2.0 covers code, not this data file.
- The release is therefore **UNRESOLVED**, which means **STOP_LICENCE: no acquisition**.
- **Lifting the gate:** only by written licence terms from the data producers (the AutoML Freiburg/Hannover maintainers), or an amended Figshare record naming a licence that permits this research use. The founder records the evidence by its hash.
- **Not a workaround:** a mirror (for example the Syne Tune Hugging Face repository) inherits the original's rights.

**Indexing and metrics: no inference from values.**
- **Upstream README:** 50 training epochs, logging validation and test accuracy (as documented by the verifier).
- **Syne Tune 0.14.2 converter:** maps `Train/val_accuracy` and `Train/test_result` to validation and test accuracy, and slices `[1:-1]` into 50 slots. That implies 52 stored entries, with raw indices 1–50 kept as epochs 1–50 and the final test value at 50.
- **Status of that evidence:** converter evidence only. Before any analysis, the integrity review needs authoritative release documentation or producer code (the LCBench `api.py`/query interface, pinned by commit) confirming:
  1. the index-to-epoch mapping;
  2. that the metric is ordinary accuracy and its scale (0–1 or 0–100);
  3. a per-configuration final test metric.
- **STOP:** if any of these is unconfirmed or the schema differs, STOP_INDEXING or STOP_METRIC. No metric substitution and no value-based inference.
- **Interface pin:** the query interface (repository commit plus file hash) is pinned at the integrity review, before data access.

## 2. Dataset manifest and splits (finding 4)
**Manifest: 35 names, exact UTF-8, in this order.** Source: Syne Tune blackbox-repository commit `95e4095b343c70b76f85bc7a692d5002e8052ada`, `lcbench/metadata.json`, `task_names`. Its objectives list includes `val_accuracy` and `test_accuracy`.

`APSFailure, Amazon_employee_access, Australian, Fashion-MNIST, KDDCup09_appetency, MiniBooNE, adult, airlines, albert, bank-marketing, blood-transfusion-service-center, car, christine, cnae-9, connect-4, covertype, credit-g, dionis, fabert, helena, higgs, jannis, jasmine, jungle_chess_2pcs_raw_endgame_complete, kc1, kr-vs-kp, mfeat-factors, nomao, numerai28.6, phoneme, segment, shuttle, sylvine, vehicle, volkert`

- **Manifest hash:** SHA-256 of the names joined by `\n` is `2b4e62966561ca141ebd836f9e68099ab1823c9e3238dfc1df5a6df43e3f7c6a`.
- **Cross-check:** the release's own dataset names must match **exactly**. Any difference is STOP_MANIFEST, with no renaming. Some papers spell one name `KDD-Cup09_appetency`, so this check matters.
- **Caution:** the list was transcribed through a fetch summary of the raw JSON, not byte-copied. It must be byte-verified against that pinned file at the integrity review.

**Split (sealed now):** names are sorted by SHA-256 of their UTF-8 bytes.
- **Development (first 10):** credit-g, segment, KDDCup09_appetency, jungle_chess_2pcs_raw_endgame_complete, Amazon_employee_access, sylvine, blood-transfusion-service-center, jannis, kc1, car.
- **Held-out (25):** bank-marketing, cnae-9, phoneme, mfeat-factors, APSFailure, shuttle, nomao, kr-vs-kp, dionis, christine, volkert, jasmine, albert, fabert, adult, Fashion-MNIST, Australian, numerai28.6, higgs, vehicle, MiniBooNE, helena, airlines, connect-4, covertype.

**Groups:** configuration ids are written in decimal, 0–1999. Within every dataset they are sorted by SHA-256 of `AR001|{id}`; consecutive blocks of 100 form groups 1–20. **No replacement datasets.**

**Development use:** pipeline and integrity only. No tuning.

## 3. Arms and exact formulas (finding 5: integer scoring)
For cutoff t, window w = 5, and validation accuracy v_e:
- **A:** the configuration with the highest v_50; ties go to the lowest id.
- **B:** the 20 highest v_t; ties go to the lowest id.
- **C:** compute **doubled midranks** within the group (rank 1 = best; ties take 2 × the average rank, which is always an integer) for:
  - V = v_t;
  - S = −pstdev(Δv_{t−4…t});
  - P = #{Δv_e > 0} over that window;
  - D = r(v_{t−5}) − r(v_t).
- **C score:** **score = 3·R(V) + R(S) + R(P) + R(D)**, using integers only. Retain the 20 lowest scores; ties go to the lowest id. This is the same weighting as AR-001-B (½ current, ⅙ each trajectory feature), scaled by 6.
- **Final choice in B and C:** the highest v_50 among the retained configurations; ties go to the lowest id. All selections use validation values only.

## 4. Concealment and execution order (finding 4)
1. **Custodian:** an isolated process holds the archive. It hands each fresh ranking process **only** copied validation prefixes (epochs ≤ t) and the ids. The ranking process has no archive path, no evaluator access and no future epochs. Tests verify that it cannot reach them.
2. **t = 10:** compute every B and C retention set, then **seal** them (hash manifest committed).
3. **t = 20 (descriptive):** only after that seal is the t = 20 prefix released; compute and seal its retention sets.
4. **Evaluation:** only after both seals does the custodian release v_50. A, B and C final choices are computed and **sealed** before any test value is released. Test values are released last.
5. **Missing data:** any missing or non-finite **required** value (v_1–v_50, or the final test value for a chosen configuration) is an **integrity STOP**. There are no future-dependent exclusions.

## 5. Outcomes and inference (findings 1 and 5)
**Gain.** Per held-out dataset d, ΔR_d = mean over its 20 groups of [test(C_choice) − test(B_choice)], in percentage points. This equals R_B − R_C. Ḡ is the equal-weight mean over the 25 datasets.

**False exclusion (FE).**
- The protected target is **A's id-tiebroken validation winner**, not a test oracle.
- c_d and b_d are the shares of d's 20 groups whose target is not retained by C and by B respectively.
- **c̄** is the equal-dataset mean of c_d; **Δ̄FE** is the mean of the paired differences c_d − b_d.

**Bootstrap.**
- Settings: NumPy PCG64, seed 20261218, 10,000 replicates. The dataset order is the held-out list above. The NumPy version is pinned at the integrity review.
- Each replicate draws 25 indices uniformly with replacement and **shares them** across Ḡ, c̄ and Δ̄FE (and t = 20, descriptively).
- Quantiles are linear (NumPy default):
  - gain: 0.025 and 0.975;
  - c̄ and Δ̄FE: one-sided upper bound at 0.95.
- **What it assumes:** the inference is approximate. It treats datasets as exchangeable and independent, conditional on the shared configuration panel. If that is judged untenable, results are reported descriptively only and the verdict cannot be PASS.
- **Degenerate bootstrap:** if all 25 values are identical for a quantity that a gate uses, that gate cannot certify, so the verdict is INCONCLUSIVE unless a STOP applies.

**Sign test:** descriptive only. Datasets with ΔR_d = 0 are omitted; if all tie, p = 1.

## 6. Single decision order (primary t = 10 only)
1. **Integrity:** STOP_LICENCE, STOP_INDEXING, STOP_METRIC, STOP_MANIFEST or another integrity STOP → **STOP**.
2. **Observed breach:** c̄ > **a = 0.10**, **or** Δ̄FE > **0.02**, **or** the gain's 97.5% upper endpoint < **0.10 pp** → **STOP**.
3. **PASS** only if **all** hold:
   - c̄ upper bound ≤ 0.10;
   - Δ̄FE upper bound ≤ 0.02;
   - gain's 2.5% lower endpoint > 0;
   - Ḡ ≥ 0.10 pp.
4. **Otherwise:** INCONCLUSIVE.

**How to read it.**
- The gates are conjunctive. No separate success claim is made for any single gate.
- A point estimate inside a limit whose upper bound lies outside it is INCONCLUSIVE.
- PASS supports a **positive** gain with a practically sized point estimate. It does **not** demonstrate a gain of at least 0.10 pp; that would need the lower endpoint to clear 0.10.

**Why these ceilings.**
- **a = 0.10:** C may lose the eventual validation winner in at most 1 of 10 groups on average. Above that, early selection discards too often to be operationally trusted.
- **0.02:** C may be no more than 2 pp worse than B. No standard-error rationale is claimed; uncertainty comes from the dispersion across the 25 paired datasets.

**Multiplicity:** **t = 20 is descriptive only.** No Holm procedure and no secondary rescue. It cannot change the primary verdict.

## 7. Stages (each separately authorized)
1. **L0:** licence resolution, through documentary evidence of licence terms.
2. **I0:** integrity review: byte-verify the manifest, pin the interface, confirm indexing and metrics. This happens without outcome access, ideally from documentation and code.
3. **I1:** implement against synthetic data, with independent verification.
4. **E1:** a single sealed run.

**Resources:** a 339 MB download, at most about 1.5 GB unpacked (estimate), seconds of CPU, $0.
