# OFC-105 (Saturday resumption) — Claude independent verification and acceptance disposition

Activation **NONE**. Track A **HOLD**. FD-102B offline scope only. Dispatch received from the founder 2026-12-05 (GPT strategic coordination). No order submission, broker connectivity, recovery, automation or live capital. No settled finding reopened.

## 1. Pins

| Item | Value | How verified |
| --- | --- | --- |
| Candidate | `a31158aeeb9a3de1407172273ea13c75c117037e` | fresh clone; `git rev-parse` |
| Candidate tree | `64d7950b77599810fbc019d5f90a4b0d7343da62` | `git rev-parse a31158a^{tree}` — matches Codex return and OFC-107 |
| Codex branch head | `codex/ofc-105-p21-f4` @ `12eefe6` (package index only; no harness change after `a31158a`) | `git show --stat` |
| Control (pre-fix parent) | `0939e6b7fe41e6310ebb4cae379c322e7d8e1258` | separate worktree |
| GPT index | `gpt/strategic-dispatches` @ `e9177ad` | `INDEX.md` still names OFC-103 active; this dispatch was founder-relayed and is not yet on the branch |

The Codex ZIP links in `OFC105_P21_F4_REVIEW_PACKAGE.md` point to a ChatGPT file library and are not reachable from this environment. All results below come from the Git object store; the ZIP SHA-256 values (`5d3970f1…`, `8b24e50d…`) were **not** checked.

## 2. Executed in this session by Claude

Fresh Linux environment. `env -i PATH HOME PYTHONNOUSERSITE=1`, credentials absent, run from `harness/`.

| Suite | py3.13.18 | py3.11 / 3.12 |
| --- | --- | --- |
| targeted `test_ofc103_p21.py` | **23/23** | — |
| `tests_i` (includes targeted) | **399/399** | 399/399 · 399/399 |
| legacy `tests` | **214/214** | — |
| historical P2 standalone verifier self-test | **11/11** | — |
| Claude oracle self-test | 15/15 | — |
| Claude P2.1 engine route | PASS | — |
| A1–A16 | 16/16 | — |
| C1–C12 | **12/12** (control `0939e6b`: **8/12**, failing C2, C3b, C10, C12) | — |
| Claude standalone P2.1 closure verifier self-test | 13/13 | — |
| **New D1–D8 (this session)** | **8/8** (control: 2/8) | 8/8 · 8/8 |
| **New R1 (this session)** | **FAIL → finding F-5** | FAIL · FAIL (identical) |

The OFC-107 tool bundle was decoded from the **base64 copy** on this branch (`f7b7e5ed…` → `8a905194…`) and checked with `SHA256SUMS` before use. These are re-executions in a new environment, not copies of the earlier OFC-107 results.

**Evidence class.** These are independent non-author executions of Codex code. The A, C, D and R suites and the standalone verifier are Claude-authored, so they are not self-certifying and GPT execution of them is still outstanding. All evidence here is **synthetic** (StubBroker, frozen or scripted clocks).

## 3. F-4 challenge (missing proof and contradictory classification)

Probe file: `ofc105s_claude_f4_probe_test.py`. Every forgery is re-chained and re-manifested, so the forger has full write access to the bundle.

| ID | Attack | a31158a | 0939e6b |
| --- | --- | --- | --- |
| D1 | Grid field of the bound observation substituted in the journal | refused | refused (audit: raw normalization) |
| D2 | Proof bound to a superseded observation digest | refused | **accepted** |
| D3 | Proof carries the wrong `quantity_increment` | refused | refused (audit) |
| D4 | Partial proof: each of the 3 fields kept alone | refused ×3 | **accepted ×2** |
| D5 | Grid-sized SELLABLE inventory relabelled DUST, with dust quantity and labels made consistent | refused | **accepted** |
| D6 | Residual check time moved past metadata age; label kept ELIGIBLE | refused | n/a (no check-time evidence) |
| D7 | Embedded residual quote edited (bid 1/ask 2), relabelled BELOW_NOTIONAL_FLOOR/UNRESOLVED | **accepted** — residual R-1 | n/a |
| D8 | Exact-zero residual `observation_digest` replaced | **accepted** — residual R-2 | — |

The proof is enforced by **two independent layers**: `_derive_residual` in `p21_closure`, and the earlier `audit()` check in `p21_evidence.py:179–194`. The audit check binds `reconcile_seq` to a passing RECONCILE with no intervening activity, and checks the observed `min_trade_increment` against the policy grid. My first draft of D8 assumed the residual policy digest was unchecked when the inventory is exactly zero. That was wrong: the audit catches it whenever a proof is present. I narrowed D8 to the field that really is unchecked and left the correction visible in the probe docstring.

**F-4: CLOSED (re-confirmed).** No missing-proof or contradictory-classification forgery that changes the **disposition** was accepted.

## 4. New finding F-5 — honest closure is not certifiable at a freshness boundary under an advancing clock

