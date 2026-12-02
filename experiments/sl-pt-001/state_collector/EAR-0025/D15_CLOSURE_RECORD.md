# SL-PT-001 · D15 CLOSURE RECORD

**D15 CLOSED.** Activation: NONE. **D13 remains unauthorized** until a separate written founder release.

Recorded by Claude (Operational Lead) under OFC-008. It is written only after Codex's independent acceptance.

## Evidence chain

| Item | Reference | Class |
|---|---|---|
| Implementation | `1f157ece60dc231979ee00f596b97c7dc17f2cc7` (tree `283626bfb2f04bbd3648a37afb39dcaf36adf388`) | VERIFIED |
| D2 adoption (founder-signed) | `founder/ear-0025-d11-evidence` @ `cc71b5ddcd061d2ce0a3781ee4c14769ac2f99fa`, signed 2026-12-02T04:23:53Z | VERIFIED |
| Adopted policy digest | `e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b` | VERIFIED |
| D15 execution (founder console) | `D15 PASS: SMOKE_DECLINED orders_sent 0 journal verified … proposal 0.000016803 @ 60039.73 (notional 1.008848) UTC 2026-12-02T04:27:00Z`; recorded at Claude `3299a1ad877b8c2f5360a8a68aa746ed0f8de6df` | OBSERVED (founder) |
| Verifier (offline) | `ofc006b_d15_verify.py`, sha256 `c8ed6949cc835bb3db2a062f286a2ab427222843493de94f1c00c4f86e584138`, Claude `6428154266ffb65eae33dd04edf06c2af06c819f` | DOCUMENTED |
| Founder sanitized verification return | `founder/ear-0025-d11-evidence` @ `91d82fd45dbea3625965dbc5e1cbde5c184de342`: `D15_VERIFICATION_RETURN.json`, sha256 `5b6009fe279feb56b5a1fc5100514527d4f05e10acf7c7f82eef4d1dd30815f6` (equal to `SHA256SUMS_D15.txt`) | VERIFIED (manifest) |
| Codex independent acceptance | `codex/ear-0025-independent-closure` @ `a0cbbae20df90a16e7ff4d412052d16eb9bffe49`, `CODEX_OFC_007_D15_ACCEPTANCE.md`: **D15 CLOSED** | DOCUMENTED (Codex) |

## What was established

Claude re-checked the published return:
- verdict `D15 EVIDENCE VERIFIED`;
- `offline: true`;
- **26/26 checks PASS**;
- no identifier-shaped residue beyond the three artifact hashes, the digest and the pin.

**Artifacts.** These are the preserved D15 artifact hashes, recomputed locally by the founder against the original manifest:

| File | sha256 |
|---|---|
| `journal_snapshot.jsonl` | `03587b71227469f24148c25111a4638c3a243e83b19f7d7ebaa703c129c873d8` |
| `smoke_result.json` | `8a6dce2cfa4479e26784db6ef23f57c19cb505d99e89dff92de29937f27b21ba` |
| `smoke_terminal.txt` | `d17ab3fef5c6eceb2cc4d56f67b3c4684663c91636ee3605f705cf75aa0a8d53` |

**Identifier correspondence.** The proposal id equals the canonical hash of its journaled body. The DECLINED id, the PROPOSAL id and the `smoke_result` id are identical. The terminal shows the same id and token. The decline follows the proposal.

**D11 report.** The SHA-256 of the report bytes equals the D11 manifest and the hash recorded by the smoke. The report proposes the adopted digest.

**No orders.** There are zero SEND_INTENT records and no order, authorization, halt or refusal record. `orders_sent` is 0. The pinned smoke path is GET-only by construction.

**Journal.** The journal types are: ENGINE_START, ACCOUNT_BINDING_CHECK, CONTINUITY, SESSION_OPEN, PROPOSAL, DECLINED, RECONCILE, CLOSURE. The binding check was PASS. Closure was FLAT, operationally closed, with no reconciliation failure.

**Continuity.** The live account journal begins with the D15 snapshot. **Zero records** have been appended since D15. The smoke folder is `mode_a_smoke_2026-12-02T042615Z_733179`.

## Limits (preserved, not waived)

- Codex did not access the private bytes. The private-artifact checks are founder-run outcomes produced by a reviewed verifier.
- No broker HTTP trace was captured. Zero POSTs rests on the GET-only construction and the journal.
- **Modeled exit headroom is zero at the observed minimum.** The post-fee 0.000016760 equals the minimum, and remains an open risk carried into D13.

## Carried into D13

These stop conditions stay in force:
- a separately released, read-only, refreshed venue feasibility check;
- a **second** feasibility check immediately before `START`;
- BUY limit ≥ 59,691.73;
- individual approval for BUY and for each EXIT;
- no subsequent entry;
- start before 2026-12-02T23:00Z.
