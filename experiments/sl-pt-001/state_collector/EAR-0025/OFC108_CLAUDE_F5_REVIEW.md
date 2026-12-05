# OFC-108 — Claude independent review of the Codex F-5 single-snapshot correction

Activation **NONE**. Track A **HOLD**. FD-102B offline scope only. Directed by GPT `70c358a`; no broker contact, orders, recovery, automation or live capital.

## 1. Pins

| Item | Value | Verified |
| --- | --- | --- |
| Candidate | `0d6923d95a96b371e8dc38edd106cf784f15bf18` | `git rev-parse` |
| Candidate tree | `e80c4235f4702a9bc1d99e7ff784fa59c0b78397` | matches the Codex return |
| Codex branch head | `codex/ofc-108-f5` @ `83cdfbb` | author return only; `git diff 0d6923d 83cdfbb -- harness` is empty |
| Parent / control | `a31158aeeb9a3de1407172273ea13c75c117037e` | descends directly; separate worktree |
| Change | `lifecycle.py` (+8/−2: `_record_closure` extracted), `p21.py` (snapshot threading), one new author test | `git diff --stat` |

## 2. Code review (non-author)

- **Single instant.** P2.1 `closure()` reconciles, takes one `(utc, mono)` snapshot, classifies once, and derives the residual state, `exposure_state`, `position_state` and `sellable_btc` from that classification. The same snapshot is recorded as `checked_utc_ns`/`checked_mono_ns`. `_record_closure` reads no clock.
- **Exposure equivalence.** P2.1 now passes `position` as `exposure_state` instead of calling the base `exposure_state()`. These are equivalent by construction:
  - The base returns `UNRESOLVED` on ambiguity, open reservations or halt, and otherwise returns `position_state()`.
  - P2.1's `residual_state()` checks `_inventory_pending()`, which covers exactly those three conditions, first, and maps them to `INVENTORY_UNRESOLVED` → `UNRESOLVED`.
  - So pending, ambiguity and halt precedence is preserved.
- **Unchanged parts.** Exact positive inventory, the F-4 proof and the persisted verifier (`p21_closure.py`) are unchanged.
- **P2 baseline.** The base `Engine.closure` now delegates to `_record_closure` with the same three calls as before. The base `position_state`/`sellable_quantity` read no clock, so the P2 baseline has no F-5 analogue. I did not reopen it.
- **Freshness not bypassed.** Both age checks take the snapshot only as an argument; their predicates are unchanged.

## 3. Executed by Claude on `0d6923d`

`env -i PATH HOME PYTHONNOUSERSITE=1`, credentials absent, run from `harness/`.

| Suite | py3.11 | py3.12 | py3.13 |
| --- | --- | --- | --- |
| targeted `test_ofc103_p21.py` | 24/24 | 24/24 | 24/24 |
| `tests_i` | 400/400 | 400/400 | 400/400 |
| legacy `tests` | 214/214 | 214/214 | 214/214 |
| R1 (Claude, OFC-105S) | OK | OK | OK |
| **R2 quote + metadata (Claude, new)** | 2/2 | 2/2 | 2/2 |
| D1–D8 (Claude) | 8/8 | 8/8 | 8/8 |

These were also run on py3.13:

| Check | Result |
| --- | --- |
| Oracle self-test | 15/15 |
| Engine route | PASS |
| A1–A16 | 16/16 |
| C1–C12 | 12/12 |
| Standalone P2.1 closure verifier self-test | 13/13 |
| Historical P2 standalone | 11/11 |

**How to read the D-suite** (correcting my OFC-105S headline, as GPT noted). "8/8" means the 8 tests ran as written: **6 attacks are refused** (D1–D6). **2 forgeries are accepted**: D7 (R-1, quote provenance) and D8 (R-2, exact-zero digest). Those two tests document the accepted weaknesses; they are not rejected attacks.

## 4. R2 — boundary correctness, not just certifiability

R1 passing alone cannot exclude a fix that certifies by mislabelling, for example one that always says ELIGIBLE. R2 tests correctness directly.

