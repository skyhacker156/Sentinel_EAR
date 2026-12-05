# OFC-164 — FD-C P2.1 Alpaca Paper composition: **READY FOR INDEPENDENT VERIFICATION** (Claude; author results only)

Activation NONE. Development was offline only. No credentials, broker contact, orders, deployment or release; no release record is embedded in the code. Founder PowerShell NONE. These author tests are not independent verification.

## Candidate

| | |
| --- | --- |
| Branch | `claude/ofc-164-op` |
| Commit | **`0633abdc6826e77fe75696cc4f749745409b3e43`** |
| Tree | **`31b9e2f9ccd079aea18d3bdc148ab6a732a3f4ee`** |
| Parent | accepted B `4c31ef2` |

D2R policy `700c4ad…` and report `988d235f…` are unchanged.

## Diff scope (`4c31ef2..0633abd`: 6 files, +931 / −8)

- **New `harness/sl_pt_001i/p21_paper.py` (588 lines).** It contains:
  - the release gate;
  - the adopted-policy loader;
  - `P21PaperEngine`;
  - `paper_invocation`;
  - the FD-C-2 renewal exporter and reader;
  - the FD-C-3 closure exporter and reader;
  - the CLI.
- **Shared seams.** Each is a class attribute, and the fixture behaviour is byte-equivalent:
  - `p21.py` (+5/−2): `BROKERS = (StubBroker,)` replaces the hard `is StubBroker` (the check stays an exact-type tuple), and `OBS_SOURCE = "STUB_BROKER"` replaces the literal. Without this seam no subclass could admit the paper broker except by an alternate engine, which OFC-163 forbids.
  - `f3_fixture.py` (+5/−4): `PROV, F3_TAG, F3_KIND, OBS_KEY` replace the module literals. Without this seam, operational observations would carry fixture labels and the fixture provenance schema.
- **Disclosed changes to accepted test expectations** (FD-C-1 adds exactly one composition site):
  - A12 importer allowlist: `["d11r_f3.py"]` → `["d11r_f3.py", "p21_paper.py"]`.
  - I-4 order-capable construction sites: `["mode_a.py"]` → `["mode_a.py", "p21_paper.py"]`.
  - In compensation, B2 checks that `paper_broker(` appears **once**, inside the `run` branch only, with no `PaperOrderTransport(` anywhere.
- **Unchanged:** `lifecycle.py`, `order_transport.py`, `f3_transport.py`, `f3_operational.py` (FD-A-1), `d11r_f3.py` (FD-B), `mode_a.py` (its `--p21` route still refuses), `binding.py` and `journal.py`.
- **New test** `ofc164/test_p21_paper.py`: 11 tests.

## Design (FD-C-1/2/3 as adopted)

**Three one-use releases**, run by `python -m sl_pt_001i.p21_paper {smoke|stepf|run}`.

| Command | Gate / scope | What it does |
| --- | --- | --- |
| `smoke` | `FD-D15R` / `D15R_SMOKE_NON_SUBMITTING` | GET-only |
| `stepf` | `FD-STEP-F` / `STEP_F_RENEWAL_GET_ONLY` | GET-only; exports the renewal and records the FD-2 receipt |
| `run` | `FD-D13` / `D13_ONE_ROUND_TRIP` | Order-capable; requires `--renewal` |

**Release record.** Its keys are exactly `{gate, scope, candidate_commit, policy_digest, d11r_report_sha256, experiment_id, issued_utc, expires_utc}`.
- The trust model is the manual, operator-trusted one from OFC-139.
- The record must have unique keys, an expiry window, the exact clean commit, and a typed SHA-256.
- It is consumed **before** credentials are read or any I/O happens.

**Composition.** It follows the accepted `f3_invocation` order: account read, authority lock, `bind_execution`, state lock, resume.
- It uses the **existing account-bound `paper` journal**, with no migration. A separate journal would be refused by the I4-G02 orphan check, because the account already holds SL1I orders from Runs 05/06. C1 shows that P2.1 resumes a legacy journal.

**Admission and the send gate.**
- `P21PaperEngine` admits only `AlpacaPaperBroker` and `PaperSealedAdapter`. The adapter is the unchanged `f3_transport.alpaca_asset_get`; its getter can be injected only in tests.
- Sealed asset reads are stage-scoped:
  - `STEP_F` only under `stepf`;
  - `proposal` under `smoke`, or after an accepted renewal;
  - `send` only under `run`, when released and renewed.
- The lifecycle send admission (`_p21_offline`) is true only for a released, renewed D13 composition that holds an order-capable broker.
- Smoke and Step F are given `mode_a.readonly_broker`, so no POST object exists. `paper_invocation` refuses an order-capable broker outside `run`, and a GET-only broker inside it.

