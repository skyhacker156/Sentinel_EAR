# FD-098 — Narrow P2.1 specification and acceptance matrix

**Specification only. Activation NONE. Track A HOLD.**

GPT's coordination index, OFC-098 and FD-098 authorize specification and
test-matrix development. Baseline P2 is
`ac66815bfd0bbabfdb71e8e62ded82db88502a6d` with tree
`20a9b4007b95ec85dda1612abcf844608ffa4aa8`. Codex inspected the pinned
lifecycle, ledger and preflight sources, Gemini's relayed review at
`5123384114580063c975e7dcd57810b7136f598d`, and the founder decision. No
private Step F bytes or replay logs were inspected and no tests were executed
for this specification. The reported Step F refusal is preserved. Consumed
releases stay consumed. P3 and LEAN are outside this amendment.

## 1. Founder decision surface

P2.1 makes only the BTC/USD observed minimum quantity dynamic. In a new
policy schema, replace the single frozen min_order_size with a closed
founder-approved range `[Q_lo,Q_hi]`, where `0 < Q_lo <= Q_hi`. Add a
schema identifier and a separately approved metadata maximum age
`T_meta > 0`. Adopt neither the numerical envelope nor age here. This
proposal uses a one-quantity-grid-point margin above the envelope ceiling in
the full-fill EXIT model. It does not impose that margin on actual EXITs.
Existing fee, stress, headroom, floors, risk caps, instrument, IOC semantics
and individual proposal approval remain exact. The $10.21 reservation is
an outcome from prior inputs. It creates no new cap.

Keep the original frozen equity provenance, price increment, quantity
increment and other exact fields. At D11R and feasibility, derive the
non-minimum policy fields through the same pinned account/asset route and
require exact equality with the adopted fields. An equity-derived policy
field change requires full Stage D and separate readoption. During an
admitted round trip, apply the existing live equity and exposure checks
against the frozen thresholds. Do not re-freeze equity after a fill.
A changed live quantity or price increment, asset identity, currency pair,
class, fractionability, active/tradable eligibility or account binding
stops the path. No field besides the observed minimum gets an envelope.

## 2. Exact arithmetic and residual classification

Use exact rational/decimal arithmetic, no binary floats. Let dq and dp be
the fixed positive BTC quantity and USD price increments. Preserve the
baseline zero-origin grids. Define ceil_grid(x,d) = ceil(x/d)*d and
floor_grid(x,d) = floor(x/d)*d. Keep 20 bp headroom h, 1% modeled EXIT stress
s, 0.25% modeled fee f, existing BUY and EXIT notional floors F_buy and
F_exit, and the reservation rounding rule from P2.

Given a fresh validated proposal bid B and ask A, compute:

    L_buy = ceil_grid(A, dp)
    B_min = B * (1-h)
    L_stress = floor_grid(B_min*(1-s), dp)
    Q_strict = floor_grid(Q_hi, dq) + dq
    Q_exit_needed = max(Q_strict, ceil_grid(F_exit/L_stress, dq))
    Q_buy = ceil_grid(max(Q_hi, F_buy/L_buy, Q_exit_needed/(1-f)), dq)
    Q_net_modeled = floor_grid(Q_buy*(1-f), dq)
    Reservation = ceil_cent(Q_buy*L_buy*(1+f))

Refuse nonpositive or invalid inputs, including L_stress <= 0. Verify
Q_net_modeled >= Q_exit_needed and Q_net_modeled*L_stress >= F_exit. The
BUY candidate is chosen against the fixed upper envelope from inception.
An observed minimum moving within that envelope gives no basis to increase
the approved BUY. Apply cash availability, R7, R8, R12, R20 and every
existing entry, basis, freshness, execution and reconciliation safeguard
with no relaxation. An infeasible candidate stops before proposal approval.
At BUY send, retain the proposal bid headroom check; re-evaluate stressed
EXIT feasibility from the fresh bid and the same Q_hi using the immutable
BUY terms. No resize or top-up. This models a full fill; it supplies no
guarantee about a partial fill, future metadata, bid, or acceptance.

For actual EXIT, obtain authoritative settled available BTC with existing
reservations and fees reflected. Do not apply the modeled fee again to an
already net balance. Use `q = floor_grid(available_BTC,dq)` and
`L_exit = floor_grid(fresh_bid,dp)`. Require `q > 0`,
`q >= fresh_observed_min`, and `q*L_exit >= F_exit`; the exact terms then
need their own human approval. Under-threshold, unverified, stale,
out-of-envelope or rejected EXIT leaves a documented incident, blocks a new
BUY and grants no recovery. Preserve exact ledger inventory even when too
small to submit. Distinguish confirmed flat, unresolved, nonzero below the
quantity floor, nonzero below the notional floor and currently eligible
residual. A heuristic dust label must never drive order eligibility or
suppress residual reporting. A post-EXIT partial fill does not create a
second attempt.

