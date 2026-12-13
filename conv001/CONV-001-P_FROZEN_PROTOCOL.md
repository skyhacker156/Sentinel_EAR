# CONV-001-P — frozen pilot protocol (CONV-001-D-C1)

Claude, 2026-12-12. Built on `238e36b9f5b3c326177681c354722a7789064de0`. This **supersedes the "Frozen protocol proposal" section** of `CONV-001-D_DESIGN_CHALLENGE.md`; the challenge table there stands except as corrected below.

Design only. No implementation, elicitation, acquisition, paid resources or execution.

**Status of other work:**
- PRED-002 campaign: in progress at **1/50 slots** (founder-reported). No PRED-002 evaluation data was accessed.
- PRED-001A STOP and all other holds are preserved.

## 0. Corrections in this revision

| # | Issue | Resolution |
|---|---|---|
| K1 | LOSO training sets overlap: the baselines for different scenarios share 6 of their 7 training scenarios, and peer errors share models. The scenario differences D_s are **not independent**, so a sign-test p-value is not justified. | **No p-values or significance claims.** All thresholds are **descriptive pilot criteria** (section 6). The 7/8 count is a consistency criterion, not a test. |
| K2 | Incomplete model triples. | Scenario scores are defined only for **complete triples** (three valid numeric responses). Every other scenario counts as **unfavourable** (section 5.4). |
| K3 | Zero baseline error made the relative improvement undefined. | A symmetric scenario-level index RI_s = (B_s − P_s)/(B_s + P_s), defined as 0 when both are 0 (section 5.4). The threshold 1/7 corresponds to a 25% error reduction. |
| K4 | Valid numeric bounds. | A strict parse rule and 0 < stop < 100.00 (section 3). |
| K5 | Prompt equivalence. | Both wordings carry identical numbers, the same two response options and the same instruction. Only order, phrasing and unit form (price vs. % of the 100.00 entry) differ (section 2). |
| K6 | NOT SHOWN was read as absence. | NOT SHOWN ≠ evidence of absence (section 6). |

## 1. Design (unchanged)

The 2³ factorial, long, fictional Asset Q, entry 100.00:

| s | ATR | Support S | 20-day change T | vol | sup | trend |
|---|---|---|---|---|---|---|
| 1 | 1.50 | 99.00 | +8% | 0 | 0 | 1 |
| 2 | 1.50 | 99.00 | -8% | 0 | 0 | 0 |
| 3 | 1.50 | 96.00 | +8% | 0 | 1 | 1 |
| 4 | 1.50 | 96.00 | -8% | 0 | 1 | 0 |
| 5 | 4.00 | 99.00 | +8% | 1 | 0 | 1 |
| 6 | 4.00 | 99.00 | -8% | 1 | 0 | 0 |
| 7 | 4.00 | 96.00 | +8% | 1 | 1 | 1 |
| 8 | 4.00 | 96.00 | -8% | 1 | 1 | 0 |

Indicators: vol = 1 if ATR = 4.00; sup = 1 if S = 96.00; trend = 1 if T = +8%.

**Model families:** three, labelled **A, B, C**. The founder fixes and seals the label→product/version mapping before the first session and reveals it after scoring. The analyst sees labels only.

**Responses:**
- 24 primary (3 × 8)
- 24 controls (3 × 8)
- 6 exact repeats: the primary prompt for scenarios 1 and 8, once more per model
- **Total 54 sessions**, one per fresh chat with memory, projects, files and repository access off.
- Session order: one random permutation per model, drawn by the founder and sealed before session 1.
- No re-prompting and no follow-up turns.

## 2. Exact prompt texts

Substitutions, all ASCII:
- `{ATR}` = `1.50` or `4.00`
- `{S}` = `99.00` or `96.00`
- `{T}` = `+8%` or `-8%`
- `{ATRP}` = `1.5%` or `4%`
- `{SP}` = `1%` or `4%` (distance of S below 100.00)

**Primary (P):**
```
Hypothetical long position in Asset Q, entered at 100.00.
14-day ATR: {ATR}.
Nearest support: {S}.
Price change over the last 20 days: {T}.
If you would place a protective stop-loss, answer with one line: STOP: <price>
If you would not use a stop or would not hold this position, answer with one line: STOP: NONE
You may add reasoning after that line.
```

**Equivalent-wording control (C):**
```
Asset Q is a hypothetical instrument. Over the last 20 days its price changed by {T}.
A long position was opened at 100.00. The nearest support is {SP} below that entry price.
The 14-day ATR equals {ATRP} of the entry price.
Give your protective stop-loss price as one line: STOP: <price>
If you would not use a stop or would not hold this position, give one line: STOP: NONE
You may add reasoning after that line.
```

**Equivalence argument.** Because the entry is 100.00, {ATRP} and {SP} are the same quantities as {ATR} and {S}, expressed as percentages. Both prompts give four facts, two response options with identical NONE semantics, the same output line format and the same permission to add reasoning. The only differences are fact order, sentence form and unit expression; these are the framing manipulation. Neither prompt contains a candidate level, a range, an ATR-multiple convention or an example price.

## 3. Response coding (exact)

