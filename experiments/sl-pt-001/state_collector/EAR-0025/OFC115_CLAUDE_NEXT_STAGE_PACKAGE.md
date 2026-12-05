# OFC-115 — Next-stage package (Claude technical lead)

Activation **NONE**. Track A **HOLD**. FD-F3-2 offline only. No real credentials, broker contact, orders, operational wiring or release artifact. Mission: the first manually governed BTC/USD Alpaca Paper round trip.

## 1. State

| Pin | What it is | Status |
| --- | --- | --- |
| `0d6923d` (tree `e80c4235`) | P2.1 baseline | Accepted offline (Claude) |
| `ed4cd3f` (tree `a2d5bbac`) | F-3 offline port (Codex) | Accepted offline (Claude) |
| **`4b40cb0` (tree `b9cfa0e5`)** | **N-1 fix, plus N-1/N-2/N-3 tests (Claude)** | **Author execution only. Non-author verification required.** |
| runbook `8ef63ed`, runner `b2bcd18` | Offline reproduction | Reviewed; 23/23 stages on Linux (Claude) |

Outstanding and not waived: GPT's independent execution of `0d6923d`, `ed4cd3f` and now `4b40cb0`.

## 2. Windows offline run (founder action **after GPT releases it in the SITREP**)

This run targets the accepted pins in the reviewed runner (`0d6923d`, `ed4cd3f`, `03ef832`). It does **not** cover `4b40cb0`. It never touches the broker or your private FD-2 domain.

**Where.** The runbook is at `experiments/sl-pt-001/state_collector/EAR-0025/ofc114/OFC114_WINDOWS_RUNBOOK.md` at commit `8ef63edd016dc8dcaefbf651368b43a8a51f1208`. Copy the PowerShell block from **that commit**, not from a branch head.

**Step 0: RB-2 prerequisite.** Run this in the same fresh PowerShell 5.1 window, before the runbook block. It checks that OpenSSL can create a test certificate without `OPENSSL_CONF`, as the runner requires. Do not redirect its output: in PS 5.1, redirecting a native command's error output can throw spuriously.

```powershell
$pre = Join-Path $env:TEMP ('ofc114-pre-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $pre | Out-Null
$savedConf = $env:OPENSSL_CONF
Remove-Item Env:OPENSSL_CONF -ErrorAction SilentlyContinue
& openssl req -x509 -newkey rsa:2048 -nodes -subj '/CN=ofc114-prereq' -days 1 -keyout (Join-Path $pre 'k.pem') -out (Join-Path $pre 'c.pem')
$code = $LASTEXITCODE
if ($savedConf) { $env:OPENSSL_CONF = $savedConf }
if ($code -ne 0) { throw 'STOP: OpenSSL cannot create a test certificate without OPENSSL_CONF. Report openssl version; do not edit the runner.' }
'RB-2 prerequisite PASS'
```

**Step 1.** Run the runbook block exactly as written.

**Expected output.** The runner prints `Local evidence directory <path>`. It then prints these 23 lines in order:

```
PASS baseline-intraday
PASS baseline-legacy
PASS baseline-A
PASS baseline-C
PASS baseline-D
PASS baseline-R1
PASS baseline-R2
PASS baseline-engine
PASS baseline-closure
PASS candidate-intraday
PASS candidate-legacy
PASS candidate-A
PASS candidate-C
PASS candidate-D
PASS candidate-R1
PASS candidate-R2
PASS candidate-engine
PASS candidate-closure
PASS candidate-G
PASS candidate-parity
PASS historical
PASS oracle
PASS reference
```

The last line is `OFC-114 OFFLINE REPRODUCTION COMPLETE`.

**Stop conditions.** Any `STOP:` line, a non-zero exit, or a missing PASS line.

**RB-3.** A failure is evidence. Keep that run's evidence directory unchanged.
- If you rerun, use a new window. The runbook creates a new `$runRoot` for you.
- Report both runs. A rerun never replaces the failing log.
- Timing-only failures in `reference` are reported as Windows timing results, not waved through.

**Return.** Send back:
- the full console transcript;
- the outputs of `py -3.12 -VV` and `openssl version`;
- the evidence directory path;
- a zip of its `*.log` files.

The logs contain synthetic data only; no credentials are used. Nothing from `%LOCALAPPDATA%\SentinelEAR` should be included. Publish the zip on a founder branch (for example `founder/ofc-116-windows-offline`) or hand it to GPT.

## 3. N-1, N-2, N-3, S-11: closure plan