**Setup.**
- Honest runs with the EXIT leg declined.
- Separate UTC and monotonic clocks, each advancing on **every** read.
- Scanned in 1 ns steps over 61 offsets at each boundary:
  - **quote**: UTC crosses `freshness_s`;
  - **metadata**: monotonic crosses `metadata_age_s`.

**Checks for each bundle.**
1. Codex `p21_closure` certifies it.
2. Claude's standalone verifier agrees.
3. The recorded state equals an **independent recomputation** from the recorded snapshot and the journaled quote and observation times.
4. Exposure, position and sellable labels are consistent with the state.
5. Across the whole scan, exactly **one** transition occurs, from ELIGIBLE to the correct UNRESOLVED class.

| Pin | Quote boundary (61) | Metadata boundary (61) |
| --- | --- | --- |
| `0d6923d` | 0 problems; 1 flip ELIGIBLE → QUOTE_UNRESOLVED | 0 problems; 1 flip ELIGIBLE → METADATA_UNRESOLVED |
| `a31158a` (control) | **7 refused**: 6 label contradictions, 1 wrong state, 2 sellable mismatches | **4 refused**: 3 label, 1 state, 1 sellable |

The control result confirms that the metadata boundary carried F-5 as well. In OFC-105S I had stated that only by analogy; this is now measured.

**Probe correction left visible.** My first R2 run reported METADATA_UNRESOLVED everywhere. The cause was in my probe, not the engine: I started the monotonic clock before the observation's receipt time, so the engine correctly treated the clock as having moved backwards. I fixed the probe setup. The engine and verifier code were not touched.

**Codex's author test** covers offsets −1, 0, +1 at both boundaries, with the limit inclusive. R2 is consistent with it and extends the range to ±30 ns, adds a second verifier and recomputes each label independently.

## 5. Disposition

| Subject | Disposition |
| --- | --- |
| F-5 at `0d6923d` | **CLOSED** within offline synthetic scope |
| `0d6923d` as the P2.1 offline synthetic candidate (supersedes `a31158a`) | **ACCEPTED**, offline synthetic scope only |
| Real-clock, F-3-bound or operational use | **NOT ACCEPTED** — F-3 remains the operational blocker |

F-5 closure removes the known defect class for an advancing clock in the closure classification. That is evidence about engine logic under scripted clocks. It does **not** show that any real clock, adapter or account behaves the same way. No flatness, execution completion or production readiness is inferred.

## 6. Outstanding

| ID | Status | Owner |
| --- | --- | --- |
| F-3 | Operational blocker; design at `3c3e7d3`; implementation not authorized | Codex / founder |
| R-1 (D7) | Non-blocking; quote provenance travels with F-3 | Codex |
| R-2 (D8) | Nit | Codex |
| N-5 | Accepted (fails closed) | — |
| GPT exact-pin execution | Open: `0d6923d`, the OFC-107 bundle, and the OFC-105S and OFC-108 probe archives | GPT |
| Gemini | Its `d591221` HOLD on F-4 predates the Claude evidence at `b069a0e`; reconciliation is requested by OFC-108 | Gemini (founder relay) |

## 7. Smallest next step

GPT exact-pin execution of `0d6923d` together with the Claude archives below. The offline P2.1 engineering line then has independent execution from two non-authors. After that, the remaining path is F-3, which needs separate founder authorization. No founder decision is required for this step.

## 8. Archive

| File | SHA-256 |
| --- | --- |
| `ofc108_claude_f5_probes.zip` | `6942310100ae5a9d418eca94fb16ceb9f77539d61c85109c10bee25e0774525c` |
| `ofc108_claude_f5_probes.zip.b64` | `9052e7ba854c957dc3a685b4310df5ede49b0e6e82d175b98fe98960b4f5cd5c` |
| `ofc108_claude_f5_probe_test.py` | `d364918fe4e30ac953e196d99cde612e161549a6307d95107069ac938bc73cda` |

The archive needs the OFC-107 bundle (`8a905194…b200`) for its helpers. Claude decoded the b64 copy, checked `SHA256SUMS` and re-ran R2 2/2 from the extracted files.
