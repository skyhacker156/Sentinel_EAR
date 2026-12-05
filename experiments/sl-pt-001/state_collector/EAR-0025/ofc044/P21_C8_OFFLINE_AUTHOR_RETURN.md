# C8 synthetic Stage D and closure migration — bounded Codex return

Activation NONE. Exact parent `1c71e8d56778b31a30bdf7673efe6f36ac5a1d61`,
tree `feca1a643f477b2789957dc23f554ef1d2d6e357`. GPT index still assigns
bounded offline FD-102B. Claude's latest nonauthor review reports F-1/F-2
closed on that prior pin. This child changes evidence paths only.

| File | Change |
| --- | --- |
| harness/sl_pt_001i/p21_stage_d.py | Versioned synthetic D11R Tier 2 export and independent arithmetic reader. Enforces a whitelist, manifest, public observation digest, exact field profile, modeled sizing and caps. |
| harness/sl_pt_001i/p21_closure.py | Persists a bounded, single-invocation synthetic bundle and audits from disk. Recomputes fill/fee balances, terminal sums, intent ordering and residual versus closure. Missing gate or unresolved outcome does not validate closure. |
| harness/sl_pt_001i/p21_evidence.py | Shared private raw asset loader for the two standalone routes. |
| harness/sl_pt_001i/p21.py and lifecycle.py | Journal P2.1 reconciled baseline and fixture fill fees required for exact persisted balance reconstruction. P2 fill records and execution predicates are unchanged. |
| harness/tests_i/test_ofc103_p21.py | Persisted Tier 2 and fee-in-BTC round trip, re-chained fee-tamper refusal, unresolved ambiguous submission. |

Run from harness, Python 3.12, credentials absent:

    python -B -m unittest discover -s tests_i -p test_ofc103_p21.py -v
    python -B -m unittest discover -s tests_i
    python -B -m unittest discover -s tests
    python -I -B /path/to/ofc041_run06_closure_verifier_selftest.py /path/to/harness
    python -B -m sl_pt_001i.p21_stage_d verify /path/to/fixtures/stage-d
    python -B -m sl_pt_001i.p21_closure /path/to/fixtures/closure

Author results: targeted 22/22, intraday 398/398 including targeted, legacy
214/214, historical P2 closure self-test 11/11. Codex ran Claude's original
pin-checked A1–A9, 9/9. The prior nonauthor 16/16 applies only to the F-1
parent. Both new persisted fixture commands passed. The fee-in-BTC closure
returns ROUND_TRIP_EXECUTED_RESIDUAL_DUST and exact inventory
29/200000000000 BTC. No additional credentials, market data or broker access.

The Stage D export contains a public projection digest distinct from the
private observation digest. The public reader checks published bytes and
arithmetic. The raw response and fixture binding are excluded from the
projection. The private closure bundle retains exact raw synthetic bytes
and is never a public-report export. Existing legacy P2 verifier and
manifest remain unchanged.

## Limits and next action

This is a synthetic C8 migration candidate for nonauthor review. It proves
one persisted fixture route, not production C8 closure. The bundle verifier
intentionally accepts one P2.1 fixture invocation; cross-run production
history, authorized private export provenance, operational attestation and
cancellable total I/O are outside its claims. A failed or interrupted run
without a complete closure bundle remains unverified. Claude and GPT should
verify the exact pin and fixtures and reconcile whether any additional
offline C8 acceptance cases are required. No operational adoption or
release. Track A remains HOLD; P3 stays offline.
