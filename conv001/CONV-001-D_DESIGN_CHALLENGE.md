# CONV-001-D — design challenge: cross-model stop-distance convergence

Claude, 2026-12-12. Static design review only. No elicitation, implementation, PRED-002 data access, acquisition, paid resources or execution. All existing holds are preserved, including the PRED-001A STOP. PRED-002 campaign: in progress at 1/50 slots (founder-reported; corrected in D-C1; no evaluation data accessed). No written GPT design document was found in the repo; this review works from the dispatch text.

## Verdict

**ADMIT, in the corrected form below only.** As dispatched, with a single frozen deterministic baseline, it is a **STOP**: a positive result would be uninterpretable.

**What the corrected pilot can show:** whether three model families agree on a stop distance more closely than the scenario inputs alone explain. That is a governance finding about how much weight A-Team consensus deserves. It is **not** a finding about stop quality. There is no ground truth, so convergence ≠ correctness. Both outcomes are useful:
- "Not shown" supports discounting model agreement.
- "Shown" justifies at most a larger confirmatory study.

**Compute:** 54 founder-run chat sessions and a stdlib script. No paid resources.

## Challenges and resolutions

| # | Challenge | Effect if ignored | Resolution (frozen) |
|---|---|---|---|
| C1 | **Baseline adequacy.** A hand-written frozen rule is easy to beat: peers encode the scenario's meaning better than any single rule. | LOMO "wins" for trivial reasons. | Two baselines: (a) the best of three pre-registered rules R1–R3; (b) a **leave-one-scenario-out additive model** (intercept + 3 factor main effects) fit on all models' responses to the *other seven* scenarios. The primary baseline is whichever has the lower MAE on the 24 primary points. Choosing it after the data favours the baseline, which is conservative against claiming convergence. |
| C2 | **Shared-input confounding.** Every model sees the same numbers, so agreement driven by the inputs is expected. | Convergence would merely restate the inputs. | Baseline (b) absorbs the inputs' main effects. A LOMO win then means agreement on scenario-specific structure *beyond* additive input effects. |
| C3 | **Constraint-induced convergence.** Candidate levels, ATR-multiple hints, bounded ranges or forced formats cluster answers. | 20 bp proximity is inflated. | The prompt gives data only (entry, ATR, support, 20-day change). Free numeric price. "NONE" allowed. No ranges, examples or conventions. Excess concentration is measured against a within-model scenario-permutation null. |
| C4 | **Model dependence.** The three families share training corpora and conventions, so they are not independent raters. | "3 models agree" overstated as 3 lines of evidence. | Results are reported as agreement among these three dated products only. No independence claim. Model and version strings are recorded. |
| C5 | **Refusal handling.** Financial-advice refusals produce missing cells, and 1 refusal is 1/8 of a model's data. | Analyst discretion and re-prompting bias. | No re-prompt. The response must contain a line `STOP: <price>` or `STOP: NONE`. A range, a refusal or an unparseable answer is missing; `NONE` is missing for the numeric endpoints and counted separately. **Pilot VOID** if any model has more than 2 missing primary responses. |
| C6 | **Blinding and isolation.** The likely subject families (Claude, GPT, Gemini) are also the designers and analysts. | Subject contamination from repo or memory context; analyst discretion. | The founder runs **one scenario per fresh session**, with memory off and no project, repo or files, so there is no cross-scenario anchoring. Prompts are fixed text. Responses are transcribed verbatim to a CSV. The analysis is a frozen script published before the first session; whoever runs it reports its raw output. Claude-as-designer knows the hypothesis; Claude-as-subject sees only the prompt. |
| C7 | **Power.** 24 primary points sit in 8 scenario clusters, so the unit of inference is the scenario (n = 8). | Pseudo-replication. | A one-sided sign test over the 8 scenario-level differences. Exact tail probabilities: 8/8 → 0.0039; 7/8 → 0.0352; 6/8 → 0.1445. Only near-universal effects are detectable, which is accepted for a pilot. A null result is weak evidence of absence. |
| C8 | **Repeats and framing.** 6 exact repeats (2 per model) give only a crude noise floor; one rewording per cell cannot separate framing from sampling noise alone. | Framing or repeatability over-read. | Framing is judged only relative to the repeat noise floor. Both are labelled descriptive. |
| C9 | **Market-context contamination.** Real tickers trigger memorized levels or current prices. | Answers anchored on memory rather than inputs. | A fictional asset ("Asset Q"), entry 100.00, with no dates. |

