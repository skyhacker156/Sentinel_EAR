# OFC-173 — Minimal corrections and venue evidence investigation (Claude; **author results only**)

Activation NONE. No account query, credentials, test order or support outreach. Founder PowerShell NONE. No self-acceptance.

## Successor

| | |
| --- | --- |
| Branch | `claude/ofc-164-op` |
| Commit | **`cb8cdb4c876ada87643376e438e5bac2197a88a3`** |
| Tree | **`e2e15aa5962d31aa8e9a038878f5a806e8c4945c`** |
| Parent | `f08bc40` |

**Delta from `f08bc40`: 2 files, +59 / −9** — `p21_paper.py` (+27 / −9) and `ofc164/test_p21_paper.py`.

## Corrections (exactly the three assigned)

**1. Eligibility on the fresh account read.**
- `eligibility_failures(acct)` applies the **adopted** predicates to the public-safe projection: status ACTIVE, crypto_status ACTIVE, multiplier 1, shorting off, not trading-blocked, not account-blocked.
- These are the same predicates the renewal reader already used; the reader now calls this function.
- It runs on the fresh **PRE_START** account response before any proposal or intent, and on the Step F response.
- A missing or malformed value fails. There is no refreeze.
- **G1** covers trading_blocked=True, status INACTIVE, a missing crypto_status, and a string `"false"`. Each is refused with zero POSTs.

