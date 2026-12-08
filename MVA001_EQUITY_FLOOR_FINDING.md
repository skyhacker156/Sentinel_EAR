# MVA-001 minimum equity floor

**Minimal correction required.** Candidate `547fe3394df21fb812af53ad06461b14af7726aa` can re-adopt an R12 BUY gate below $2,700. At verified equity of $2,690 the derived gate is $2,421, so $2,690 passes this equity comparison. Other gates remain independent.

1. The policy default is $2,700. The freeze constructor explicitly overwrites it with 90% of newly verified equity, and the P2.1 envelope inherits that value. [Default](https://github.com/skyhacker156/Sentinel_EAR/blob/547fe3394df21fb812af53ad06461b14af7726aa/harness/sl_pt_001i/lifecycle.py#L41) · [Derivation](https://github.com/skyhacker156/Sentinel_EAR/blob/547fe3394df21fb812af53ad06461b14af7726aa/harness/sl_pt_001i/lifecycle.py#L96-L104) · [Envelope freeze](https://github.com/skyhacker156/Sentinel_EAR/blob/547fe3394df21fb812af53ad06461b14af7726aa/harness/sl_pt_001i/p21.py#L84-L92)
2. Adoption reconstructs the fields and verifies the digest. Renewal reproduces the policy from current account equity. Both retain the derived value. [Adoption](https://github.com/skyhacker156/Sentinel_EAR/blob/547fe3394df21fb812af53ad06461b14af7726aa/harness/sl_pt_001i/p21_paper.py#L226-L246) · [Renewal](https://github.com/skyhacker156/Sentinel_EAR/blob/547fe3394df21fb812af53ad06461b14af7726aa/harness/sl_pt_001i/p21_paper.py#L687-L700)
3. Both feasibility and the BUY rule compare against the policy field. [Feasibility](https://github.com/skyhacker156/Sentinel_EAR/blob/547fe3394df21fb812af53ad06461b14af7726aa/harness/sl_pt_001i/p21.py#L208-L212) · [BUY gate](https://github.com/skyhacker156/Sentinel_EAR/blob/547fe3394df21fb812af53ad06461b14af7726aa/harness/sl_pt_001i/lifecycle.py#L724)

Minimum correction: derive the MVA BUY threshold as the greater of $2,700 and 90% of verified equity. Require the same lower bound when adopting policy fields so a previously issued below-floor digest cannot reintroduce it. Align exact policy-field verification with that rule. Existing BUY comparisons can continue to consume the field.

Static inspection only. FP-01 remains mandatory. Activation NONE. Track A HOLD. RT05 unauthorized.
