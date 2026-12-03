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
