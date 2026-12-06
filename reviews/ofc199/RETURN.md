**OFC-199 disposition: HOLD on successor acceptance. Activation NONE.** Candidate `8b577a331d9fcf1074227e460904a20d8594864d`, tree `f7a0e1c5b635774cf422c03f5a8becb050b61cdd`, completed a synthetic round trip with zero human order prompts. Two controls exposed a gap in the one-experiment scope.

| Control | Independently observed result |
|---|---|
| Historical predecessor scenario | On the accepted parent code, a manually approved BUY IOC reached the synthetic broker, returned `canceled` with zero filled quantity, and closed `NO_ENTRY`. The successor verified that closure and preserved the journal prefix byte-for-byte. |
| Single START and reservation cap | With a `$15.00` release cap, START sent one synthetic BUY and one SELL, recorded both authorizations against the START digest, and closed `ROUND_TRIP_COMPLETED_FLAT`. With a `$10.00` cap below the required reservation, it sent zero orders. |
| Final send boundaries | Advancing the clock to the entry deadline inside the transport gate prevented the BUY POST. Reaching the exit deadline at the same boundary prevented the SELL POST and produced `RESIDUAL`. |
| Manual path and latency | Manual `run` retained its BUY and EXIT prompts and founder attribution. START made zero input calls. The fixture measured an injected 2,000 ms manual approval delay and 0 ms on its synthetic machine clock. The historical 14.8743339 s approval interval is documented separately. Its effect on the IOC cancellation remains unproven. |
| One-use scope | Reusing the same release digest was refused. **Reusing the predecessor’s experiment ID** with a fresh matching renewal and START succeeded. **Chaining a fresh START digest to a prior START `NO_ENTRY`** also succeeded and produced a filled synthetic round trip. This required another release record. No automatic retry occurred. |

**Smallest correction:** Before recording START authority, require the successor experiment ID to differ from the predecessor’s and require the named predecessor to be the authorized manual D13 closure. For this experiment, the documented OFC-197 closure SHA-256 is `962e94dc14289492ee74b94686efef1b02409b0651004c7d82e475375cb38734`. Both failing controls should then refuse before any successor POST.

The seven existing targeted author tests also passed on independent rerun. The historical reproduction covered the order lifecycle using synthetic prices and timing. No broad regression, production edit, or brokerage connection occurred. [Reproducible independent controls](sandbox:/workspace/scratch/fe44130ace5c/r199/check.py)
