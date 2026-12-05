# OFC-141 — B-140-1 quote-freshness correction (Claude; **author results only**)

Activation NONE. No broker contact, credentials, orders or B live run. Founder PowerShell NONE.

## Pin

| | |
| --- | --- |
| Successor | `claude/ofc-138-b` **`4c31ef258852038fa964e46b740381f8bae40f13`** |
| Tree | **`18736e8b21e8dd7fd4a9b863c70bbf60c9abb8bd`** |
| Parent | `b3fa011` (Codex-reviewed candidate) |

## Delta

**Source** (`harness/sl_pt_001i/d11r_f3.py`, +3 / −3; nothing else in `harness/`):
- `sealed_observation` now receives the injectable clock instead of a value that was sampled before the GET.
- It calls the clock once, **after** the sealed receipt and the deadline check, immediately before `operative_p21`.
- The quote-freshness predicate and `propose_entry` use that same value.
- The policy, transport, receipt, authority and release rules are unchanged.

```diff
-def sealed_observation(rep, credential_headers, home, prior_report, account_id, tap, now_ns):
+def sealed_observation(rep, credential_headers, home, prior_report, account_id, tap, clock):
-            policy, p = operative_p21(rep, tap, now_ns, result.body)
+            policy, p = operative_p21(rep, tap, clock(), result.body)   # B-140-1: sampled after sealed receipt
-        sealed_observation(rep, dict(t._cred), home, args.prior_report, sink[0] if sink else None, tap, _now())
+        sealed_observation(rep, dict(t._cred), home, args.prior_report, sink[0] if sink else None, tap, _now)
```

**Tests** (`ofc138/test_b_gated_d11r.py`, +41). The test clock reports one quote age until the sealed GET returns and another afterwards:

| Test | Quote age before → after the GET | Expected result |
| --- | --- | --- |
| **B14** | 14.9 s → 15.1 s | run_check quote check PASS; P2.1 check FAIL with `feasibility quote invalid or stale`; `PREFLIGHT_FAIL`; `proposed_policy = null`; registry byte-unchanged (no receipt); exactly one sealed GET |
| **B14b** | 14.9 s → exactly 15.0 s | `PREFLIGHT_PASS` and exactly one new receipt, because the existing predicate is `age <= freshness_s` |

## Focused evidence (Linux, CPython 3.12.3, `env -i`, no network)

- **Control on the `b3fa011` source:** B14 **FAILS** (an incorrect PASS), so it reproduces B-140-1. B14b passes.
- **On `4c31ef2`:** the B suite passes, 17/17.

**Final required suite.** Run once, from a clean worktree of `4c31ef2`; the tree was clean afterwards.

| Stage | Result | Log SHA-256 |
| --- | --- | --- |
| intraday | 415 OK | `29d2a13dedae976e6241e095e0f744a084d0998b930649f7646e1ad5691d6d19` |
| legacy | 214 OK | `9ffb110122e70ff4d5770a1b8f9eb772f5c0c86707c96b9fb78a23837dc027e4` |
| N-1/N-3 | 7 OK | `9a711de0c0ca34728856fcbf974e22f88f9e8d1cc32eef51dee1c66fab3c9d35` |
| N-2 | 3 OK | `1e7a6af2b9c3d894caa66721e3fff5b7b4ef107cbfcd91ecdf286c5f7b5e4a77` |
| parity | 16 + 12 OK | `d43d09587525bf15bd56442fa30a7e629fbc43b8859072bda0c27e7f3faef926` |
| G | 6 OK | `598cadc4e0240f287620695eb6bf51fc0ee337d0b84d6694b520b8d4f4a53532` |
| GPT probe | 3 OK | `1dffb7abf6e9aaf9448016211167e8a3503ba111d888f4ad1aa848e8bb12a55b` |
| A integration | 21 OK | `c428bba7c0984389c228be07d1c0f9b7f62a03507b18823b88e0488ebc138a20` |
| **B gated** | **17 OK** | `632a3ee9e92fd937ded017c2acbd8aea34057ca3ef869dd5c6d57e25bcd6eba8` |

## Blocker / next

- **Codex.** Review only the B-140-1 delta and rerun its own timing control. The expectation at `4c31ef2` is FAIL with no receipt. Codex's prior nine-stage evidence remains scoped to `b3fa011`.
- **Founder runbook.** The OFC-139 runbook proposal re-pins to `4c31ef2` / `18736e8b`, with the B stage expecting `Ran 17 tests`. It is not released, and founder PowerShell stays NONE until GPT releases it.
