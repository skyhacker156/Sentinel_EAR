# OFC-139 — B-G1 policy identity and B-G2 release trust corrections (Claude; **author results only**)

Dispatch: `gpt/strategic-dispatches` `d14bc6d` (recorded at `3d85fa2`). **No run was performed against any broker.** No credentials were used, no broker was contacted, and nothing was deployed, released or executed automatically. Founder PowerShell remains **NONE** until the candidate is reviewed and released. These author tests are **not** independent acceptance.

## Final candidate

| | |
| --- | --- |
| Branch | `claude/ofc-138-b` |
| Commit | **`b3fa0113949e39e81a7354fba3e3bf7957164166`** |
| Tree | **`5d240f97fea79494ffe38a795de335c36bcc9970`** |
| Parents | `e6428a2` (code corrections) ← `05a0d78` (OFC-138 candidate) ← `97cbb70` (accepted Authority A) |
| Blobs | `harness/sl_pt_001i/d11r_f3.py` `da607583b745e2cfa25c0a2506f536bf8bb08346`<br>`harness/sl_pt_001i/preflight.py` `8fdb6da2147a3a4c80c5c61249b9a5a663f452d7`<br>`harness/sl_pt_001i/f3_provenance_live.py` `2e3175baad3d95d617dd3907bb653d8cb2ee40d9`, byte-identical to reference v2 `ofc110_f3/provenance.py`<br>`…/ofc138/test_b_gated_d11r.py` `2a6ca1a04ae20d972a3dbaf0896526e4edf2f6ed` |

## Exact minimal diff

**Delta from the OFC-138 candidate `05a0d78` to `b3fa011`:** 3 files changed, +309 / −66. Nothing else was touched.

- **`d11r_f3.py`.** B-G1 and B-G2 below.
- **`preflight.py`.** Reduced to a pure dispatch. Against the accepted `97cbb70`, the whole change to this file is:

  ```diff
  -    ap.add_argument("--p21", action="store_true", help="reserved F-3 operational route")
  +    ap.add_argument("--p21", action="store_true", help="F-3 D11R (check only); requires an FD-B-2 release")
  +    ap.add_argument("--release-record", help="--p21: FD-B-2 release record (JSON)")
  +    ap.add_argument("--release-sha256", help="--p21: SHA-256 of the release record, typed by the operator")
  +    ap.add_argument("--prior-report", help="--p21: previously accepted D11 report (renewal binding)")
       args = ap.parse_args(argv)
  -    if args.p21:
  -        raise SystemExit("F-3 operational route disabled under FD-F3-2 offline-only authority")
  +    if args.p21:                                     # FD-B-1: gated, released, GET-only D11R (d11r_f3.run_gated)
  +        from . import d11r_f3
  +        return d11r_f3.run_gated(args)
  ```

  `run_check`, `build_transport`, `ReadOnlyTransport`, the execution engine, the StubBroker guard, `mode_a` and `f3_operational` are all **unchanged**.
- **Test file.** B05 strengthened; B02 extended; B10–B13 added.

**Delta against the accepted Authority A pin `97cbb70`:** 5 files changed, +851 / −4. The extra files are the new `d11r_f3.py`, the byte-identical `f3_provenance_live.py`, the B tests, and the disclosed one-line A12 allowlist change (`[]` becomes `["d11r_f3.py"]`, already disclosed in OFC-138).

## B-G1: the operative policy is the adopted P2.1 EnvelopePolicy

**How the policy is derived.**
- `operative_p21` computes `p21.freeze(account cash, account equity, sealed raw asset bytes)`. The raw bytes are those of request 10, the same bytes stored under `f3_provenance/<raw sha256>.raw`.
- If `freeze` raises (asset above CAP `0.000050`, or invalid metadata), the result is the required check `P2.1 EnvelopePolicy D11R feasibility (adopted policy identity)` = **FAIL** with detail `asset metadata outside the adopted P2.1 envelope (CAP) or invalid`.

**Feasibility predicates.** These are the P2.1 D11R predicates of `OfflineEnvelopeEngine.check_feasibility`, lines 201–209:
- the quote is valid and within `policy.freshness_s`;
- `propose_entry("OPERATIONAL_TEST", …)` is formed;
- `R ≤ min(cash, R7)`, `q·L ≤ R8` and `equity ≥ R12 gate`.

The predicates are **transcribed, not called**. Calling the method would need an `OfflineEnvelopeEngine`, which by design accepts only `StubBroker`. Two disclosed differences follow:
- the quote is the BTC/USD quote from run_check's own `latest/quotes` response, kept in memory by a pass-through tap with no extra request;
- the engine's observation-age check is replaced by the sealed GET's absolute deadline (`engine_stop(call, 0)`, i.e. call + 4 s).

**One policy, everywhere.** The same `EnvelopePolicy` object is used for every downstream field:

| Field | Value |
| --- | --- |
| `rep.proposed_policy` | `{kind: "P21_ENVELOPE_POLICY", digest, fields, d11r_proposal}`, or `null` on any failure |
| `execution_readiness.policy_digest` and `minimum_exitable_size_btc` | taken from it, then readiness is recomputed |
| Private provenance record | `policy_digest` = the P2.1 digest |

