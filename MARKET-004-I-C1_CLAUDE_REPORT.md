# MARKET-004-I-C1 — Report binding correction (Claude)

Sentinel Labs / Subutai / MARKET-004-I-C1 · 17 December 2026 · Targeted correction against candidate d5a3d77 (independently verified 12/12 checksums, 87/87 tests).

- Synthetic testing only. No credentials, no acquisition, no financial execution. Activation NONE.
- The observer engine, fixtures, ledger, m001, report gate and all acquisition code are **unchanged.** Only `hist_run.py` and `test_hist.py` changed.
- The three synthetic reference ledger hashes are reproduced.

`MARKET-004-I.sha256` is superseded by `MARKET-004-I-C1.sha256`.

## Defect

`verify_binding` checked hashes, the ledger chain and the session id. It never checked the report's *semantic* fields. It therefore accepted independent edits of:

- `selected_ell_s` (30 to 60);
- `retrospective` (true to false);
- `classification` (to PROSPECTIVE).

## Fix: bind by re-derivation

`hist_run.derive(archive, ell_s)` is the single deterministic path from a sealed archive and a latency to the ledger and the semantic report. `replay` writes its output.

`verify_binding(archive, out)` now returns `(ok, reasons)`, and the CLI exits 2 on failure. It checks:

1. **Archive:** every file digest and the seal (any failure rejects).
2. **Ledger:** hash chain valid, and the ledger bytes **identical to a fresh deterministic replay** of the archive.
3. **Fixed invariants:**
   - `classification == RETROSPECTIVE_EXPLORATORY`;
   - `retrospective is True` and `synthetic is False`;
   - assumptions equal to the declared list;
   - `selected_ell_s` in {30, 60};
   - every gate row has that `ell_s` and status RETROSPECTIVE_EXPLORATORY;
   - the archive seal matches in both places.
4. **Full semantic equality:** the entire report, except the unbound `resources` block, must equal a fresh derivation at the report's stated latency. Changed, added and removed fields are all rejected.

**What "run configuration" binding means.** A report is accepted only if it is *exactly* what the frozen code derives from the sealed archive at its stated latency. A report relabelled from 30 to 60, even with its gate rows edited to match, is rejected whenever the genuine ℓ = 60 derivation differs. It always differs once any 60-second outcome differs; in Example 3, REVERSE's SA is 1 at 30 s and 0 at 60 s.

If two latencies happen to derive byte-identical reports, the report *is* a valid derivation for both. No independent record of which command was typed exists without an external commitment (for example, committing the run configuration hash to Git before replay). That is noted as a limitation.

**Cost.** `verify` re-runs the replay: about as long as the original replay.

## Mutation regression tests (16 new; 104 total pass on Python 3.12.3 and 3.13)

All mutations are made on an Example 3 archive, where ℓ = 30 and ℓ = 60 derive different reports.

| Mutation of report.json | Result |
|---|---|
| Untouched | accepted, no reasons |
| `selected_ell_s` 30 → 60 | rejected |
| `selected_ell_s` and all gate `ell_s` → 60 | rejected |
| `selected_ell_s` → 45 | rejected |
| `retrospective` → false | rejected |
| `synthetic` → true | rejected |
| `classification` → PROSPECTIVE | rejected |
| A gate status → REPORTABLE | rejected |
| Assumptions shortened | rejected |
| A pair's concordant count + 1 | rejected |
| A fresh-quote share edited | rejected |
| `archive_seal`, `binding.ledger_sha256` or `session_id` edited | rejected (3 cases) |
| An extra field added (`validated: true`) | rejected |
| `resources.derive_s` edited | **accepted** — documented as unbound run observations |
| A genuine ℓ = 60 replay | accepted |
| Relabelled ℓ = 30 compared with genuine ℓ = 60 | differs, demonstrating that relabelling is detectable |
| An archive manifest edited after replay | rejected, with reason "archive: …" |

The existing tests were updated for the `(ok, reasons)` return value and the renamed `derive_s` resource field.

## Minimal interface for future WebSocket capture (documented, not implemented)

A future live capture can reuse the seal, derivation and verification paths unchanged if it provides the following.

1. **Archive layout.** Gzipped frame files, `frames_<nnnnn>.jsonl.gz`. Each line is `{"recv_ns": <int local receipt ns, UTC epoch>, "frame": [<raw messages exactly as received>]}`, in receipt order, with no reordering or editing.
2. **Manifest.** The same digest and seal scheme as `seal_archive`, with additional fields:
   - `source: "ws_iex"`;
   - `subscription_ack` (the raw acknowledgement);
   - `liveness` (ping/pong receipt times);
   - `clock_checks` (offset at start and end);
   - `rule_version` (the frozen spec commit);
   - `prospective_commitment`: the Git commit of the rule version and universe, made **before** the session opened.
3. **Adapter.** A `load_frames(archive)` that yields `(recv_ns, [msg…])`, mapping `t`/`q`/`c` (oi → ci registration)/`x`/`s`/`l` to engine messages, with **receipt = recv_ns** and not the exchange time. It is a drop-in replacement for `load_records`.
4. **Fixture flags.** `retrospective = False` only when the manifest carries a valid prospective commitment that predates the session. Otherwise the session is classified as retrospective.
5. **Verification.** `verify_binding` stays as is. The invariant table switches on `source` (historical: RETROSPECTIVE_EXPLORATORY; live with a commitment: eligible for the prospective gate).

The open MARKET-003-A blockers (B1 freshness semantics, B2 liveness, B3 trade conditions, B4 correction lifecycle, B5 status codes, B7–B9) must be resolved before any live capture.

## Remaining limitations

- Which command was run is bound only through derivation equivalence. An external pre-replay commitment is needed to prove it independently.
- `resources` (runtime, peak memory, byte counts) are observations, not verifiable from the sources.
- Earlier limitations stand: real API responses unseen; Windows not run; memory risk on busy sessions; halts unmodelled; B1 expected to starve eligibility.