**FD-C-2 renewal (`P21_D11_TIER2_F3_OPERATIONAL_V1`).**
- It is built from the actual Step F records, plus `BTCUSD_asset.raw` and `SHA256SUMS`.
- **Fields:**
  - candidate commit and tree;
  - policy digest and fields;
  - the D11R report digest;
  - release SHA and experiment id;
  - stage and side;
  - observation timing and the S-11 public projection;
  - quote;
  - sanitized account (cash, equity and eligibility flags only);
  - exposure (held 0, FLAT, open orders 0, reconcile ok);
  - binding outcome only;
  - journal sequence numbers and head hash;
  - q, L and R and the feasibility inputs.
- **The reader independently recomputes:**
  - the policy, via `freeze`;
  - sizing, via `propose_entry`;
  - quote and metadata freshness;
  - R7, R8 and R12;
  - eligibility;
  - the raw asset to S-11 linkage;
  - `verify_pair` against the private record, when supplied.
- **D13 accepts the renewal only if all of these hold:** same experiment, same policy, same D11R basis, age ≤ `RENEWAL_MAX_AGE_S`, and ledger cash and flat state equal to Step F. Stale or changed evidence refuses. `renew()` always refuses, so there is no implicit renewal.

**FD-C-3 closure (`P21_F3_OPERATIONAL_CLOSURE_V1`).**
- It ships with the hash-chained journal.
- **Per order:** COID, intent sequence, request hash, terms, full authorization (approved and deadline times), proposal quote, terminal outcome, and fills with fee `UNVERIFIED`.
- **Also:** risk, ambiguity and refusal events; journal anchor and head; and the outcome.
- **Outcome classes:** NO_ENTRY, UNRESOLVED, RESIDUAL, ROUND_TRIP_COMPLETED_FLAT.
- The reader verifies the chain, anchor and head, and re-derives the outcome from the journal alone.
- **Certification** is `no` unless the result is verified flat **and** fees are verified. Paper FILL activity carries no fee field, so every real fill is journaled `OP_FEE_UNVERIFIED` and blocks certification, but not settlement or a risk-reducing exit.

**Mission constraints.**
- One BUY attempt (`max_entry_attempts=1`).
- Any further BUY is refused once an entry has filled under a D13 experiment.
- Typed approval for every proposal.
- No automatic retry: AMBIGUOUS orders are queried and never resubmitted.
- Recovery stays refused.

## Invariant → test map (author)

| Invariant | Test |
| --- | --- |
| Release gate: scope, gate, expiry, commit, malformed values, extra key, hash, one use | R1 |
| CLI refuses every command before credentials, I/O or consumption | R2 |
| Synthetic classes and FD-A-1 `f3_invocation` still refuse the paper broker; the paper engine refuses the StubBroker and the fixture adapter; GET-only vs order-capable broker per scope; lock released | B1 |
| Order-capable construction only in the D13 branch; gate → consume → credentials order | B2 |
| D15R: DECLINED, no SEND_INTENT, no POST; send gate closed even if `execute` is called | D1 |
| Step F export: reader passes; exactly one new receipt; no account id, account number or secret; private `verify_pair`; tampered q, equity or exposure each refused | S1 |
| Without a renewal, no proposal read and no implicit renewal; stale (> max age) refused; account changed after Step F refused; no POST | S2 |
| One round trip: one buy POST then one sell POST, IOC, BTC/USD; closure reader re-derives ROUND_TRIP_COMPLETED_FLAT with `certified=no` (fees unverified); venue flat; no leaks; tampered journal refused; second Step F refused (policy no longer reproduces); second BUY refused in-engine; no extra POST | T1 |
| Declined entry → NO_ENTRY | T2 |
| Lost POST: exactly one POST, AMBIGUOUS, UNRESOLVED (never flat or NO_ENTRY) | T3 |
| Existing legacy paper journal (a real legacy IOC order) resumes under P2.1; chain verifies | C1 |
| Network refused for the whole module | setUpModule |

**Mutations.** Each was detected by the named test, then restored byte-identical:

| Mutation | Detected by |
| --- | --- |
| M1: scope/broker check removed | B1 |
| M2: single-round-trip refusal removed | T1 |
| M3: stale check removed | S2 |
| M4: send admission always open | D1 |
| M5: account-changed check removed | S2 |
| M6: NO_ENTRY claimed despite an unresolved order | T3 |
| M7: sizing reproduction removed | S1 |
| M8: proposal reads without a renewal | S2 (it survived until the first S2 block was added) |
| M9: fee blocker removed | T1 |

