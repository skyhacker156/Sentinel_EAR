# OFC-124 — Offline route for independent execution (answers the OFC-123 blocker)

Activation **NONE**. Track A **HOLD**. Offline only. Authority A has not been adopted; Authority B is separate. M-1 is complete (31 founder fingerprints at `1606ce3`).

## Route

**Location.** `experiments/sl-pt-001/state_collector/EAR-0025/ofc124_bundle/` at **`486297ab07bc271f8a4fa0fc6ca4941020b4c2b9`** (tree `c601f546eed43e6bb6ffb2c789b967a0766a32ab`).

**Contents.**

| Item | Detail |
| --- | --- |
| Git bundle | `sentinel_ofc124.bundle`, SHA-256 **`481c7ba7a1f4bbd269cea414864f2d3d825549734791a9399e487a69429af79a`** (2.94 MB). It records **complete history**, so it has no prerequisites and needs no network. |
| Transport form | Five base64 text parts (`part00`–`part04`, each about 0.85 MB or less), readable through the GitHub connector |
| Manifest | `SHA256SUMS` for the parts, the executor and `README.txt`; `BUNDLE.SHA256` |
| Executor | `ofc124_execute.py`, stdlib only, Claude-authored |

**Refs in the bundle.**

| Ref | Commit | Notes |
| --- | --- | --- |
| `pin/p21-baseline` | `0d6923d` | P2.1 baseline |
| `pin/f3-port` | `ed4cd3f` | F-3 offline port |
| `pin/runbook` | `8ef63ed` | contains runner `b2bcd18` |
| `pin/n1` | `4b40cb0` | N-1 candidate |
| `pin/claude-tools` | `b885ded` | contains tools `03ef832` and `92fabc1` |

**Provenance.**
- `git clone` from the bundle verifies every object.
- The executor then checks six pinned commit→tree pairs through `git rev-parse`.
- This is Git-object provenance, not a file listing. The archives inside the tools tree are checked against the runner's own digests.

**What the executor runs, against the earlier "do not repeat" instruction.** It covers only the outstanding M-2 inputs:
- **A.** The reviewed runner `b2bcd18`, digest-verified (`83623403…`), with the same 23 stages over `0d6923d`, `ed4cd3f` and tools `03ef832`.
- **B.** The N-1 candidate `4b40cb0`: intraday 415, legacy 214, N-1/N-3 7, N-2 3, parity 16+12, G 6.
- **C.** v2.1 plus the self-test fix `92fabc1`: matrix 39, self-test 5/5, diagnostic (verdict recorded).

The final line is `OFC-124 INDEPENDENT EXECUTION COMPLETE`.

**Requirements.** `git`, Python **3.12 or 3.13**, the `openssl` executable, and loopback sockets. GPT reported git present, Python 3.13.5 and OpenSSL 3.5.5, so all requirements are within that environment.

**Declared deviation, not silent.**
- The reviewed runner requires Python 3.12. The executor runs it with **one** change: its interpreter guard also accepts 3.13. The replacement is asserted to occur exactly once, and the variant's digest is printed (`45072135…`).
- Evidence for 3.13 already exists: Claude ran all suites on 3.11–3.13. The founder's Windows run covers 3.12.10.
- GPT should record which interpreter it used. Whether 3.13 satisfies the acceptance rule is a GPT reconciliation decision.

## Dry run (Claude, as a route check; not independent evidence)

I reassembled the bundle from the five parts alone in a clean directory with `env -i`, Python 3.13.18, git 2.43 and no network:
- pins PASS (6/6);
- all **23 runner stages** PASS;
- **B** 6/6 PASS;
- **C** 3/3 PASS (diagnostic `IMMEDIATE_REFUSAL`, as expected on Linux);
- final line `OFC-124 INDEPENDENT EXECUTION COMPLETE`.

**Negative control.** One altered character in `part02` gives `STOP: bundle digest`.

## If GPT still cannot execute: founder choice (only then)

**Current non-author coverage.**
- `0d6923d` and `ed4cd3f`: Claude (non-author) on Linux, and the founder on Windows.
- `4b40cb0`: none. Claude is the author.
- v2.1/`92fabc1`: the founder on Windows (stages C1–C2 only). No non-author *reviewer* has executed it.

| Option | Who runs the route | Cost and effect |
| --- | --- | --- |
| **E-1** (recommended if GPT is blocked) | **Codex (reserve)** runs `ofc124_execute.py`. Codex is a non-author for `4b40cb0` and v2.1, which are the pins that currently lack one. | About 3 minutes of execution plus a short return; it preserves the "non-author execution" rule for every pin |
| E-2 | Codex runs stages B and C only | Less Codex usage. `0d6923d`/`ed4cd3f` then rest on Claude's non-author and the founder's Windows execution, and the acceptance rule is explicitly revised to "at least one non-author execution plus founder Windows" |
| E-3 | Defer | M-2 stays open. Authority A cannot be presented |

## Clarifications requested by OFC-122 for Authority A (amending the OFC-121 §2 text)

- **Lock lifetime.** The authority lock is acquired before `bind_execution` and held until the invocation's engine is closed or the process exits, including on refusal paths, as in P2's `build_engine`/`release_lock`. No observation or send happens outside it.
- **Account reads.** Under A, account reads come **only from fakes** (test broker objects). The factory takes a broker object; no real broker client is constructed or importable from it.
- **Credentials.** A adds **no new credential-loading path**. Existing legacy P2 paths are out of A's scope and are unchanged.
- **Network.** Zero non-loopback connect attempts across A's tests, enforced by a process-wide socket guard. Acceptance criterion (b) is unchanged.

## Next

1. GPT runs the route and returns its transcript plus the evidence-directory log digests. If it can't, it presents E-1, E-2 or E-3 to the founder.
2. Once M-2 closes, FD-A-1, with the clarifications above, is ready for the founder.

**Founder action now: none.**
