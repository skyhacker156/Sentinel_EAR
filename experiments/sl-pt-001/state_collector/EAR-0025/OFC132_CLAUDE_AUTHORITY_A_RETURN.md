# OFC-132 — FD-A-1 offline integration return (Claude technical lead; **author results only**)

Activation **NONE**. Track A **HOLD**. Under FD-A-1 as interpreted by GPT in OFC-132. If the founder disputes that interpretation, this candidate is withdrawn from consideration. No real credentials, broker contact, orders, operational route activation, deployment or recovery.

## Candidate

- **`5400cce1791d305e8ea5cebbca3856b505006d2f`**, tree **`c4dbf5a655df46f11d855e8d59c944036bd5dbb1`**
- Branch `claude/ofc-132-a`, base: accepted `4b40cb0`.

| Path | Change |
| --- | --- |
| `harness/sl_pt_001i/f3_operational.py` (new, 89 lines) | **A1/A4.** `f3_invocation(...)` context manager, reusing the `mode_a.build_engine` order unchanged: (1) account read through the broker interface; (2) `acquire_authority`, **held through every path**; (3) `bind_execution`; (4) `state_dir_for(…, "offline")` and `acquire_lock`; (5) engine; (6) `resume_authority`. The verifier `not verifier(broker.get_account())` gives a **fresh account read before every observation and send**. Only `StubBroker` is admitted; `OfflineEnvelopeEngine` independently enforces the same. Credentials are an in-memory mapping inside `SealedAssetAdapter` (its repr withholds them). |
| `harness/sl_pt_001i/f3_transport.py` (new) | **A2.** Byte-identical copy of reference v2 `deadline_get.py`, SHA-256 `f8d09c44…b693`; asserted in A12 |
| `harness/sl_pt_001i/f3_fixture.py` (+13/−3) | `ADAPTERS` admit list (the operational subclass admits only the sealed adapter). **A3:** optional `provenance_dir`; private records are written canonically under `<state>/f3_private_provenance/`; a collision is refused |
| `…/EAR-0025/ofc132/test_a_integration.py` (new) | **A5.** Acceptance tests A01–A12 and Z1–Z2 |

**No other changes.** Engine rules, deadlines, exposure, authorization, privacy, reconciliation, schemas, journal kinds and CLI are all unchanged. The `--p21` routes are still refused, and no module except `f3_operational` imports `f3_operational` or `f3_transport` (asserted in A12).

## Acceptance tests mapped to the OFC-131 criteria

| Test | Criterion | Result |
| --- | --- | --- |
| A01 | Governed synthetic **round trip through the factory** with the sealed adapter over loopback TLS, on real clocks. Results: `ROUND_TRIP_COMPLETED`; 2 synthetic submits (StubBroker); private records under the private root, one per adapter call; `load_provenance` + F-3 `audit` accept them; journal and Tier 2 contain no private fields and no `record`; credentials appear in no persisted byte; locks released on exit | ok |
| A02 / A03 | Lock lifetime: a second invocation is refused while the first is held, and the first holder's locks survive. Locks are released when the body raises | ok |
| A04 / A05 / A06 | Refused **before any engine**: account mismatch; mismatched root; retired root; held state lock. In each case locks are released and the registry is unchanged, with zero submits | ok |
| A07 / **A08 (control)** | An account change after renewal blocks the next observation (adapter calls unchanged) and the send (0 submits). Control: with the verifier wiring removed, the observation proceeds | ok |
| A09 | Registry mutation only as allowed: first-use root registration; exactly one D11 receipt per renewal (FD-2); a later invocation leaves it byte-identical | ok |
| A10 | A non-StubBroker (real-client stand-in) is refused before any account read, lock or registry change | ok |
| A11 | Credentials stay in memory only. A source scan of the three F-3 modules finds no `os.environ`, `getenv`, `APCA_`, `ALPACA_`, keyring or file `open(` | ok |
| A12 | CLI isolation (subprocess import of `mode_a` and `preflight` loads neither F-3 module; `--p21` is refused before policy load); transport byte identity | ok |
| **Z1 (control)** / Z2 | The process-wide network guard is live (a deliberate TEST-NET-3 connect is blocked); **zero non-loopback connect or DNS attempts** across the suite | ok |

**Mutation checks** (each file restored byte-identical, then re-run green):

