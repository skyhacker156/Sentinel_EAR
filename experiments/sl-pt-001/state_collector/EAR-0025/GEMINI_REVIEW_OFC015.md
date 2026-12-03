# OFC-015 review package for Gemini

**Activation NONE. Proposal review only. Implementation and D13 HOLD.** Prepared by Codex as AUTHOR. This package contains the full OFC-014 proposal verbatim in Appendix A. Gemini can review this file without repository access by receiving its text through the founder. No credentials, account identifiers, private reports, or raw journals included.

## Evidence register and corrections

| Class | Evidence |
| --- | --- |
| OBSERVED-F, independently manifest-verified | Founder sanitized evidence commit `37d646aa618ed90be6e6c579999f5b1f45f20f4c`. Attempt 02 sole transmitted request was BTC/USD BUY limit IOC, quantity 0.000016803, limit 60118.31, at 2026-12-02T04:58:56.088Z. Outcome REJECTED_BY_VENUE_AFTER_TRANSMISSION. Venue response HTTP 403, code 40310000, message `cost basis must be >= minimal amount of order 10`. No acknowledgment, fill or ambiguity reported. Closure reported flat with no reconciliation failure. Codex checked the published hashes, while the founder ran the private-artifact checks. |
| COMPUTED | Request quantity times limit is $1.01016796293, approximately $1.01. This corrects the earlier $1.50–$1 estimate. R20 is a realized-loss stop. The $15 threshold does not cap entry notional. |
| DOCUMENTED | Alpaca public Crypto Spot Trading documentation distinguishes asset quantity minimum and precision and describes fees on the received asset and end-of-day posting. This does not establish account-specific Paper BUY and EXIT cost-basis rules. |
| INFERRED / UNVERIFIED | Whether the observed 10 applies generally, applies to EXIT, uses submitted limit as price basis, or admits a below-minimum close-out. Live fee rounding/posting and partial-residual handling also remain unverified. |
| PROPOSED / COMPUTED | Path B assumes $10.03 each way, a 1% adverse bid scenario at entry and a 0.25% BTC fee. The fixture gives 0.000169280 BTC BUY, 0.000168856 BTC modeled EXIT and $10.21 reservation. This is conditional arithmetic, not observed venue behavior. |

Evidence pins: correction `7c89d37eccc1d77e2b6e31be77224261abcf23bf`, rolling handoff `11875afa460cf8f0dad9da3186d72b5ac4c36f91`, accepted source `1f157ece60dc231979ee00f596b97c7dc17f2cc7`. The exact wording of Gemini's prior D-OFC014-01 through D-OFC014-03 was not supplied in this dispatch. Gemini should quote or restate its own finding before assigning a disposition to each ID.

## Relevant policy definitions

- **R6 / R7:** reserve the exact request-derived, fee-adjusted amount rounded up to cents. It must fit available cash and the per-BUY cap `min($150, 5% of frozen verified equity)`.
- **R8:** BTC marked at the current bid plus proposed BUY notional must fit `min($300, 10% of frozen verified equity)`.
- **R12:** broker/ledger equity at entry must meet the frozen 90%-of-verified-equity gate, $2,700 at the previous $3,000 input.
- **R20 Option B:** stop new BUYs when realized P&L in the rolling 24-hour window is at or below negative `min($15, 3% of frozen verified equity)`. It does not constrain risk-reducing EXITs.
- **R9/R10/R15:** EXIT must fit sellable BTC on the quantity grid. Both sides must meet asset minimum and increments. EXIT must have sellable exposure. Preserve fresh data, authority and the original proposal-specific typed approval. Venue cost-basis assumptions are separate from raw asset metadata.
- **Closure:** first-round operational success requires independently reconstructible execution and exact flatness. Dust, disputed fee posting, open exposure and unknown outcomes retain their own status. A zero-intent, no-entry, rejected or incomplete run does not count as a round trip.

## Bounded implementation specification, pending pathway selection

