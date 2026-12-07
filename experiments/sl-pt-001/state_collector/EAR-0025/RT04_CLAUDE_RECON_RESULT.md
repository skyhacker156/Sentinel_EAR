# RT04 reconciliation read: result (Claude return)

Activation NONE. Track A HOLD. Source: founder-run read under FD-RECON-1-RUN, release `40d1e40e...`, exit 0, **no STOP flags**. Claude saw the
sanitized output only. The release is used. RT04 remains UNRESOLVED, certified=no.

## New checkpoint, 2026-12-07T00:16:31Z to 00:16:32Z

| | Ledger (seq 251) | Broker (new checkpoint) | Ledger minus broker |
|---|---|---|---|
| Cash | $2,989.816430582 | $2,989.82 | **-$0.003569418** |
| BTC | 0.000220568 | 0.000220016, all available | **+0.000000552** |

State stable; no other positions, non-terminal orders, or orders or fills since RT04. The RT04 BUY and fill match the journal. Account active, not blocked. No CFEE or FEE
rows; accrued_fees 0. RT04 evidence unchanged.

## Findings

1. **Both current differences would be refused by the existing rules.** The cash difference is under a cent, but the rule allows $0. The BTC difference exceeds the limit
   of 0.00000055142 by 0.00000000058, less than one quantity step.
2. **This is the predeclared "consistent with D1 + D2" row** (`RT04_CLAUDE_RECONCILIATION.md` section 4). Broker cash equals ledger cash rounded to the cent; the BTC difference
   equals 25 bp of the fill rounded up to nine decimals. Consistent with, not proof of: the RT04-time values stay UNKNOWN and **no fee is attributed** (no fee row exists).
3. **Nothing found blocks a safe exit of the position.** What is missing is an authorized exit tool. Sellable: 0.000220016 BTC. The $10.03 floor needs a bid of
   at least $45,587.60. The current bid was not read.

## Next founder decision: RT04-X offline build

> FD-RT04X-1: AUTHORIZE CLAUDE TO BUILD AND TEST OFFLINE ONE EXIT-ONLY RT04 SUCCESSOR FROM 760790B, FOR TARGETED CODEX VERIFICATION. PREDECESSOR RT04 CLOSURE 8453CFD96B132EA11DCAA47CCC7F8FDC917CF51D6359537BA02B83A446A77B39. ONE BTC/USD LIMIT IOC SELL OF BROKER-AVAILABLE BTC, NEVER MORE THAN 0.000220568, AT OR ABOVE THE $10.03 FLOOR, WITH TYPED FOUNDER APPROVAL. NO BUY, NO RETRY; A PARTIAL OR ZERO FILL STOPS. START ONLY IF BROKER CASH IS WITHIN LESS THAN $0.01 OF LEDGER AND BROKER BTC IS BELOW LEDGER BY NO MORE THAN 0.25% OF THE RT04 FILL PLUS 0.000000001. AFTER THE SELL, RECONCILE ONLY IF BROKER BTC IS EXACTLY ZERO AND CASH IS SHORT OF PRE-SELL CASH PLUS GROSS PROCEEDS BY MORE THAN -$0.01 AND LESS THAN 0.25% OF GROSS PROCEEDS PLUS $0.01. DIFFERENCES ARE RECORDED AS UNATTRIBUTED, NEVER AS FEES. EXPORT A LINKED RT04 CLOSURE, CERTIFIED=NO UNTIL FEE EVIDENCE EXISTS. R17/R19/R20 UNCHANGED. NO BROKER ACCESS OR ORDER UNTIL SEPARATELY RELEASED BY EXACT SHA-256. ACTIVATION NONE.

Why these tolerances: one cent is the precision broker cash is reported in here; 0.000000001 BTC is one quantity step; 0.25% is the adopted reserve.
They apply to RT04-X only. If the numbers fall outside them, RT04-X stops.

Then: Codex check, founder exit release by exact digest, one typed SELL approval.
