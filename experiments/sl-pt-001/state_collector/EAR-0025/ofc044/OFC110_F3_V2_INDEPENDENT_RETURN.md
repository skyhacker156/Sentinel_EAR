# OFC-110 · Codex independent reference v2 return

Reference commit `c1cab91e678f6426691bb63e89eedb41c00279ae`, tree `75a2ab6894ba23f6a2002b41141a14bf60e13aff`. Archive SHA-256 `e505563f9dd4850aac95fc3c6f19bc41fa206108fe57a8aa2df2e8b88bb3ed6d` matched. All four source manifest entries passed. From ofc110_f3, CPython 3.12.16, `python3 -I -B test_f3.py`, one independent loopback run.

**Disposition.** Reference v2 passes the bounded review. F-3 operational provenance remains open. Source inspection confirmed deadline-bounded resolver lock and recomputed join budget, fixed-origin credential entry, strict TLS version selection, reconstructed clipped stop, engine receipt check, and reader checks against normalized raw fields, journal sequence and expected observation context. Persisted binding_verified records the live check outcome only. At integration the reader must obtain its expectations from independent journal and authorization records; the recorded deadlines alone cannot establish which deadline the founder authorized.

**Next owner.** GPT consolidates FD-F3-1 through FD-F3-5 and its deferred exact-pin execution. FD-F3-2 is pending. E7–E12 are proposed integration checks; S-11 requires an operational export. Activation NONE. Track A HOLD.

## Execution log

```text
test_F01_success_content_length (__main__.F3.test_F01_success_content_length) ... ok
test_F02_success_chunked (__main__.F3.test_F02_success_chunked) ... ok
test_F03_dns_stall_abandoned_then_busy_then_recovers (__main__.F3.test_F03_dns_stall_abandoned_then_busy_then_recovers) ... ok
test_F04_dns_failure (__main__.F3.test_F04_dns_failure) ... ok
test_F05_connection_refused (__main__.F3.test_F05_connection_refused) ... ok
test_F06_connect_stall_simulated (__main__.F3.test_F06_connect_stall_simulated) ... ok
test_F07_tls_handshake_delay_past_deadline (__main__.F3.test_F07_tls_handshake_delay_past_deadline) ... ok
test_F08_tls_handshake_never_starts (__main__.F3.test_F08_tls_handshake_never_starts) ... ok
test_F09_wrong_host_certificate (__main__.F3.test_F09_wrong_host_certificate) ... ok
test_F10_tls_delay_within_budget_succeeds (__main__.F3.test_F10_tls_delay_within_budget_succeeds) ... ok
test_F11_silent_after_request (__main__.F3.test_F11_silent_after_request) ... ok
test_F12_header_slow_drip_crosses_deadline (__main__.F3.test_F12_header_slow_drip_crosses_deadline) ... ok
test_F13_body_slow_drip_crosses_deadline (__main__.F3.test_F13_body_slow_drip_crosses_deadline) ... ok
test_F14_truncated_content_length (__main__.F3.test_F14_truncated_content_length) ... ok
test_F15_truncated_chunked (__main__.F3.test_F15_truncated_chunked) ... ok
test_F16_no_framing (__main__.F3.test_F16_no_framing) ... ok
test_F17_oversize (__main__.F3.test_F17_oversize) ... ok
test_F18_non_200 (__main__.F3.test_F18_non_200) ... ok
test_F19_duplicate_framing_header_rejected_other_repeats_kept (__main__.F3.test_F19_duplicate_framing_header_rejected_other_repeats_kept) ... ok
test_F20_authorization_budget_exhausted_zero_connect (__main__.F3.test_F20_authorization_budget_exhausted_zero_connect) ... ok
test_F21_short_remaining_authorization_clips_deadline (__main__.F3.test_F21_short_remaining_authorization_clips_deadline) ... ok
test_F22_malformed_request_refused_before_io (__main__.F3.test_F22_malformed_request_refused_before_io) ... ok
test_F23_property_total_deadline_random_delays (__main__.F3.test_F23_property_total_deadline_random_delays) ... ok
test_F24_no_resource_accumulation (__main__.F3.test_F24_no_resource_accumulation) ... ok
test_F25_tls_handshake_byte_drip_bounded (__main__.F3.test_F25_tls_handshake_byte_drip_bounded) ... ok
test_F26_content_encoding_refused (__main__.F3.test_F26_content_encoding_refused) ... ok
test_F27_resolver_lock_wait_is_bounded (__main__.F3.test_F27_resolver_lock_wait_is_bounded) ... ok
test_F28_join_uses_time_remaining_after_lock_wait (__main__.F3.test_F28_join_uses_time_remaining_after_lock_wait) ... ok
test_F29_late_resolver_result_discarded (__main__.F3.test_F29_late_resolver_result_discarded) ... ok
test_F30_credentials_refused_on_generic_transport_before_io (__main__.F3.test_F30_credentials_refused_on_generic_transport_before_io) ... ok
test_F31_sealed_entry_has_no_injection_points_and_strict_tls (__main__.F3.test_F31_sealed_entry_has_no_injection_points_and_strict_tls) ... ok
test_F32_tls_version_allowlist_enforced_after_handshake (__main__.F3.test_F32_tls_version_allowlist_enforced_after_handshake) ... ok
test_P01_provenance_and_public_observation_bind (__main__.F3.test_P01_provenance_and_public_observation_bind) ... ok
test_P02_tls_version_allowlist (__main__.F3.test_P02_tls_version_allowlist) ... ok
test_P03_clipped_budget_and_engine_transport_order_reconstructed (__main__.F3.test_P03_clipped_budget_and_engine_transport_order_reconstructed) ... ok
test_P04_reader_boundary_cross_checks (__main__.F3.test_P04_reader_boundary_cross_checks) ... ok
test_P05_no_account_commitment_persisted (__main__.F3.test_P05_no_account_commitment_persisted) ... ok

----------------------------------------------------------------------
Ran 37 tests in 20.751s

OK
```