1. **Policy contract.** Freeze source class, separate side floors and price basis, modeled adverse bid fraction, and fee/rounding assumptions affecting admission in the canonical digest. Reject missing or invalid values for the corrected Mode A path. Preserve exact original venue metadata and existing caps. Path A uses confirmed side terms. Path B uses explicitly adopted assumptions and requires a founder-approved residual handling scope. No code or policy change before review and pathway selection.
2. **CX-08.** From a fresh BTC/USD quote, round BUY limit up and stressed exit reference down on the price grid. Compute the smallest grid-aligned quantity satisfying asset minimum, BUY floor, and modeled post-fee EXIT eligibility. Reject if a cash, exposure or equity gate fails. At approval/send preserve the immutable quantity and limit, reevaluate cost-basis and applicable fresh-reference feasibility, and refuse stale, incompatible, or over-limit terms without POST. At EXIT use only the verified broker-eligible quantity rounded down, with current limit and the applicable rule. Neither side may substitute a new proposal without fresh manual approval.
3. **Partial fills and residuals.** A full fill passes only the stated model. A partial BUY can fall below the EXIT cost-basis or asset threshold. A partial EXIT, fee rounding, or delayed fee debit can leave residual BTC. A price move beyond the stress may invalidate a previously feasible EXIT. Reconstruct terminal cumulative fills and current broker sellable balance. If there is no eligible EXIT, preserve exposure, block all new BUYs, and invoke only separately authorized recovery. No automatic top-up, forced trade, write-off, or exact-flat status. Without a reviewed residual response that the founder accepts, Path B remains HOLD.
4. **CX-09.** An acknowledged nonterminal order must be resolved through bounded GET-only polling of its existing COID or an independently demonstrated separately released recovery procedure. Record exhaustion as unresolved, retain reservations, never resend, and block entry. Preserve distinctions between definitive no-send, venue rejection, acknowledged open, terminal partial fill, and ambiguous acknowledgment.
5. **Acceptance.** Reproduce the exact arithmetic fixture and test one-tick boundaries on both legs, fee-rounding divergence, partial BUY/EXIT, below-floor residuals, cash/R7/R8/R12/R20, stale input, zero POST on refusal, persistent and resolving OPEN, no resend, and independent approval per leg. Run pinned legacy and intraday regression suites plus targeted candidate tests. Author results stay AUTHOR. Claude or another non-author must independently review the eventual pin and results. Founder must separately select the pathway and release each renewed gate before any execution.

## Gemini decision requested

For D-OFC014-01 through D-OFC014-03, state the finding, evidence inspected, what the actual proposal resolves, and what remains blocking. Specifically challenge the single rejection inference, two-sided stress/fee model and unsupported EXIT rule, residual recovery, and the distinction between proposal acceptance, implementation acceptance, and execution authority. Return **METHODOLOGICALLY ACCEPTABLE WITH STATED CONDITIONS** or **HOLD**, with specific deficiencies and exact evidence exposure.

## Appendix A — exact OFC-014 proposal

# OFC-014 venue minimum correction proposal

**CORRECTION PROPOSAL READY for independent review. Activation NONE. D13 HOLD.** Codex AUTHOR. Implementation baseline 1f157ece60dc231979ee00f596b97c7dc17f2cc7. This proposes changes only. The adopted policy and implementation have not changed.

## Evidence and choice

