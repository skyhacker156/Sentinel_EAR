# OFC-083 P3 offline candidate contract

Activation NONE. Parent P2 ac66815bfd0bbabfdb71e8e62ded82db88502a6d,
tree 20a9b4007b95ec85dda1612abcf844608ffa4aa8. This candidate adds an offline
session path against the exact StubBroker type. The existing CLI remains
individual-authorization only. Neither operational P3 nor P2 execution is
released here.

## Authority and state

- The signer signs the domain-separated, canonical UTF-8 grant with Ed25519.
  Verify against an independently pinned public key. There is no key generator
  or signer in the runner. The test harness creates disposable fixture keys.
  P3 requires Python cryptography with Ed25519 and public_bytes_raw support.
- The signed grant binds a high-entropy unique session ID, implementation SHA,
  tree SHA, private account commitment, policy digest, original D11R report
  SHA-256, paper venue, BTC/USD, quantity cap for both legs and BUY reservation
  cap. Binding input and revocation status are trusted fixture observations in
  this implementation. Floating-point grants and noncanonical encodings are
  excluded by schema. The authority shape fixes one BUY and one EXIT allowance.
- Admission requires ordinary first-contact mode, active engine authority,
  flat resolved exposure, the signed entry window, and the shared exclusive
  journal lock. Compare the journal against disk and durably claim the ID once.
  A claimed session cannot resume after restart, even if no send occurred.
  This proof assumes the one retained journal and its existing lock. Cross-root
  or rollback protection needs the real private account authority boundary.
- Approved exact proposals use the same engine authorization record and send
  checks. The durable SEND_INTENT records the session ID and fingerprint in
  the same fsynced append that spends the allowance. No allowance refund on
  NOT_SENT, rejection or ambiguity. An EXIT requires the same session's
  terminal BUY fill plus P2's independently enforced sellable inventory cap.
  A lost acknowledgment is reconciled through existing state and cannot trigger
  resend. Ordinary P2 and incident handling retain their current behavior.
- The entry UTC window is half-open. A separate signed same-day EXIT expiry
  may extend beyond entry expiry for inventory reduction. Monotonic session
  time starts at claim and gates both legs. This gates submission rather than
  bounding actual inventory exposure. An unavailable revocation source, or
  revocation, stops both future sends and is latched in the run. The guard is
  consulted at authorization, before intent, and again in the transport gate.
  Revocation committed after the last check cannot undo an in-flight request.
  No automatic recovery. Reconciliation remains available and an unresolved
  position remains an incident. P2's 25-minute threshold remains reporting only.
- Session evidence contains the signed grant, public-key fingerprint,
  authorization identity, exact request, consumption, send-gate observations
  and closure records. reconstruct_intents checks journal chain, grant
  signature, proposal/authorization identities, submitted terms, quantity and
  reservation caps, leg windows and allowance uniqueness. It reconstructs
  intents, including NOT_SENT; the P2 lifecycle records establish outcomes.
  A real deployment must keep private binding metadata outside public exports.

## Verification and remaining integration

From harness, run:
- python -B -m unittest discover -s tests_i -p test_ofc083_session_authority.py
- python -B -m unittest discover -s tests_i
- python -B -m unittest discover -s tests

The paired fixture uses identical market and broker behavior for P2 and P3.
P2 uses the synthetic per-proposal callback, P3 consumes signed allowance.
Both complete one round trip in the fixture. This demonstrates a path and
supplies no statistical estimate of founder workload or latency improvement.
Independent comparison should pair the same valid, stale, delayed, partial,
revoked, ambiguous and restart traces and count prompts, proposal-to-send
latency, refusal reason, governance violations, closure and reconstructability.
Any unbound or duplicated intent is a failure regardless of latency.

Operational integration is outside this candidate. Before any operational P3
proposal, independently review how trusted implementation/account/report
observations and revocation are obtained, how the pinned key is provisioned,
and how the one authoritative journal is protected against rollback and root
changes. Verify the operational closure package against the session records.
Step F remains required pending equivalent observation coverage. Keep D11R,
policy adoption, feasibility and operational releases separate until their
replacement evidence and scope are accepted.

## Codex author verification

Linux, Python 3.12.16, cryptography 50.0.0. Targeted 9/9. Intraday 385/385
including the nine P3 tests. Legacy 214/214. The pinned P2 closure verifier
self-test passed 11/11 on the existing individual-authorization path. The
P3 intent reconstruction was exercised separately by its paired fixture.
Existing fixture ResourceWarnings remained nonfatal. These are author
results awaiting independent execution.
