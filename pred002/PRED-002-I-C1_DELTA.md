# PRED-002-I-C1 — admission and experimental-integrity correction (delta vs `f92bbae`)

Branch `claude/pred-002-i-c1`, built on `claude/pred-002-i` @ `f92bbaef2da1990a282d062e8f5cdf8595495659`.
Candidate digest (`admission.candidate_digest()`, CRLF-normalized over `admission.py`, `capture.py`, `evaluate.py`, `replay.py`): `f18bfdc122c5872afa113ac608bc23dca3e90c74ab82ffbfb3d3f5fc939644a4`.
Offline only: no capture, network, broker access, execution or optimization. PRED-001A STOP and all historical holds are preserved. The written GPT findings behind this dispatch were not in the repo; this delta follows the dispatch text.

## Corrections

1. **Exact founder authorization (new `admission.py`).** `--authorization` is now a JSON file with exactly 11 keys, checked before any connection. Any non-empty string was accepted before.
2. **Candidate binding.** The authorization must carry this candidate's code digest. Capture records the digest and the authorization's SHA-256 in `session.json` before connecting. Evaluation re-verifies both, so a session from any other code version is refused.
3. **Session limits.** Limits come only from the authorization and must equal the fixed values of its purpose: sizing 900 s / 500,000 frames / 1 GiB; evaluation 14,400 s / 5,000,000 frames / 8 GiB. The CLI limit flags were removed. The validity window is at most 24 h.
4. **Sizing vs. evaluation.** These are separate purposes. A sizing authorization cannot carry evaluation fields. An evaluation authorization needs a campaign index plus the sizing gate's release ID and raw SHA-256, and must start after 2026-12-13T00:00:00Z. Evaluation refuses sizing sessions and the gate session itself.
5. **Session admission (`evaluate.admit`).** It rejects: a campaign other than exactly 6 sessions; campaign index ≠ position; repeated directories, session IDs, release IDs or raw hashes; overlapping or reversed capture spans; raw records from another session; authorization/session mismatch; different sizing gates across sessions. Rows are recomputed from `raw.jsonl` by replay; a stored `rows.csv` is never trusted.
6. **Sample and stopping (protocol 4a).** A fixed campaign of 6 × 4 h sessions: training is 1–3, held-out is 4–6. One evaluation after session 6. No interim outcome inspection, no replacement, no extension. If the sample falls short, the result is INSUFFICIENT — NOT ACCEPTED.
7. **Robustness.** Missing or constant training features now return *not evaluable* (not accepted) instead of crashing.

## Unchanged

The primary hypothesis, `nli`/`mom_bp`/`flow` definitions, the 30 s horizon and grid, the baseline and full models, and the acceptance thresholds (A1 sign; A2 one-sided Newey–West lag 4, p < 0.01; A3 ≥ 2/3 symbols; ≥ 1,500/1,500 rows; ≥ 70% coverage). In `replay.py` the only change is that the existing body of `run` was split into a `replay_file()` helper; the measurement code is identical.

## Tests (executed by Claude; affected suite only)

- `python -m unittest pred002.test_pred002`: **35/35 OK** (was 30). New tests: authorization rules (valid sizing and evaluation; wrong limits, digest, keys, window, index, gate, freeze, release ID; sizing carrying evaluation fields); capture refusal before any network; existing output directory; valid campaign admitted and replayed; too few sessions; misordering; index order vs. time order; duplicate directory; duplicate copy; overlap; sizing session substituted; inconsistent gates; tampered authorization. The evaluator tests were moved to the 6-session campaign, and the low-coverage case now also checks the not-evaluable path.
- **Mutation:** all 10 admission mutants were killed: overlap, campaign order, sizing purpose, campaign size, gate consistency, authorization-hash binding, digest binding, exact limits, window and freeze. The campaign-order mutant initially survived and was killed after the index-vs-time test was added.
- **Not executed:** the unaffected ORC/BB suites (no change to them); a live connection.

## Founder actions before any capture

The C1 freeze needs a **new sizing authorization** against digest `f18bfdc1…44a4`. Nothing is authorized by this delta.