**The legacy report is kept separate.**
- The legacy proposal survives only as `rep.legacy_proposed_policy`, with `status: "LEGACY - not operative under --p21"`.
- The legacy `Mode A size fits proposed R7/R8` check becomes `INFO` / required `no`, with `superseded_by` naming the P2.1 check.

**Fixtures that tell the two policies apart.**
- **B05 (PASS path).** The P2.1 test asset (min size `0.000022733`, within CAP) with a $3000 account. The test independently recomputes `freeze(cash, equity, <stored .raw>)` and asserts that `proposed_policy.digest/fields` equal it. It also asserts:
  - the legacy digest is **different** from the adopted digest;
  - the readiness digest equals the adopted digest;
  - provenance is bound to it.
- **B10 (above CAP).** The fixture's original asset (`0.0001`, above CAP), with both readings in agreement. Expected: `PREFLIGHT_FAIL`, the P2.1 check FAIL with the CAP label, `proposed_policy = null`, the legacy digest still reported, and the **registry unchanged** (no receipt).
- **B13 (new; infeasible).** A within-CAP asset but a $100 account. Expected: the P2.1 check FAIL with `feasibility cash or R7/R8/R12 failure`, `proposed_policy = null`, and the registry unchanged. With a $100 account, R ≈ $10.21 against R7 = $5.

## B-G2: release trust

**Trust model, stated plainly** (module docstring and this return).
- The release is a **manual, operator-trusted** gate. It is **not** cryptographic founder authorization, and there is no PKI or signature.
- The operator types the SHA-256 the founder published for one exact record. The code checks:
  - the record bytes against that hash;
  - the exact form of the record;
  - that the record names the running **clean** commit.
- Anyone with filesystem access could write a record and type its hash. The control is the founder's procedure, not the code. Stronger enforcement would need a separately adopted trust anchor, and none is invented here.

**Validation added.**
- Duplicate JSON keys are rejected (`object_pairs_hook` refuses repeats).
- `issued_utc` must exactly match `YYYY-MM-DDTHH:MM:SSZ`, with range-checked fields.
- B02 covers both, alongside the existing malformed cases.

**Scope of the one-run marker.**
- `releases/<release sha256>.consumed` is scoped to **that release digest** and to **this private FD-2 domain** only. It does not enforce a single run across machines or domains.
- Records are used **byte-exact as published**. There is no reserialization or normalization before hashing.
- There is **no retry**: a failed run consumes its release.

**"Independent normalizer" wording corrected.**
- `verify_pair` uses the **same** `normalize_asset` as `freeze`, so it is not independent.
- The separate reading is the agreement check: the sealed fields against `run_check`'s own parsing (`validate_asset`) of request 2, a different response obtained by a different transport.
- OFC-138's phrase "verify_pair passes with an independent normalizer" is therefore **withdrawn**.

**Bounded public failure labels.**
- Public check details are fixed labels: `sealed GET <ExceptionClass>`, `provenance validation failed`, `live account binding not verified`, the P2.1 labels above, and `internal error (details withheld)` for anything unexpected.
- Exception text never reaches the report.
- B12 injects private text through three paths (provenance `ValueError`, operative `RuntimeError`, transport `TransportFailure`) and asserts the text is absent and the lock is released.

## Pagination, request count, concurrency

**Request count.** This was measured on the PASS path, not assumed: run_check issues **9** transport requests, and the sealed GET adds 1, for **10** in total. This matches the OFC-138 allowlist.

**Pagination.**
- Only request 9 (BTC/USD 1-minute bars, a 15-minute window, `limit=10000`) can paginate. It normally needs **one page**.
- `next_page_token` is followed up to the existing `fetch_paginated` cap of **50 pages**. Reaching the cap marks the run INCOMPLETE, which gives a required FAIL; it never truncates silently.
- The worst case is therefore 58 + 1 = 59 GETs.
- Orders (`limit=500`) and FILL (`page_size=100`) read one page only. The report labels FILL `(page 1)`, and order truncation is reported.

**No concurrent invocation.** The existing FD-2 `acquire_authority` lock is taken **before** the release is consumed or any credential is loaded, and is held until `finally`. A held lock refuses with "another Sentinel invocation holds the private authority lock". B11 checks this: no credential load, no I/O, no consumption and no registry change. The founder procedure also requires that no other Sentinel process runs.

## Stop and receipt conditions (one released run)

**Refused before any effect** (no credentials, I/O, consumption or registry change):
- wrong options;
- no record, or a malformed hash;
- hash mismatch;
- not unique-key JSON;
- wrong keys, gate or scope;
- bad `issued_utc`;
- wrong or dirty commit;
- authority lock held.

**Consumed, then stop.** These consume the release first: a release that was already used, then any later failure.