**Mechanism.** `OfflineEnvelopeEngine.closure()` works from several clock readings:
- the base `closure()` evaluates `residual_state()` separately for `exposure_state` and for `position_state`;
- `p21.closure()` then evaluates it a third time;
- it then reads `clock()`/`monotonic()` once more for `checked_utc_ns`/`checked_mono_ns`.

Each evaluation reads the clock. `_derive_residual` re-derives the class at the **recorded** time.

**Reproduction (R1).**
- Setup: honest run, EXIT declined, the clock advancing 1 ns per read during closure only, scanned in 1 ns steps across the 15 s quote-freshness boundary (44 offsets).
- Result: **10/44 honest bundles are refused** ("residual taxonomy contradicts reconstructed evidence").
- Contradictions observed include:
  - `exposure_state=SELLABLE` with `position_state=UNRESOLVED` inside one CLOSURE record;
  - all labels ELIGIBLE, while the recorded check time already lies past the boundary.
- The result is identical on py3.11, 3.12 and 3.13.

**Cross-check.** Claude's standalone verifier (`ofc107_p21_closure_verifier.py`, which imports nothing from the candidate) agrees with Codex's `p21_closure` on all 44 bundles: 34 certify and 10 refuse.

**Classification.**
- *Implementation defect, fail-closed.* No false certification results; the bundle is refused.
- *Unobservable by the existing suites*, because every suite clock is frozen during closure.
- *Not reachable in the FD-102B synthetic scope* as executed.
- *Reachable* by any real clock, i.e. the F-3 / operational path. The metadata-age boundary has the same structure; in this fixture it was masked because the quote ages out first.

**Smallest correction (for Codex; not implemented by Claude).**
1. Take one `(utc, mono)` snapshot at the start of closure.
2. Classify once against that snapshot.
3. Derive `exposure_state`, `position_state` and `P21_RESIDUAL.state` from that single classification.
4. Record the same snapshot.
5. Adopt R1 as a regression.

No policy or FD-102A change is needed.

## 5. Acceptance disposition

| Subject | Disposition |
| --- | --- |
| F-4 correction at `a31158a` | **ACCEPTED — CLOSED** |
| `a31158a` as the P2.1 offline synthetic candidate (FD-102B scope, C8 synthetic) | **ACCEPTED, offline synthetic scope only** |
| `a31158a` for any real-clock, F-3-bound or operational use | **NOT ACCEPTED — F-5 open** (in addition to F-3) |

This disposition does **not** support, and no inference here should be drawn toward: flatness of any real account, completion of any real execution, operational provenance, or production readiness. It covers one persisted synthetic invocation per fixture.

## 6. Outstanding deficiencies

| ID | Severity | Owner | Note |
| --- | --- | --- | --- |
| **F-5** | Consequential for operational use; fail-closed | Codex | Single-snapshot closure (§4) and R1 regression |
| F-3 | Operational blocker (unchanged) | Codex / founder | Real adapter with cancellable total I/O and provenance |
| R-1 (D7) | Non-blocking | Codex with F-3 | The residual quote is not bound to journaled market evidence, e.g. the EXIT PROPOSAL `L`. It changes only the SELLABLE/UNRESOLVED label; disposition is unchanged, and entries and operational closure stay `no`. This is a provenance item. |
| R-2 (D8) | Nit | Codex | The exact-zero residual `observation_digest` is unchecked; disposition is unaffected |
| N-5 | Accepted (carried) | — | A sub-grid residual without a proof raises rather than returning UNRESOLVED; this fails closed |
| GPT execution | Open | GPT | Exact-pin `a31158a`, plus the OFC-107 bundle and this probe archive |

## 7. Smallest necessary next step

The **Codex F-5 single-snapshot correction** on top of `a31158a`, kept within FD-102B, with R1 adopted as a regression. Claude would then re-run R1, D, C and the full suites on that exact pin. GPT exact-pin execution of `a31158a` (or its successor) and the Claude tools continues in parallel. No founder decision is required yet.

## 8. Archive for reproduction

| File | SHA-256 |
| --- | --- |
| `ofc105s_claude_f4_probes.zip` | `07de796c5e54b1bd5f76753b5b823afd306bd5235d980d65e40f11d681f6e353` |
| `ofc105s_claude_f4_probes.zip.b64` (76-col; `base64 -d` / `certutil -decode`) | `60beeae382409f28966540840ed99845006a7515e7e17b8ae12f17521b8cd67a` |
| `ofc105s_claude_f4_probe_test.py` | `077feb94ca39756671ae9a00755ddf88d29126d12872be385a1dab2b7000ec3e` |

The archive needs the OFC-107 bundle (`ofc107_claude_tools.zip`, `8a905194…b200`) for its helpers. Its commands are in `README.txt`. Claude decoded the b64 copy, checked the sums and re-ran D 8/8 from the extracted files.
