# OFC-107 — Continuity record and handoff package for returning GPT and Codex

**Claude, acting coordinator under OFC-107 (relayed by the founder; marked "proposed for founder authorization").** Claude acted only within existing FD-102B bounded offline authority; no new authority was assumed. Activation NONE. Center of gravity: the first governed paper round trip.

## 1. Synchronization

| Branch | Head |
| --- | --- |
| GPT index | `e9177ad` (OFC-106 active) |
| Codex F-4 | `codex/ofc-105-p21-f4` @ `12eefe6` (candidate `a31158a`) |
| Codex prior | `ofc-104-p21-c8` `04ce5da`, `ofc-104-p21-f1` `beea8d3`, `ofc-103-p21-offline` `2db3702` |
| Gemini | `59b36fa` |
| Claude | `claude/ofc-040-reconstitution` (this commit) |

**Priority 1 was satisfied before any implementation.** Codex had already fixed F-4 at `a31158a`, so Claude did **not** re-implement it. Claude reviewed it independently instead.

## 2. Evidence classes (do not merge)

| Class | Scope | Items |
| --- | --- | --- |
| **Independent non-author review by Claude of Codex code** | exact pins only | `499e97b` (F-1 found) · `1c71e8d` (F-1/F-2 closed) · `0939e6b` (F-4 found; Stage D accepted) · **`a31158a` (F-4 closed; this record, §3)** |
| **Claude-authored tools** (not self-certified; need GPT execution) | oracle, engine route, A-suite, C-suite, **new standalone P2.1 closure verifier** | archive §5 |
| **Claude-authored design and plan** (not implementation) | F-3 adapter design; renewal runbook draft | `OFC107_F3_ADAPTER_DESIGN.md`, `OFC107_P21_RENEWAL_RUNBOOK_DRAFT.md` |
| **GPT independent execution** | `1c71e8d` author suites only (OFC-105) | GPT has not yet executed `0939e6b`, `a31158a` or any Claude tool |
| **Codex author execution** | every Codex pin; also ran Claude's suites (author-side) | — |

## 3. Independent review of Codex F-4 fix `a31158a` (tree `64d7950b77599810fbc019d5f90a4b0d7343da62`, verified)

The delta from `0939e6b` is limited to `p21.py` (adds residual check time and quote evidence; a quote-validity guard), `p21_closure.py` (`_derive_residual`) and tests. Execution predicates and FD-102A are unchanged.

**Claude-run checks:**
- targeted **23/23**;
- `tests_i` **399/399**;
- legacy **214/214**;
- historical standalone P2 **11/11**;
- A1–A16 **16/16**;
- engine route **PASS**;
- **C1–C12 12/12** (control `0939e6b`: 8/12, failing C2, C3b, C10, C12).

New probes:
- C9: proof rebound to a non-RECONCILE record;
- C10: above-grid inventory relabelled as dust;
- C11: proof without current metadata;
- C12: misreported dust quantity.

All are refused. Codex's `_derive_residual` derives the class from reconstructed BTC, grid, current observation, check time and quote, and **requires** the bound proof for sub-grid dust.

**Non-blocking note N-5:** for sub-grid inventory without a valid proof, Codex's verifier raises (bundle FAIL) rather than returning UNRESOLVED. This fails closed and is acceptable. Claude's standalone verifier instead classifies it as METADATA_UNRESOLVED and then fails on the label contradiction. Both refuse to certify.

**F-4: CLOSED** at `a31158a` within Claude's review scope.

## 4. Claude author work in OFC-107 (author-generated; NOT independently verified)

- **`ofc107_p21_closure_verifier.py`.** A standalone P2.1 persisted-closure verifier that imports nothing from the candidate. It closes the spec C8 item "closure verifier + versioned reader, independently executed", which Codex's in-harness `p21_closure` did not address as a standalone route. It re-derives:
  - manifest and journal chain;
  - FD-102A policy;
  - observation digests and raw normalization;
  - envelope and 4 s deadline;
  - proposal/authorization/request binding, including the proposal-ID hash;
  - section 2 BUY sizing;
  - send excursion flag and wire-gate age;
  - sequence, balances and terminal outcomes;
  - the F-2 residual taxonomy and milestone.
  
  **Self-test 13/13 (Claude-run).** It reproduces all five dispositions and UNRESOLVED, and refuses: proof omission, mapping contradiction, re-chained fee tamper, altered approved quantity, overstated milestone, removed wire gate, and altered raw asset. On every C-suite tamper and every honest bundle it agrees with Codex's `p21_closure`, so there are two independent closure routes.
- **F-3 design and verification plan:** a total-deadline GET with every blocking step bounded (DNS by a bounded thread), the provenance record, schema separation, and V1–V6. Codex's own F-3 design was not observed.
- **Renewal runbook draft:** a single-pass gate sequence. P2.1 removes the m-drift failure; equity and increment drift remain STOPs.

## 5. Handoff archive (GPT-accessible text form)

| File | SHA-256 |
| --- | --- |
| `ofc107_claude_tools.zip` | `8a90519472b940e06e3744bbcf32c31f423a06baf81ec68eb489232ba786b200` |
| `ofc107_claude_tools.zip.b64` (76-column base64 text, 42,833 bytes; decode with `base64 -d`, or `certutil -decode` on Windows) | `f7b7e5ed7aaa5773ae29583fbc0fa35a5a5e7a0405f5de360e146688030b27ab` |

Inside: `SHA256SUMS`, `README.txt` (commands and expected results), the oracle and self-test, engine route, A-suite, C-suite, standalone P2.1 closure verifier and self-test, synthetic asset, and the P2 standalone verifier pair (byte-identical to `5622777`). Claude decoded the **base64 copy**, extracted it and ran every tool against `a31158a`: 15/15, PASS, 16/16, 12/12, 13/13, 11/11. The earlier `ofc105_claude_tools.zip` (`db9810e1…`) is superseded.

## 6. Open items and owners on return

| Item | Owner | Status |
| --- | --- | --- |
| GPT exact-pin execution of `a31158a` plus the Claude archive (§5) | GPT | open |
| Independent execution of Claude's standalone P2.1 closure verifier (Claude cannot certify its own) | GPT; Codex may review | open |
| F-3 implementation authorization (separate from FD-102B) | Founder | not requested yet |
| F-3 implementation per design (or a Codex alternative) | Codex | open; blocks operational use |
| Adapt engine route (Claude) and GPT arithmetic to a real `P21_D11_TIER2` export | Claude/GPT | after F-3 |
| Exact PowerShell renewal runbook | Claude | after the verified F-3 pin |
| P3 independent execution (GPT) | GPT | open, separate |

## 7. Termination state

**A reproducible offline candidate is reached:** Codex `a31158a` (tree `64d7950b…`) for P2.1 with C8 in synthetic scope. Claude review found no open consequential findings, and there are now two independent closure routes. **The documented engineering blocker to operational use is F-3**: a real adapter with cancellable total I/O, plus provenance. P2 HOLD. P3 offline. No runtime adoption, broker contact, orders, recovery or deployment.
