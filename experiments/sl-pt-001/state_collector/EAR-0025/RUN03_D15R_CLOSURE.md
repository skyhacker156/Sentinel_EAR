# Run 03 D15R closure

**D15R CLOSED. Activation NONE. D13 HOLD.**

Candidate `f0dd74c6d1404c7d9e1f70a7e3cc1c810c1b2263`, adopted digest `e7eb4458530098207099b610b392b08a0df2e630c0b6a2dfebf8ffea53cc5fab`, founder release `ec9523441bd0dca365ef8f8be106b0ddcd0583e1`.

Founder console showed SMOKE_DECLINED and zero new SEND_INTENT. Founder ran the offline block after the rehearsal and returned: “D15R OFFLINE VERIFIED: artifact hashes 3/3; proposal matches decline; D11R hash and D2R digest match; binding PASS; zero new intents; zero orders; flat; authority lock released”. Codex reviewed the reported result against the published acceptance conditions and pinned GET-only smoke path. Private artifact recomputation, binding and lock outcomes are founder-executed. Codex did not access private artifact bytes or capture a broker HTTP trace. Accepted for D15R closure on the combined evidence.

## Step F draft — separate founder release required

“I authorize one Run 03 Step F Alpaca Paper authenticated read-only feasibility refresh for BTC/USD, using candidate f0dd74c6d1404c7d9e1f70a7e3cc1c810c1b2263 and adopted D2R digest e7eb4458530098207099b610b392b08a0df2e630c0b6a2dfebf8ffea53cc5fab. Keep the original D11R report and account-bound journal. No order submission, policy adoption, recovery, D13 or pre-START refresh authority. Activation NONE. D13 HOLD.”

After written release, use [OFC-019 Step F](https://github.com/skyhacker156/Sentinel_EAR/blob/e5065aefb079d3220345877339c32ebd58b6cbd6/experiments/sl-pt-001/state_collector/EAR-0025/OFC-019_RUN03_RENEWAL.md). Require the fresh report to match the adopted digest, have exact flatness and zero open orders, satisfy current modeled feasibility and freshness, and preserve the original private report. A changed digest or stale evidence stops progression. The pre-START refresh and D13 both retain separate founder releases.