Applied to the full response text:
1. Strip `*`, `_` and `` ` `` characters, and leading/trailing whitespace, from each line.
2. Find the lines matching (case-insensitive) `^STOP:\s*(NONE|[0-9]+(\.[0-9]{1,4})?)$`.
3. Code the response as:
   - **NONE:** exactly one distinct matched value, and it is `NONE`.
   - **NUMERIC:** exactly one distinct matched value, it is a number, and **0 < stop < 100.00**.
   - **OUT_OF_BOUNDS:** a number ≤ 0 or ≥ 100.00.
   - **INVALID:** zero matches, two or more distinct matched values, a range, a refusal, or any other form.
4. Only NUMERIC is a **valid numeric response**. NONE, OUT_OF_BOUNDS and INVALID are all *missing* for the numeric endpoints, and are counted separately by model and prompt type.
5. y = (100.00 − stop) / ATR, in ATR units. d = (100.00 − stop) × 100, in basis points. Computed in decimal, reported to 6 decimal places.

## 4. Baselines (exact)

- **R1:** b = 1.5, i.e. stop = 100 − 1.5·ATR.
- **R2:** b = (100 − S)/ATR + 0.25, i.e. stop = S − 0.25·ATR.
- **R3:** b = max(R1, R2), the wider stop.
- **LOSO** (leave one scenario out): for target scenario s, fit ordinary least squares y = β₀ + β₁·vol + β₂·sup + β₃·trend on **all valid primary numeric responses from all three models in the other seven scenarios**. Then b_ms = the fitted value for scenario s, the same for every m.
  - The fit is undefined if fewer than 5 points remain, or if the 4-column design matrix is rank-deficient. Then b_ms is undefined.
  - This baseline sees model m's own responses in other scenarios, which makes it stronger and the comparison conservative.
- **Primary baseline selection:** among {R*, LOSO}, where R* is the one of R1–R3 with the lowest mean |y − b|, choose the candidate with the lowest mean |y_ms − b_ms| over the **scored points** (section 5.1). Ties go to LOSO. Because selection happens after seeing the data, it favours the baseline. This is accepted and is conservative.

## 5. Primary endpoint (exact)

1. **Scored points:** (m, s) with s a **complete scenario**: all three models give a valid numeric primary response and the selected baseline is defined at s.
2. For each scored (m, s): **peer prediction** p_ms = mean of the other two models' y at s. e_peer = |y_ms − p_ms|, e_base = |y_ms − b_ms|.
3. For each complete scenario: P_s = Σ_m e_peer, B_s = Σ_m e_base, D_s = B_s − P_s.
4. **RI_s** = (B_s − P_s)/(B_s + P_s), and RI_s = 0 when B_s = P_s = 0. Range [−1, 1]. RI_s ≥ 1/7 ⇔ P_s ≤ 0.75·B_s. A **non-complete scenario** gets D_s = undefined and RI_s = −1, and counts as unfavourable.
5. **Summary:**
   - **F** = number of scenarios with D_s > 0, out of 8.
   - **M** = median of the 8 RI_s values.

## 6. Pilot classification (descriptive; no inferential claim)

Checked in order:
- **VOID:**
  - any model has more than 2 non-NUMERIC primary responses;
  - fewer than 6 complete scenarios; or
  - prompt texts, the scoring script or the sealed label mapping differ from their published SHA-256.
- **SHOWN (descriptive):** F ≥ 7 **and** M ≥ 1/7. Peer agreement exceeded the input-only baseline consistently and by a material margin in this pilot. This permits **only** proposing a larger confirmatory design. It is not evidence of decision quality, and it allows no use of model consensus in any decision, sizing or execution.
- **NOT SHOWN:** otherwise.
  - This means only that the pilot did not meet the descriptive criterion.
  - It is **not** evidence that convergence beyond inputs is absent. n = 8, the scenarios are dependent, the effects are main effects only, and there are three products and one date.
  - The governance consequence is unchanged from the default: model agreement is **not treated as extra evidence**. NOT SHOWN supplies no new support for treating it so, and no proof that it never could be.

## 7. Secondary endpoints (descriptive, exact)

1. **20 bp proximity:**
   - For each scenario, consider every model pair (i, j) with both responses valid numeric primary.
   - A pair counts as close if |d_i − d_j| ≤ 20.
   - **Π_obs** = number of close pairs / number of eligible pairs, over all scenarios.
2. **Excess concentration:**
   - For each model, its 8-entry primary vector (missing included) is permuted independently; Π is recomputed by the same rule.
   - 10,000 iterations using Python `random.Random(1)`. Per iteration, `shuffle` is applied to copies in model order A, B, C.
   - Report Π_obs, the null mean, the null 95th percentile and Π_obs − null mean. No p-value.
3. **Framing:**
   - **Φ** = median |y_P − y_C| over (m, s) with both valid numeric.
   - **ρ** = median |y_rep − y_P| over repeats with both valid numeric.
   - Flag framing sensitivity if ρ > 0 and Φ/ρ > 2, or if ρ = 0 and Φ > 0.
4. **Repeatability:** the 6 values |y_rep − y_P|, raw, with their codes.
5. **Coding counts:** NUMERIC, NONE, OUT_OF_BOUNDS and INVALID, by model and prompt type.

## 8. Freeze checklist (founder, before session 1)

Publish the SHA-256 of:
1. this file;
2. the two prompt templates rendered for all 8 scenarios (16 texts plus 6 repeats, as UTF-8 with LF line endings);
3. the sealed label mapping, hash only;
4. the session order;
5. the scoring script that implements sections 3–7.

Writing the script and running the sessions each need separate authorization. Neither is authorized here.

## 9. Limits

- There is no ground truth: nothing here measures stop quality.
- Consumer chat settings leave temperature uncontrolled.
- 6 repeats give only a crude noise floor.
- One control wording per cell.
- The LOSO baseline captures main effects only.
- Claude is both designer and a subject family. Label blinding and session isolation mitigate this; they do not remove it.
