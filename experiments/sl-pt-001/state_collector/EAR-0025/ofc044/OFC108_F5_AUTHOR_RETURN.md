# OFC-108 Codex author return

Candidate `0d6923d95a96b371e8dc38edd106cf784f15bf18`, tree `e80c4235f4702a9bc1d99e7ff784fa59c0b78397`, parent `a31158aeeb9a3de1407172273ea13c75c117037e`. Activation NONE. Track A HOLD.

After final reconciliation the engine samples UTC and monotonic time once, classifies the reconciled inventory once, and records that classification and snapshot. The persisted verifier is unchanged. Author execution only. D7/D8 still document accepted limitations. F-3 remains open. The separate F-3 design is at `3c3e7d335ea33c510ecd407f8dbaa362b454bec4`.

## Offline reproduction

From the control and candidate checkouts use their respective harness directories. Extract ofc107_claude_tools.zip and ofc105s_claude_f4_probes.zip under experiments/sl-pt-001/state_collector/EAR-0025 at Claude pin b069a0edc8e1fc2d9ada88b68ee93c5e58106d93. Set ORACLE_DIR and PROBE_DIR to the absolute extracted directories containing the Python files. On the parent run the R1 command below with the same PYTHONPATH. On the candidate run this script:

```sh
set -eu
: "${ORACLE_DIR:?set ORACLE_DIR to extracted OFC-107 tools}"
: "${PROBE_DIR:?set PROBE_DIR to extracted OFC-105S probes}"
export PYTHONPATH=".:tests_i:$PROBE_DIR"
python -VV
python -B -m unittest discover -s tests_i
python -B -m unittest discover -s tests
python -B -m unittest test_ofc103_p21
python -B "$ORACLE_DIR/ofc103_claude_adversarial_test.py"
python -B "$ORACLE_DIR/ofc105_claude_c8_adversarial_test.py"
python -B -m unittest -k F4Probe.test_D ofc105s_claude_f4_probe_test
python -B -m unittest -k F5Race.test_R1 ofc105s_claude_f4_probe_test
python -B "$ORACLE_DIR/ofc107_p21_closure_verifier_selftest.py"
python -I -B "$ORACLE_DIR/ofc041_run06_closure_verifier_selftest.py" .
```

## Parent R1 log

```text
F
======================================================================
FAIL: test_R1_honest_closure_at_quote_boundary_is_certifiable (ofc105s_claude_f4_probe_test.F5Race.test_R1_honest_closure_at_quote_boundary_is_certifiable)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/tmp/f5review/ofc105s_claude_f4_probes/ofc105s_claude_f4_probe_test.py", line 190, in test_R1_honest_closure_at_quote_boundary_is_certifiable
    self.assertEqual(refused, [], f"{len(refused)}/44 honest bundles refused")
AssertionError: Lists differ: [(-12, 'residual taxonomy contradicts reco[576 chars]ce')] != []

First list contains 10 additional elements.
First extra element 0:
(-12, 'residual taxonomy contradicts reconstructed evidence')

Diff is 658 characters long. Set self.maxDiff to None to see it. : 10/44 honest bundles refused

----------------------------------------------------------------------
Ran 1 test in 0.512s

FAILED (failures=1)
```

## Candidate log

