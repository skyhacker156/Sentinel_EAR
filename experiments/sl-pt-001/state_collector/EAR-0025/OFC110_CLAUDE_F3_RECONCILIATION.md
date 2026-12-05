# OFC-110 — Claude reconciliation of the Codex F-3 design review

Activation **NONE**. Track A **HOLD**. This is design and offline reference work only. There is no harness change, broker contact or order, and FD-F3-2 is not assumed.

**Pins.**
- Codex review: `aad18a8`.
- Reference v1: `3c3e7d3`, `ofc109_f3/`, left unchanged.
- **Reference v2: `ofc110_f3/` (this commit).**
- P2.1 candidate: `0d6923d` (tree `e80c4235…`).

**Delta.**
- `deadline_get.py`: DNS lock and wait time fixed; sealed entry point added; TLS allowlist added.
- `provenance.py`: schema v2.
- `test_f3.py`: 27 → 37 cases.
- `fixtures.py`: unchanged.

**Evidence.**
- Claude-run, Python 3.13.18, loopback only: **37/37**, three consecutive runs.
- Author-generated, so not self-certifying.
- One Python version only, per the OFC-110 compute discipline.

## Codex findings, checked against source

Every source claim about the reference was confirmed. The harness claims (`binding.py:152`, `lifecycle.py:734/953`, `p21_closure.py:17`) were confirmed at `0d6923d`.

| Surface | Disposition | Focused check |
| --- | --- | --- |
| **S-7** DNS duration sampled before the lock; lock wait unbounded | **Corrected in reference.** The lock is acquired with the remaining-time timeout. Remaining time is recomputed at the join. A late result is never read. | F27 (lock held → `dns` within budget, 0 accepts); F28 (lock held for 60% of B plus a stalled resolver → within budget); F29 (late address never connected) |
| **S-7** Injection points reachable alongside credentials | **Corrected.** `alpaca_asset_get(credential_headers, stop_mono_ns, tls_floor)` is the only credential path. It has a fixed origin, path and port, a strict TLS context (`CERT_REQUIRED`, `check_hostname`) and the system resolver. The generic transport refuses credential headers before any I/O. A sealed call off-origin or without TLS is refused. | F30 (credentials refused, 0 accepts); F31 (exact signature, strict contexts, off-origin and plaintext sealed calls refused) |
| **S-8** TLS check used a `TLSv1.` prefix | **Corrected** in both transport and provenance. The allowlist is {1.2, 1.3}, or {1.3} under FD-F3-5. | F32 (negotiated version outside the allowlist → `tls:version`); P02 (1.0, 1.1, 1.4, SSLv3 rejected; 1.2 rejected under a 1.3 floor) |
| **S-2** Engine and transport times conflated; clipped budget not reconstructible | **Corrected in schema v2.** New fields: `engine_call_mono_ns`, `approval_stop_mono_ns`, `engine_received_{mono,utc}_ns`. Required: `stop = min(call + 4 s, approval_stop)`, and `call ≤ start ≤ received ≤ engine_received < stop`. The UTC order is checked too. | P03 (unclipped stop, order violations, receipt at stop, send without approval stop: all refused) |
| **S-8** `verify_pair` weak at the reader boundary | **Corrected.** It now takes `normalize`, `journal_seq` and `expect{stage, side, proposal_id, policy_digest}`. It re-derives fields from the raw body and checks the endpoint. | P04 (7 mismatch cases refused) |
| **S-2** Adapter result contract | **Design rule D-F3-2.** See below. | E7, E8 |
| **S-1, S-5, S-6** Binding API | **Design rule D-F3-1.** | E9 |
| **S-3, S-4** `_p21_offline()` gates | **Design rule D-F3-3.** | E10, E11 |
| **S-9, S-10** Readers require fixture markers | **Design rule D-F3-5.** | E12 |
| **S-11** Operational export contract | **Open.** It cannot be defined or verified without a real export; a loopback result is not a substitute. | after FD-F3-2 |

**Controls.** Run against the v1 transport:

| Check | v1 result | Reading |
| --- | --- | --- |
| F27 | hangs (killed at 15 s) | v1 defect |
| F28 | 0.961 s against a 0.72 s ceiling | v1 defect |
| F30 | credentials accepted | v1 defect |
| F29 | passes | confirms existing behaviour; not a v1 defect |

## New finding: Claude self-correction C-F3-1 (privacy; not raised by Codex)

In v1, the HMAC account commitment (`account_binding`) was persisted in two places:
- the journaled P21_METADATA observation;
- the private provenance record.

