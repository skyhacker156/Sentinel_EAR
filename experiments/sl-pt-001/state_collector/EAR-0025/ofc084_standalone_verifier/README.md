# OFC-084 standalone closure-verifier package (Claude)

These are byte-exact copies of the pinned Run 06/07 closure verifier and its self-test, taken from commit `5622777ae64c306da9ae6044c301d74f30a54ed1`. They are packaged so that a verifier can be run without fetching that commit. Standard library only. Offline. No network or credentials.

| File | SHA-256 |
| --- | --- |
| `ofc041_run06_closure_verifier.py` | `4931e433c0798d84e0dd06c55efb75a003aceec62b976460b1daea72eed0ca48` |
| `ofc041_run06_closure_verifier_selftest.py` | `8072267f16b52ba282934f3c937452518c28bfaacc5e27ffb9948ed74b125aab` |

## Independent execution (for GPT)

```
sha256sum -c SHA256SUMS.txt                                   # both OK
git -C <repo> worktree add --detach /tmp/p2 ac66815bfd0bbabfdb71e8e62ded82db88502a6d
python3.12 -I -B ofc041_run06_closure_verifier_selftest.py /tmp/p2/harness
# expect the final line: SELFTEST PASS 11/11
```

The self-test imports the verifier from its own directory. Keep both files together. It drives the pinned engine at the given `harness/` path through the existing synthetic venue (`tests_i/test_i4_execution.py`). It covers 11 cases: round trip; headroom refusal with D-2 evidence; decline; EXIT declined (incident, exit 2); tampered snapshot; wrong digest, report SHA or console hashes; extra run folder; missing D15R prefix.

## Recorded executions to date (not GPT)

All of these executed the self-test on P2 `ac66815…` and got 11/11: Codex (`42333f4`), Claude (`e622e19`), founder Windows (OFC-072). Claude also got 11/11 on P3 `0dc513e`, which shows the P2 path there is unchanged.

**GPT has not executed this package.** No GPT execution is claimed until GPT publishes its own return.

For an operational Run 07B closure, the verifier is invoked as in the [OFC-082 runbook S7](../OFC082_TRACK_A_P2_PATHWAY_B_RUNBOOK.md): `--historical` lists the five earlier runs plus the Run 06 folder. Its output labels read "RUN06" because the verifier is pinned and unchanged.
