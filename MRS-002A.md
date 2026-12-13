# Subutai | MRS-002A | Claude | Prospective design proposal (unfrozen)

Base: MRS-001B @ 9ce701fce1b0c791ab01f7ea555544e6cd842277 and MRS-001C-E @ 3df1dbeee04a06a9eceafe23f21aed5ca291f37e. This is design only. Activation NONE. No implementation, collection, outcome screening, optimization, broker access or financial execution. All holds preserved. Nothing here is frozen until GPT and the founder adopt it.

## 0. Inputs read
* **MRS-001C-E checksums.** I re-checked `PUBLICATION.sha256` independently and it passes. The replay is byte-identical to Claude candidate 584e937. Claude did not recompute the results.
* **What the design takes from MRS-001C-E.** Only structural facts:
  * BTC-USD rate: 17,855 records over about 15 min.
  * Starting spread was 0.01 USD in 14/14 blocks.
  * Pressure aligned with the simultaneous midpoint move in 11/14 blocks. This counts predictor quantities only.
* **What the design does not take.** It uses no OP01 outcome (R, the slope or the means) to set any choice below. OP01, MRS-001C-E and all BB, ORC, VANISH, HALF-LIFE and PRED-002 data are development-only and are excluded from both phases.

## 1. Question
On BTC-USD, does signed trade pressure P over [S,C) reduce out-of-sample error in predicting the delayed midpoint return R over [C,E), beyond a matched baseline that already includes momentum, spread, displayed liquidity, turnover and volatility?

## 2. Unit, clock and measures
* **Measures and integrity rules.** P, R, M, quote and integrity rules are exactly as MRS-001B:
  * 60 s blocks, C = S+30 s, E = S+60 s.
  * Receipt clock, maker-side signing and USD weights.
  * As-of quotes strictly before each boundary, with 5 s lag and age rules.
  * Heartbeat reconciliation.
  * Block exclusion on any local failure.
* **Blocks per session.** Blocks start on every full UTC minute. The first block starts at least 60 s after recording start, and the last block ends at least 10 s before recording end. That gives at most 58 blocks per 62-minute session.
* **Controls.** All are computed only from records received strictly before C:
  * **Momentum:** M = 10⁴(mC/mS − 1).
  * **Spread:** dC in bp = 10⁴ dC/mC.
  * **Displayed liquidity:** top-of-book imbalance at C, (bid size − ask size)/(bid size + ask size).
  * **Turnover:** ln of gross USD turnover over [S,C).
  * **Volatility:** RV = √Σ(10⁴ ln(mᵢ/mᵢ₋₁))² over consecutive non-initial ticker midpoints from the as-of quote at S through the as-of quote at C.
* **Outcome.** R uses only quotes whose events fall after C.

## 3. Models (OLS, equal-weight blocks, no interactions, no transforms beyond the above)
* **B0** (simple momentum reference): R ~ 1 + M.
* **B1** (matched baseline): R ~ 1 + M + spread + imbalance + ln turnover + RV.
* **B1P** (augmented): B1 + P, on identical rows.
* **Degeneracy rule, fixed now.** Any control with zero variance in training is dropped from both B1 and B1P. For BTC-USD the one-tick spread may make spread nearly constant.

## 4. Two-phase protocol (temporal contamination control)
1. **Freeze.** Commit the slot schedule, this design and verified tooling (§8) before any new recording.
2. **Training (T).** Record 10 valid sessions, using at most 15 slots. Fit B0, B1 and B1P once on all accepted training blocks. Publish the coefficients, training-row hash and manifest in a **coefficient-freeze commit**. Never refit afterwards.
3. **Evaluation (V).** Record N = 30 valid sessions, using at most 40 slots.
   * Every V recording's first receipt must be later than the GitHub push time of the coefficient freeze.
   * Each raw file's SHA-256 enters an append-only manifest at recording time.
   * No V outcome is computed until the last V session closes. There is one scoring run and no interim looks.
