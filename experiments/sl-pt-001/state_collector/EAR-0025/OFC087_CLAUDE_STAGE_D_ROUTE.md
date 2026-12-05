# OFC-087 — Claude: S0/S1 recorded; full Stage D route; R-B2 wording; engine-route reconstruction tool

Activation NONE. No connectivity. **R-B2 is not yet adopted.**

## 1. Track A record (founder-executed; evidence class: founder-reported console, relayed in GPT OFC-087)

- **S0 (offline setup) PASS** at P2 `ac66815…`; founder-executed.
- **R-B1 adopted** by the founder, and **S1 (Run 07B D11R) PASS**, founder-reported:
  - observed **2026-12-05T03:03:06Z** (UTC day **2026-12-05**);
  - 14/14 checks, exact flat per S1, binding receipt recorded;
  - report SHA-256 **`2a2a9ee2b688e3cb934bbe23deffbae7d2d89dddaea3723f930fdc2bd2afca52`**;
  - **proposed digest `e66c81df6c6ffab6117c6c3186b401ee4d085446e814aad76ecbb119b83ac2c4`**;
  - modeled 0.000230878 BTC, reservation USD 10.21.
- **The digest differs** from Run 06's adopted `6e7a6204…`. **No carry-forward equivalence is assumed. Stage D-lite does not apply; a full Stage D follows.** Claude has not inspected the report or console bytes; nothing above is Claude-verified.
- **Window:** fresh feasibility checks (Step F, pre-START, START) must come **before 23:00 UTC on 2026-12-05, i.e. 18:00 US Eastern on Saturday**.

## 2. R-B2 Stage D disclosure: precise wording (sign separately)

> **FOUNDER AUTHORIZATION — R-B2 / Run 07B Stage D disclosure**
> I authorize one offline Stage D export from the Run 07B D11R report, SHA-256 `2a2a9ee2b688e3cb934bbe23deffbae7d2d89dddaea3723f930fdc2bd2afca52`, observed 2026-12-05T03:03:06Z, at implementation `ac66815bfd0bbabfdb71e8e62ded82db88502a6d`. I authorize publication of only `RUN03_D11_TIER2.json` and `SHA256SUMS_RUN03_D11.txt`, on branch `founder/ofc-082-run07b-stage-d`. They include the equity-derived policy fields (verified equity inside `frozen_from`, and R7, R8, R12 and R20), the asset metadata and the observed public BTC/USD quote, for independent full reconstruction. The raw report, binding receipt, account identifiers and credentials remain private. No policy adoption, broker connectivity, recovery or order authority. Activation NONE.
> Signed: __________ UTC: __________

## 3. Full Stage D route (sequence)

1. **Founder:** sign R-B2, then run **runbook S2** ([OFC-082](OFC082_TRACK_A_P2_PATHWAY_B_RUNBOOK.md)) in the S0/S1 window. S2 exports, runs the D-lite checker and publishes the two files.
   - **Expected now:** `STAGE D-LITE DIFFERS: policy_fields differ in [...]` and `D-LITE EXIT CODE: 1`. **That is expected and is not a STOP**; S2 deliberately continues to the JSON display and publication.
   - Inspect the JSON before publishing. It must contain no account identifiers, flat and manifest flags `true`, 20 bp, OFC-014-B, and a `policy_digest` equal to `e66c81df…`.
   - Return `TIER2 SHA256` and `PUBLISHED COMMIT`.
2. **Independent full reconstruction from the published bytes, by three separate routes, never from the summary:**
   - **Codex:** its standalone reconstruction (it does not import Sentinel), as at `f0055da`.
   - **GPT:** its independent recomputation of the fields, the digest and the quote-dependent sizing.
   - **Claude (non-author):** [`ofc087_stage_d_engine_route.py`](ofc087_stage_d_engine_route.py) (SHA-256 `d06a1d65da146795d1489321a298fa9c6a1b9506a37d681f1f317a76d5ab8e31`). It rebuilds the policy with the **pinned engine's own** `freeze_policy_from_account` from the exported equity and asset metadata. It requires all fields and the digest to match. It **names every field that changed** against `e07c242` and requires each change to be explained by equity or asset metadata. It then recomputes the BUY limit, quantity, reservation and stressed EXIT limit, the EXIT notional, quantity minimality, R7, R8, the BUY floor, the minimum order size and the R5 band.
   - **Self-test:** the reference against itself passes; a synthetic engine-built export with a moved `min_order_size` and quote passes and names exactly `min_order_size`; a forged digest fails (exit 1); a changed non-derived field (`band`) fails (exit 1).
3. **D2R-07B (R-B3), full-reconstruction variant:** "I adopt policy digest `e66c81df6c6ffab6117c6c3186b401ee4d085446e814aad76ecbb119b83ac2c4` for Run 07 at `ac66815…` (tree `20a9b400…`), OFC-014-B, 20 bp, separate 1% modeled EXIT stress. It is bound to D11R `2a2a9ee2…2ca52` (2026-12-05T03:03:06Z) and Stage D export `<TIER2_SHA>` at `<COMMIT>`, independently reconstructed by Codex `<REF>`, GPT `<REF>` and Claude `<REF>`, all yielding the digest above. Valid for UTC day 2026-12-05; feasibility before 23:00 UTC. Supersedes D2R-07 (OFC-059). No order or release authority." Sign only after all three reconstructions match.
4. Then **runbook S3** (binding; it is digest-generic and accepts `e66c81df…` because it equals the report's proposed digest), followed by S4 to S7, each under its own release.

## 4. Hypothesis to test with the export (and an operational consequence)

**Hypothesis (unverified until the export is published):** the digest changed because Alpaca's BTC/USD `min_order_size`, which is a policy field (`0.000016867` at Run 06, about $1 at roughly $59k), is set in BTC terms and plausibly re-indexed to price. Today's modeled quantity of 0.000230878 BTC at $10.21 implies BTC near $44k, which would shift that minimum. Equity is the other possible driver. The engine-route tool reports which fields actually moved.

**If confirmed, there are two consequences:**
- **(a) Stage D-lite will rarely apply across days,** so a full Stage D becomes the daily norm, and the P3 daily pathway (OFC-082 §5) should plan for it.
- **(b) Intraday risk.** If Alpaca changes `min_order_size` *within* the UTC day, the fresh Step F, pre-START or START check rebuilds a different digest, and the checker STOPs (fail-closed and correct, but it costs the attempt). Yesterday the digest held from D11R to Step F (about 33 minutes) and across the calibration steps. The practical mitigation is to compress S2 → S6 within the day. That is no gate change.
