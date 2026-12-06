# OFC-216 — Claude return: RT02 nonmarketable-IOC send-validation assessment

**Type:** bounded offline design assessment. **No production edit, policy amendment, release, broker I/O, order,
credential or repricing/retry.** Activation NONE. Codex in reserve until a concrete candidate exists.

**Inspected pin:** `4e8a2d6d153d5aa8b44cdede4b50d090f7c18d94` (tree `952f2632…`), the RT02 candidate.
Line numbers below refer to `harness/sl_pt_001i/lifecycle.py` and `harness/sl_pt_001i/p21_paper.py` at that pin.

## 1. RT02 fixture (actual quotes)

| Item | Value |
|---|---|
| Proposal quote | bid 43706.48 / ask 43715.16 |
| BUY limit L0 = ceil_to(ask, 0.01) | 43715.16 |
| Quantity q | 0.000232851 |
| Reservation R = ceil_cent(q·L·(1+f_res)), f_res = 0.0025 | 10.21 |
| Fresh send quote | bid 43706.70 / ask 43717.82 |
| Ask move between proposal and send | +2.66 USD = **+0.6085 bp** |
| Venue outcome | IOC BUY canceled, filled ZERO |

## 2. Root cause — why send revalidation allowed L < fresh ask

1. `marketable_limit` (l.166) makes the BUY limit equal to the **proposal-time** ask rounded up. `propose_entry`
   (l.206) fixes L, q and R once. Nothing re-derives L at send.
2. `_rule_failures` (l.681) re-runs against the fresh quote. None of its checks compare the BUY limit with the
   fresh ask:
   - R4 staleness only checks quote age.
   - R5 (l.694) is a symmetric ±1 % band around the fresh mid. 43715.16 is +0.0066 % from the fresh mid (43712.26), so it passes.
   - Increment checks pass.
   - The headroom check (l.703) compares the fresh **bid** with `minimum_send_bid` (20 bp adverse). It protects the
     exit, not entry marketability. The bid moved *up* 0.22, so it passes.
   - The stressed-exit, post-fee exit minimum and R6/R7/R8/R12/R19/R20 checks are size, cash and exit checks.
3. `send_gate` (l.800) re-checks clock, authorization expiry, quote staleness, delta_send and the metadata gates.
   It does not check marketability either.

**Conclusion.** The system validates that L is *reasonable* (inside the band and safe for exit). It never validates
that L is *marketable*. An IOC at a proposal-time ask is therefore nonmarketable whenever the ask ticks up at all
before arrival. RT02's +0.61 bp uptick was enough. That is consistent with RT01, where the IOC at 43274.92 also
canceled ZERO. Both attempts are evidence of this design gap, not of policy failure. The venue's behaviour matches
standard IOC semantics. I am not claiming any further causality, such as the venue's ask at arrival, which no
record shows.

## 3. Options

### Option A — fail-closed nonmarketability refusal (detection only)
- **Change.** Add a BUY rule: `quote.ask > p.L → "BUY limit below fresh ask (nonmarketable)"`. Put it in the P2.1
  paper engine's send-time failure set, alongside `_metadata_failures`, so lifecycle stays unchanged.
- **Effect.** Nothing is sent, and the refusal is journaled. The single entry is not consumed by a doomed order.
- **Limit.** It does **not** produce a fill. Under single entry with no automatic retry, RT02 would have ended
  `NO_ENTRY` (refused) instead of `NO_ENTRY` (canceled). It is more honest and saves a venue round trip, but it does
  not advance the first filled trade.

### Option B — bounded entry headroom h, plus the Option A guard (recommended)
- **Change.** At proposal, set `L = ceil_to(ask·(1+h), 0.01)` for BUY only, with h fixed and founder-chosen. Size q and
  compute R from that L, then apply the existing START cap. At send, keep Option A's guard as a fail-closed backstop.
  Both changes can sit in `P21PaperEngine` (`_proposal_inner`, l.368, plus the send failure set) and leave lifecycle
  alone.
- **Price paid.** A marketable limit order fills at the venue's available ask or better, never worse than L. So h is
  a *ceiling* on extra cost, not the expected cost. [Paper-venue price improvement is unverified for this account.]

RT02 figures (q = 0.000232851; fresh ask 43717.82; 1 % R5 band; START cap $15):

| h | L | Marketable vs fresh ask | R | Worst extra cost vs L0 | Distance from fresh mid | Notional |
|---|---|---|---|---|---|---|
| 0 (current) | 43715.16 | **no** | 10.21 | — | 0.007 % | 10.18 |
| 1 bp | 43719.54 | yes | 10.21 | $0.0010 | 0.017 % | 10.18 |
| 2 bp | 43723.91 | yes | 10.21 | $0.0020 | 0.027 % | 10.18 |
| **5 bp** | **43737.02** | **yes (≈8× the observed move)** | **10.21** | **$0.0051** | **0.057 %** | **10.18** |
| 10 bp | 43758.88 | yes | 10.22 | $0.0102 | 0.107 % | 10.19 |
| 20 bp | 43802.60 | yes | 10.23 | $0.0204 | 0.207 % | 10.20 |
| 50 bp | 43933.74 | yes | 10.26 | $0.0509 | 0.507 % | 10.23 |

- **Cap.** Every row from h = 0 to h = 50 bp stays below $15. The cap check (l.361) runs *after* L is widened, so it
  still binds whatever h is chosen.
- **R5.** The rule stays unchanged and still bounds h, because any h > ~1 % is refused.
- **Quantity.** `first_contact_quantity` (l.199) is driven by bid and exit minimum. A higher L slightly *lowers* the
  `buy_cost_floor/L` term, so q never rises because of h. R7 and R8 are unchanged in effect.
