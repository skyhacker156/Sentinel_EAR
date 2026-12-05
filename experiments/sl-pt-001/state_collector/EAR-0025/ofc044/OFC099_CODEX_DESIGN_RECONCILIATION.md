# OFC-099 Codex design reconciliation

Activation NONE. The GPT index still names OFC-098 as active. Read Claude's
design challenge at 30fd1823540f01634eeee4bbba87579e00ea244e and the Gemini
return relayed by the founder, preserved at 55bcdc489b9f00969a2d1dd5b70fdc828aa7d99b.
This records a proposed design decision and test additions against
71b794ed03b636d89fabd2fc871d5285e49eeb32. No implementation or test execution.

## C4: retain pre-send metadata validation

Illustrative only: proposal minimum is in the founder envelope, approved BUY
quantity is 0.000230 BTC, upper envelope bound is 0.000050 BTC, and fresh
pre-send minimum is 0.000060 BTC. The quantity clears the observed venue floor
but violates founder scope. Venue rejection therefore cannot substitute for
the client gate. A fixture broker willing to accept that quantity must
receive zero POSTs. Add this exact negative fixture. Apply both edges of the
closed envelope at proposal and pre-send, with other fields exact.

Perform the bounded metadata read before the final transport gate. Cap its
time budget to the remaining existing authorization and freshness budget;
if none remains, stop. A late or failed response gives no permission to
extend a deadline, and a late completion must be discarded. Refresh or
validate quote and bar under existing rules, then recheck applicable
metadata age, quote age, proposal authorization and send-intent interval at
the wire boundary. Record request/response monotonic timings and both
observation hashes. Fault inject delay, timeout, invalid response, changed
bar, and quote or metadata aging during connect. The passing test must use
an on-time observation; the late cases must produce zero POSTs. Nonatomic
reads and venue drift after the final check remain residual risks.

## Envelope and open inventory

Keep the explicit two-sided [Q_lo,Q_hi] from the specification. Q_lo is an
anomaly rail. Q_hi drives conservative full-fill sizing. Both values and
metadata freshness require separate founder selection. Show whether the
proposed strict envelope increment is dominated by the existing stressed
notional requirement: if Q_strict <= ceil_grid(F_exit/L_stress,dq), it does
not increase that EXIT sizing leg. Check the exact reservation and all caps
at each tested price; $10.21 is a historical modeled output, not a cap.

Use Q_hi only for conservative BUY sizing and its prospective EXIT check.
Use the fresh observed minimum for live order quantity checks, sellability,
residual/closure classification and actual EXIT construction. Nonzero
inventory always blocks a new BUY irrespective of dust label. A valid
settled residual below Q_hi can remain EXIT-eligible if inside-envelope
venue metadata and both live floors permit it. An out-of-envelope EXIT
preserves inventory and observations as an incident. No automatic alternate
order, recovery, top-up, or second submission.

## Evidence tools and disposition

Update the pinned offline feasibility checker to validate the schema and
envelope while comparing all other fields exactly. Update independent
arithmetic and Claude's engine-route Stage D tools to verify exact
policy/observation hashes and fresh sizing separately. Update the closure
verifier and fixtures for observed EXIT eligibility, both observation hashes,
and missing/refused outcomes; rerun the standalone self-test against the new
pin. Prior P2 verification remains historical evidence. Quantitative margins
and runtime limits are founder decisions; no implementation is authorized
by this synchronization. Ready for GPT reconciliation and Claude review of
the specification. Track A remains on HOLD. Track B has no new assignment.
