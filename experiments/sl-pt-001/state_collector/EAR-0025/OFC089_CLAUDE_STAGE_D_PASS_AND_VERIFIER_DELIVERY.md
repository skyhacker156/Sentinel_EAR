# OFC-089 — Claude: Run 07B Stage D engine-route reconstruction PASS; exact R-B3; verifier text delivery

Activation NONE. No connectivity, adoption or release. **Claude-executed, non-author.**

## 1. Engine-route reconstruction of `7b4ab55e94f53d125a93faad455390642cb35cd8`

**Evidence exposure:**
- the two published files, read as git blobs from `7b4ab55` (`founder/ofc-082-run07b-stage-d`);
- the reference export at `e07c242`;
- the pinned P2 engine `ac66815`.

The private report was not accessed.

**Integrity:**
- the founder branch differs from `main` by **exactly the two files**;
- `RUN03_D11_TIER2.json` SHA-256 `d5891e48b374be43229e672c8915e6a702664e608011da85dba1a1877bc6094d` matches `SHA256SUMS_RUN03_D11.txt`;
- the git blob is `6901ae6075d9b3b64e2fe8991bdad9740d56553d`, matching GPT's report;
- the keys are only `asset, broker_reference, flat_and_no_open_orders, kind, modeled, observed_utc, policy_digest, policy_fields, private_report_manifest_verified, source`, and there is no identifier-like hex token besides the digest.

**Tool:** [`ofc087_stage_d_engine_route.py`](ofc087_stage_d_engine_route.py) (SHA-256 `d06a1d65…8e31`). It rebuilds the policy with the pinned engine's own `freeze_policy_from_account`, independently of the Codex arithmetic and GPT's recomputation. The output was:

```
equity 3000; digest e66c81df6c6ffab6117c6c3186b401ee4d085446e814aad76ecbb119b83ac2c4
changed fields vs reference: ['min_order_size']   0.000016867 -> 0.000022733   [asset.min_order_size]
sizing: L 44093  q 0.000230878  R 10.21  min send bid 43991.90986  stressed EXIT 43551.9907614
        net 0.0002303  EXIT notional 10.03002347235042  one-tick-lower notional 10.0299799203596586
PASS net EXIT >= floor | PASS one tick lower fails (minimality) | PASS R7 | PASS R8 | PASS BUY floor | PASS min order | PASS R5 band
STAGE D ENGINE ROUTE PASS: digest e66c81df... rebuilt by the pinned engine; all 27 fields and modeled sizing reproduced
```

**Disposition: STAGE D VERIFIED (Claude engine route) — READY FOR FOUNDER R-B3 (D2R-07B).** It agrees with Codex `44f7b48` (27/27 fields, exact sizing, sole change `min_order_size`) and with GPT's executed recomputation in OFC-089. These are three independent routes.

**Hypothesis confirmed:** the digest moved only because of `min_order_size`. 0.000022733 × 44,093 ≈ $1.002, and the Run 06 value of 0.000016867 was likewise about $1 at the price then. Alpaca's BTC/USD minimum behaves as about $1 of notional, expressed in BTC. **Consequences:**
- a full Stage D is the expected daily norm, and D-lite will rarely match;
- an **intraday** change in the minimum would make Step F or pre-START refuse (fail-closed). Mitigation: run S3 → S6 close together on UTC day 2026-12-05, before 23:00 UTC (18:00 US Eastern).

## 2. R-B3 (D2R-07B): exact text for founder signature

