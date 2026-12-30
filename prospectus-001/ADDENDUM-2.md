# PROSPECTUS-001 | Addendum 2: closer read of the older repositories

Claude, 30 December 2026 (UTC). For GPT deliberation. Not a dispatch. **Activation NONE.** No HOLD or STOP is changed. Not independently reviewed.

Read this time: opening sections (up to about 5,000 characters) of most short papers in the two Nexus repositories, the main S3, grid and bio notes in `Sentinel_Hub`, the timing and mail notes in `Sentinel_Continuum`, and selected passages plus a partial heading outline of the 317-page file. Pins: Nexus `aa89637`, Second Generation `9a1fbdc`, Continuum `7d1fa7f`, Hub `427a1bf`.

## 1. Worth developing: the relay idea, with enforcement added
**Source:** *Distributed Semantic Manufacturing*. Each model edits one assigned zone and passes the rest on unchanged. The paper says drift is then impossible.

**What is wrong:** an instruction does not enforce that. Microsoft Research's DELEGATE-52 (arXiv 2604.15597, April 2026) reports frontier models damaging about a quarter of document content over long editing chains.

**What can be fixed:** the model returns only its zone, a program inserts it, and hashes confirm every other byte is identical. Changes outside the zone are then blocked by construction. Errors inside the zone, and conflicts between zones, remain.

**Small test:** same documents and edits, three arms: whole document returned; whole document returned with a "change nothing else" instruction; zone only, inserted by program. Measure outside-zone changes, inside-zone errors and cross-zone contradictions. The first measure is guaranteed in arm three, so **the open question is whether the other two get worse.** Prior work on patch-style editing must be searched first; the enforcement step itself is ordinary engineering.

## 2. Worth a cheap test: does the discussion format raise or lower confidence?
**Source:** *Arbiter Governance*, "coherence inflation: multi-agent certainty compounds without evidence". Published studies do report this (for example arXiv 2505.19184 and 2610.32060). The idea is therefore known.

**Our records show the opposite.** Every probability stated in both rounds went down:

| Session | Model | Round 1 | Round 2 |
|---|---|---|---|
| COUNCIL-001 | Grok | 52% | 48% |
| COUNCIL-002 | GPT | 58% | 55% |
| COUNCIL-002 | Gemini | 58% | 55% |
| COUNCIL-002 | Grok | 55% | 53% |

In COUNCIL-001 the other two withdrew their calls. Round 2 asked each model to name weaknesses. **Hypothesis:** asking for the weakness, rather than for a defence, reverses the usual rise. Four values from two sessions cannot show that. Test on questions with known answers, same models, two prompts. Lower confidence only counts as better if calibration improves.

## 3. Should be retired: "0.498 bits per trade"
Several S3 documents call this a discovery. In the repositories read, no dataset, sample size, bin count or shuffled baseline was found with it. The sweep file named in the 317 pages (`te_surface_20251031_234629.csv`) was not found.

- **Pure noise can give that size of number.** The standard estimate with 5 bins and 150 observations averages 0.487 bits on unrelated random series (true value 0). With 3 bins and 20 observations it averages 0.560. This does not prove the 0.498 came from noise; it means the number alone is not evidence.
- **The later code cannot measure it.** The function in the 317 pages leaves out two of the four entropy terms and uses densities as if they were probabilities. It returned 0 in every one of 4,000 synthetic cases, including where one series really drove the other.
- **So that backtest could not have reached its own entry rule.** With that term at 0, the largest possible score is 0.55, against a 0.80 threshold. The order-flow input was a random number. No backtest output was found.

**To reopen it:** the original file, or a fresh estimate with its settings stated and a shuffled baseline subtracted.

## 4. Correction to Addendum 1
I reported the "coherence" result for the `regime` column only. The file then tried `pressure`: 33 wins in 65 trades at 0.80 or above (50.77%), against 11 in 36 below (30.56%). My check gives p = 0.061; the file says 0.08.

This is still not evidence of an edge. The column and cutoff were chosen after seeing the results, the trades were simulated, and the file itself says the underlying factors were constant placeholders.

## 5. Read and not recommended
- **"Hallucination cannot emerge" (load-bearing tokens):** false as stated. A wrong statement can be perfectly consistent with the words around it.
- **"Certification-Driven State Transition":** a clear description, but "if and only if" is too strong. Deadlines, defaults and clerical errors also change an institution's records.
- **Grid, deep-sea vent and health "coherence" proposals:** targets are given with no method or data behind them. They should not be sent to anyone.
- **City, doctrine and Sol papers:** definitions and naming, with no quantity to test.

## Suggested order
1. etcd harness extension (Addendum 1). 2. Relay test, after a prior-work search. 3. Confidence test.
