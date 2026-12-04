# OFC-040 RECONSTITUTION — Claude non-author review of OFC-038

**OFC-038 REVIEW COMPLETE — READY FOR FOUNDER PARAMETER DECISION.** Activation NONE. Run 06 HOLD.

Reviewer: Claude (non-author). This is **not** independent verification. GPT's exact-pin execution and acceptance remain required. Model agreement is not verification. Date 2026-12-03.

## Pins inspected

| Item | Value | Result |
| --- | --- | --- |
| Checkpoint (OFC-039 Nightfall) | `02e1064278041998a9152cd7d99f31bfa27ff931` | present; this branch is based on it |
| OFC-038 candidate | `7ab41593bcc785a826603fb59e5d94ddfc3b741f` | present, single commit on parent `f0dd74c` |
| Candidate tree | `1c9d0bc61b0654e18d541ac9b58ef52a51bbde55` | matches `git rev-parse 7ab4159^{tree}` |
| Accepted implementation | `f0dd74c6d1404c7d9e1f70a7e3cc1c810c1b2263` | present |
| Diff scope | lifecycle.py, preflight.py, mode_a.py, ofc018_run03_evidence.py, test_ofc017_first_contact.py | 5 files, +123/−13 |

The Nightfall archive `Sentinel_EAR-7ab4159.zip` was **not** inspected by Claude. Archive and manifest verification belongs to GPT.

## Tests (Claude, Linux, offline, no credentials, from candidate `harness/`)

| Suite | Python 3.12 | Python 3.13 |
| --- | --- | --- |
| `tests_i -p test_ofc017_first_contact.py` | — | 15 OK |
| `tests_i` | 369 OK | 369 OK |
| `tests` | 214 OK | 214 OK |

The counts match the Codex AUTHOR report.

Additional property check: [`ofc040_headroom_property_check.py`](ofc040_headroom_property_check.py) (SHA-256 `4033a384afe6a8098fbb53802068a0e62e76e47d3d3d0234ed9a6438eef00fb3`). The script runs 240,000 checks over 5/10/20 bp, price ticks {0.01, 0.1, 1}, quantity ticks {1e-9, 1e-8, 1e-4} and bids $20k–$200k.

Result: **0 violations**. Whenever the send bid ≥ proposal bid × (1 − h), the pre-existing modeled post-fee EXIT-floor guard passes at the immutable quantity. The minimum effective headroom equals the selected h exactly: 5.00, 10.00 and 20.00 bp. The threshold is tight, not merely approximate.

## Focus areas

1. **Proposal-to-send sizing headroom — sound.** BUY sizing uses floor_to(bid × (1 − h) × (1 − 0.01)), then the smallest fee-adjusted on-grid quantity. Because exit_min is on the quantity grid and q ≥ exit_min / (1 − f), floor_to(q(1 − f)) ≥ exit_min holds. Since floor_to is monotone, the guard passes for any bid ≥ the sizing bid. Context for Run 05: on the prior Stage D fixture, old headroom was about $0.236 on a bid of about $59,333, roughly 0.04 bp, which is effectively zero by construction.
2. **Immutable approved quantities and prices — preserved.** `Proposal.body()` binds q, L, R, the proposal quote, bar and policy digest into `proposal_id`. That ID drives the approval token, and execute re-derives it. The request body is built from p.q and p.L and re-checked against R. The new test asserts the request sent at the boundary carries exactly (p.q, p.L).
3. **Fresh pre-send validation — preserved.** A fresh quote is fetched in `execute`. The new headroom refusal is **additional**, and the original modeled EXIT-floor check at the refreshed bid with 1% stress remains independent. A refusal produces zero SEND_INTENT and zero POST, and tests confirm this one tick below each boundary.
4. **R21 and R4 — unchanged.** This covers R21 on the decision bar, R4 freshness in `_rule_failures`, and the pre-send and in-transport `send_gate` freshness re-checks. R5, R6, R7, R8, R12, R19, R20 and the cost-basis floors are also unchanged.
5. **Digest binding.** When the field is omitted, the old digest and behavior are preserved. The three options give three distinct digests, and the round trip through preflight → mode_a loader → evidence checker is consistent. `bool`, float, `None`-substitution, out-of-set values and use without `OFC-014-B` are refused.

## Non-blocking corrections — recommended before the Run 06 pin

- **D-1 (approval screen, F02 / OFC-037 remedy).** The `terminal.py` [EXPIRY] line lists the R21 and R4 void conditions but not the new one. The screen should show the selected headroom and the exact void-if minimum send bid, proposal bid × (1 − h). The digest alone is not human-readable. This is display only and no gate reads it.
- **D-2 (refusal evidence).** `AUTHORIZATION_KILLED` records only `failures`. The refreshed quote that produced a pre-send refusal (bid, ask, t_ns) is not retained, which is exactly why the Run 05 move cannot be quantified. Adding it to the kill record means any Run 06 refusal is measurable. This is record only and no gate change.

Both are display/record-only. Folding them in before GPT's acceptance keeps the renewal to a single gate cycle. The founder may instead accept them as disclosed residuals.

Nits, no action needed: `HeadroomPolicy` defaults `proposal_bid_headroom_bps=0`, which its own `__post_init__` rejects. This is harmless because construction is always explicit. The headroom refusal is intentionally stricter than the old guard, so it can refuse a send that rounding slack alone would have allowed. Codex documented this as intended.

## Founder parameter decision (input, not adoption)

On the fixture, the extra reservation is $0.00 at 5 bp, $0.01 at 10 bp and $0.02 at 20 bp, against the $150 R7 cap. A larger h relaxes no other guard, and the BUY limit L stays fixed. Claude's recommendation is **20 bp**, on cost asymmetry for an operational test, **not** on any volatility estimate. None of the options is derived from the unretained Run 05 quote, and none guarantees a fill, sellability after a partial fill, or the venue rule.

## Shortest compliant Run 06 sequence

1. Codex lands D-1 and D-2 as a display/record-only follow-on commit, or the founder records them as residuals.
2. GPT independently verifies the exact pin (archive, manifest, suites, boundaries, digest tampering); Gemini returns its methodological scope review. Both returns are preserved before reconciliation.
3. The founder selects h in writing.
4. Renewed gates, each separately released: D11R with the option → independently verified Stage D → written D2R → D15R → Step F feasibility (`preflight check --minimum-profile OFC-014-B --proposal-bid-headroom-bps N`) → D13 → immediate pre-START.
5. Run 06 keeps the early-minute proposal timing and extends the historical guard to include verified Run 05.

No broker connectivity, orders, policy adoption, recovery or Run 06 release occurred. Standing constraints unchanged.