```text
+ set -eu
+ : /tmp/f5review/ofc107_claude_tools
+ : /tmp/f5review/ofc105s_claude_f4_probes
+ export PYTHONPATH=.:tests_i:/tmp/f5review/ofc105s_claude_f4_probes
+ python -VV
Python 3.12.16 (main, Oct 26 2026, 14:08:45) [Clang 23.1.3 ]
+ python -B -m unittest discover -s tests_i
.................................................................../tmp/ofc108/harness/tests_i/test_ear0022_continuity.py:204: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/tmpi36r79pz/sl_pt_001i_state_paper/journal.jsonl' mode='r' encoding='utf-8'>
  blob = p if os.path.isdir(p) else p + open(p, encoding="utf-8").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
.............../tmp/ofc108/harness/tests_i/test_ear0024_closure.py:180: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/tmp11nqb1g1/r.json/registry/registry.json' mode='r' encoding='UTF-8'>
  self.assertIsNone(json.load(open(os.path.join(reg, "registry", "registry.json")))["paper"])   # nothing bound
ResourceWarning: Enable tracemalloc to get the object allocation traceback
......................./tmp/ofc108/harness/tests_i/test_ear0025_closure.py:216: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/tmpdsijmnef/sl_pt_001i_state_paper/journal.jsonl' mode='r' encoding='utf-8'>
  text = open(os.path.join(dp, fn), encoding="utf-8").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
.......................................................................................................................................................................................................................................................................................................
----------------------------------------------------------------------
Ran 400 tests in 12.332s

OK
+ python -B -m unittest discover -s tests
............................................................................................................../tmp/ofc108/harness/tests/test_evidence.py:108: ResourceWarning: unclosed file <_io.BufferedWriter name='/tmp/tmpkba2c18l/artifacts/ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'>
  open(os.path.join(root, "artifacts", h), "wb").write(b"tampered")
ResourceWarning: Enable tracemalloc to get the object allocation traceback
./tmp/ofc108/harness/tests/test_evidence.py:91: ResourceWarning: unclosed file <_io.BufferedWriter name='/tmp/tmpqevsxxcs/chain/events.jsonl'>
  open(p, "ab").write(b'{"x":1}\r\n')
ResourceWarning: Enable tracemalloc to get the object allocation traceback
./tmp/ofc108/harness/tests/test_evidence.py:81: ResourceWarning: unclosed file <_io.BufferedReader name='/tmp/tmp4p71bp34/chain/events.jsonl'>
  lines = open(p, "rb").read().split(b"\n")
ResourceWarning: Enable tracemalloc to get the object allocation traceback
/tmp/ofc108/harness/tests/test_evidence.py:82: ResourceWarning: unclosed file <_io.BufferedWriter name='/tmp/tmp4p71bp34/chain/events.jsonl'>
  open(p, "wb").write(b"\n".join(lines[:2] + lines[3:]))
ResourceWarning: Enable tracemalloc to get the object allocation traceback
./tmp/ofc108/harness/tests/test_evidence.py:70: ResourceWarning: unclosed file <_io.BufferedReader name='/tmp/tmpk9s6kvh1/chain/events.jsonl'>
  data = bytearray(open(p, "rb").read())
ResourceWarning: Enable tracemalloc to get the object allocation traceback
/tmp/ofc108/harness/tests/test_evidence.py:72: ResourceWarning: unclosed file <_io.BufferedWriter name='/tmp/tmpk9s6kvh1/chain/events.jsonl'>
  open(p, "wb").write(bytes(data))
ResourceWarning: Enable tracemalloc to get the object allocation traceback
.....................................................................................................
----------------------------------------------------------------------
Ran 214 tests in 1.995s

OK

[U10] cross-process digest: a7a178f2cea94a004852798f2e5c03fe7cf410f1c1adf005d1eb6a1d1701e19a

[U53] property seed recorded: 20261126

[X8] BOUNDARY_VIOLATION_ATTEMPT (retained test output, E-1): trading-host requests refused before I/O
+ python -B -m unittest test_ofc103_p21
........................
----------------------------------------------------------------------
Ran 24 tests in 0.297s

OK
+ python -B /tmp/f5review/ofc107_claude_tools/ofc103_claude_adversarial_test.py
test_A1_sizing_matches_independent_oracle (__main__.Adv.test_A1_sizing_matches_independent_oracle) ... ok
test_A2_sizing_ignores_live_m (__main__.Adv.test_A2_sizing_ignores_live_m) ... ok
test_A3_malformed_or_wrong_asset_refused_zero_post (__main__.Adv.test_A3_malformed_or_wrong_asset_refused_zero_post) ... ok
test_A4_metadata_completing_exactly_at_deadline_discarded (__main__.Adv.test_A4_metadata_completing_exactly_at_deadline_discarded) ... ok
test_A5_authorization_replay_single_post (__main__.Adv.test_A5_authorization_replay_single_post) ... ok
test_A6_tampered_observation_binding_zero_post (__main__.Adv.test_A6_tampered_observation_binding_zero_post) ... ok
test_A7_exit_send_m_above_available_refused_zero_exit_post (__main__.Adv.test_A7_exit_send_m_above_available_refused_zero_exit_post) ... ok
test_A8_qhi_is_not_exit_sellability_floor (__main__.Adv.test_A8_qhi_is_not_exit_sellability_floor) ... ok
test_A9_fee_in_btc_round_trip_residual_classification_stable (__main__.Adv.test_A9_fee_in_btc_round_trip_residual_classification_stable) ... ok
test_A10_unreconciled_subgrid_balance_is_unresolved_not_dust (__main__.AdvResidual.test_A10_unreconciled_subgrid_balance_is_unresolved_not_dust) ... ok
test_A11_one_grid_residual_without_metadata_stays_unresolved (__main__.AdvResidual.test_A11_one_grid_residual_without_metadata_stays_unresolved) ... ok
test_A12_subgrid_but_halted_is_unresolved_never_dust (__main__.AdvResidual.test_A12_subgrid_but_halted_is_unresolved_never_dust) ... ok
test_A13_eligible_inventory_stale_metadata_not_suppressed_or_zeroed (__main__.AdvResidual.test_A13_eligible_inventory_stale_metadata_not_suppressed_or_zeroed) ... ok
test_A14_subgrid_residual_is_not_an_exit_candidate (__main__.AdvResidual.test_A14_subgrid_residual_is_not_an_exit_candidate) ... ok
test_A15_proven_dust_then_invalid_newer_observation_loses_proof (__main__.AdvResidual.test_A15_proven_dust_then_invalid_newer_observation_loses_proof) ... ok
test_A16_proven_dust_audit_rebuilds_from_journal (__main__.AdvResidual.test_A16_proven_dust_audit_rebuilds_from_journal) ... ok

----------------------------------------------------------------------
Ran 16 tests in 0.076s

OK
+ python -B /tmp/f5review/ofc107_claude_tools/ofc105_claude_c8_adversarial_test.py
test_C10_above_grid_inventory_relabelled_dust_refused (__main__.C8.test_C10_above_grid_inventory_relabelled_dust_refused) ... ok
test_C11_proof_without_current_metadata_refused (__main__.C8.test_C11_proof_without_current_metadata_refused) ... ok
test_C12_dust_quantity_misreported_refused (__main__.C8.test_C12_dust_quantity_misreported_refused) ... ok
test_C1_dispositions_match_milestones (__main__.C8.test_C1_dispositions_match_milestones) ... ok
test_C2_residual_proof_omitted_must_not_validate_dust (__main__.C8.test_C2_residual_proof_omitted_must_not_validate_dust) ... ok
test_C3_residual_state_inconsistent_with_exposure_must_fail (__main__.C8.test_C3_residual_state_inconsistent_with_exposure_must_fail) ... ok
test_C3b_residual_mapping_forgery_without_proof_must_fail (__main__.C8.test_C3b_residual_mapping_forgery_without_proof_must_fail) ... ok
test_C4_terminal_record_dropped_must_not_close (__main__.C8.test_C4_terminal_record_dropped_must_not_close) ... ok
test_C5_second_exit_intent_injected_refused (__main__.C8.test_C5_second_exit_intent_injected_refused) ... ok
test_C6_stage_d_tampers (__main__.C8.test_C6_stage_d_tampers) ... ok
test_C7_bundle_extra_file_or_symlink_refused (__main__.C8.test_C7_bundle_extra_file_or_symlink_refused) ... ok
test_C9_proof_rebound_to_earlier_reconcile_refused (__main__.C8.test_C9_proof_rebound_to_earlier_reconcile_refused) ... ok

----------------------------------------------------------------------
Ran 12 tests in 0.297s

OK
+ python -B -m unittest -k F4Probe.test_D ofc105s_claude_f4_probe_test
........
----------------------------------------------------------------------
Ran 8 tests in 0.206s

OK
+ python -B -m unittest -k F5Race.test_R1 ofc105s_claude_f4_probe_test
.
----------------------------------------------------------------------
Ran 1 test in 0.543s

OK
+ python -B /tmp/f5review/ofc107_claude_tools/ofc107_p21_closure_verifier_selftest.py
PASS fee-in-BTC round trip -> residual dust 
PASS exact flat round trip 
PASS BUY declined -> no entry 
PASS EXIT declined -> incomplete 
PASS partial BUY -> incomplete 
PASS ambiguous submission -> UNRESOLVED 
PASS C2 proof omitted (re-chained) -> FAIL 
PASS C3b mapping contradiction -> FAIL 
PASS re-chained fee tamper -> FAIL 
PASS approved BUY qty altered -> FAIL 
PASS milestone overstated -> FAIL 
PASS wire gate removed -> FAIL 
PASS raw asset altered -> FAIL 
SELFTEST PASS 13/13
+ python -I -B /tmp/f5review/ofc107_claude_tools/ofc041_run06_closure_verifier_selftest.py .
PASS round trip completed -> 0
PASS no coid/venue id printed
PASS tampered snapshot -> STOP
PASS headroom refusal NO_ENTRY -> 0 with D-2 evidence
PASS wrong digest -> STOP
PASS wrong report sha -> STOP
PASS console hash mismatch -> STOP
PASS extra run folder -> STOP
PASS founder decline NO_ENTRY -> 0
PASS missing D15R smoke prefix -> STOP
PASS EXIT declined after BUY fill -> INCIDENT 2
SELFTEST PASS 11/11
```
