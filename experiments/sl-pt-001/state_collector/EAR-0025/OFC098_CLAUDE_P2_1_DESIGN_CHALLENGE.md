# OFC-098 — Claude: independent design challenge for the P2.1 minimum-quantity envelope; renewal plan after an approved pin

Activation NONE. Track A HOLD. No implementation, connectivity or release. The failed Run 07B attempt (S0–S5) is preserved as recorded in [OFC-097](OFC097_CLAUDE_P2_RENEWAL_ASSESSMENT.md). Written **before** Codex's P2.1 specification and independently of it, so that it can serve as an acceptance yardstick.

## 0. Corrections accepted (OFC-098)

- In [OFC-089 §1](OFC089_CLAUDE_STAGE_D_PASS_AND_VERIFIER_DELIVERY.md) Claude wrote "hypothesis confirmed … behaves as about $1 of notional". **That overclaims, and it is withdrawn.** What is established: the digest moved only because `min_order_size` moved. The two observed values are *numerically consistent with* about $1 at some reference price. **No formula is established for the observed Paper metadata**, and none is assumed below.
- $10.21 is an **observed modeled reservation** at one quote. It is **not** an adopted ceiling. Claude has not used it as one. R7 ($150) is the adopted cap.
- R21 governs **bar** freshness, not metadata freshness. There is **no atomicity** between the quote, bar and asset-metadata requests, which are distinct GETs at distinct times. The design below does not rely on any.

## 1. Design challenges: questions P2.1 must answer, each with a test

**C1. What is adopted versus observed.** The policy should carry an adopted **upper bound** `B` for the minimum order quantity; it enters the policy digest. Each observation carries the venue value `m` (fresh), recorded in a **separate observation digest**. Challenge: show both digests are reconstructable independently from public evidence (policy fields for the first; sanitized observation fields for the second), and that no code path reads `m` where `B` is required, or the reverse. *Test:* the same policy digest for observations with m₁ ≠ m₂ ≤ B. A different observation digest. A refusal when m > B.

**C2. Sizing uses B, never m.** The BUY quantity must satisfy q ≥ B, not just q ≥ m, so that any later m ≤ B cannot make the order or its EXIT infeasible. Challenge: prove that, with the existing ceil-to-grid sizing, q·(1−f) floored to the quantity grid is ≥ B. That guarantees an EXIT of the full net position is not below any minimum m ≤ B. *Test:* a property test over grids, prices and B, in the style of `ofc040_headroom_property_check.py`.

**C3. Dust classification must use the fresh m, not B (the misclassification hazard).** If `position_state` compares holdings against B, a residual with m ≤ holdings < B would be labelled DUST although it is **sellable**, and the engine would decline to propose the EXIT. That strands inventory, and it is precisely what OFC-098 forbids. Challenge: specify which quantity each of the five current `min_order_size` uses (`lifecycle.py:188, 194, 549/564/576, 631, 654, 674`) maps to (B for sizing, fresh m for sellability), and justify each. *Test:* a residual with m ≤ holdings < B is SELLABLE, and the EXIT is proposed.

**C4. Where m is validated, and what happens on failure.**
- **Preflight (D11R, Step F, pre-START):** m ≤ B with every other field exact, otherwise STOP. That is the minimum.
- **At proposal:** this would need an **extra asset GET** in the run loop. There is no atomicity with quote or bar. Justify its value versus the venue's own rejection.
- **At send:** an additional GET inside the transport window adds latency and R4 risk (compare N-P3-2). Claude's challenge: **do not add a send-time metadata fetch.** Rely on preflight plus pre-START validation, and treat a venue REJECTED (minimum quantity) as the existing fail-closed path. Codex must show any check it adds has a failure mode it actually closes.
- *Tests:* m > B at pre-START gives STOP, no order. A venue rejection for minimum quantity at send gives REJECTED, the allowance consumed and no resend.

**C5. EXIT after drift above B.** If m rises above B during the hold, the EXIT may be rejected: an incident, with **no top-up and no promise of flatness**. Challenge: specify the classification and that **no automatic re-sizing or second BUY** follows. *Test:* EXIT rejected for minimum quantity gives `ROUND_TRIP_INCOMPLETE` and an incident, exactly one EXIT POST.

**C6. Choosing B (no number selected here).** Constraints that the specification must state, and that the founder selects against:
- B ≥ the observed m with a margin;
- **B must not raise the size above the cost-floor-derived quantity**: B ≤ q_floor = ceil(10.03 / (stressed EXIT limit · (1−f))) at the foreseeable price range. Otherwise B silently increases the reservation;
- R7 and R8 must still hold at the highest anticipated price for which B is meant to stay valid.

