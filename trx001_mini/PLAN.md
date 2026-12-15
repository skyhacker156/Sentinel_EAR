# TRX-001-MINI: pre-execution declaration (exploratory instrument diagnostic)

Claude, 2026-12-14. Founder-direct dispatch "SUBUTAI — TRX-001-MINI". This file and `mini.py` are committed and pushed **before any world is generated or scored**. Nothing below may change after execution starts.

**Status.** Exploratory diagnostic only. It **cannot substitute for V1 or any formal SV gate**, and its seeds and results are isolated from V1 and from historical confirmation. No historical acquisition, V1, production modification or financial activity. HFX-001 STOP and all other holds preserved. Activation NONE.

## Instrument

- **Solver:** the ratified EFF-C fit (`trx001_eff_c` @ 9716bff). It minimizes −yᵀd subject to Xᵀd = 0 and −1 ≤ d ≤ 1, using `linprog(method="highs-ipm")` with default crossover. β is recovered as the negated equality marginals; predictions are X_test β; optimal status is required.
- **Generator and builder:** EFF-B1 `bench.py` (sha256 176a9872…19559b4) world, accessor, flow, build, spline and fixed-effect code, copied unchanged except for:
  - the World B impairment term;
  - a fourth spawned RNG child, which leaves the first three children identical to bench.py's;
  - a day index carried for the bootstrap;
  - removal of M4x.
- **Host and fold:** BOS only; fold 0 (test = ISO week mod 4 = 0); 362 scored dates × 220 pairs.

## Worlds (parameters fixed now)

- **A, present-state sufficiency.** bench.py unchanged: y = 7 + min(85, 3B) + ⌊(46 − R)/4⌋ + ε, with ε uniform on {−7…7}.
- **B, persistent hidden impairment from historical disturbances.**
  - y = min(120, y_A + I).
  - I = min(20, ⌊u_day · K / 100⌋).
  - K = Σ over completed host departures with t − 360 ≤ g ≤ t − 61 of max(0, delay − 15) · exp(−(t − g)/180).
  - u_day is drawn once per day, uniform on {0.5, 1.0, 1.5}, from an independent stream, and is never observed.
  - The impairment is hidden: its decay of 180 differs from H's 120, and its daily factor and cap are unobserved. Impaired turn delays feed back into later history and the queue.
  - The cap at 120 keeps every outstanding job within the 120-minute B window, so observed B equals the true queue (asserted).
- **C, present-state sufficiency with omitted backlog.**
  - Generator identical to A, with its own seeds.
  - Instrument: M3noBA = M3 without s(B) and s(A); M4noBA = M3noBA + s(H). Full M3 and M4 are also fitted in C as a within-world control.

## Seeds (dedicated development seeds; isolated)

seed = the first 16 bytes, little-endian, of SHA-256("TRX-001-MINI|world|W|k") for W ∈ {A, B, C} and k ∈ {1, 2, 3}:

| | k = 1 | k = 2 | k = 3 |
|---|---|---|---|
| A | 55155005429145329392982233746974197954 | 246556776981854100941823935479105969979 | 143769241411994919746281714614506413081 |
| B | 204622298727311275759977826705760560895 | 116168605103300365987070843915618081768 | 200793893791358411606634370021072463201 |
| C | 215195416831286383564592024160833105591 | 153241366735185097808106468563900347746 | 219281056697984401752259052668712742658 |

None equals V0's 987431620 or EFF-B1's seed. These nine seeds and their outputs must never enter V1, SV calibration or historical work.

## Measures

1. **Incremental history contribution:** Δ_H = MAE(M3) − MAE(M4) on fold-0 test pairs. In World C, also Δ_H(noBA) = MAE(M3noBA) − MAE(M4noBA).
2. **Exploratory CI:** stationary day-block bootstrap over the fold-0 test days.
   - Mean block 7, 2,000 replicates, 2.5 and 97.5 linear percentiles.
   - RNG PCG64(SHA-256-derived "TRX-001-MINI|boot|W|k|comparison"). This is **not** the frozen scoring stream.
   - Labelled with the frozen δ = 0.5 four-way rule, descriptively.
3. **Q2, distinguishing the planted mechanism:**
   - DISTINGUISHED if all three A seeds are PRACTICAL EQUIVALENCE and all three B seeds are PRACTICAL BENEFIT;
   - PARTIAL if min Δ_H(B) > max Δ_H(A) but labels differ from that;
   - otherwise NOT DISTINGUISHED.
4. **Q3, apparent benefit from omitted state:** ARTEFACT REPRODUCED if all three C seeds' Δ_H(noBA) are PRACTICAL BENEFIT **and** their full Δ_H are PRACTICAL EQUIVALENCE; otherwise NOT REPRODUCED.
5. **Q4, stability:** per world and comparison, the min, max and range of Δ_H across seeds, sign agreement and labels.
6. **Q5, cost:** build seconds, design and fit seconds per model, HiGHS iterations, peak RSS, aggregate wall time.

There are no gates. These are descriptive outcomes of an exploratory diagnostic.

## Budget and execution

- **Order:** A1 B1 C1 A2 B2 C2 A3 B3 C3, one child process per world-seed, with threads pinned to 1 and an address-space cap of min(6 GB, available − 1.5 GB).
- **Hard aggregate budget: 1,200 s.** The supervisor kills the running child at 1,200 s. The run then stops as HOLD, and only completed world-seeds are analysed and reported as partial. Post-run analysis seconds are reported in `aggregate_s`.
- One execution only. A failure caused by a code error (not by an outcome) may be fixed and the whole run repeated from scratch once, with the fix and the first run's ledger published. No parameter, seed or criterion may change.
- **Environment:** Claude's cloud workspace, NumPy 2.3.5, SciPy 1.17.0, HiGHS 1.8.0, psutil 7.2.2. **Deviation from the EFF-C lock:** CPython 3.13.18 instead of 3.12.16. It is recorded and acceptable for an exploratory diagnostic only.
