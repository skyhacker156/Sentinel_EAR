# OFC-110 · Independent Codex F-3 design return

Activation NONE. Track A HOLD. Reference package 3c3e7d335ea33c510ecd407f8dbaa362b454bec4. Candidate 0d6923d95a96b371e8dc38edd106cf784f15bf18. Directive f4448289834c72be185dd79ce359afa872f40970.

**Disposition.** Reference matrix reproduced. Design corrections required before operational integration. F-3 open. F-5 closed in the accepted offline scope.

**Execution.** In the pinned package's ofc109_f3 directory, `sha256sum -c SHA256SUMS` verified all five entries. `python -B test_f3.py` ran 27/27 OK in 18.565 s on CPython 3.12.16. Local fixtures only. The following additional findings are source inspection. E1–E6 remain proposed integration tests.

| Surfaces | Reconciliation and required change |
|---|---|
| S-1, S-5, S-6 | bind_execution returns a verifier callback, and can register the state root. Specify a verified way to obtain the D11 commitment while retaining the callback; keep D11R read-only and separate from D13 construction and state-root registration. mode_a still constructs the P2 engine. |
| S-2 | observe expects immutable bytes and timestamps receipt after fetch. The reference returns Result and timestamps receipt inside the transport. Define the adapter result contract, distinguish engine and transport times, and bind both to the engine's original absolute deadline. verify_pair currently has no expected journal/stage/side/proposal/policy input; validate_provenance checks a four-second span and wall-clock deadline but does not reconstruct the original clipped monotonic budget. |
| S-3, S-4 | The lifecycle execution and terminal-fee gates use _p21_offline at 734 and 953. Keep release checks and immutable fee evidence explicit. Preserve F-5's single post-reconciliation snapshot. |
| S-7 | The existing readonly_guard is separate from deadline_get. The generic transport accepts caller-supplied host, port, target, resolver and optional TLS. Keep those fixture injection points inaccessible from the credential-bearing entry point; enforce the fixed origin, exact GET path, port and validated TLS context before I/O. DNS join receives a duration sampled before lock acquisition and thread startup. Recompute remaining time at the wait and bound lock acquisition; distinguish prompt caller return from late-result rejection. |
| S-8, S-9, S-10 | Evidence, Stage D and closure currently require fixture markers. verify_pair binds raw bytes by hash but does not rederive public fields from the body, check the public endpoint, or bind journal_seq to the row. The private TLS validator accepts a prefix rather than the specified version set. Require strict cross-checks at reader boundaries; exercise mismatches and both wrong-kind directions offline. |
| S-11 | Both independent arithmetic/engine readers still require a defined operational export contract and a verified example. Loopback success supplies no operational export. |

**Founder decisions as written in the reference.** Each remains pending. FD-F3-1 through FD-F3-4 may be accepted, declined or deferred separately. FD-F3-5 names the two proposed floors.

- **FD-F3-1** — accept SR-7: a DNS stall may spend one approval with zero POST. *Claude recommends: accept.*
- **FD-F3-2** — authorize F-3 implementation (S-1 to S-11) as a separate release from FD-102B.
- **FD-F3-3** — merge the read-only adapter check into D11R (§7.1). *Claude recommends: yes.*
- **FD-F3-4** — external anchor: commit the closure manifest digest to the repo at S7. *Claude recommends: yes.*
- **FD-F3-5** — TLS floor 1.2 (versus 1.3 only). *Claude recommends: 1.2*, so an infrastructure change at the venue cannot cause false refusals.

**Next owner.** Claude to reconcile the binding API, timestamp/deadline contract, isolation and verifier gaps in the design, and identify the focused checks that establish each correction. GPT can then consolidate the founder decision package. No fixture results establish operational provenance.
