# TRX-001-MINI-011-I — implementation delta

Protocol: `250d9838561869f3cb022cf247c543d7a229a694` (`gpt/trx-001-mini-011-p`, `PLAN.md` unchanged).
Inherits MINI-010-I-C1 `89f18985…` (verified `a1b0bc72…`). Synthetic stand-ins only: no experimental world built, no MINI-011 seed consumed, F8 not repeated, MINI-010 report not replaced. HFX-001 STOP. Activation NONE.

## What changed
Nothing in `trx001_mini010/` changed. The driver, fixtures, tests, F8 ledger and reviewed report are byte-identical and pinned by digest. MINI-011 adds four files:
- **`SEEDS_CONFIG.json`:** the literal namespaces `TRX-001-MINI-011|world|P|{k}`, `…|boot|{k}` and `…|perm|{k}|{d}`, with k 1–3, P120/P480, the inherited direction labels and the inherited derivation.
- **`mini011.py`:** the separately pinned entry point. It loads the MINI-010 driver only if its digest matches, then replaces exactly four attributes: `WORLD_LABEL`, `BOOT_LABEL`, `PERM_LABEL` and `check_seed_isolation`. The test `Identity.test_only_namespace_attributes_replaced` compares the driver against an unpatched load to confirm nothing else changed. The children (`child1`, `child2`) and the aggregator run through this file. The grandchild scorer already receives the permutation label through argv. Each process writes a small namespace record (`mini011_ns_*.json`).
- **`test_mini011.py`:** 33 tests. It writes `DELTA_REPORT.json` only with `--write-report`.
- **`DELTA_REPORT.json`:** the verification evidence bound to the run.

Arms, controls C1–C9, classifier, precedence, thresholds, margins (0.5 / 0.10), bootstrap, fold 0, pins and limits are the inherited objects. The limits are 1,200 s budget, 1,080 s last start and 1,170 s cutoff, serial, with one solver thread.

## Validation binding (C9)
C9 in the aggregate and at `run` preflight requires **both** of these:
1. **The unchanged MINI-010 code** must pass the unchanged `validate_report` against the reviewed report, whose digest `a6cbbe9c…` is pinned in `mini011.py`. That validator re-derives the fixtures, recomputes the truth table and checks the F8 ledger without re-evaluating it. It does not validate the new code.
2. **The new code** must pass `validate_delta`, which binds the MINI-011 delta report to:
   - the current digests of every pinned input plus `mini011.py` and `test_mini011.py`;
   - the seed config and the recomputed isolation record;
   - the inherited binding;
   - the observed namespace propagation;
   - every test in the file passing (no skips);
   - the reviewed digest supplied as an external pin.

`run` requires `--authorize <sha256 mini011.py>` and `--report-sha256 <reviewed DELTA_REPORT.json digest>`. A second launch is refused because `run/` must not exist. Stand-in worlds are refused whenever an experiment flag is set, and `__main__` never passes them.

One environment detail: the inherited validator imports `fixtures010` (which imports `mini010`) by name. `mini011.py` therefore appends the MINI-010 directory to the end of `sys.path`, which reproduces the setting it was reviewed in. Neither module uses the experimental labels.

## Seed isolation
18 new labels (3 world, 3 boot, 12 perm) are checked against 122 prior seeds:
- MINI, MINI-002 to 005 (MINI-006/007 reused MINI-005's seeds);
- MINI-008 world seeds;
- MINI-009 world and boot seeds;
- MINI-010 world, boot and perm seeds;
- every MINI-009/010 fixture stream, including F8;
- V0 `987431620` and EFF-B1.

V1 has no committed seeds in the repository, so V1 isolation rests on the distinct `MINI-011` namespace.

## Propagation evidence (stand-ins, real processes)
The inherited supervisor ran phase 1, phase 2 and the aggregate through `mini011.py` on the three MINI-010 fixture worlds (`fx10a`–`c`), completing all six phases. Observed:
- **Phase 1:** each child requested P120 and P480 under the MINI-011 world label and seed.
- **Phase 2:** each child used the MINI-011 perm labels. The `python -I` grandchild's Z errors equal the in-process ones and differ from what the MINI-010 label gives.
- **Aggregate:** the bootstrap intervals match the MINI-011 boot label and differ under the MINI-010 one. The combined gate passed.
- **Negative cases:** a wrong or stripped delta report gives CONTROL-FAILED (C9). Removing one seed's record gives HOLD.

## Terminal decision (`terminal.json`)
This file is derived only from the inherited `aggregate.json`.
- **Target met:** only when the evaluation is COMPLETE and the classification is exactly the sole class SIGN-MISMATCH DOMINANT, with both sources CONFIRMED, P0 SUPPORTED and all controls passing. A target label without those is flagged as INCONSISTENT.
- **Every case reports:**
  - the label or the reason it was withheld;
  - per-seed source intervals;
  - gains for removal, reversal and recalibration;
  - reversal-minus-removal, taken as −PM with the interval flipped;
  - Harm, Total, Remainder, baseline shift, P8, s*, the information gate and the reverse leg.
- MINI-010-E stays SOURCE-WEAK.

## Results and disclosures
- **Tests:** 33 of 33 passed in 46.8 s, most of it the stand-in chain.
- **Delta report:** SHA-256 `256672803af1710af07b6d09276a85f5d29261d529db70473ab1698445182476`.
- **Entry point:** `mini011.py` SHA-256 `d955fccdb2007533cd147fe757fab586da956b8010ecb507c31525b1df4be80a`.
- **Not from the pinned host:** tests ran on CPython 3.12.3 with the pinned packages. The delta report records `environment` and `python_matches_pin: false`.
- **Expected run cost (not a measurement):** the MINI-010-E run took 352.7 s, and MINI-011 should be about the same.

Everything above is author-reported. Nothing has been independently verified.