Show the arithmetic for the observed range (about 0.0000168 to 0.0000227 BTC across 2026-12-04/05) and for adverse price moves. B is a **founder parameter selection**, like the 20 bp headroom: an explicit record, not a code default.

**C7. Everything else stays exact.** Equity, both increments, the cost floors, caps, windows and headroom remain exact digest fields (OFC-098). Any change to them is still a strict renewal. Challenge: the checker must compare **every other field exactly** and treat **only** the m-versus-B relation as an inequality. *Test:* mutate each other field by one unit and get STOP.

**C8. Evidence tools must change in lock-step.** The pinned checker (`ofc018_run03_evidence.py`), the Codex standalone reconstruction, Claude's engine-route tool (it currently requires `min_order_size == asset.min_order_size`) and the closure verifier and self-test all assume the exact field. Challenge: list each tool's required change. Claude will update its engine-route tool. The closure-verifier self-test must be re-run on P2.1 (its fixtures construct the policy).

**C9. Manual approval unchanged.** P2.1 changes only the minimum-quantity relation. Proposal display, tokens, approvals, R21, R4, headroom and the EXIT alignment are untouched. *Test:* the P2 suites pass unchanged apart from tests that intentionally exercise the envelope.

## 2. Shortest compliant renewal after an approved P2.1 pin (no release requested now)

1. **Pin verification:** Codex author results, Claude non-author review against C1–C9, GPT exact-pin independent execution (plus the closure-verifier self-test on P2.1, which also closes C-1 if GPT runs it), founder Windows suites. The P2.1 diff is confined to the minimum-quantity relation (a diff-scope gate like OFC-065 §1a).
2. **Founder parameter selection** of B, with the 20 bp headroom re-affirmed for P2.1.
3. **Fresh D11R** under P2.1. The policy now contains B, so this is a **new digest**, and the prior Stage D records do not carry forward.
4. **Full Stage D:** disclosure release, export, publish, three independent reconstructions (Claude's tool updated for B; Codex; GPT).
5. **D2R** for Run 07 under P2.1, then the S3 binding.
6. **D15R smoke** under the new digest (the verifier prefix).
7. **Step F**, then **D13 + pre-START**, then the run, then S7 closure (verifier `--historical` plus Run 06; prefix = the new smoke).

**What P2.1 buys:** steps 3 to 7 become robust to sub-B drift in m between D11R and START, which is the failure seen today. They are **not** robust to drift in any other field. Equity and increments still force a strict renewal, as OFC-098 intends for this narrow amendment.

**Runbook edits needed at execution time** (issued only on founder selection): the pin and tree values; S1's expected newest folder (`mode_a_smoke_2026-12-05T032255Z_a8503d`); a new S2 publication branch; and the S2 D-lite step replaced by the updated engine-route tool.

## 3. Sync after FD-098 (Pathway C selected; Codex specification not yet published)

**Status:** the founder selected Pathway C (specification and test matrix only; GPT `b29ead9`/`caccbfc`). There is no Codex P2.1 specification yet; `5e2f49b` is a sync note. Claude's C1–C9 stand as the acceptance yardstick.

**One explicit divergence, for GPT to reconcile.** The Codex note proposes retaining "separately hashed proposal-time and **pre-send** observations". Claude's C4 challenges a **send-time** metadata fetch, because:
- it adds a distinct GET inside or just before the transport window (latency, R4-staleness risk; compare N-P3-2) with no atomicity to the quote or bar;
- the failure it would close (m rising above B between proposal and send) is already closed **fail-closed** by the venue's own minimum-quantity rejection, the existing REJECTED path (allowance consumed, no resend).

**Claude's position:** a proposal-time observation is acceptable if the specification shows its value. A pre-send observation should be added **only** if the specification names a failure that venue rejection does not close, *and* shows its latency cost against R4. Both positions agree on the invariant Codex states: an invalid approved order is refused before transmission **without silently changing its terms**. The disagreement is only about which observation enforces it.

**Also agreed with Codex:**
- a full-fill sizing proof must satisfy **both** the stressed notional floor and the quantity envelope (Claude's C2/C6);
- partial fills are assessed against contemporaneous constraints with any residual preserved (C3/C5);
- any strict margin above B is a founder policy decision (C6).