- **Residual risk.** If the ask moves by more than h before arrival, the IOC can still cancel. With the backstop, that
  is refused before send whenever the fresh quote already shows it. No retry is added either way.

## 4. Exit and fee implications

- **Same gap on exit.** The EXIT limit is `floor(bid)` from `propose_exit` (l.220). It has the mirror risk: a bid
  downtick before arrival cancels the IOC SELL.
- **Already mitigated.** `manual_exits` (l.935) re-proposes on a fresh bid inside the exit deadline, up to
  `MAX_EXIT_ATTEMPTS = 10` (l.932). It does this for an existing position under the already-authorized exit path,
  which is not a new entry. Exit liveness is therefore much better than entry liveness today.
- **Optional symmetric exit headroom** (`L = floor(bid·(1−h_x))`) would be a **separate** founder decision. It must
  stay inside the existing 20 bp `adverse_bid_fraction` and the modeled post-fee exit minimum. I do not recommend it
  for RT03. The retry loop already covers exit.
- **Fees.** At 25 bp (f_res), the fee on ≈$10.18 is ≈$0.025 per side. h = 5 bp adds at most $0.005, which is
  about 20 % of a single fee and 0.05 % of notional.
- **Certification.** Fee-evidence and certification limits are unchanged. FD-C-6 still requires positive
  `OP_FEE_EVIDENCE`, which has no writer. A filled RT03 would therefore close as an attributed-or-pending round
  trip, **not** a certified one. That is a pre-existing limit, unrelated to h.

## 5. Explicit founder decisions required

1. **Choose between A and B.** Recommendation: B with the A backstop, if the goal is the first filled trade.
2. **Choose the value of h.** Recommendation: 5 bp. An allowlist of {1, 2, 5, 10} bp would let any of these be chosen
   without design change.
3. **Decide where h lives.**
   - (i) A typed, bounded field `entry_limit_headroom_bps` in the **FD-D13S release record**. This adds no policy
     digest change: D2R `700c4ad4…` is preserved, and the value is journaled in P21_START_AUTHORITY.
   - (ii) An `EnvelopePolicy` field. That changes the D2R digest and requires re-adoption and a new X2 reproduction.
   - Recommendation: **(i)**.
4. **Grant a new experiment scope.** RT02's START authority is consumed. OFC-203 binds START to the OFC-197 manual
   predecessor and forbids chaining from a START closure. A third attempt (RT03) therefore needs an **explicit new
   predecessor rule**: for example, admit the RT02 NO_ENTRY closure `2f973d44…` as the authorized predecessor, or
   re-admit the OFC-197 binding for exactly one further experiment ID. No change is possible under the current
   authority.
5. **Renew P-A and Step F, and issue a new FD-D13S release** for the corrected pin. Full certification and the
   H = 300 s handoff are unchanged.

## 6. Exact changed surfaces (if B(i) is adopted)

| Surface | Change |
|---|---|
| `p21_paper.py` `_proposal_inner` / BUY path | Recompute L with h when `self.entry_headroom` is set; recompute q and R via the existing helpers; the existing cap runs after |
| `p21_paper.py` send failure set | BUY backstop: `quote.ask > p.L` → refusal, journaled `P21_PROPOSAL_REFUSED` |
| `p21_paper.py` `check_release` (D13S scope) | Typed field `entry_limit_headroom_bps ∈ {1,2,5,10}`; exact-keys preserved; recorded in P21_START_AUTHORITY |
| `p21_paper.py` predecessor constants | Only per decision 4 |
| ofc200 package / template / runbook | Re-pin to the successor SHA; add the headroom field to the template |
| `lifecycle.py`, policy, journal, binding, transport | **No change** |

Unaffected: the StubBroker guard, the manual D13 path, FD-C-4 deadlines, FD-C-5 handoff, FD-C-6, closure and latency,
the FD-2 registry, raw/projected eligibility, and the no-retry and no-chaining rules other than decision 4.

## 7. Minimal synthetic tests (offline, FakeAlpaca, actual RT02 fixture)

| ID | Setup | Expect |
|---|---|---|
| M1 | Proposal 43706.48/43715.16; send quote 43706.70/43717.82; h = 0 | Backstop refuses ("nonmarketable"); **no POST**; START consumed; NO_ENTRY closure verifies |
| M2 | Same fixture; h = 5 bp; venue ask 43717.82 | L = 43737.02, R = 10.21, POST once, fill at ≤ L (fake fills at 43717.82); entry→exit round trip; closure verifies |
| M3 | h = 5 bp; send ask 43740.00 (> L) | Refused pre-send; no POST |
| M4 | Cap control: max_buy_r below R(h) | Cap refusal after widening; no POST |
| M5 | Release field absent, or not in {1,2,5,10} | Release refused (exact keys / typed) |
| M6 | Manual D13 path with the same fixture | Byte-identical behaviour to 4e8a2d6 (h never applied) |
| M7 | Existing 31 + 11 suites | Unchanged pass |

Mutation controls: remove the backstop (M1 and M3 must fail); apply h to EXIT (M2's exit limit check must fail).
Author tests are not independent acceptance.

## 8. Bottom line

The defect is a **missing marketability invariant at send**, not a policy or venue failure. The smallest correction
that can actually produce a filled entry is **B(i)**: a release-scoped 5 bp entry headroom with a fail-closed
`ask > L` backstop. It leaves R at $10.21, stays well under the $15 cap and the 1 % band, adds at most $0.005, and
changes no policy digest. Nothing proceeds without founder decisions 1–5. Nothing was implemented.

