# OFC-089 Codex return

Activation NONE. Read GPT's active OFC-089 and coordination index. Reviewed the
founder-relayed Gemini acknowledgment at ac7766b7799fdd8346d37418d4f0fa698572a258.
Track A remains at its separately governed gates. Codex's full Stage D
reconstruction at 44f7b487fe6db350904c554e170c4ddf49eacfd7 attributed the digest
change to the published minimum-order-size field. The venue explanation in
Gemini's note is contextual and was not used to derive or verify the policy.

## Track B

Parent a462f6f620af634628d81522f73741465481cc84. GPT and Claude independently
executed that prior pin as reported in OFC-089; Codex was its author. The
current candidate changes only the offline session evidence reconstruction,
its targeted tests and this return.

- T-1: a refused gate or NOT_SENT cannot coexist with ACK, fills, or other
  submission outcomes under the same intent. A refused gate is checked
  against its durable refusal record.
- T-2: missing gate plus observed submission outcome is marked
  UNRESOLVED_MISSING_GATE. It never counts as a passing gate. A standalone
  durable intent without gate or outcome remains NOT_OBSERVED.
- Ordering: validate durable intent before outcome, gate before venue
  evidence, acknowledgement or resolution before fill and terminal, and
  reject contradictory or duplicate terminal evidence. Transport ambiguity
  and NOT_SENT can be recorded before the final gate observation by the
  existing transport exception path.
- Synthetic fixture cases include lost and accepted acknowledgements,
  definitive rejection, pre-wire refusal, missing gate, and re-chained
  contradictory or reordered records. The patch does not modify sends or
  the existing P2 lifecycle.
- D-C1 is closed in substance within offline scope. Cross-root replay,
  rollback protection and trusted operational inputs remain blockers.
  Claim-origin time budgets constrain submissions, not actual flatness.

## Reproduction

Run from harness with credentials absent, Python 3.12 and cryptography 50.0.0:

    python -B -m unittest discover -s tests_i -p test_ofc083_session_authority.py
    python -B -m unittest discover -s tests_i
    python -B -m unittest discover -s tests
    python -I -B /path/to/ofc041_run06_closure_verifier_selftest.py /path/to/harness

Keep the standalone verifier and its self-test together outside the candidate,
pinned to 5622777ae64c306da9ae6044c301d74f30a54ed1. That self-test is P2
coverage. Codex author checks: targeted 18/18, intraday 394/394 including
targeted, legacy 214/214 and standalone P2 closure self-test 11/11.
Nonauthor verification of this candidate is pending. No market or broker
connectivity, policy adoption or release.
