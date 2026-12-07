# FD-RECON-1: reader candidate (Claude return)


> **SUPERSEDED pins:** Codex HOLD `ac69733`. Use `FD_RECON_1_SHORT_ID_CORRECTION.md`. Release `257a7589...` is withdrawn.
2026-12-06. Activation NONE. Built and tested offline only. No broker access, credentials, orders or recovery. **Not released.**

## Pins

| Item | Value |
|---|---|
| Candidate commit | `6f3e979fec8d2d92fd2e9f1bff1867917a2c40b8` |
| Tree | `d2d6422a05c02b65aa3d0e8e57ba106301d17e2d` |
| `rt04_recon/rt04_recon_read.py` | `7baff7dd56a3e7ad2d3be9041e98a65c1313b08b0b01067600ce6c5ae83bb884` |
| `rt04_recon/test_recon_read.py` | `d7eb548b6636c7c4f31c94b8dc35595bf481250050b607f18e590eedd88ecb57` |
| **Proposed release record** `rt04_recon/FD-RECON-1_RELEASE.json` | **`257a7589a6ae28f229e56f682c04eb82fdc58ae3ad9e4f4ed218d5dc3af99f32`** |

The release record names the exact reader and the RT04 closure, allows one run, and expires 2026-12-08T05:00:00Z. Publishing it releases nothing;
the founder must name its digest. Any reader change changes both digests.

## What it does

- One standalone standard-library file. At most eight GETs to `paper-api.alpaca.markets`, fixed order: account, positions, orders,
  FILL, CFEE, FEE, then positions and account again to show the state was stable. No retry, redirect or proxy; any failure stops.
- **Before using the release:** exact release and reader digests, expiry, RT04 closure, journal chain ending at that closure, E1
  ledger values, binding files, no other invocation. A failure here sends nothing and leaves the release unused.
- **First read:** the account must match the FD-2 binding or nothing else is read. Rechecked on the last read.
- **Evidence:** journal and closure are hashed before and after. The local writes are a one-use marker, a temporary lock and a private results folder.
- **Privacy:** FD-RECON-1 keeps raw responses private on the founder PC, while FD-2 bars saving the account identifier. Both are met by never
  saving the account response and withholding any other response that contains the account id or number.

## Sanitized output contract

Printed, and nothing else from the venue:
- checkpoint UTC times, labelled NEW CHECKPOINT, historical RT04 deltas UNKNOWN, no fee attributed;
- broker cash, BTC held and BTC available (both readings), stable yes/no, count of other positions;
- account status flags and reported `accrued_fees`;
- RT04 BUY status, filled quantity and average price; order counts; fill match yes/no;
- CFEE/FEE rows since 2026-12-06: date, symbol, quantity, price, net amount, status, whether the row links the RT04 order, and field names;
- signed deltas, ledger (seq 251) minus broker (new checkpoint), and three arithmetic yes/no tests;
- STOP flags.

Exit 0 complete; 3 complete with STOP flags; 1 refused, release unused; 2 stopped, release used. Never printed: order, fill, activity or
account ids; credentials; descriptions; tracebacks.

## Tests (author-run, Linux, Python 3.12, sockets blocked)

- 46/46 pass. With `HARNESS` set to the accepted `760790b` harness they include a match with its account-binding formula.
- 16/16 deliberate code breaks caught, including POST for GET, skipped account check, reuse, and reversed delta sign.
- The exact reader accepts the exact release record.

Run: `HARNESS=<760790b>/harness python3.12 -B -W ignore test_recon_read.py`

**Untested:** Windows; real Alpaca response shapes. An unexpected shape stops the run and uses the release.

## Codex targeted check

1. GET-only, one host, fixed paths, no retry. 2. Account check before other reads. 3. Nothing sent and release unused on any
early refusal. 4. No identifiers printed or saved; journal and closure untouched. 5. Delta sign and no fee or cause inference. 6. Digests above.

## Next founder decision, after Codex PASS

> FD-RECON-1-RUN: RELEASE ONE GET-ONLY RT04 RECONCILIATION READ UNDER EXACT RELEASE SHA-256 257a7589a6ae28f229e56f682c04eb82fdc58ae3ad9e4f4ed218d5dc3af99f32. ONE RUN, NO RETRY. NO ORDER, CANCEL, EXIT, RECOVERY, POLICY CHANGE OR FEE INFERENCE.

Fees may not have posted yet if the read runs tonight. That does not block exit sizing; a later fee read would need its own release.