4. **Session validity.**
   * Integrity: archive integrity and the identity checks (MRS-001B style) must pass.
   * Coverage: at least 30 accepted blocks of 58.
   * Failures are logged and the next scheduled slot is used. The founder never chooses which slot replaces a failure.
5. **Schedule.**
   * One session per UTC day, with at least 20 h between starts.
   * Start times come from the pre-committed list.
   * Every started recording is counted.
6. **Exclusions.** No standardization, cleaning thresholds or exclusions derived from V data.

## 5. Primary endpoint (one)
* **Per-session improvement.** For each V session s, compute d_s = MSE_s(B1) − MSE_s(B1P), the mean squared out-of-sample error over its accepted blocks in bp², using the frozen training coefficients.
* **Test.** Let k be the number of sessions with d_s > 0; exact ties are dropped and reported. Apply an exact one-sided binomial sign test against 0.5 across sessions.
* **Why sessions are the units.** Sessions are the independent units. Serial dependence within a session cannot inflate evidence, and the sign test needs no variance model for heavy-tailed bp² errors.
* **Effect size, reported only.** The median relative reduction 1 − MSE_s(B1P)/MSE_s(B1).

## 6. Sufficiency
Critical counts and power from an exact binomial calculation (Claude Science run `run_wr88gpmeswtv1xtb645b5vmsgd`). q is the true per-session probability that B1P beats B1.

| N | k_crit | α | power q=.65 | .70 | .75 | .80 |
|---:|---:|---:|---:|---:|---:|---:|
| 20 | 15 | .021 | .245 | .416 | .617 | .804 |
| 25 | 18 | .022 | .306 | .512 | .727 | .891 |
| **30** | **20** | **.049** | .508 | .730 | **.894** | .974 |
| 40 | 26 | .040 | .572 | .807 | .946 | .992 |

* **Proposal:** N = 30, k_crit = 20, α = .049. That gives power .89 if pressure helps in three sessions out of four, and .73 at .70. Effects at q ≤ .65 are not resolvable at this size.
* **Training size.** T = 10 sessions gives at least 300 accepted blocks, which is at least 40 per parameter for B1P's 7 coefficients.
* **What sessions measure.** Thirty sessions are 30 independent days, not 30 independent markets. Common regimes across days remain a limitation.

## 7. Decision rules (fixed before any data)
* **STOP:** any of the following.
  * Integrity or protocol breach: a V session recorded before the coefficient-freeze push, a refit, an interim V look, or a manifest or hash mismatch.
  * Fewer than 10 valid training sessions in 15 slots, or fewer than 30 valid V sessions in 40 slots (coverage STOP).
  * In training, P has zero variance or there are fewer than 30 blocks of each sign of P.
  * In training, R² of P on the B1 regressors is ≥ 0.95, meaning pressure cannot be separated from its controls. This is predictor-only; MRS-001C-E's 11/14 simultaneous alignment makes collinearity a live risk.
* **ADMIT:** k ≥ 20 of 30 and median relative reduction > 0. Meaning: pressure carried incremental out-of-sample information about 30 s delayed BTC-USD midpoint returns in this design. No costs, executability, trading value or other instruments are implied.
* **INCONCLUSIVE:** a valid run without ADMIT. Report the subtype:
  * adverse: k ≤ 10, where B1P is worse;
  * null: otherwise.
  Either way, no extension or re-run with altered windows under this study.
* **Secondary, descriptive only:** B1 vs B0, B0+P vs B0, pooled V R² per model, the training coefficients, and P's sign per block.