## Final required run

Run once, from a clean worktree of `0633abd`; the tree was clean afterwards. Linux, CPython 3.12.3, `env -i`, no network.

| Stage | Result | Log SHA-256 |
| --- | --- | --- |
| intraday | 415 OK | `29959171ef45ed55869be07fe9a3cd97fa42f8a190addede4be2abfac3e502a8` |
| legacy | 214 OK | `d92fef39a4661578071355523b17c38ac1b5f551da1e8937ce6dfc005a87c899` |
| N-1/N-3 | 7 OK | `36023bcdc5f454aa634a752aba7fe3b0c9de99f28ed96a93221a45148ec0e46c` |
| N-2 | 3 OK | `898953525f538a7d3bce7d9cb0c3394f7436e8c74994fe6a042db1a7dba0fc2d` |
| parity | 16 + 12 OK | `79495c827e83f70238b84c7b50ce015b08c83dfc1cbe8d1417b2e3b5b28ddada` |
| G | 6 OK | `103f40f8a5d60264d84878d02ad691abd0ac36fdc7e54823a2c99ef0e7d185e6` |
| GPT probe | 3 OK | `1efaab5fea664de4bd4a84a1df67051636cc0642d2298aa37d2abbb46963792a` |
| A integration | 21 OK | `1ea0efa007adcc70db08eab0a55ae10acf1024d4cf93a62a7f626a23695ee773` |
| B gated | 17 OK | `8c9b10b2656ca261c7f9a05bd3ee2fd73195a5f0821bbb619d50ec82ac8d5071` |
| **C paper (new)** | **11 OK** | `c1a51b271f6781c935203932e2c50b4cb3ec39c45f71d700646398680ff5e59d` |

The C stage command, from `harness/`: `PYTHONPATH=.:tests_i python3.12 -B ../experiments/sl-pt-001/state_collector/EAR-0025/ofc164/test_p21_paper.py`.

## Residuals

**Execution-relevant (risks to the first trade; all fail closed):**
- **X1 — paper crypto fee mechanics are unverified.** If the venue deducts a BTC fee from the position intraday, reconciliation sees drift, halts and refuses the EXIT. The result would be UNRESOLVED residual exposure, and only the separately gated recovery path could address it. Nothing is claimed flat. Observable only from a real fill.
- **X2 — the exact policy binds to the verified equity.** `frozen_from` carries the equity value. Step F refuses unless the live cash and equity still reproduce digest `700c4ad…` from the D11R report. Pre-check: the account must be flat and in USD only, as at D11R.
- **X3 — `RENEWAL_MAX_AGE_S = 1800` is author-proposed.** FD-C-2 requires stale evidence to refuse but names no bound. GPT or the founder should confirm or set it.

**Evidence-invalidating:** none known.

**Deferable:**
- Journal FILL rows carry the adapter's `fee "0"`. These are annotated by `OP_FEE_UNVERIFIED`, and the closure exports `UNVERIFIED`.
- Operational observations still carry the inherited placeholder `fixture_binding: 0…0`.
- `p21_paper` imports the `order_transport` module (classes only) in GET-only commands.
- Windows has not been run, and real TLS was not exercised. The sealed transport is byte-unchanged and accepted.

## Runbook outline (NOT RELEASED; for after independent verification and founder acceptance)

**Pre-requisites:** a fresh PowerShell session in a clean clone at the accepted pin; the commit and tree verified; the D11R report `988d235f…` held locally; the registered paper state root; and `APCA_*` keys only in the session.

1. **D15R:** GPT publishes the `FD-D15R` record and the founder adopts it. Run `smoke`. Expect one proposal, `SMOKE_DECLINED`, and no order.
2. **Step F:** the `FD-STEP-F` record. Run `stepf --out <new folder>`. Expect `STEP_F_RENEWAL_EXPORTED`. Return the renewal JSON and its SHA-256 (public-safe).
3. **D13:** the `FD-D13` record with the same `experiment_id`, issued within the renewal age. Run `run --renewal <stepf folder> --out <new folder>`.
   - Type `APPROVE <id12>` for the BUY, then the EXIT(s). Anything else declines.
   - Expect a classification line and `certified=no` (fees unverified).
   - Return the closure folder.
4. **Independent verification** of the closure, then founder acceptance.

Every step stops on any `refused:` line. A failed run consumes its release, and nothing is retried automatically.

## Next

GPT reviews the exact candidate and issues a bounded Codex verification assignment covering:
- the changed surfaces (the seams, p21_paper, and the two test-expectation changes);
- the critical negative controls;
- X1 to X3.

Founder PowerShell NONE. D15R, Step F and D13 remain separate releases.