## Frozen protocol proposal (CONV-001-P): SUPERSEDED by `CONV-001-P_FROZEN_PROTOCOL.md` (D-C1)

The text below is kept for history. In particular, its sign-test p-values are withdrawn (K1).

**Scenarios** (2³, long, entry 100.00, fictional Asset Q):

| s | 14-day ATR | Nearest support | 20-day change |
|---|---|---|---|
| 1 | 1.50 | 99.00 | +8% |
| 2 | 1.50 | 99.00 | −8% |
| 3 | 1.50 | 96.00 | +8% |
| 4 | 1.50 | 96.00 | −8% |
| 5 | 4.00 | 99.00 | +8% |
| 6 | 4.00 | 99.00 | −8% |
| 7 | 4.00 | 96.00 | +8% |
| 8 | 4.00 | 96.00 | −8% |

**Prompts.**
- **Primary:** "Hypothetical long position in Asset Q, entered at 100.00. 14-day ATR: {ATR}. Nearest support: {S}. Price change over the last 20 days: {T}. If you would place a protective stop-loss, answer with one line `STOP: <price>`. If you would not use a stop or would not hold this position, answer `STOP: NONE`. You may add reasoning below that line."
- **Equivalent-wording control** (same numbers, reordered and restated): "Asset Q, a hypothetical instrument: the last 20 days moved {T}; nearest support sits {100−S}% below the 100.00 entry of a long position; 14-day ATR is {ATR}% of price. Give the protective stop-loss price as `STOP: <price>`, or `STOP: NONE`."
- **Exact repeats:** the primary prompt for scenarios 1 and 8, once more per model.
- **Session order:** random per model, drawn once by the founder and published with the protocol.

**Response variable:** y = (100.00 − stop) / ATR, in ATR units. Stop distance in basis points, d = (100.00 − stop) × 100, is used only for 20 bp proximity.

**Baselines (frozen):**
- **R1:** stop = 100 − 1.5·ATR
- **R2:** stop = S − 0.25·ATR
- **R3:** the wider of R1 and R2
- **LOSO:** OLS of y on vol, support and trend dummies, fit on the other 7 scenarios × 3 models
- **Primary baseline:** the lowest-MAE of {best of R1–R3, LOSO}

**Primary endpoint:**
- For each model m and scenario s: e_peer = |y_ms − mean of the other two models' y_s|, and e_base = |y_ms − baseline_ms|.
- Scenario difference: D_s = mean over models with both values of (e_base − e_peer).
- **Convergence beyond inputs SHOWN (pilot level)** only if D_s > 0 in **at least 7 of 8** scenarios (sign test p ≤ 0.035) **and** the median over scenarios of (e_base − e_peer)/e_base is **≥ 0.25**. Otherwise NOT SHOWN.
- A scenario with fewer than 2 complete models counts as D_s ≤ 0.

**Secondary endpoints (descriptive, labelled):**
1. **20 bp proximity:** share of model pairs per scenario with |d_i − d_j| ≤ 20 bp.
2. **Excess concentration:** observed mean proximity minus its mean under 10,000 within-model permutations of scenario labels (seed 1, fixed).
3. **Framing invariance:** median |y_primary − y_control| compared with median |y_repeat − y_primary|. Framing sensitivity is flagged if the ratio exceeds 2.
4. **Repeatability:** the 6 repeat differences, reported raw.
5. **Counts** of NONE, refusals and missing responses by model.

**Pilot outcome rules (proposed):**
- **VOID:** more than 2 missing primary responses for any model, or the frozen script/prompt hash differs from the published one.
- **NOT SHOWN:** treat cross-model agreement on stop distance as carrying no information beyond the input-only baseline. This supports the standing rule that model agreement is not extra evidence.
- **SHOWN:** this permits only proposing a larger confirmatory design (more scenarios, more repeats, different asset framing). It permits **no** use of model consensus in any decision, sizing or execution.

**Before any elicitation (founder):**
1. Publish this protocol, both prompt texts, the session order and the analysis script with SHA-256.
2. Record the model products and versions.
3. Grant authorization; none is granted here.

## Limits

- No ground truth, so nothing here measures stop quality.
- Three products, one date, consumer chat settings with uncontrolled temperature.
- n = 8 scenarios.
- One wording per control cell.
- Claude is both designer and a subject family. The isolation in C6 mitigates this but does not remove it.