That exceeds the adopted rules:
- **FD-2** permits the commitment only in the OS-protected local registry; it is never exported, logged or committed.
- **EAR-0022** forbids persisted account identifiers, including hashed forms.

v2 persists **only** the outcome of the live binding verifier: `binding_verified: "yes"`. A record without it is refused. The v1 field is rejected (P05).

I applied the strict reading, so **no founder decision** is required. The consequence is that offline verification can no longer re-check the account binding. It remains a live pre-observation and pre-send gate.

## Design rules for the harness port (Codex, under FD-F3-2 only)

- **D-F3-1 (binding).**
  - Split out a read-only `binding_check(home, report_path, account_id) -> failures`. It writes nothing to the registry and is used by D11R and before each observation.
  - `bind_execution` is used only at D13 engine construction. It may register the root, and it returns the verifier callback.
  - The engine keeps that callback and invokes it before every operational observation and every send.
  - Provenance stores only the outcome.
  - `mode_a` and P2 construction are unchanged. P2.1 operational construction is a separate constructor.
- **D-F3-2 (adapter contract).**
  1. The engine records `engine_call_mono_ns` and computes `stop = engine_stop(call, approval_stop)`.
  2. It calls `alpaca_asset_get(..., stop)`, which returns `Result` with an immutable `bytes` body and the transport timings.
  3. It records its own receipt after the call returns. It **refuses** if `engine_received_mono_ns ≥ stop`, which covers a slow return after a transport-level success.
  4. It builds the provenance record (v2) and then the journaled observation.
- **D-F3-3 (release gates).**
  - Replace the `_p21_offline()` uses at `lifecycle.py:734/953` with explicit predicates:
    - `offline_fixture()`: today's semantics;
    - `operational_release()`: an FD-F3-2 release record, an operational adapter kind, and a D11R pass on this root.
  - Terminal-fee handling requires immutable fee evidence in either mode.
  - F-5's single post-reconciliation snapshot is preserved; closure code is not touched by F-3.
- **D-F3-5 (reader kinds).**
  - Every reader (evidence, Stage D, closure) requires an exact bundle kind, `FIXTURE` or `OPERATIONAL`, and refuses the other.
  - Operational readers call `verify_pair` with an independent normalizer.
- **D-F3-6 (freshness anchor).**
  - Metadata age is measured from the transport start (`start_utc_ns`/`start_mono_ns`): the earliest moment the venue could have produced the body.
  - This is stricter than the engine's current post-return timestamp, and no FD-102A value changes.

**Proposed integration checks** (offline, to accompany the port):

| Check | What it establishes |
| --- | --- |
| **E7** | A delay after transport success pushes engine receipt to ≥ stop → refusal, zero POST |
| **E8** | Freshness is computed from transport start, at the boundary ±1 ns |
| **E9** | D11R leaves the registry bytes unchanged; the verifier callback is invoked before each observation and send; a binding failure → zero POST |
| **E10** | No `operational_release()` → zero POST and no adapter call |
| **E11** | A fee without immutable evidence → terminal-fee gate refuses |
| **E12** | Wrong-kind bundles in both directions (FIXTURE→operational reader, OPERATIONAL→fixture reader) are refused at all three readers |

## Founder decisions (pending; no change in substance)

- **FD-F3-1, FD-F3-3, FD-F3-4:** unchanged.
- **FD-F3-5:** now an implemented parameter (`tls_floor`). The recommendation stays TLS 1.2.
- **FD-F3-2:** its scope now includes D-F3-1 to D-F3-6 and checks E7–E12.
- **FD-F3-4 (external anchor):** v2 records contain no account commitment, so the anchored manifest digest discloses nothing account-derived.

## Blockers and next step

**Blockers.**
- F-3 stays open until FD-F3-2 authorizes the port and the port passes E7–E12 and the 37-case matrix.
- S-11 needs a real operational export.

**Next step.**
1. Codex inspects the v2 delta and runs the 37-case matrix once on any supported Python version.
2. GPT then consolidates the founder decision package and the outstanding exact-pin execution of `0d6923d`.

| File | SHA-256 |
| --- | --- |
| `ofc110_f3_package.zip` | `e505563f9dd4850aac95fc3c6f19bc41fa206108fe57a8aa2df2e8b88bb3ed6d` |
| `ofc110_f3_package.zip.b64` | `e31976fba058d13d71a16715bd702e2e19c143c3a4929fbd176d3ac08b056730` |

Claude decoded the b64 copy, checked the inner `SHA256SUMS` and re-ran the matrix 37/37 from the extracted files. Run with `python3 -I -B test_f3.py`; it needs the system `openssl` binary and uses loopback only.
