# OFC-041 — Claude non-author review of Codex D-1/D-2

**FINAL RUN 06 CANDIDATE — READY FOR INDEPENDENT ACCEPTANCE.** Activation NONE. Run 06 HOLD. 20 bp proposed, not adopted.

This is a non-author review, not independent verification. GPT verifies the final pin once. Model agreement is not verification.

## Candidate

| Item | Value |
| --- | --- |
| Final candidate | `feed27281feeb524b082d7e1fba2af626c9a34d3` (branch `codex/ofc-041-final-run06`) |
| Tree | `4a9ce748666f0da507f6a5b9774bff2efe96a0ff` |
| Parent | `7ab41593bcc785a826603fb59e5d94ddfc3b741f` (single commit) |
| Scope | `lifecycle.py` (`_kill` and its two post-quote call sites only), `terminal.py`, `test_ofc017_first_contact.py`. +49/−5 |

The Codex archive, SHA-256 manifest and the verbatim Gemini OFC-040 return were **not present** on the branch at review time (`feed272` contains code only). Codex still owes these for GPT.

## Results against the published OFC-041 criteria

**D-1 — PASS.** A `[HEADROOM] N bp; minimum send bid X USD/BTC` line appears for BUY under `HeadroomPolicy` only. X = `pol.minimum_send_bid(q.bid)` with `q = p.quote`, so it is exactly the gate threshold. It is formatted with exact `S()`. Nothing is shown for EXIT or non-headroom policies. It is display only: no gate reads it. The test asserts the displayed value equals the threshold.

**D-2 — PASS.** The refreshed quote (bid, ask, t_ns), `checked_ns` and `max_quote_age_s` are recorded only when a quote exists: the post-quote rule-failure kill and the reservation-mismatch kill. Pre-quote kills and quote-unavailable kills record no quote. The applicable thresholds are recorded for First Contact BUY only when the authorization matches the proposal: `minimum_send_bid` under headroom, and `minimum_bid_for_modeled_exit` from the immutable net quantity. That threshold matches the one independently derived in the OFC-040 review. The test covers a refusal one tick below the 20 bp boundary.

**Eligibility unchanged — PASS.** `_rule_failures`, check order, the failure list, the `KILLED` transition, the raised `GovernanceRefusal`, `Proposal.body`/`proposal_id`/approval token, `Policy.digest`, sizing, the request body and R21/R4/R5–R8/R12/R19/R20 are all untouched. Zero SEND_INTENT and zero POST on refusal are asserted. There are no new dependencies and no account identifiers in the evidence.

**Consumers:** the only other reader of `AUTHORIZATION_KILLED` in code is `test_ear0024_closure.py:258`, which matches on `auth_id` only. Adding keys is safe there, and historical journals are unchanged. The OFC-037-style offline verifiers outside the repository code should still be checked by GPT for exact-key assumptions.

## Tests (Claude, Linux, Python 3.12, offline, from `feed272` `harness/`)

- `tests_i -p test_ofc017_first_contact.py`: 16 OK (+1)
- `tests_i`: 370 OK
- `tests`: 214 OK
- `ofc040_headroom_property_check.py` against `feed272`: 240,000 checks, 0 violations; minimum effective headroom exactly 5.00/10.00/20.00 bp

## Non-blocking nits (no action required for Run 06)

- **N-1:** `_kill` builds the threshold evidence **after** `_transition(..., "KILLED")`. If `S(minimum_send_bid)` raised on a non-terminating rational, the authorization would be KILLED without an `AUTHORIZATION_KILLED` record, and a `ValueError` would surface instead of `GovernanceRefusal`. This is not reachable live: `LiveMarket.quote` parses exact venue decimal strings, a terminating bid × 998/1000 terminates, and the same `S()` in `render` would already have failed closed before approval. A later hardening could compute the evidence before the transition.
- **N-2:** Exact-match formatting is mixed: `str(Fraction)` for the quote and modeled-exit threshold versus `S()` for `minimum_send_bid`. This is intentional per the code comment and lossless either way.
- **N-3:** There is no explicit test that a pre-quote kill omits quote fields, or that the non-headroom screen is byte-identical. Both are evident from the guards, and existing terminal and closure tests pass.

## Run 06 pathway

[`OFC-041_RUN06_RENEWAL_PATHWAY.md`](OFC-041_RUN06_RENEWAL_PATHWAY.md) applies unchanged. If and only if GPT accepts this exact pin, the E0 values are:

```
$Run06Pin  = 'feed27281feeb524b082d7e1fba2af626c9a34d3'
$Run06Tree = '4a9ce748666f0da507f6a5b9774bff2efe96a0ff'
```

At the BUY prompt the operator should see `[HEADROOM] 20 bp; minimum send bid …`. If it is absent, decline.

No broker connectivity, orders, policy adoption, recovery or Run 06 release.