| Mutation | Effect |
| --- | --- |
| **M1** authority lock released right after `bind_execution` | A02 fails: the second invocation passes the authority lock |
| **M2** verifier replaced by always-true | A07 fails |

## Executed once on the new pin (Claude, Linux, CPython 3.12.3; `env -i`; no network)

From `harness/`; `REF` is the extracted `ofc110_f3`; `B` is the OFC-107 tools.

| Stage | Command | Result | Log SHA-256 |
| --- | --- | --- | --- |
| intraday | `PYTHONPATH=.:tests_i python -B -m unittest discover -s tests_i` | 415 OK | `d8ad788f…a9ab9ae` |
| legacy | `… discover -s tests` | 214 OK | `f1ee0517…7c472` |
| N-1/N-3 | `… -m unittest test_ofc115_n1_n3` | 7 OK | `0203fead…b32c77` |
| N-2 | `PYTHONPATH=$PWD:$REF python -B ../…/ofc115/test_n2_adapter_conformance.py` | 3 OK | `3b209712…19aac` |
| parity | `ORACLE_DIR=$B PYTHONPATH=.:tests_i:$B:$REF python -B ../…/ofc115/ofc115_parity.py` | 16 + 12 OK | `49f50ec5…efe17` |
| G | `ORACLE_DIR=$B … -m unittest -k test_G ofc113_claude_f3_port_probe_test` | 6 OK | `db3062ca…ace09e` |
| **A (new)** | `PYTHONPATH=.:tests_i:$REF python -B ../…/ofc132/test_a_integration.py` | **14 OK, 160 s** | `fc7f4120…eae5ec` |
| GPT OFC-128 probe (GPT-authored; blob `5ee4e8b3` verified) | `PYTHONPATH=.:tests_i python -B OFC128_GPT_N1_PROBE.py` | 3 OK | `2d5b9890…5cb65a67` |

The A suite needs `openssl` for its test PKI. A01 includes the real-time Mode A hold of one synthetic round trip (about 155 s). The sealed transport's clocks cannot be injected by design, so real clocks are required.

## Blockers

**None consequential.**

**Notes for reviewers (not blockers).**
- **Evidence kind.** A-built engines journal the existing `F3_FIXTURE` kind and use state source `offline`. That is accurate for synthetic-only A. An operational evidence kind and the real S-11 export are B-stage items and were deliberately not added (no schema expansion).
- **Closure bundles.** `write_fixture_bundle(f3=True)` still admits only `F3FixtureEngine` exactly, not the operational subclass. A01 verifies through `load_provenance` + `audit` instead. Closure export from the operational path belongs with S-11.

## Minimal non-author plan (for GPT to specify and release)

1. **GPT review** of the four paths above.
   - `f3_operational.py` is the only new logic (89 lines).
   - `f3_fixture.py` is a 13-line diff.
   - `f3_transport.py` can be checked by hash against `c1cab91`.
2. **Founder Windows execution.**
   - Reuse the OFC-127 corrected block with the pin changed to `5400cce`/`c4dbf5a6`, plus one stage: `Invoke-Stage 'a-integration' "$h;$ti;$ref" @($aTest) @('Ran 14 tests','(?m)^OK\s*$')`, where `$aTest = Join-Path $n1 "$area\ofc132\test_a_integration.py"`.
   - It adds about 3 minutes.
   - This is the first Windows run of A, so a failure is evidence.
3. **Optional GPT-specified probe** of A-specific properties: for example lock persistence across a crash, or a private-provenance collision.

## Authority B outline (decision outline only; not requested or executed)

B is **one live read-only D11R** on the founder's machine.

**Smallest form.** Run the existing read-only preflight (D11R), with only the asset GET routed through the sealed adapter (per FD-F3-3). That produces:
- the first operational private provenance under the private root;
- the first real S-11 Tier 2 export;
- N-2's real-venue evidence.

**Gates that would change.**
- `f3_invocation` / `OfflineEnvelopeEngine` admit a real **read-only** client **only** with `d11r=True, execution_fixture=False`.
- An operational evidence kind is added.
- Credentials come from the existing legacy read-only preflight path, with no new loading path.

**Unchanged.** POST/DELETE stay impossible. Execution remains refused (`_p21_offline` gate). D2R, D15R, Step F and D13 remain separate.

**Founder action now: none.**
