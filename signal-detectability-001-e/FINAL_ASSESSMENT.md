# SIGNAL-DETECTABILITY-001-E: final assessment

## Verdict: STOP, non-identifiable objective

Controlled probes cannot identify favorable environments for a signal whose dependence on participation is unknown. Probe data do not depend on that signal, so no number or mix of probes helps. With no restriction, the minimax rule is a fixed, near-uniform random choice with 94.63 points of worst-case regret.

The bounded version (worst-case regret over a stated class) is meaningful, and stops on a second ground: existing theory is sufficient.

## Three separate questions

- **Mathematical novelty:** none.
- **Practical usefulness:** injecting known signals is a sound way to calibrate detection of those shapes in those conditions. If the signal only adds to the noise, noise-only recordings do the same job without physical probes.
- **Empirical performance:** synthetic only. A constant probe is near the oracle for constant-like signals (40.73 against 41.00) and poor for a collective one (11.40 against 29.87). Even the oracle misses 59% of original signals at 5% false alarm.

## Not done, and why

Phase 2 removed the contribution, so these were not run: the Phase 3 multi-probe experiment, the Phase 4 concealed families (including delayed, intermittent, saturating, mixed, shifted, heavy-tailed and time-correlated cases), `FROZEN_PROTOCOL.md` and `RESULTS.md`. Which selector wins such a contest is set by which target families the tester puts in it. Nothing here says how the numbers behave under heavy-tailed or time-correlated noise.

## What would reopen it

Either of these, stated before any experiment:

1. An independently justified, testable restriction on how the target depends on participation, narrow enough that its members share good environments.
2. A physical case where the signal passes through an environment-dependent channel that only an active disturbance can measure, with a reason the source does not depend on participation.

Both would start from standard methods (channel identification, minimax regret), so reopening would be an application, not a new mechanism.

## Reproduce

    python3 -B -m unittest test_detect_model -v
    python3 -B run_analysis.py
    sha256sum -c SHA256SUMS.txt

Python 3 with NumPy and SciPy. Seed 20261231.

Activation NONE. Existing STOP decisions preserved. No market acquisition, broker contact, trading, or change to existing Sentinel implementations.
