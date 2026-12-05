# OFC-103 P2.1 offline author candidate

Activation NONE. Exact parent P2 ac66815bfd0bbabfdb71e8e62ded82db88502a6d,
tree 20a9b4007b95ec85dda1612abcf844608ffa4aa8. Read the GPT index, OFC-103 and
FD-102B (4ec37ae99eee27308385da63e5863dfbf10c7ff0), FD-102A
(774197c9c8690e4a4a8d26ea5e2c1b2d468beeb3), consolidated spec
(97991511451a9bc761a44242e3e2427361efd5e4) and founder-relayed Gemini
(c59bc2435ba70f85b118788ccc2c5f2f21ff5168).

## Diff and matrix

| Files | Implemented or exercised |
| --- | --- |
| harness/sl_pt_001i/p21.py | Seven fixed adopted parameters, observation separate from policy hash, feasibility fixtures, exact equity/increments, inclusive bound and positive-only entry predicate, manually approved EXIT excursion, residual taxonomy. Only ordinary synthetic StubBroker execution. |
| harness/sl_pt_001i/lifecycle.py and operational.py | Proposal and intent evidence hooks, R9/R10/R15 use current metadata, prospective sizing and kill evidence use the strict modeled bound, position and closure observations distinguish unknown inventory eligibility. Preserve P2 defaults. |
| harness/sl_pt_001i/p21_evidence.py | Offline schema-specific audit reconstructs policy and raw observation hashes, exact BUY sizing and feasibility caps, approval-to-intent request binding, and wire timing. |
| harness/tests_i/test_ofc103_p21.py | Venue-acceptable policy-invalid BUY, positive-only and inclusive edge, changing observed minimum with stable digest, exact increments/equity, EXIT excursion, partial residual/no reentry, deadline clipping and late response, independent clocks, stale metadata versus stale quote, R21, wire NOT_SENT, and observation tamper or missing gate. |

## Author verification

Linux/Python 3.12, synthetic broker and credentials absent. From harness:

    python -B -m unittest discover -s tests_i -p test_ofc103_p21.py -v
    python -B -m unittest discover -s tests_i
    python -B -m unittest discover -s tests
    python -I -B /path/to/ofc041_run06_closure_verifier_selftest.py /path/to/candidate/harness

15/15 targeted; 391/391 intraday including targeted; 214/214 legacy;
11/11 pinned standalone P2 closure self-tests. Existing ResourceWarnings
were nonfatal. The P2 closure suite is not P2.1 closure verification.

P2.1 audit command: python -B -m sl_pt_001i.p21_evidence <journal.jsonl>
<raw_asset_directory>. Raw fixture bytes are named by SHA-256 with .json
extension. Missing wire evidence remains unresolved. The fixture callbacks
and tests provide the raw bytes; this entry point does not contact any API.
Standalone P2 verifier and companion remain at 5622777ae64c306da9ae6044c301d74f30a54ed1.

## Remaining deficiencies

Full C8 remains open: Claude's separate engine-route reconstruction,
publication-grade P2.1 Stage D/export compatibility and end-to-end P2.1
closure verification over a complete persisted artifact set with terminal
outcome reconciliation. Legacy evidence readers are unchanged, and the new
schema-specific audit is limited to the evidence described above. GPT and
Claude can review this exact offline pin independently.

The fixture provider receives the clipped total deadline. Late responses are
rejected after return. A future real provider must implement cancellable
total I/O, and fixture binding is not operational account/provenance
attestation. No operational CLI, adoption, broker connectivity, orders,
recovery, deployment or release. Existing P2 remains HOLD and P3 offline.