**FAIL (no receipt).** The run ends in `PREFLIGHT_FAIL` and writes the report, but no receipt, if any of these happens:
- any required run_check check fails;
- the sealed GET raises or misses its deadline;
- `freeze` refuses (above CAP or invalid);
- a feasibility predicate fails;
- binding is not verified;
- provenance or `verify_pair` fails;
- the two readings disagree.

**Receipt.** Exactly one FD-2 `d11_receipts` entry, only when the verdict is `PREFLIGHT_PASS`, by unchanged code.

## Author evidence (Linux, CPython 3.12.3, `env -i`, no network)

**Mutation checks.** Each mutation was applied in place, the B suite run, and the file restored byte-identical (checked with `cmp`).

| Mutation | Detected by |
| --- | --- |
| MB2: release consumption removed | B05 |
| MB3: binding failure ignored | B06 |
| MB4: CAP `ValueError` not converted to the refusal label | B10 |
| MB5: duplicate-key hook replaced by `dict` | B02 |
| MB6: R7/R8/R12 predicate removed | **B13**: survived at `e6428a2`, closed by the test-only commit `b3fa011` |
| MB7: authority lock not taken | B11 |
| MB8: exception text in the transport label | **B12**: survived at `e6428a2`, closed by `b3fa011` |

MB6 and MB8 surviving at `e6428a2` were author test gaps. `b3fa011` changes **tests only**.

**Final required run.** Run once, from a fresh clean worktree of `b3fa011`; the tree was clean before and after (0 changes).

| Stage | Result | Log SHA-256 |
| --- | --- | --- |
| intraday | 415 OK | `d6dafd4e18b1c52578af989af72012896f879d5d5aa61dbc17133e3afc7a58ab` |
| legacy | 214 OK | `6ffd74b4bb7205bacb29fb77d02b858fe7647e8836458dd6dce8cd88fa2b1d65` |
| N-1/N-3 | 7 OK | `622c3730a605a544dab27d774d5fb7b5c1d6806cf9938609846572a283857668` |
| N-2 | 3 OK | `cfc7851b5d90660f0258aeda9d17972c22630e4f149d502785f8e47e50af3cf3` |
| parity | 16 + 12 OK | `2ea8c88ca1a9b664be038aeb6197e605bc0c8dce8674f47d48096400b21c2af0` |
| G | 6 OK | `632da46819bebb9fb041f6f8c608bd2b676953f104a57644b405d3af0a327d63` |
| GPT probe | 3 OK | `2d5b9890dac9773005f257078cdebc079327e8dffc5d25fb06a53b444cb65a67` |
| A integration | 21 OK | `ab9480973cefe0d889271ec0a9ecaef88ce08efd6231443b55e1530aca20429c` |
| **B gated** | **15 OK** | `b7095698fa76bfc7d6b45e6fff60ca58351851e916c1fc8c8c60085ef1d67aad` |

The same run at `e6428a2`, before the two tests were added, was also all-OK with B at 14. It is superseded by the run above.

## Founder runbook proposal (offline; for use only after GPT review releases it)

Use the OFC-134 eight-stage block unchanged, except for the items below.

**Re-pin and rename.**
- Candidate worktree commit `b3fa0113949e39e81a7354fba3e3bf7957164166`.
- Tree check value `5d240f97fea79494ffe38a795de335c36bcc9970`.
- Folder prefix `ofc139-`.
- End marker `OFC-139 AUTHORITY B FOUNDER RUN COMPLETE`.

**Unchanged.** Tools `03ef832` / `a461128d`, GPT probe `3434702` / blob `5ee4e8b3`, and both zip digests.

**Ninth stage.** Insert before the hash listing:

```powershell
$bt = Join-Path $a "$area\ofc138\test_b_gated_d11r.py"
Invoke-Stage 'b-gated'       "$h;$ti;$ref" @($bt)                                 @('Ran 15 tests','(?m)^OK\s*$')
```

**Notes.**
- B04 runs the real `git` on PATH; the block already requires it.
- The run stays fully offline, with loopback fixtures only, and takes about 4–5 minutes.
- Credential variables are still cleared at the start, as before.

## Future one-run D11R procedure (NOT RELEASED)

The OFC-138 procedure stands, with these changes:

1. **Pin.** It applies to `b3fa011`, or the accepted successor.
2. **Manual trust model.** The founder publishes the exact record bytes and their SHA-256, and types the hash personally.
3. **No other process.** No other Sentinel process may run during the run, which is enforced by the authority lock.
4. **Expected output.** Two required PASS lines:
   - `F-3 sealed asset GET: provenance, binding and agreement with preflight asset`
   - `P2.1 EnvelopePolicy D11R feasibility (adopted policy identity)`

   In addition, `proposed_policy.kind = P21_ENVELOPE_POLICY`.
5. **Return.** The return reports that P2.1 digest. It is the D2R input that a separate future decision would adopt; D2R is **not** authorized here.
6. **Stop conditions.** As listed above. A failed run consumes its release, and a new FD-B-2 is required.

**Not covered.** Orders, D2R, D15R, Step F, D13, recovery and any automatic behaviour. Execution remains StubBroker-only, and the StubBroker guard is untouched.

**Founder action now: none.**
