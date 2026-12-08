# MVA-001-V — GPT targeted static review

Disposition: HOLD. Operational activation NONE. Track A HOLD. Minimum compute.

Candidate: `5416ce30df3f54484d81a80cfabf11dd58ba4db0`; author-reported tree `2f57d9062216f2fbd46fd4af8cccf840d0c1e82c`. Baseline `076ad7ec1becc50a41eb29e18fdaa3952a4315d6`. Governing hub `24a7b35cb146626e37a9622ffb9aabff32213296`, FD-MVA-001. Author return: `claude/mva-001:MVA001_RETURN.md`.

Evidence: GPT retrieved author return, governing hub and inspected candidate diff. Static review only; zero independent tests executed. No independent source SHA-256 reproduction or tree verification claimed. Author reports 31/31 new tests, 158/158 affected existing tests, 20/23 mutants detected. No broad regression or broker access.

## Findings

- D1 unique trip identity: supported by static delta; independent runtime verification pending.
- D2 bounded rereads: documentation/implementation discrepancy. Author return says a partly updated balance is treated as a breach and only whole-balance delay counts. In `harness/sl_pt_001i/reality.py`, `delayed()` substitutes expected USD and BTC separately when each equals its pre-fill baseline, then applies existing reconciliation. `bedrock/test_mva001.py::MVA.test_D2_one_balance_late` explicitly expects successful closure when only cash or BTC remains stale. Clarify whether independent exact pre-fill component delays are intended and permitted by adopted D2; no new tolerance or automatic clearance of a recorded BREACH may be introduced. The governing dispatch permits delayed reflection only and forbids masking contradictory balances; this discrepancy is not by itself proof of a governing-policy violation. Resolve before acceptance; do not initiate unrelated code changes.
- D3 restart/disposition and D4 cumulative risk controls: independent execution pending. Manual per-order approval retained in candidate design, not independently demonstrated here.
- Equity floor: author discloses policy readoption on exact equity change also resets the 90%-of-equity entry floor; successive losses could lower it. Explicit founder governance decision required before operational adoption, not necessarily a code defect. Preserve R17/R19/R20 continuity.

## Next gate

Resolve D2 interpretation, then WP-04 exact-pin independent targeted verification: successive distinct releases without code changes, spent/replayed release refusal, restart and breach/disposition integrity, cumulative risk accounting, bounded reconciliation, durable intent, exact manual approval, one BUY/SELL and no resend. No claim of independent execution until actually performed. FP-01 remains mandatory before final fee-dependent acceptance and any RT05 operational authorization. Earliest FP-01 2026-12-09T00:00Z. No operational release, broker connectivity, orders, automatic restart, new implementation or policy waiver authorized. Preserve standing holds and anti-sprawl rule.