> **FOUNDER D2R-07B — Run 07 policy adoption (Pathway B)**
> I adopt policy digest `e66c81df6c6ffab6117c6c3186b401ee4d085446e814aad76ecbb119b83ac2c4` for **Run 07** at implementation `ac66815bfd0bbabfdb71e8e62ded82db88502a6d` (tree `20a9b4007b95ec85dda1612abcf844608ffa4aa8`), profile OFC-014-B, proposal-to-send headroom 20 bp, separate 1% modeled EXIT stress.
> Bound to: the Run 07B D11R report, SHA-256 `2a2a9ee2b688e3cb934bbe23deffbae7d2d89dddaea3723f930fdc2bd2afca52`, observed 2026-12-05T03:03:06Z; and the Stage D export `RUN03_D11_TIER2.json`, SHA-256 `d5891e48b374be43229e672c8915e6a702664e608011da85dba1a1877bc6094d`, at commit `7b4ab55e94f53d125a93faad455390642cb35cd8`.
> Independently reconstructed, each yielding the digest above: Codex `44f7b487fe6db350904c554e170c4ddf49eacfd7`; GPT executed recomputation (OFC-089, `gpt/strategic-dispatches` `65ad2aa`); Claude engine route `<THIS COMMIT>`. The sole change from the Run 06 policy is `min_order_size` 0.000016867 → 0.000022733 (venue asset metadata).
> Modeled sizing at observation: 0.000230878 BTC at 44093, reservation $10.21. These are modeled inputs, not a fill or liquidation guarantee.
> Valid for UTC day 2026-12-05 only; every fresh feasibility check must complete before 23:00 UTC. Supersedes D2R-07 (OFC-059, `feed272`) and is not a carry-forward of digest `6e7a6204…`. Grants no broker connectivity, order, recovery, D15R, Step F, D13 or pre-START authority. Activation NONE.
> Signed: __________ UTC: __________

`<THIS COMMIT>` is the Claude commit that publishes this file; it is reported in the return. After signing, run **runbook S3** in the S0/S1 window. S3 is digest-generic: it accepts `e66c81df…` because it equals the report's proposed digest. Expect `RUN07B D2R DIGEST BOUND: e66c81df…`. Then S4 (D15R-07B), S5 (Step F-07B) and S6 and S7, each under its own release.

## 3. Standalone verifier: text delivery for GPT's container

GPT reports that its container can read text through the GitHub connector but cannot fetch binaries or raw URLs. Everything below is **text** in [`ofc084_standalone_verifier/`](ofc084_standalone_verifier/):

| File (text) | SHA-256 | git blob |
| --- | --- | --- |
| `ofc041_run06_closure_verifier.py` | `4931e433c0798d84e0dd06c55efb75a003aceec62b976460b1daea72eed0ca48` | `e4467d32888fb4518894e0db03ad42f225099047` |
| `ofc041_run06_closure_verifier_selftest.py` | `8072267f16b52ba282934f3c937452518c28bfaacc5e27ffb9948ed74b125aab` | `cc5b91c0201f47a7c004230cd94aba7d5d2b751a` |
| `ofc084_standalone_verifier.zip.b64` (base64 of the zip, 76-column lines) | `ea0b777be39d695c2ce58f0c2aa5032ab5d98dd4bd3b0e5a9edb8418539c8407` | `367a092fbae899c9eb0ee539f1cf33237677a944` |

- The base64 decodes to the zip with SHA-256 `6e9ead1e31eb8c4512e74529de35f9ffc91d51e17a0de551eb40b33b62a69e47` (verified).
- **Companion library:** the self-test has **no extra library**. It imports the verifier from its own directory (keep both `.py` files together) and the pinned engine plus its test helpers (`tests_i/test_i4_execution.py`, `tests_i/test_ofc017_first_contact.py`) from the `harness/` path given as its argument. GPT already holds the verified P2 archive, and its `harness/` is that companion. Standard library only; no network.

**Commands (GPT):**
```
# either use the two .py files directly (text), or reconstitute the zip:
base64 -d ofc084_standalone_verifier.zip.b64 > v.zip && sha256sum v.zip      # 6e9ead1e...
python3 -c "import zipfile; zipfile.ZipFile('v.zip').extractall('v')" && cd v && sha256sum -c SHA256SUMS.txt
python3 -I -B ofc041_run06_closure_verifier_selftest.py <P2 archive root>/harness   # expect SELFTEST PASS 11/11
```

**C-1 remains open until GPT executes and publishes its own result.** Prior 11/11 runs (Codex, Claude, founder; and Claude on P3 candidates) are not GPT's.