| Item | Offline work (done or remaining) | Operational-only evidence | Authority needed |
| --- | --- | --- | --- |
| **N-1** private provenance kept out of the journal | **Fixed at `4b40cb0`.** The journal carries the public projection and `provenance_sha256` only. Private records live in a digest-keyed store that readers load (`load_provenance`). A journal carrying a `record` is refused. N1 tests 3/3, using unique peer and request-id sentinels: absent from journal, Tier 2 and result, present only in `provenance/`; tamper, omission and missing store all refused. Control `ed4cd3f`: 0/3. | none | Non-author verification only (GPT; Codex reserve if needed) |
| **N-2** adapter conformance | **Demonstrated offline.** The sealed `alpaca_asset_get` (reference) was driven against loopback TLS with only module-level dependencies patched. Its `Result` meets the harness provenance contract (`verify_pair` with the harness normalizer). The request on the wire is exactly `GET /v2/assets/BTC%2FUSD HTTP/1.1` with the fixed Host. Credentials go on the wire only, never into a record. A late engine receipt is refused. Wrong-host certificates and the deadline still hold. N2 3/3. | The real venue's TLS chain, DNS, response shape and timing | The live read-only D11R (B below) |
| **N-3** binding constructor | **Contract pinned offline** against the existing FD-2 code. `bind_execution` refuses a mismatched or retired root before any engine exists. Its verifier, used as `binding_check`, blocks observation and send after an account change (0 adapter calls, 0 submits). Handover is refused while the authority lock is held. N3 4/4. Finding: the verifier rechecks **only the account**, and root checks happen once at construction. The operational constructor must therefore hold the authority lock for the whole invocation. | none until wiring | A below |
| **S-11** operational export | The fixture Tier 2 kind and both reader directions are offline-tested (E12). | A real Tier 2 export from a real read-only D11R, independent reconstruction, privacy review | B below |

**Minimum separate founder authority, in order.** Neither is requested now.

- **A. Offline operational wiring.** Authorize Claude or Codex to implement the operational constructor. It would:
  - take the authority lock and call `bind_execution`;
  - use the verifier callback before each observation and each send;
  - use the sealed adapter, plus the private-provenance store, in place of `AssetReplay`.

  The `--p21` routes stay refused, so this is still unreachable. Testing uses fakes and loopback only. No credentials are loaded and no execution is possible.

  The authority is needed because OFC-115 forbids wiring the real adapter to an operational entry point.
- **B. One live read-only D11R (F-3 asset GET plus the existing preflight GETs).** On your Windows machine, with Paper credentials, zero POST/DELETE, under a pinned runbook. It produces the first operational provenance, the first real S-11 Tier 2 export, and N-2's real-venue evidence.

  It depends on A, on the Windows offline pass, and on non-author verification of the A candidate. D2R, D15R, Step F and D13 remain separate decisions after B.

## 4. Blockers and the next founder action

**Blockers.**
- GPT exact-pin execution of `0d6923d`, `ed4cd3f` and `4b40cb0`.
- The founder's Windows offline run.

**Founder action now: none.**
1. GPT verifies and releases the Windows run in the SITREP.
2. You then run §2 and return the evidence.
3. Authority A is proposed only after GPT's verification of `4b40cb0` and a Windows pass.

## 5. Claude-authored artifacts (author execution; not self-certified)

Location: branch `claude/ofc-115-n1` @ `4b40cb0`.

| Artifact | Author result (Linux) |
| --- | --- |
| `harness/sl_pt_001i/{f3_fixture, p21_evidence, p21_closure, p21_stage_d}.py` (N-1) | — |
| `harness/tests_i/test_ofc115_n1_n3.py` | 7/7 |
| `…/EAR-0025/ofc115/test_n2_adapter_conformance.py` | 3/3 (py3.12, 3.13) |
| `…/EAR-0025/ofc115/ofc115_parity.py`: Codex's parity script, changed only to pass the private store to the F-3 Stage D export | 16/16 and 12/12 |

Regressions on `4b40cb0`:
- py3.11, 3.12 and 3.13: `tests_i` 415/415, legacy 214/214.
- py3.13 tool suites: A 16/16; C 12/12; D 6 refused plus 2 documented; R1 OK; R2 2/2; G 6/6; engine route PASS; closure verifier 13/13.
- A fresh worktree of the pushed pin reproduces 415/415 and N-2 3/3 on py3.12.

**Reproduce from `harness/`:**
- `PYTHONPATH=.:tests_i python -B -m unittest discover -s tests_i`
- N-2: `PYTHONPATH=<harness>:<ofc110_f3 extracted from c1cab91> python -B ../experiments/sl-pt-001/state_collector/EAR-0025/ofc115/test_n2_adapter_conformance.py` (needs `openssl`)
- parity: `ORACLE_DIR=<OFC-107 tools> PYTHONPATH=.:tests_i:<OFC-107 tools>:<ofc110_f3> python -B ../experiments/sl-pt-001/state_collector/EAR-0025/ofc115/ofc115_parity.py`