## 3. Observation, authority and evidence

At D11R, Step F and pre-START validate the authenticated Paper asset result,
exact fields, metadata age and inclusive envelope before feasibility.
Neither a previous valid report nor an earlier valid observation substitutes
for a current one. At proposal creation obtain a new validated asset
observation, quote and completed bar. Retain separate receipt times for
these independent reads. At send obtain fresh metadata and retain the
existing fresh quote and R21 decision-bar checks. Use the same validation
for both legs. The send boundary repeats the age, approval expiry and
unchanged-order checks immediately before any request bytes. Do not silently
refresh on that boundary using stale evidence or alter approved terms. If a
valid in-envelope minimum changes but immutable terms still pass every
check, preserve both observations and permit normal manual approval to
remain effective. If metadata becomes invalid, mismatched or stale, refuse
with zero POST. Treat future receipt timestamps, backwards clocks, unknown
provenance and malformed or missing results as fail-closed. Measure age
from response receipt, with elapsed monotonic samples within an invocation
and UTC provenance for audit; a restart never inherits in-memory freshness.
Metadata observations are not atomic with the quote, bar or venue match.

Use the repository canonical UTF-8 JSON encoding with exact decimals and
timestamps represented as strings. Compute `H_policy` as SHA-256 of the
versioned adopted policy object. Do not include the runtime observed
minimum. Compute `H_obs` as SHA-256 of a canonical observation envelope
that contains schema, source/endpoint, exact BTC/USD normalized fields,
receipt UTC, and SHA-256 of the original response bytes. Archive those
original bytes and authenticated provenance privately without credentials.
A hash proves retained bytes, not venue truth. Verify separately retained
market and account-observation inputs used by the decision under the
existing privacy rules.

Each proposal binds H_policy and proposal-time H_obs, market evidence
references, and exact side, instrument, limit, quantity, IOC and reservation.
The existing per-proposal manual approval binds that immutable proposal.
Send evidence binds the original proposal, approval, exact request and
both proposal-time and send-time observation hashes. Refusal records bind
the available hashes and exact reasons, with missing observations marked
unavailable instead of fabricated. The verifier must rebuild both hashes,
verify raw-byte links, repeat exact calculations, confirm freshness,
envelope and exact fields, and independently replay the decision. Preserve
uncertain transmission and reconciliation handling under the current
intent/order protocol.

## 4. Offline acceptance matrix

| Fixture | Required result |
| --- | --- |
| Reported small minimum drift inside an approved test envelope | Stable H_policy; changed H_obs; same quote gives same BUY terms and no risk increase. |
| Exactly Q_lo/Q_hi, one unit outside each, invalid/missing/future metadata | Inclusive edge passes only with all guards; outside or invalid stops, zero POST. |
| Price/quantity increments, equity-derived fields or eligibility change | Exact mismatch stops; no equivalence shortcut or automatic readoption. A normal in-run equity change uses the existing fixed thresholds. |
| Off-grid ask/bid, off-grid Q_hi, exact-grid Q_hi, previous BUY tick | Exact ceiling/floor as specified. Chosen BUY passes both EXIT gates; one tick lower fails at least one binding requirement in a boundary fixture. |
| Fee, stressed notional and exposure boundaries | Verify post-fee grid, equality at the notional floor, strict envelope margin for modeled sizing, nearest cent up, and refusals at cash/R7/R8/R12/R20 failure. |
| In-envelope proposal-to-send minimum change, unchanged valid request | Original approval stays bound to exact terms; proposal and send evidence retained; no automatic resize. |
| A new minimum invalidates an approved EXIT, or metadata expires after approval or during connect | Zero POST, recorded refusal, exact residual retained. R4/R21 failures still refuse independently. |
| Partial BUY, partial EXIT, quantity-eligible but notional-ineligible residual, and unconfirmed inventory | Reconciled available balance and fee handling, clear residual disposition, no top-up, re-entry, second EXIT or false flatness. |
| Stale/reused approval, changed quote/bar, send uncertainty or rejected order | Existing state machine preserved, no replay or resend, incident and reconciliation retained. |
| Corrupt/missing raw observation, changed timestamps, digest substitution or omitted send snapshot | Independent offline replay detects mismatch or marks evidence unresolved; no success inferred. |
| Legacy and P2 preservation | Exact prior pinned source and evidence retained; P2.1 has a new schema/digest and no implicit migration or previous release inheritance. |

## 5. Disposition

Ready for Claude's independent design challenge and GPT reconciliation. Obtain
a separate founder implementation decision and explicitly select Q_lo, Q_hi
and T_meta before adoption. Any implemented candidate needs an exact pin,
targeted and full offline regression, independent reconstruction and a fresh
authorized renewal sequence. Existing P2 stays on HOLD. No implementation,
numerical envelope, connectivity, orders, recovery, or operational release
was made by this return.
