# TRX-001-MINI-010-E — HOLD before experimental seed consumption

Authorized candidate 89f18985a8761cd9a53d8492b5317b1d257d19a0; verification a1b0bc72d4164ce2dc7f8fcea87e6805503ff43d (targeted PASS, confirmed present on `codex/trx-001-mini-010-i-c1-v`).
Driver SHA-256 6a6db0b1916cb7be11e8d1e4531cd697b6cd636ae8914516fa7bbcda1b080f49; reviewed report SHA-256 a6cbbe9caca49cac02852a1f5cceb19a8fd5aed548aed1e90a93efd9d568de51 (candidate files unchanged; not re-hashed into any new artifact).

**Status: HOLD. The exact pinned environment is not available here. No experiment was run and no MINI-010 experimental seed was consumed.**

Authorization requires CPython 3.12.16 (with numpy 2.3.5, scipy 1.17.0, HiGHS 1.8.0, psutil 7.2.2).
- Interpreters present: CPython 3.12.3 (system and `/tmp/v12`, with the pinned packages), 3.11, 3.13.
- `uv python install 3.12.16` failed: "No download found for request: cpython-3.12.16-linux-x86_64-gnu". The newest 3.12 build offered is 3.12.13.
- The driver also enforces the Python pin, so running on 3.12.3 would be refused or would breach the authorization; I did not substitute it.

Not done: no `run`, no aggregate, no F8 repetition, no report replacement, no retries, no amendments. Budget (1,200 s) unspent.

Next action: provide a host with CPython 3.12.16 and the pinned packages (the verifier's host matched), or re-authorize execution there quoting the same driver and report digests. HFX-001 STOP. Activation NONE.