- OBSERVED in the founder's preserved return, independently manifest-verified: commit 37d646aa618ed90be6e6c579999f5b1f45f20f4c. One BTC/USD Paper BUY limit IOC of 0.000016803 BTC at 60118.31 received HTTP 403 / 40310000 citing 10. Zero fills and flat closure were founder observations.
- DOCUMENTED: [Alpaca Crypto Spot Trading](https://docs.alpaca.markets/us/docs/crypto-trading) describes separate asset quantity minimum and precision metadata, fees on the received asset and end-of-day fee posting. No account-specific Paper BUY/EXIT cost-basis schedule was established from that source.
- **A, preferred:** obtain the account-specific BUY and EXIT floors, cost-basis price, fee rounding/posting, and residual-close terms using the support inquiry in the source handoff 47f01c2712c33d4ccef9e14320e32ccbf4856240. Use confirmed separate side rules where available. No test orders.
- **B, bounded alternative:** if clarification remains unavailable, propose a **$10.03 operational floor on each side**, using submitted limit × quantity, and a BUY admission scenario with EXIT limit 1% below the contemporaneous bid. The 0.3% notional margin and 1% bid stress are Codex-selected review inputs, not venue rules or statistically validated buffers. $10 is supported by one BUY rejection only; the analogous EXIT floor, price basis and exact account-specific rules are UNVERIFIED. If the founder and independent reviewers accept that uncertainty, allow the procedure to fail closed on rejection and preserve any open exposure. No claim this bound dominates an unknown venue rule. If no bounded residual recovery is acceptable, HOLD under B.

## Minimum practical size under the stated model

Use exact rationals. Let Q be the quantity increment, M the asset minimum, B and E the approved BUY and EXIT cost-basis floors, Lb the tick-rounded BUY limit, Le the positive tick-rounded-down stressed bid, and f the conservative modeled fraction of BTC withheld from a BUY. Round required EXIT quantity up: qe = ceil_Q(max(M, E/Le)). The smallest modeled BUY is max(ceil_Q(max(M, B/Lb)), ceil_Q(qe/(1-f))). This assumes the fee model, no additional fee rounding beyond the modeled net and quantity grid, and a full fill. If the venue rounds fees upward, use the worst supported rounding rule in the inequality and verify the previous quantity tick fails. At actual EXIT use verified available BTC rounded down, current marketable limit, and the actual eligibility check.

COMPUTED example from a historical BUY limit of 60118.31 and a synthetic reference bid of 60000, with Le = 59400, Q = 1e-9, M = 0.00001676, and f = 0.0025: BUY **0.000169280 BTC**, modeled on-grid EXIT **0.000168856 BTC**, BUY reservation **$10.21**. The preceding BUY tick fails the modeled EXIT floor. These numbers are fixtures, not an order ticket or a guarantee of exit. A partial BUY can leave no eligible EXIT. A partial EXIT or delayed fee posting can leave residual exposure. Record actual fills, broker quantity and fees, keep unresolved reservations held and require separately scoped recovery. No automatic top-up and no exact-flat claim for any residual.

## Smallest implementation and policy scope

- **CX-08 is necessary for this candidate.** Bind the approved per-side floors, calculation basis and admission assumptions to the digest. Leave raw venue metadata intact. Mode A proposes the smallest feasible on-grid quantity under the formula. Recheck the actual immutable request's size, price, cost basis and existing authority before transmission. Reject stale inputs or an infeasible size, with zero POST. Preserve R7 $150, R8 $300, R12 $2700 for the prior equity input, and R20 Option B $15 for that input. Renewal uses the existing verified-equity formulas, without relaxing any gate. Keep account continuity, flat-only entry, fresh data, individual tokens and a single governed round trip.
- **CX-09 is a closure requirement if the procedure must handle an acknowledged OPEN order in the same invocation.** The pinned runner performs a first read but only loops SETTLING. Prefer a bounded GET-only recheck for the same COID. Stop on limit, preserve unresolved state and block new entries. An independently verified, separately released recovery procedure that demonstrably handles OPEN and partial exposure can satisfy this requirement without an in-run change. Until one of those paths is verified, HOLD execution. Never resend an uncertain request.
- Before D13 require signed D2 on the renewed digest, D15 rehearsal on that digest, independent acceptance and a separately released fresh feasibility read. Repeat feasibility before START and use the actual displayed proposal and individual token for each leg. No stage acquires authority from this proposal.

## Exact offline founder verification (PowerShell 5.1)

Paste this block. It uses only the Python standard library, reads no account or broker state, and does not change the checkout. It verifies the arithmetic specification only. Expected final line: `PASS proposal arithmetic | BUY 0.000169280 BTC | modeled EXIT 0.000168856 BTC | reserve USD 10.21`.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $Code = @'
from fractions import Fraction as F
from math import ceil, floor

step = F("0.000000001")
asset_min = F("0.00001676")
keep = 1 - F("0.0025")
buy_limit = F("60118.31")
exit_limit_floor = floor(F("60000") * F("0.99") / step) * step
bound = F("10.03")

def up(value):
    return ceil(value / step) * step

def sellable(gross):
    return floor(gross * keep / step) * step

def eligible(qty, limit):
    return qty >= asset_min and qty % step == 0 and qty * limit >= bound

exit_qty = up(max(asset_min, bound / exit_limit_floor))
entry_qty = max(up(max(asset_min, bound / buy_limit)), up(exit_qty / keep))
reservation = F(ceil(entry_qty * buy_limit * (2 - keep) * 100), 100)
assert eligible(entry_qty, buy_limit)
assert eligible(sellable(entry_qty), exit_limit_floor)
assert not (eligible(entry_qty-step, buy_limit) and eligible(sellable(entry_qty-step), exit_limit_floor))
assert eligible(exit_qty, exit_limit_floor)
assert not eligible(exit_qty-step, exit_limit_floor)
assert eligible(F("0.001"), F("10030")) and not eligible(F("0.001"), F("10029.999999999"))
assert not eligible(sellable(entry_qty/2), exit_limit_floor)
assert not eligible(step, exit_limit_floor)
assert reservation <= 150 and entry_qty * buy_limit <= 300
assert F("0.000016803") * buy_limit < bound
print(f"PASS proposal arithmetic | BUY {float(entry_qty):.9f} BTC | modeled EXIT {float(sellable(entry_qty)):.9f} BTC | reserve USD {float(reservation):.2f}")
'@
    $Code | py -3.12 -I -B -
    if ($LASTEXITCODE -ne 0) { throw 'STOP: arithmetic verification failed.' }
}
```

Codex executed the Python body successfully. PowerShell wrapper is statically reviewed and has not been run on Windows. These are AUTHOR checks of the spec. Engine integration cases required before release: verify refusal one tick below each floor and at stale/send boundaries, cent reservation and R7/R8/R12/R20 rejections, partial BUY and EXIT with below-floor residue, fee divergence and off-grid holdings, one acknowledged OPEN that resolves and one that persists, no duplicate POST, no unauthorized BUY or EXIT, and no exact-flat result with residual exposure. Run pinned legacy, intraday and targeted suites on the reviewed candidate. Exact implementation-pin verification commands must be issued with that candidate.

## Review routing

Gemini receives this exact published commit through the founder. Challenge evidence classification, both-side margin and price basis, full versus partial fill, residual recovery and the claim boundary. Return the disposition and inspected evidence. GPT adjudicates substantive disagreements. Claude, when available, independently reproduces the arithmetic and reviews the eventual patch, target tests and recovery behavior. Codex cannot provide independent acceptance of its own proposal or implementation. No broker contact, orders, policy adoption or branch changes to the implementation.
