# OFC-084 Codex return

Activation NONE. Dispatch index and OFC-084 inspected at
12238e6e7409e58db6dd8d9fe297a8a9b8b51b21 on gpt/strategic-dispatches.
Candidate parent 0dc513e4ab21937aec92ddec6027b7d6dc8ccc7f. This return
supersedes the corresponding revocation and transport-evidence portions of
the OFC-083 offline contract.

| Finding | Disposition |
| --- | --- |
| G-P3-01 | Operational blocker remains. Exclusive lock, disk-view check and durable claim cover one retained journal. Cross-root and rollback protection require the trusted private account authority domain. |
| G-P3-02 | Offline scope addressed. The fixture revocation source returns False (none), ENTRY (block BUY, preserve EXIT), or True (block both). Unavailable/invalid is latched as ALL. ENTRY can escalate to ALL and cannot return to NONE. |
| G-P3-03 | Offline scope addressed with a limitation. Separate transport observations record the sampled gate UTC, quote timestamp, session state or refusal, and outcomes. The verifier recomputes expiry, quote age and intent-to-send checks and validates successful session inputs against the signed grant. It reports missing observations as NOT_OBSERVED. Fixture revocation checks are recorded observations. The observation is appended after the synthetic transport returns; a crash before append leaves the gate unproven. The durable intent still exists. The gate audit is not a broker outcome. |
| G-P3-04 | Offline scope addressed. Controlled fixtures advance UTC with monotonic frozen and advance monotonic with UTC frozen. Both verify the respective refusal or timing boundary. |
| G-P3-05 | Operational blocker remains. Binding, pinned key and revocation inputs are fixture trust roots. This candidate does not authenticate observations from an operational host or provision an authority domain. |

Evidence exposure: Codex author inspected the index, dispatch, candidate source
and diff and executed the offline runs below. No independent reviewer results
are asserted. No external market or broker observation. Track A and Step F
remain separate and unchanged. P2's 25-minute threshold is incident reporting.

## Executable verification package

Use this commit's checkout or source archive, Python 3.12 and cryptography
50.0.0 available offline. From harness, with broker credentials absent:

    python -B -m unittest discover -s tests_i -p test_ofc083_session_authority.py
    python -B -m unittest discover -s tests_i
    python -B -m unittest discover -s tests
    python -I -B /path/to/ofc041_run06_closure_verifier_selftest.py /path/to/harness

Keep that self-test and its companion verifier together at source pin
5622777ae64c306da9ae6044c301d74f30a54ed1. The full regression includes the
targeted suite. The standalone closure self-test exercises the P2 path;
it does not independently verify P3 transport evidence.

Author results: targeted 12/12, intraday 388/388, legacy 214/214, standalone
P2 closure self-test 11/11. No operational P3 or P2 release. Next action:
GPT and Claude independently review and verify the exact offline candidate.
