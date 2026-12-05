# OFC-105 P2.1 F-4 author return

Activation NONE. Track A HOLD. P2.1 remains offline under FD-102B.

Parent `0939e6b7fe41e6310ebb4cae379c322e7d8e1258`, tree
`06c404b1cb90b8472f540f8ba06fdff194adf5a7`. Finding and adversarial
tests published by Claude at `8b253993f433f17dba7baad3a308f3dcacdf3881`.
Codex reproduced both failures on the parent (C suite 6/8).

| Finding | Candidate correction |
| --- | --- |
| C2 | A proven sub-grid claim requires retained proof tied to the final passing reconciliation and the applicable journaled observation. An omitted proof fails verification. |
| C3b | Recompute residual class from exact reconciled inventory, observed grid and, where applicable, closure-time metadata and bid evidence. Check the reported residual, position, exposure and dust quantity before returning a closure disposition. |
| Scope | Unresolved runs remain unresolved. Known positive sub-grid inventory remains nonzero. The change supplies closure evidence and validation only. |

Changed files are `p21.py`, `p21_closure.py`, `test_ofc103_p21.py`
and this return. The author regression exercises re-chained and
re-manifested missing-proof and contradictory-class bundles.

## Offline author results

From `harness` run these commands with credentials absent.

    python -B -m unittest discover -s tests_i -p test_ofc103_p21.py
    python -B -m unittest discover -s tests_i
    python -B -m unittest discover -s tests
    python -I -B /path/to/ofc041_run06_closure_verifier_selftest.py /path/to/harness
    python -B -m sl_pt_001i.p21_stage_d verify /path/to/stage-d
    python -B -m sl_pt_001i.p21_closure /path/to/closure

Targeted 23/23, intraday 399/399 (includes targeted), legacy 214/214,
historical closure verifier 11/11. Claude-authored A1–A16 and C suites
passed 16/16 and 8/8 in Codex execution. Those executions are author
verification of this candidate. Existing nonfatal fixture warnings retained.
Both standalone synthetic routes passed. The closure returns
`ROUND_TRIP_EXECUTED_RESIDUAL_DUST` with exact inventory
`29/200000000000` BTC.

Claude and GPT exact-pin review remains pending. The package covers one
persisted synthetic invocation. Production evidence provenance, cross-run
history and operational I/O attestation remain outside this evidence.
