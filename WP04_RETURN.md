# WP-04 independent offline runtime verification — HOLD

Candidate 5416ce30df3f54484d81a80cfabf11dd58ba4db0, tree 2f57d9062216f2fbd46fd4af8cccf840d0c1e82c. Command Hub 726e799, prior scope d47d085, clarification 847d09d. All five SHA-256 values in the clarification matched the checked-out files. Candidate production files were unchanged.

## Executed results

31/31 candidate-authored targeted unittest cases passed under independent execution. These cover distinct trips and replay, the synthetic RT04-X linked predecessor, session continuity and daily risk limits, crash/refusal/disposition, delayed/contradictory observations and bounded send counts. Approvals in those tests are fixture inputs. Genuine founder typing through CLI admission remains unverified.

Two independent positive SELL controls passed. With only cash stale or only BTC stale for 25 simulated seconds after SELL, each run recorded three pending rereads at 10-second intervals, zero breaches, exactly one synthetic BUY and SELL, and EXITED_PENDING_ATTRIBUTION.

**Blocking counterexample.** Same cash-late SELL fixture. On first pending reread the scheduler resumes after 65 simulated seconds for a requested 10-second sleep. The 60-second limit has expired. Expected UNRESOLVED and fail-closed handling. Observed one pending record, zero breaches, EXITED_PENDING_ATTRIBUTION. No extra send occurred. The venue's clean observation at wakeup cannot establish reconciliation within the deadline. The loop checks the budget before sleeping but accepts the returned verdict without enforcing the absolute stop time at wakeup or after the read.

**Targeted correction required.** Enforce the earlier of the absolute reread and exit deadlines before starting a reread and before accepting its result. On timeout retain a fail-closed journal outcome and restart restriction. Retain controls for an overslept wait, a read completing late, and timely one-component SELL reflection. No candidate change made. Remaining CLI, mutation-survivor and disposition edge probes stopped at the first independent blocking counterexample per hub. No independent PASS.

## Reproduction

In a clean candidate checkout, place the published wp04_controls.py in a separate directory, set WP_CONTROLS to its absolute directory, and run from harness/:

```bash
E=$(realpath ../experiments/sl-pt-001/state_collector/EAR-0025)
export PYTHONPATH="$WP_CONTROLS:.:tests_i:../bedrock:$E/ofc164:$E/ofc199:$E/ofc218:$E/ofc237:$E/rt04x"
python -m unittest -v test_mva001
python -m unittest -v wp04_controls
```

See verification/wp04 for control source and both run logs. Simulated venue and clock, sockets refused by fixture, no real broker activity. FP-01 remains mandatory, earliest Dec 8 at 7 p.m. Eastern. Equity floor, session-per-trip and disposition operational decisions remain open. Activation NONE. Track A HOLD. No RT05 authority.
