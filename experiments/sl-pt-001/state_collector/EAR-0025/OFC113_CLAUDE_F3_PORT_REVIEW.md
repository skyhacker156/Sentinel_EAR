# OFC-113 — Claude independent exact-pin review of the Codex F-3 offline port

Activation **NONE**. Track A **HOLD**. Authority: FD-F3-2 **offline only** (`5e6de48`); scope per OFC-113 (`a9b2368`).

**Pin.**
- Candidate `ed4cd3f80a7323a7f5dc86ce49674e13637b7ec0`, tree `a2d5bbac13d0d6a5ed26fae5a01a511887dae9f8` (verified).
- The branch head `ddf0e1e` adds documentation only; there is no harness change after the candidate.
- The checkpoint `f519620` has a harness identical to `0d6923d`.

**Delta.** 15 files, +912/−30:
- new: `f3_fixture.py`, `f3_provenance.py`, `test_ofc112_f3.py`;
- gated hooks in `p21.py`, `lifecycle.py`, `binding.py`, `mode_a.py`, `preflight.py`;
- kind-aware readers in `p21_evidence.py`, `p21_stage_d.py`, `p21_closure.py`.

## Executed by Claude (`env -i`, credentials absent, no network)

| Suite | 3.11 | 3.12 | 3.13 |
| --- | --- | --- | --- |
| `tests_i` | 408/408 | 408/408 | 408/408 |
| legacy `tests` | 214/214 | 214/214 | 214/214 |
| `test_ofc112_f3` (E1–E12 integration) | 8/8 | 8/8 | 8/8 |
| **G1–G6 (Claude, new)** | 6/6 | 6/6 | 6/6 |

These were also run on py3.13:

| Check | Result |
| --- | --- |
| Oracle self-test | 15/15 |
| Engine route | PASS |
| A1–A16 | 16/16 |
| C1–C12 | 12/12 |
| D1–D8 | 6 refused, plus 2 documented accepted residuals on the legacy route |
| R1 | OK |
| R2 | 2/2 |
| Standalone closure verifier self-test | 13/13 |
| Historical P2 standalone | 11/11 |
| Codex `ofc112_parity.py` | 12/12 |

The reference v2 matrix (37/37) was executed earlier by Claude and by Codex and is unchanged at `c1cab91`. The F-4 and F-5 properties survive the port.

## Code review (non-author)

- **Faithful port.** `f3_provenance.py` is reference v2 with only the schema and source renamed to fixture identifiers. That prevents any fixture/operational kind confusion.
- **E10 per OFC-113.** `F3FixtureEngine._read_asset` allows a D11R-stage read only when `d11r is True`, and an execution-stage read only when `execution_fixture and renewed`. The adapter type is pinned to `AssetReplay`. There is no URL, credential or order-transport constructor. The `--p21` routes in `mode_a` and `preflight` exit before any policy load or transport construction.
- **E9 per OFC-113.**
  - `check_renewal_binding` is read-only.
  - `renew` checks binding before and after the export, then calls the existing `record_d11_receipt`, which adds exactly one entry.
  - Codex's test compares the registry JSON before and after, and checks that a refused binding leaves it unchanged.
- **Binding.** The binding is re-checked before every observation and before send (`F3_SEND_BINDING`). The audit requires a verified send binding for a valid wire gate.
- **Deadlines and provenance.**
  - Engine time and transport time are both captured.
  - Freshness is anchored on the transport start (`fresh_*`).
  - The reader cross-checks the private record against the journal timing fields.
  - The send-stage deadline is matched to an **independent AUTHORIZATION row** (OFC-112 requirement).
- **R-1 (quote provenance) closed in F-3 mode.** The residual quote must equal the last journaled `F3_QUOTE`.
- **Fees.** Both fee fields are required, contradictions are refused, and every FILL is bound to `F3_FEE` evidence.

## Independent probes G1–G6

Each is a refusal or zero-effect check, with the actual refusal reason inspected, not just the pass count.

| ID | Attack | Result |
| --- | --- | --- |
| G1 | Private D11 receipt withdrawn **after** a successful renewal | Every later observation is refused ("fixture binding refused"); 0 further adapter calls; 0 submits; NO_ENTRY |
| G2 | Execution fixture disabled after renewal, full run | "fixture stage authorization absent"; adapter calls stay at 1 (D11R only); 0 SEND_INTENT; 0 submits |
| G3 | Search every persisted byte (closure bundle, provenance files, Tier 2 export, journal) for the account id, the D11 commitment and the binding key | none found |
| G4 | Re-chained `F3_SEND_BINDING` verified→no | refused: wire gate disposition mismatch |
| G5 | Re-chained residual quote forgery (my D7 attack, now in F-3 mode) | **refused**: residual quote differs from fixture market evidence |
| G6 | Re-chained removal of `F3_FEE` rows | refused: unbound fee evidence |

G1 is a revocation case that Codex's E5 (account mismatch) does not cover. G5 shows that R-1 is closed for the F-3 kind; the legacy kind still documents it as an accepted residual (D7).

## Findings

There is no consequential finding. Three non-blocking items carry forward to any operational authorization:

| ID | Item | When it must be resolved |
| --- | --- | --- |
| N-1 | The full private provenance record (`observation.f3_fixture.record`: peer address, kept headers) is embedded in the journaled observation, not only its digest. The design intended the journal to carry `provenance_sha256` only. The public Tier 2 export correctly carries only the public projection (G3 clean; no account material). | Before any journal is published or used in an operational S-11 export |
| N-2 | The harness proves the adapter **contract** with `AssetReplay`. The sealed network adapter (`alpaca_asset_get`) is proven only in the reference matrix. The conformance of the real adapter's `Result` to the harness has not been exercised, by design under offline authority. | At operational integration |
| N-3 | The execution binding callback is supplied by the test here. An operational constructor must use the `bind_execution` verifier per D-F3-1, which includes the retired-root and state-root checks; `check_renewal_binding` has no root input. | At the operational constructor |

## Disposition

| Subject | Disposition |
| --- | --- |
| `ed4cd3f` as the F-3 **offline** port (FD-F3-2 scope, OFC-113 E9/E10) | **ACCEPTED** |
| F-3 operational provenance | **OPEN**. Still outstanding: S-11 real export, Windows execution, operational D11R, real adapter conformance (N-2), N-1, N-3 |
| P2.1 baseline properties (F-4, F-5) after the port | Preserved |

No flatness, operational readiness or real-broker behaviour is inferred. Every result here uses synthetic evidence: replay adapter, synthetic binding, stub fills.

**Next step.**
1. GPT runs the consolidated exact-pin execution of `0d6923d`, `ed4cd3f` and the Claude tool archives.
2. Codex's Windows readiness proposal is reviewed as a pinned runbook.
3. No founder decision is required now. The operational gates stay separate.

| File | SHA-256 |
| --- | --- |
| `ofc113_claude_f3_port_probe_test.py` | `157376080fed32d9a8ba368a2d49a3e3c07cea2771a92389afb569d4db38abfb` |

Run it from the candidate's `harness/` with `ORACLE_DIR=<OFC-107 tools> PYTHONPATH=.:tests_i:<dir>`, then `python -B -m unittest -k test_G ofc113_claude_f3_port_probe_test` → 6/6.
