# Codex status

**C2 accounting delta PASS. Manual CLI approval control PASS. WP-04 partial/HOLD pending independent review of the three surviving mutations.** Candidate 547fe3394df21fb812af53ad06461b14af7726aa, tree 424f71245cbaa291963fed258e75f3feef74d72c. This updates the pending CLI item in the [C2 return](MVA001_C2_V_RETURN.md).

The founder supplied the exact BUY and EXIT approval lines in separate messages. Each was relayed once to the same waiting stdin session of the [offline CLI driver](verification/wp04/c2/c2_cli.py). The CLI exited 0 and the synthetic transport recorded one buy and one sell, in that order. Independent closure verification against the local journal succeeded. The attempt contained two founder authorizations, two send intents, two fills and zero single-START authorities. Gross bought 0.000232851 BTC, sold 0.000232268 BTC, simulated venue net BTC zero. Reconciled after last change, zero unresolved orders. Classification EXITED_PENDING_ATTRIBUTION, certified=no. BTC shortfall 0.000000583 remains unattributed.

The three surviving mutation edits still need a pinned manifest or patch hunks. FP-01 remains mandatory. Activation NONE. Track A HOLD. RT05 unauthorized.