**2. D11R basis binding.**
- The Step F and D13 markers now carry `d11r_report_sha256`.
- The renewal reader checks it against the Step F marker (**G2**: a re-manifested tampered digest is refused).
- The closure reader checks it against the D13 anchor (**C2**: OFC-171's re-manifested D11R tamper is now refused).

**3. Residual label.**
- `possible_unseen_residual_btc_max` is replaced by `recorded_discrepancy_bound_btc` = `{value, scope: "CONDITIONAL_ON_RECORDED_DISCREPANCY_ONLY: not a guarantee against stale, hidden or later-posted holdings"}` (U1).

**Author evidence:**
- **C suite: 30/30.** That is 28 plus G1 and G2; C2 was extended.
- **Mutations:** Oa (PRE_START eligibility removed) → G1, Ob (closure D11R check removed) → C2, Oc (Step F marker D11R check removed) → G2. Each was detected and restored byte-identical.
- **Final required run** (author), once, from a clean worktree of `cb8cdb4`; the tree was clean afterwards:

| Stage | Result | Log SHA-256 |
| --- | --- | --- |
| intraday | 415 OK | `21cd60d09e1c41c063b638b920ef8e92a34ad4a41edb8b4e086fd7bd5c62caf7` |
| legacy | 214 OK | `f17ffef6626fc3cb7b1363314f0077f5d8ce3e269ac43969dcdf80d2a658851a` |
| N-1/N-3 | 7 OK | `6853a1d5dff4e3f84ee6391f923a514f613a9021603c69b6f8f2336734d4e16a` |
| N-2 | 3 OK | `ab5210b44cc01827b9a3677876ccfdf6679d21b7fdbdc075b349a0c85e6693a8` |
| parity | 16 + 12 OK | `62fec5d52f5c1f9f49359affc651db0dec41816bdc27db9e45fd46e9ca0effa2` |
| G | 6 OK | `ad6f50518db3bdb399922279c14f90b46b2b67748a73eead7d5b5aa6b00c1f17` |
| GPT probe | 3 OK | `ae4b7f12881060b85ea6e08780f09424075f1266580ba0fc6971dfe46ac3694f` |
| A | 21 OK | `ce7dc582ddf34d10920ff20ead1e321befe972c58153e11f423aad1d513e5af5` |
| B | 17 OK | `7e7c5e7b098bcde1ee2386600a645ec7defc376fd855ea084ffcbd21c5296d1a` |
| **C** | **30 OK** | `4d4842714c3b00ca99388130fbb3d5bc745fb89067126adf6a062d9bf8fecf6c` |

## Venue evidence investigation (public primary documentation only)

**Documented facts (Alpaca docs, read 2026-12-05):**
- Crypto fees page (https://docs.alpaca.markets/us/docs/crypto-fees):
  - The fee is charged on the credited asset per trade: BUY of BTC/USD in BTC, SELL in USD.
  - Fees are "calculated and posted end of day"; a same-day query "might not get results". Real-time posting is announced only as a future update.
  - Fees are retrieved by Activities API `CFEE` / `FEE`.
  - The example CFEE object has `id`, `activity_type`, `date`, `net_amount`, `description`, `symbol`, `qty` (negative), `price` and `status`.
- Account activities page (https://docs.alpaca.markets/us/docs/account-activities):
  - The FILL object has `order_id`, `qty`, `cum_qty`, `leaves_qty`, `price`, `side`, `symbol`, `transaction_time` and `id`. It has **no fee field**.
  - Non-trade activities (CFEE / FEE) have **no order or fill identifier**. The page states nothing about posting time.
- Positions reference (https://docs.alpaca.markets/reference/getallopenpositions): the position schema is not documented there. Nothing is said about crypto fees or when `qty` changes.

**Account-specific evidence:** none available to me.
- The accepted D11R evidence predates any fill (flat).
- I know of no retained, authorized record of a filled BTC/USD order on this account.
- No account query was authorized or made.

**Assumptions (not relied on):**
- That the paper position reflects the BTC fee intraday. This rests only on a community forum reply, not documentation.
- The CFEE aggregation granularity (per trade or per day).
- That `qty` × `price` maps to a single fill.

**Conclusion.** Timely, **independently sourced** evidence of net sellable BTC, or of an attributable debit with source, denomination, timing and linkage, **is not established** before exit for this paper account:
- the only intraday holding source is `/v2/positions`, a single source;
- fills are gross;
- fee records post at end of day and carry no fill or order linkage.

**FD-C-6 remains OPEN.** This is not waived and not converted to acknowledgement.

**Precise missing evidence (any one would close it):**
- **(i)** Written Alpaca documentation or support statement that paper crypto BUY fees reduce `/v2/positions` `qty` at fill time, plus a venue field linking the debit to the order.
- **(ii)** Real-time CFEE posting that carries `order_id`.
- **(iii)** An authorized retained observation of a prior filled order on this account, showing position versus fill versus CFEE over time.

## Founder policy alternatives (one must be chosen explicitly; none is implemented as a default)

- **P-A — bounded execution experiment.**
  - Explicitly amend FD-C-6 for the **first trade only**: the venue-reported position is the sole exit basis.
  - Expected outcome: `EXITED_PENDING_ATTRIBUTION`, uncertified. A possible residual is reported conditionally.
  - Mission certification stays gated by FD-C-3. The candidate already behaves this way.
- **P-B — evidence first.** Separately authorize written Alpaca support outreach for (i) or (ii). Entry stays held until the answer arrives.
- **P-C — P-A plus post-trade attribution.**
  - After P-A, a separately released GET-only CFEE read the next day.
  - It attributes by date, symbol, denomination and sign, under a **founder-adopted mapping rule**, because the venue gives no linkage. It is valid only if exactly one BUY and one SELL occurred that day.
  - Certification would remain qualified as "rule-mapped, not venue-linked" unless FD-C-3 is amended.
- **P-D — hold entry.** Keep the hold until (i), (ii) or (iii) exists. No first trade.

**My assessment:** P-C is the smallest path to a first trade that keeps every claim honest. P-B is the evidence-first alternative.

## Unresolved dependencies

- The FD-C-6 decision (P-A to P-D).
- The FD-C-3 certification path (a CFEE read release and a mapping rule).
- **X2:** live balances must still reproduce `700c4ad…`.
- An independent acceptance basis while Codex is in reserve. GPT is to propose one.

D15R, Step F and D13 remain HOLD.
