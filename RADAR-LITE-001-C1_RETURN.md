# RADAR-LITE-001-C1 | Offline correction candidate — HOLD

Base verification 5b6a99ffd8325dd515427472c47d1f670c0204d2. Original implementation bf24a9751e74a55ce43854cb46c89a64ded8498b. Changes limited to Lite and tests. No live acquisition, broker access or orders. All historical holds preserved.

- Exact grant decision, scope, pin and limits; issue/expiry UTC, maximum eight hours; clean tracked checkout; interactive live only including live-read; expiry/duration checked throughout. No standing records issued. Original founder authorization templates are obsolete.
- Quote age sampled on receipt and again at publication, including position quotes (5 s); live Coinbase quote also checked at publication. Serial request delay can legitimately yield zero candidates.
- Shared raw writer caps inventory plus frames; session deadline begins before discovery/account reads, checked around startup, receive, individual GETs and publication. GET waits poll the deadline and keyboard using a daemon worker; an already-started request may finish during CLI shutdown. Synchronous Coinbase discovery and WebSocket connect/close retain bounded library timeouts, not a hard preemption guarantee. Startup failures produce STOP.
- Poll even at refresh=10; during live receive and GET waits, Q terminates and focus is handled. No claim of Windows validation.
- Targeted tests authored; NOT EXECUTED here (connector access only; local clone unavailable). Run offline: py -3.12 -W error::ResourceWarning -m unittest -v radar001.test_lite. Independent review must assess in-flight I/O deadline limitations and all four original findings before any operational authorization.

Activation NONE. Governed execution and attended advisory live use HOLD.
