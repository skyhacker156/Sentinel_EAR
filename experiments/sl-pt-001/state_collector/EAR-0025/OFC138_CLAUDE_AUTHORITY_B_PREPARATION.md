# OFC-138 — FD-B-1 gated GET-only D11R pathway, prepared offline (Claude; **author results only**)

Activation **NONE**. Track A **HOLD**. FD-B-1 offline preparation only. **No broker contact, no credentials, no live preflight has been run.** A run requires independent acceptance **and** a distinct founder release FD-B-2.

## Candidate

- **`05a0d785b485311ff6c41f471dc0046817aa1e51`**, tree **`bc924f3ec0b439809f3bc9ccfc00422f0ed1e9bb`**
- Branch `claude/ofc-138-b`; base: accepted A `97cbb70`.

| Path | Change |
| --- | --- |
| `harness/sl_pt_001i/d11r_f3.py` (new, 131 lines) | Release gate, one-run consumption, the sealed asset observation, operational provenance, S-11 public projection |
| `harness/sl_pt_001i/f3_provenance_live.py` (new) | **Byte-identical** port of reference v2 `provenance.py` (SHA-256 `0c9a8bcc…4400`): the operational schema `OFC-102-P2.1/asset-provenance-v2`, source `ALPACA_PAPER`, so a real observation is never labelled as a fixture |
| `harness/sl_pt_001i/preflight.py` (+15/−3) | `--p21` (formerly an unconditional refusal) becomes the gate. `--release-record`, `--release-sha256` and `--prior-report` are added. One hook after the unchanged `run_check` |
| `…/ofc138/test_b_gated_d11r.py` (new) | B01–B09, Z1–Z2 |
| `…/ofc132/test_a_integration.py` (+3/−1) | **Disclosed change to an accepted test:** A12's importer allowlist moves from `[]` to `["d11r_f3.py"]`. The subprocess check that `mode_a` and `preflight` load no F-3 module at import is kept |

**Unchanged:**
- `run_check`;
- `ReadOnlyTransport` (GET-only, AST-checked);
- `f3_transport` (`f8d09c44…`);
- the execution engine, `f3_invocation` (StubBroker only) and `mode_a` (`--p21` still refused);
- policy, deadlines, privacy rules and the receipt mechanism.

**No real client is reachable through any execution-enabled path.**

## The gate (everything here happens before any credential load or I/O, in this order)

1. `--p21` is accepted only with `check --live-read-only`, with no sizing options.
2. The release record is present, and its SHA-256 equals the **operator-typed** value.
3. The record is JSON with exactly the keys `{gate: "FD-B-2", scope: "D11R_READ_ONLY_ONE_RUN", candidate_commit, issued_utc}`.
4. `candidate_commit` equals the **running checkout's exact commit** (`git rev-parse HEAD`), and the tracked tree is **clean**.
5. The release is **consumed once**: exclusive creation of `<private domain>/releases/<sha256>.consumed`. A second use is refused.

Every refusal says "… offline-only until an FD-B-2 release". That keeps the existing accepted CLI-isolation tests valid.

## Exact GET allowlist for one released run (no other request is possible)

| # | Host | Request | Credentials |
| --- | --- | --- | --- |
| 1 | paper-api | `/v2/account` | yes |
| 2 | paper-api | `/v2/assets/BTC%2FUSD` | yes |
| 3 | paper-api | `/v2/positions` | yes |
| 4 | paper-api | `/v2/orders?status=open&limit=500` | yes |
| 5 | paper-api | `/v2/orders?status=all&limit=500&direction=desc` | yes |
| 6 | paper-api | `/v2/orders:by_client_order_id?client_order_id=SL1I-PREFLIGHT-<random>` (expected NOT_FOUND) | yes |
| 7 | paper-api | `/v2/account/activities/FILL?page_size=100` | yes |
| 8 | data | `/v1beta3/crypto/us/latest/quotes?symbols=BTC%2FUSD` | **no** (keyless) |
| 9 | data | `/v1beta3/crypto/us/bars?symbols=BTC%2FUSD&timeframe=1Min&…` (paginated, bounded by run_check) | **no** |
| **10** | paper-api:443 | **`/v2/assets/BTC%2FUSD` through the sealed `alpaca_asset_get`**: fixed origin, TLS ≥ 1.2 with verification, 4 s absolute deadline, one attempt | yes |

