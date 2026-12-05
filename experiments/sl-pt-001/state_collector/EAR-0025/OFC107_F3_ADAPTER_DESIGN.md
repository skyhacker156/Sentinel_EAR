# OFC-107 — F-3 operational metadata adapter and provenance: design and verification plan

**Design only (Claude, author-generated). No implementation, broker connectivity, deployment or authorization.** Activation NONE. Codex was asked for this design in OFC-105 and OFC-106, but no Codex return containing it was observed at `12eefe6`. This draft is for Codex and GPT to accept, amend or replace.

## 1. The gap

At P2.1 candidate `a31158a`, metadata comes only from the fixture `fetch(deadline_mono_ns)`. Late responses are rejected **after** return. Several guards keep P2.1 confined to synthetic runs:
- `OfflineEnvelopeEngine.__init__` requires `type(broker) is StubBroker` and a fixture binding;
- `Engine.execute` refuses P2.1 unless `_p21_offline()` is true;
- there is no `mode_a` CLI entry point for P2.1.

Operational use needs three things:
- **F-3a:** a real request that cannot outlive `min(4 s, remaining authorization)`;
- **F-3b:** provenance that binds each observation to the authenticated paper account, the host and the exact response;
- **F-3c:** a guarded integration that keeps every P2 safeguard.

## 2. Integration surface (from source at `a31158a`)

| Surface | Today | Operational change (proposed) |
| --- | --- | --- |
| `p21.OfflineEnvelopeEngine` | StubBroker only; `fetch` fixture; `binding` = 64-hex commitment | New `OperationalEnvelopeEngine(OfflineEnvelopeEngine)` accepting only the existing read/order client stack built by `mode_a` (`AlpacaPaperClient` and transports). `fetch` becomes `MetadataAdapter.get(deadline_mono_ns)`. `binding` becomes the D11 account binding commitment (`binding.record_d11_receipt`) |
| `Engine.execute` P2.1 guard | `_p21_offline()` | Becomes `_p21_authorized()`: true only for the operational subclass with a released receipt. Default P2 path unchanged |
| `transport.py` / `order_transport.py` | `HTTPSConnection(host, 443, timeout=t)` gives **per-operation** socket timeouts, not a total deadline | Metadata-only total-deadline connection (§3). The order transport is unchanged |
| Read guard | `("GET", "/v2/assets")` already allow-listed | Pin the exact path `/v2/assets/BTC%2FUSD`, GET only |
| `mode_a` | P2 policy, build engine, smoke | A P2.1 branch selected only by an explicit P2.1 policy report, with no fallback between schemas |

## 3. F-3a: cancellable total-deadline GET (stdlib only)

Let `stop = request_start_mono + min(4 s, remaining_auth)`. Every blocking step is bounded by the time left, `r = stop − now`. If `r ≤ 0` at any point, abort with `DeadlineExceeded` before the next step.

1. **DNS.** `getaddrinfo` ignores socket timeouts. Run it in a daemon thread joined with timeout `r`. If it hasn't finished, abort and abandon the thread; there is no retry. Alternatively, resolve once at the D11R stage and pin the address with SNI and hostname check still on the real host. **Founder or Codex choice; Claude recommends the thread bound.**
2. **Connect:** `socket.create_connection(addr, timeout=r)`.
3. **TLS:** `ssl.create_default_context()` with hostname check and CERT_REQUIRED; set `sock.settimeout(r)` before `wrap_socket` and `do_handshake`.
4. **Request:** `settimeout(r)` and `sendall` of the fixed GET.
5. **Status, headers and body:** read in chunks. Before each `recv`, recompute `r` and `settimeout(r)`. Enforce the existing `MAX_BYTES` cap. Stop at Content-Length or chunked end. An incomplete body is a failure.
6. **Completion:** take `received_mono` only after the full valid body. Require `received_mono < stop` and `received_utc ≤ approval_deadline`, as at `a31158a`.
7. **Close** the socket in `finally`. There are no retries inside one authorization.

The ordering stays as at `a31158a`: metadata → quote → bar, then the pre-intent kill or the post-intent NOT_SENT classes. The adapter adds no new clocks and extends nothing.

**Residual risk to state:** the kernel may still hold buffered bytes after abort. This is harmless because the response is discarded and never parsed.

## 4. F-3b: provenance per observation (private evidence, public digest)

Record privately:
- request start (UTC and monotonic), deadline, receipt (UTC and monotonic);
- the HTTP status and the `X-Request-ID` header if present;
- the server `Date`;
- the TLS peer leaf certificate SHA-256 and negotiated hostname;
- the response body SHA-256 and raw bytes;
- the D11 account binding commitment (never the account ID);
- the policy digest.

Publish only the observation digest, which already covers source, endpoint, fields, raw SHA-256 and receipt time, plus a provenance digest over the private record. Change `source` from `STUB_BROKER` to `ALPACA_PAPER` and the schema to `OFC-102-P2.1/asset-operational`. The schema change keeps fixture and operational evidence from ever validating as each other.

**Limit (explicit):** none of this makes the record impossible to forge for someone holding the private bundle. It binds an observation to a TLS session and the account binding as observed by the operator's machine. External anchoring, such as publishing the closure manifest digest to the repo before S7 review, is the cheapest available tamper-evidence. Claude recommends it as an S7 step.

## 5. F-3c: verification plan (offline first, then a single founder-released read)

| Step | What | Who | Network |
| --- | --- | --- | --- |
| V1 | Unit tests with an injectable socket factory:<br>• DNS stall<br>• connect stall<br>• TLS stall<br>• slow-drip headers/body crossing `stop` by 1 ms<br>• oversize body<br>• truncated body<br>• chunked body<br>• wrong host certificate (fixture CA) | Author (Codex) | none |
| V2 | Property test: for random step delays, wall time from start to return ≤ `min(4, remaining)` + ε, and no parse after `stop` | Author | none |
| V3 | P2.1 engine fixture parity: same A1–A16 and C1–C12 outcomes with the adapter behind a fake socket | Author, then Claude and GPT | none |
| V4 | Schema separation: a fixture bundle never verifies as operational and vice versa (`ofc107_p21_closure_verifier` extended) | Claude | none |
| V5 | Founder-released **read-only** asset GET from the operator's Windows machine (no order client constructed); evidence of the deadline and provenance fields | Founder | paper read only, **separately released** |
| V6 | Full release chain (renewal runbook draft) | Founder | per release |

## 6. Decisions required later (not now)

- DNS bound method.
- Whether to anchor the closure manifest digest externally.
- Authorization to implement F-3 (a separate release from FD-102B).
- The V5 read release.
