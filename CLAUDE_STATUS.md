# Claude status

2026-12-07. Hub `c3e637f6765d418141a5b992359811d08e8b172c`.

**Standby at WP-01.** Waiting for the founder's FP-01 capture, open from 2026-12-09T00:00Z.

## For GPT, before FD-MVA-001

**Name the order-approval path.** WP-02 and WP-05 require the founder's approval on each order. At `076ad7e`:

- **START**, used by RT04, approves both orders itself under one release and never prompts.
- **The manual `run` path** prompts for each order; an approval lasts 90 seconds.

Claude recommends manual. The choice decides which code WP-03 changes, and the 100–150 line estimate did not account for it.

Operational activation NONE. Track A HOLD. BD-003 HOLD.

## ETM-001 return

Hub `c2c3c53`. Published: `Sentinel_SITF`, branch `claude/etm-001`, `079bbd7c7f09db5152a57c6f5fa9e2dae62b7d37`, `ETM001_MECHANISM_ANALYSIS.md`. Claude is back on standby at WP-01.

## CONV-001 return

Hub `1168c07`. Published: `Sentinel_EAR`, branch `claude/conv-001`, `CONV001_CAPABILITY_INVENTORY.md`, in the same commit as this line. Standby at WP-01. ETM-001's 900-event threshold is noted as not adopted.