## 8. Collectors (assessment)
* **orc002/collect.py at ORC-002-C1** (9e2d65409c2927809f4d30990ada18654cf22033).
  * What it covers: matches + heartbeat + ticker in the OP01-compatible `{received, body}` format, with every field this design needs.
  * Why it is **not sufficient as-is:**
    * It subscribes to the whole USD universe, about 380k frames per 900 s estimated, with an overload-stop risk; BTC is about 5% of that.
    * SECONDS is fixed at 900. With warm-up that yields at most 13 blocks, below the 30-block validity floor.
    * Its single recording is not authorized.
  * Minimum change, separately authorized: product set fixed to BTC-USD and duration 3,720 s. That is two constants, plus tests and independent verification, then one trial recording, which is development data and not training.
* **mrs001c/replay.py.** Its integrity and P/R/M logic can be reused. It hard-codes the OP01 identity, one date and 14 blocks. It needs per-session manifests, the block schedule, the four new controls, and the fit, freeze and score stages. Implementation is separately authorized.
* **mob001/observer.py** (Advanced Trade, L2). Not required, because depth beyond top-of-book is outside the minimum design. Its 330 s limit, 20k-iteration cap and unverified live conformance would also need work.

## 9. Not used: naive within-window sign permutation
* **What it tests.** Shuffling aggressor signs inside [S,C) tests "P is independent of everything", not "P adds nothing given M and the controls". The hypothesis is conditional: E[R | X, P] = E[R | X].
* **Why it fails here.** P and M are mechanically linked: buyer-initiated trades lift the ask and move the midpoint. Permutation breaks that link, so the null distribution no longer reflects the real P–M dependence and over- or understates evidence.
* **Other problems.**
  * A valid conditional permutation would need exchangeability of P within strata of X, which a single session's serially dependent blocks do not provide.
  * It ignores serial dependence.
  * It is not out-of-sample.
* **Alternative used.** The frozen-coefficient, session-level comparison tests the incremental claim directly without those assumptions.

## 10. Absorption definition: recommend RETIRE
* **Degenerate for BTC-USD.** MRS-001B's band is ±half the spread. Spread was 0.01 USD at S in 14/14 MRS-001C-E blocks, so the band is ±0.005 USD, about 0.001 bp at about 47.7k.
  * Midpoints move in 0.005 USD steps, so "compatible with absorption" can occur only when the midpoint is essentially unchanged over 30 s.
  * The smallest published |M| was 0.044 bp, about 42 half-ticks.
  * So 0/14 compatible is a tick-size artifact, not evidence about absorption. The delayed "muted" class has the same defect.
* **Conceptual problem.** Absorption needs a counterfactual: displacement smaller than expected for that pressure and turnover. A quoted-spread band does not supply it.
* **Recommendation.**
  * Retire both classifications for BTC-USD.
  * Keep MRS-001C-E's published counts as recorded history, without interpretation.
  * Do not replace them in MRS-002. If revived, absorption should be a residual against a training-fit impact relation (M on P and turnover), frozen separately.

## 11. Resource estimate (not measured)
* **Data.** About 20 BTC records/s, from OP01: 17,855 records over about 897 heartbeat-seconds. That is about 74k records per 62-minute session. Assuming 300–500 B per line, about 22–37 MB per session and about 0.9–2 GB over at most 55 slots. All raw data stays founder-local; only hashes and derived rows are published.
* **Calendar.** 40 valid sessions at one per day, with at most 55 slots, is about 6–8 weeks.
* **Compute.** Seconds per session replay; trivial OLS.
* **Founder time.** About 70 min unattended per session plus about 5 min hashing.
* **Other work.** Code: one collector change and one replay generalization, each with independent verification.
* **Network.** One public WebSocket, no credentials.

## 12. Decisions for GPT and the founder
1. N = 30 and T = 10 (detectable q ≈ .75). Changing N changes k_crit.
2. Fixed start time versus a pre-committed rotating slot list. Fixed controls for time of day; rotating broadens coverage.
3. Approve the BTC-only, 3,720 s collector change, or accept 900 s sessions. The latter needs a redesign: a 10-block floor and more sessions.
4. Adopt absorption retirement.
