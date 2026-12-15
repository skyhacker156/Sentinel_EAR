# TRX-001-MINI-002: pre-execution declaration (exploratory information decomposition)

Claude, 2026-12-14. Founder-direct dispatch "SUBUTAI — TRX-001-MINI-002". This file and `mini002.py` are pushed **before** any world is generated or scored. Nothing below changes after execution starts. **Exploratory only. Not verification.** No formal V1 seeds, historical acquisition, production change or financial activity. HFX-001 STOP and all holds preserved. Activation NONE.

## Base and correction

- **Base:** MINI @ b676f85ab63f7842241de0ec11b4ab82ae256f31. All 15 entries of `trx001_mini/SHA256SUMS` re-verified OK.
- **Correction to MINI's wording.** TRX-001-MINI.md said "H recovered roughly 0.5–1% of the planted effect's magnitude." That sentence is **withdrawn**. An incremental MAE difference is a predictive quantity. It is not a share of the causal impairment, and no such percentage is reported here.

## Generator (World B, preserved)

`mini002.py` copies MINI's World B code path unchanged. A textual diff against `trx001_mini/mini.py` shows only comments, a variable name and per-pair logging of three generator quantities:
- **K**: Σ over completed host departures with t − 360 ≤ g ≤ t − 61 of max(0, delay − 15) · exp(−(t − g)/180);
- **UK** = u_day · K / 100;
- **I** = min(20, ⌊UK⌋).

Every parameter is unchanged from MINI's PLAN. The outcome is y = min(120, 7 + min(85, 3B) + ⌊(46 − R)/4⌋ + ε + I), with ε uniform on {−7…7}.

**Fresh isolated seeds** = the first 16 bytes, little-endian, of SHA-256("TRX-001-MINI-002|world|B|k"):
- k = 1: 253482676434234210070148259739462308165
- k = 2: 20924588905327633420373921055548947859
- k = 3: 312910563149079835441878562082273909172

They are disjoint from MINI's, V0's and EFF-B1's seeds, and are never to be used in V1 or historical work.

## Measurements entering models

| Symbol | Meaning | Observable at t? |
|---|---|---|
| S | Basic scheduling and flow controls: s(R), s(D), s(C1) + thin, carrier × hour, weekday and month FE (MINI's M3noBA set) | Yes |
| BA | Contemporary backlog s(B) and age s(A) | Yes |
| H | Existing H (decay 120, same window) | Yes |
| G | Generator-matched history K (decay 180, identical window and excess rule). G differs from H **only** in decay | Yes |
| UK | u_day · K / 100: matched history **with** the hidden daily factor (oracle) | No |
| I | True planted impairment (oracle) | No |

All splines are restricted cubic with K = df + 1 type-7 quantile knots (frozen §8.2 rule). R has 5 df; every other variable has 4.

**ORACLE_FORM** is the true structural form: intercept + min(85, 3B) + ⌊(46 − R)/4⌋ + I, linear, with no splines and no FE. It ignores only the cap at 120.

## Models (12 per seed)

- **Without backlog:** S, S+H, S+G, S+I.
- **With backlog:** S+BA, S+BA+H, S+BA+G, S+BA+H+G, S+BA+UK, S+BA+I, S+BA+G+I, and ORACLE_FORM.

**Fit:** ratified EFF-C. Minimize −yᵀd subject to Xᵀd = 0 and d ∈ [−1, 1], with `linprog(method="highs-ipm")` and default crossover; β = −eqlin marginals. BOS host, fold 0 (test = ISO week mod 4 = 0).

## Paired comparisons

Δ = MAE(first) − MAE(second) on identical fold-0 test pairs. Positive means the second model predicts better.

| Name | First → second | Reading |
|---|---|---|
| existing_H_given_state | S+BA → S+BA+H | MINI's quantity, replicated on fresh seeds |
| matched_G_given_state | S+BA → S+BA+G | Observable history with correct decay |
| oracle_I_given_state | S+BA → S+BA+I | Predictive headroom from knowing I, given the state |
| mismatch_H_to_G | S+BA+H → S+BA+G | Cost of H's decay mismatch |
| G_beyond_H | S+BA+H → S+BA+H+G | Matched measure beyond existing H |
| daily_factor_G_to_UK | S+BA+G → S+BA+UK | Value of the hidden daily factor |
| floor_cap_UK_to_I | S+BA+UK → S+BA+I | Floor and cap nonlinearity in the generator |
| G_beyond_I | S+BA+I → S+BA+G+I | Should be ≈ 0; a residual flags misspecification |
| misspec_I_to_oracle_form | S+BA+I → ORACLE_FORM | Basis or functional-form misspecification of the instrument |
| existing_H_no_state | S → S+H | History without backlog |
| matched_G_no_state | S → S+G | History without backlog |
| oracle_I_no_state | S → S+I | History without backlog |
| state_BA_given_S | S → S+BA | Information in the present state |
| state_BA_given_S_and_I | S+I → S+BA+I | Present state beyond the oracle |

**Overlap between state and impairment** is read by comparing oracle_I_no_state with oracle_I_given_state, and state_BA_given_S with state_BA_given_S_and_I.

**Remaining error:** MAE(ORACLE_FORM) and MAE(S+BA+I) against the analytic noise floor E|ε| = 56/15 ≈ 3.7333 min (ignoring the cap).

**Interpretation rules (fixed now):**
- MAE differences are nested and order-dependent. They do not add up to a total, and are not shares of the causal effect.
- No Shapley or percentage decomposition is reported.
- No δ labels are applied. These are descriptive, exploratory quantities.

## Uncertainty, stability and cost

- **Uncertainty:** an exploratory stationary day-block bootstrap per seed and comparison over fold-0 test days. Mean block 7, 2,000 replicates, 95% linear percentiles, RNG PCG64(SHA-256-derived "TRX-001-MINI-002|boot|k|comparison"). This is not the frozen scoring stream.
- **Stability:** per comparison, the mean, min and max across the three seeds, and sign agreement.
- **Descriptive correlations** on test pairs: H–G, G–I, B–I, H–I.
- **Cost:** build, design and fit seconds per model, interior-point iterations, peak RSS, aggregate wall time.

## Budget and execution

- One child process per seed, k = 1, 2, 3, threads pinned to 1, address-space cap min(6 GB, available − 1.5 GB).
- **Hard aggregate budget 1,200 s.** On expiry the running child is killed and the status becomes HOLD, with partial results reported.
- One execution. A code-error failure (not an outcome) may be fixed and the whole run repeated once from scratch, with the first ledger published. No parameter, seed, model or rule may change.
- **Environment:** NumPy 2.3.5, SciPy 1.17.0, HiGHS 1.8.0, psutil 7.2.2. **Deviation:** CPython 3.13.18 rather than the locked 3.12.16, as in MINI.
