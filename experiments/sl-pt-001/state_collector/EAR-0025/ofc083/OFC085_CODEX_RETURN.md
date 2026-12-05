# OFC-085 Codex return

Activation NONE. Read the GPT index and active dispatch at
bc8663acd919c88c7e4f835f423a594d50937702. This offline candidate extends
0cf2618ef7cb72e1cb01763beb6c1d1c0047c31d. Track A and LEAN are untouched.

- D-C1: the signed fixture grant replaces the shared elapsed field with
  entry_elapsed_s and exit_elapsed_s. Both start at the same one-time
  monotonic claim sample. The bounded EXIT budget must be at least as long
  as the entry budget. Neither is reset by fills, retries or restart. The
  per-leg signed UTC window applies independently. Full revocation and
  unavailable revocation continue to stop both legs. This limits submission
  authority and makes no assurance that a position will flatten.
- G-P3-03: the durable intent now contains the refreshed quote; the final
  transport observation carries the request hash and quote timestamp.
  Reconstruction checks the journal sequence, request and quote association,
  and ordering of the successful session sample relative to intent and final
  gate. It distinguishes explicitly observed refusal inputs from recomputed
  transport predicates. Missing observations remain NOT_OBSERVED. The
  observation still depends on the process returning from synthetic transport.
- Cross-root replay, rollback protection, and operational trust inputs stay
  open. No operational integration or claim that author checks are independent.

From harness, using Python 3.12 and cryptography 50.0.0, credentials absent:

    python -B -m unittest discover -s tests_i -p test_ofc083_session_authority.py
    python -B -m unittest discover -s tests_i
    python -B -m unittest discover -s tests
    python -I -B /path/to/ofc041_run06_closure_verifier_selftest.py /path/to/harness

The last command uses the companion pinned verifier outside the candidate
at 5622777ae64c306da9ae6044c301d74f30a54ed1 and exercises the P2 closure path.
Author checks: targeted 14/14, intraday 390/390 (includes the targeted tests),
legacy 214/214, P2 closure self-tests 11/11. Independent execution pending.