Requests 1–9 are the existing preflight reads, through `ReadOnlyTransport`, unchanged. Request 10 is the only new request. **Write methods:** none exist on either path (B08 static checks; `readonly_guard` refuses POST, DELETE, PUT, PATCH and the live host).

## State effects of one released run (and no others)

| Where | Effect | When |
| --- | --- | --- |
| private domain | `releases/<release sha256>.consumed` | before any I/O |
| private domain | `f3_provenance/<provenance sha256>.json` (private record: peer, kept headers, TLS, timings, `binding_verified`) and `<raw sha256>.raw` (asset body) | only if request 10 succeeds and validates |
| private registry | `d11_receipts` gains **exactly one** entry, the existing FD-2 receipt for the new report | **only on PREFLIGHT_PASS** (unchanged code) |
| `--out` folder | `preflight_report.json` plus manifest, containing `data.f3_d11r = {s11_public_projection, kind: "F3_D11R_OPERATIONAL_V1"}` and one added required check | always (PASS or FAIL) |

**Privacy boundary.**
- The **public** projection contains `schema, source, endpoint, fields, raw_sha256, start_utc_ns, received_utc_ns, journal_seq (0: no journal), provenance_sha256`.
- **Never in the report:** account id or number, credentials, peer address, request id or any private record field (B05 checks this).
- The private record binds to the public projection by digest only.

**F-3 check.** One required FAIL results if any of these is false:
- there is a proposed policy digest;
- `binding_verified` holds, meaning `check_renewal_binding` passes against `--prior-report`, or against the registered account when none is given;
- the deadline is met;
- provenance v2 validates;
- `verify_pair` passes with an independent normalizer;
- the sealed asset fields agree with the preflight asset response (request 2).

A FAIL means **no receipt**, by the unchanged code.

## Author evidence (Linux, CPython 3.12.3, `env -i`, no network)

**Focused tests (11/11).**

