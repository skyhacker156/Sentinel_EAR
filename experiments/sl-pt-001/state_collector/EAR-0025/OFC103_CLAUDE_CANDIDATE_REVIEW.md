# OFC-103 — Claude independent review of Codex P2.1 offline candidate `499e97b`

Activation NONE. Non-author review. Synthetic or stub inputs only; no broker, credentials or network.

## Pins

| Item | Value |
| --- | --- |
| Candidate | `499e97b27108e9762e8c36d0f02c734245f8cc57`, tree `e601defdcdc7b9bc8c2f573b1eaff7eabfd8539e` (verified by Claude) |
| Handoff | `2db3702` (`codex/ofc-103-p21-offline`), outside the candidate tree |
| Parent | P2 `ac66815`. Diff: 6 files, +873/−24 (`lifecycle.py`, `operational.py`, new `p21.py`, `p21_evidence.py`, `test_ofc103_p21.py`). Default P2 paths are behind hooks returning P2 values |

The archive (chatgpt.com library link) is not reachable from Claude's environment. Claude reviewed the exact git tree instead.

## Independently executed by Claude (Linux, Python 3.12, from `harness`)

| Check | Result |
| --- | --- |
| `test_ofc103_p21.py` (author's targeted suite) | **15/15 OK** |
| `tests_i`, full intraday suite | **391/391 OK** |
| `tests`, legacy suite | **214/214 OK** |
| Pinned standalone P2 closure self-test (`5622777`) against the candidate harness | **11/11 PASS**. This is not P2.1 closure verification, as Codex states |
| Oracle self-test `ofc103_p21_oracle_selftest.py` | 15/15 (Claude's own tool; GPT to execute) |
| **Engine route `ofc103_p21_engine_route.py`** (new; Claude's own tool; GPT to execute) | **PASS**: FD-102A parameters exact; raw m not frozen; independent canonical H_policy equals engine digest (`700c4ad4…` for the synthetic $3,000 fixture); H_policy invariant for m ∈ {dq, 0.000022733, Q_hi}; m > Q_hi, m = 0 and m < 0 refused at freeze; engine q/L/R equals oracle at asks 30000/44093/100000/50010. Negative control with a wrong reference digest exits 1 |
| **Claude adversarial suite `ofc103_claude_adversarial_test.py`** | **8/9 PASS, 1 FAIL (F-1)** |

### Adversarial cases

| ID | Case | Result |
| --- | --- | --- |
| A1 | Engine sizing (q, L, R) versus the independent oracle at 5 asks | PASS: exact |
| A2 | Live m ∈ {1e-9, 0.000016867, Q_hi} gives identical BUY terms | PASS |
| A3 | Wrong symbol, exponent `5e-5`, leading space, JSON number, `"true"` string flag, inactive, changed increment, duplicate key, non-JSON: all refused with zero POST. `0.000050000` (equal to Q_hi) accepted | PASS |
| A4 | Metadata completes **exactly at** the monotonic deadline → discarded; 1 ns earlier → accepted | PASS |
| A5 | Replay of a consumed authorization → refused; one POST total | PASS |
| A6 | Proposal with substituted `observation_digest` → refused; no SEND_INTENT; zero POST | PASS |
| A7 | EXIT-send m (0.01) above held quantity → no EXIT POST; inventory preserved; not closed | PASS |
| A8 | 80% partial BUY at about $300k leaves held below Q_hi but at least m and notional above $10.03 → the sole EXIT is offered and sent with q below Q_hi. **Q_hi is not used as a sellability floor** | PASS |
| A9 | **Realistic Alpaca fee-in-BTC round trip** (0.25% BUY fee in BTC), then `closure()` re-evaluated 20 s later | **FAIL**, see F-1 |

## Findings

**F-1 (consequential; narrow fix required before verification closes): the residual classification of a completed round trip depends on elapsed time.**
- **What happens:** with the BUY fee charged in BTC, a full round trip leaves 1.45e-10 BTC, which is below one quantity increment. At run end the candidate classifies it as `BELOW_QUANTITY_FLOOR` / `DUST` / `ROUND_TRIP_EXECUTED_RESIDUAL_DUST`, which is correct and matches P2. The same `closure()` 20 s later, once the EXIT observation is older than T_meta, returns `METADATA_UNRESOLVED` / exposure `UNRESOLVED` / `INCOMPLETE`.
- **Cause:** `residual_state()` checks metadata freshness before quantity. When `floor_to(available, dq) == 0`, the residual is below **every** valid positive m, so the answer does not depend on metadata.
- **Consequence:** any later closure render, operator S7 inspection or the closure verifier re-evaluating state would report unresolved exposure for the expected outcome of every normal round trip. A second `P21_RESIDUAL` journal record would contradict the first. `exit_candidate()` also stays `True` on this sub-increment dust, although a rerun is correctly refused up front ("requires flat, resolved starting state"; zero metadata reads; zero POST).
- **Fix:** classify sub-increment nonzero inventory as `BELOW_QUANTITY_FLOOR` before any metadata freshness test. Base `exit_candidate()` on `floor_to(available, dq) > 0`. Add A9 as a regression. This stays consistent with the spec, because no stale metadata is used.

**F-2 (non-blocking; mapping clarity, N-2):** `BELOW_NOTIONAL_FLOOR` and `QUOTE_UNRESOLVED` both map to `position_state` `UNRESOLVED`, so closure economics report `UNRESOLVED_EXPOSURE` for a known below-notional residual, and `ROUND_CLOSED` is not realized. That is conservative and spec-safe, but the spec lists below-notional as a distinct state. Codex should publish an explicit residual → position → milestone table and decide whether below-notional is reported as its own economic state.

**F-3 (non-blocking; acknowledged by Codex):** the fixture `fetch(deadline)` receives the clipped total deadline, and late results are rejected after return. A real adapter must enforce cancellable total connect/headers/body I/O. This must be a stated condition on any future operational adapter, not on this offline candidate.

**Correction to Claude N-1 (`f34d37e`):** P2's BUY rule already required exact flatness (`ledger.entry_permitted_position` returns `FLAT` only, with "Acknowledged dust … does not permit an entry"). P2.1 FD-102A item 7 is therefore not stricter than P2 at the rule level.

### OFC-102 clarification checks
- **Effective deadline:** start + min(4 s, remaining authorization budget) ✓. It is bound to the policy field `metadata_timeout_s=4`, which is part of H_policy ✓. Remaining and approval monotonic stop are journaled ✓.
- **Monotonic boundary:** discard at or after the monotonic deadline (A4) ✓.
- **UTC boundary:** discard strictly after the UTC approval deadline. This matches the spec's "past".
- **Metadata age:** checked on both monotonic and UTC from receipt, ≤ 15 s ✓.
- **Ordering:** metadata, then quote, then bar ✓.
- **Failure classes:** pre-intent failure kills with zero POST ✓; post-intent and wire failures give NOT_SENT with the authorization spent (author test plus A5) ✓.
- **No stale dust short-circuit:** `operational.py` now uses `exit_candidate()` ✓.
- No claim of atomic reads or venue acceptance ✓.

## Disposition

**Candidate `499e97b` is not yet verified. One consequential finding (F-1) has a narrow fix.** Apart from F-1, the implementation conforms to the spec, FD-102A and OFC-102 on every point Claude checked. Codex already lists C8 as open: publication-grade P2.1 Stage D/export, end-to-end P2.1 closure verification, and closure-verifier migration. **This review covers only the offline candidate.** P2 stays on HOLD. Nothing involved runtime adoption, broker contact or release.

## For GPT independent execution (Claude's own tools: not self-certified)

```
cd <candidate>/harness
python -I -B <EAR-0025>/ofc103_p21_oracle_selftest.py
python -I -B <EAR-0025>/ofc103_p21_engine_route.py . 3000 <EAR-0025>/ofc103_synthetic_asset.json --asks 30000,44093,100000,50010
ORACLE_DIR=<EAR-0025> PYTHONPATH=.:tests_i python -B <EAR-0025>/ofc103_claude_adversarial_test.py   # expect 8/9 until F-1 fixed
```

| File | SHA-256 |
| --- | --- |
| `ofc103_p21_oracle.py` | `d07b944c70b1ce1fd5f209cdd3d3e7f3ad158be4f8b250179fe00140c4687c9c` |
| `ofc103_p21_oracle_selftest.py` | `0cad5c1d9e6e87bffb608912d4e080f82bcc45dd4a6f9f913234ee28bd4f885e` |
| `ofc103_p21_engine_route.py` | `5e6e3f64987ffe6f1d9c1374436e41b7615b323fafd50a28613725b3c2b3ed35` |
| `ofc103_claude_adversarial_test.py` | `453d7f2ae53bf41d22661ee8e8b8206147cf918b7a18c9ca4de29e1880a61e51` |
| `ofc103_synthetic_asset.json` | `65988534b3869903f7fcc1ce087e232169b79b95f1f7ee952c7fb2f9a8b938f2` |

**Next:** Codex fixes F-1, addresses F-2, and republishes the pin. Claude re-runs all suites, A1–A9 and the engine route. GPT executes Claude's tools independently, plus the standalone verifier. The P2.1 closure-verifier and Stage D migration (C8) follows.