| Test | What it covers |
| --- | --- |
| B01 | No release: refused; no transport built, no sealed connection, registry and out folder unchanged |
| B02 | 9 invalid releases (wrong or malformed hash, not JSON, wrong gate or scope, an extra key, wrong or short commit): each refused before I/O |
| B03 | `--p21` with a non-check command, offline fixture or sizing options: refused |
| B04 | `code_commit` on a real temporary git repository: exact HEAD; a modified tracked file is refused |
| **B05** | End to end through `preflight.main`, using the fixture ReadOnlyTransport and the sealed GET over loopback TLS: `PREFLIGHT_PASS`; one sealed connection; all logged requests are GET; the public projection has exactly `OBS_KEYS` and the operational schema; nothing private or credential-bearing is in the report; the private record holds the request id and `binding_verified: yes`; `verify_pair` passes from the persisted files; the registry gains exactly one receipt (the report's digest) with everything else unchanged; the release marker exists; no file anywhere contains the secret. **The replay is refused** with zero I/O and an unchanged registry. |
| B06 | Wrong account (another FD-2 domain): F-3 check FAIL, verdict FAIL, no projection, **no receipt** |
| B07 | Sealed asset `min_order_size` differs: "disagrees", FAIL, no receipt |
| B08 | No write method, HTTP library, socket or environment read in the new modules; one GET literal in the transport; POST, DELETE, PUT and PATCH, and the live host, refused; fixed origin constants agree |
| B09 | Execution still refused: `mode_a --p21`, `f3_invocation` with a non-StubBroker; `preflight` import does not load `d11r_f3` |
| Z1 / Z2 | Guard live; zero non-loopback attempts |

**Mutations** (each restored byte-identical):

| Mutation | Effect |
| --- | --- |
| **MB1** release check bypassed | B01 fails |
| **MB2** one-run consumption removed | B05 fails (replay) |
| **MB3** binding result ignored | B06 fails |

**Final exact-pin run, once, from a clean worktree of `05a0d78`** (the tree was clean before and after):

| Stage | Result | Log SHA-256 |
| --- | --- | --- |
| intraday | 415 OK | `81925618…ab49` |
| legacy | 214 OK | `7841c782…c083` |
| N-1/N-3 | 7 OK | `0203fead…2c77` |
| N-2 | 3 OK | `58209772…d7fa` |
| parity | 16 + 12 OK | `cddfb6d9…3d12a` |
| G | 6 OK | `75088794…f9b07` |
| GPT OFC-128 probe (GPT-authored) | 3 OK | `ff5c0a94…cb3` |
| A integration | 21 OK (139 s) | `0229bff8…dea4` |
| **B gated** | **11 OK** | `ec286ff0…77263` |

## Proposed non-author verification (for GPT to specify)

1. **GPT source review** of `d11r_f3.py`, the `preflight.py` diff, the A12 allowlist change, and the byte identity of `f3_provenance_live.py` against `c1cab91`.
2. **Founder offline Windows run.**
   - Use the OFC-134 eight-stage block re-pinned to `05a0d78` / `bc924f3e`, plus a **ninth stage**: `Invoke-Stage 'b-gated' "$h;$ti;$ref" @($bt) @('Ran 11 tests','(?m)^OK\s*$')`, where `$bt = Join-Path $a "$area\ofc138\test_b_gated_d11r.py"`. It needs git on PATH for B04.
   - About 4 minutes, still fully offline.
3. **Optional GPT-specified probe** of the gate: for example a release for a different commit, or a mutated record with a recomputed hash.

## Future one-run D11R procedure (NOT RELEASED; only after acceptance and FD-B-2)

**Release conditions.**
1. Independent acceptance of `05a0d78` (or its successor).
2. **FD-B-2**: GPT publishes the exact release record JSON, `{gate, scope, candidate_commit: <accepted pin>, issued_utc}`, and its SHA-256. The founder adopts it explicitly.
3. The founder confirms which binding basis applies: `--prior-report <previously accepted D11 report>` (its receipt must be in the private registry), or none, if the paper root is already registered.
4. The Paper API keys are present **only** in that PowerShell session's `APCA_API_KEY_ID`/`APCA_API_SECRET_KEY`, by the existing preflight method.

**Run (one time).**
- Fresh PowerShell 5.1, credential-free until step 4.
- Clone and check out the accepted pin, then verify the commit and tree.
- Save the release JSON byte-exactly and verify its SHA-256 against the published value.
- From `harness/`, with `$env:PYTHONPATH='.'`:

```
py -3.12 -B -m sl_pt_001i.preflight check --live-read-only --p21 --release-record <file> --release-sha256 <sha> [--prior-report <path>] --out <folder outside repo>
```

- Then remove the key variables from the session.

**Expected.**
- One line `PREFLIGHT_PASS  source=LIVE_READ_ONLY_PAPER  folder=…`.
- `account binding receipt: RECORDED`.
- A check list including `PASS  F-3 sealed asset GET: provenance, binding and agreement with preflight asset`.

**Stop conditions.**
- Any `refused:` line: nothing was contacted if it precedes credentials.
- `PREFLIGHT_FAIL`.
- Any non-PASS required check.
- The receipt is not recorded.

The release is consumed even on failure. A rerun needs a **new** FD-B-2 release; nothing is retried automatically.

**Return.** The console transcript, `preflight_report.json` (public; account-free by construction), its manifest digest, and the private provenance file **digest only**.

**Not covered by B.** Orders, D2R, D15R, Step F, D13, recovery and any automatic behaviour. Execution remains StubBroker-only.

**Founder action now: none.**
