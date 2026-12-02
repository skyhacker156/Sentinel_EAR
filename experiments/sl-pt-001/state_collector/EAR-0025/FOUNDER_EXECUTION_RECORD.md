# EAR-0025-FR · Founder Execution Record and Shortest Path to the First Governed Round Trip

Recorded by Claude. **Activation: NONE.** **Independent closure remains outstanding.**

## 1. Founder execution return (as reported by the Founder, 2026-12-01)

| Item | Value |
|---|---|
| Implementation | `1f157ece60dc231979ee00f596b97c7dc17f2cc7` |
| Tree | `283626bfb2f04bbd3648a37afb39dcaf36adf388` |
| Environment | Windows PowerShell 5.1, Python 3.12, Founder machine |
| Stage A (fetch, commit and tree pins) | **PASS** |
| Intraday regression (`tests_i`) | **354/354** |
| Frozen legacy regression (`tests`) | **214/214** |
| Targeted EAR-0025 (`test_ear0025_closure.py`) | **25/25** |
| Stage B | **PASS** |
| Notes | Nonfatal `ResourceWarning`s in test fixtures |

**Classification.** This is DOCUMENTED (Founder-reported) execution of **author-written** tests on a second platform. It is **not** independent adversarial closure, which is still Codex's.

**What it adds:**
- The pin, the test counts and the Python 3.12 behaviour reproduce on **Windows**.
- That includes the binding module's file operations (`O_EXCL` creation, `os.replace`, the authority lock), because the tests create private test domains under temporary folders.

**What it does not exercise:**
- `%LOCALAPPDATA%\SentinelEAR` itself;
- `icacls` (C0);
- live paper behaviour;
- any CLI path that reaches the broker.

## 2. Correction: the targeted test count is 25, not 24

**What I got wrong.** My EAR-0025 documents said 24 tests and gave `CX02_PrivateBinding` as 9. Both were wrong.

**Correct counts** (unittest's own summary, `Ran 25 tests`):

| Class | Tests |
|---|---|
| `CX01` | 4 |
| `CX02` | **10** |
| `CX03` | 4 |
| `CX05` | 5 |
| `R20` | 2 |

**Cause.** I counted lines ending in ` ok`. The test `test_no_identifier_key_or_commitment_outside_the_private_domain` triggers a `ResourceWarning` (an unclosed file in the test itself), which prints between its name and its `ok`.

**Fix.**
- Stage B now checks `Ran 25 tests` with no `FAILED (`.
- `CLAUDE_STATE.json` is corrected.
- The earlier evidence commit `f17d79c` is left unchanged as the historical record.
- **No production code was changed.**

**The ResourceWarnings** (also in the frozen `test_evidence.py`) are test-fixture hygiene, P2. Fixing them would change test files and so the reviewed tree, so they stay.

## 3. Operational review of stages C0–H

| Stage | Finding | Fix |
|---|---|---|
| B | A line-count check was fragile under warnings and PowerShell 5.1 stderr decoration | Checks unittest's summary instead |
| C0 | Expected output and prerequisites were not stated | Stated: `Successfully processed 1 files`; listing shows only `<DOMAIN>\<you>:(OI)(CI)(F)`; run before the first C |
| C | The receipt line's position and the exit-3 behaviour were not stated; there was no list of prerequisites | Exact console order and nine prerequisites added, including the $3,000 account only, the same machine and user for C–H, an account that is flat with no open orders, and clock sync |
| C–G | The 24 h report limit was implicit | Stated: F and G must complete within 24 h of the accepted C. Otherwise repeat C (new receipt) and re-verify D2. |
| E–G | Depend on `$ReportPath`, `$Report` and `$Adopted` from earlier stages | Use one PowerShell window. In a new window, re-set them from the accepted C folder. |
| F | The smoke prompt was not described | Press Enter (anything typed is declined). Use the **same** `$ReportPath` as C; the receipt is bound to that file. |
| G | The approval prompt was not described | `approve BUY? >` / `approve EXIT? >`: type the exact `APPROVE <12 hex>` |
| D, H | No defects found | — |

**Re-checked without change:**
- the `icacls` inheritance on folders created later;
- the helper's exit-code handling: a FAIL exits 0 and is caught by the verdict check, while a receipt refusal exits 3 and is caught by the helper;
- the whitelist regex against the actual asset fields;
- the byte-safe `cmd /c` exporter fetch;
- `binding status`, which prints outcomes and the root path only.

## 4. Shortest defensible sequence from independent closure to the first governed paper round trip

| # | Step | Kind | Gate or prior authorization | Pass condition | Stop condition |
|---|---|---|---|---|---|
| 0 | Codex publishes **READY FOR FOUNDER PREFLIGHT** for `1f157ec` | — | Codex | Verdict published on `codex/ear-0025-independent-closure` | HOLD, or CONDITIONALLY READY with an open P0 |
| 1 | **C0** domain protection (once) | offline | none | Only your user in the `icacls` listing | Any other principal, or icacls error |
| 2 | **C** D11 pre-flight | read-only | **D11 release** | `PREFLIGHT_PASS`, receipt `RECORDED`, 14 PASS, R20 = 15 at $3,000 | Any other FAIL; up to 3 freshness-only retries |
| 3 | **D** Tier 2 export (`PUBLISH-POLICY-FIELDS`) | offline + GitHub | your choice to publish Tier 2 | Branch `founder/ear-0025-d11-evidence` pushed; `digest recomputed: True` | Any `STOP` |
| 4 | Codex recomputes the digest from the export | — | Codex | Matches the report digest | Mismatch |
| 5 | **E** + **sign D2** (commit your D2 record) | offline | **D2 adoption (your written act)** | Digest equals Codex's; R20 is Option B | Mismatch |
| 6 | **F** D15 smoke | read-only | **D15 release** | `SMOKE_DECLINED`, `orders_sent: 0`, root registered | Any `refused:` or order activity |
| 7 | **G** D13 attended round trip | **ORDER-CAPABLE** | **D13 written release** | `ROUND_TRIP_COMPLETED`, 0 reconciliation failures | HALT, AMBIGUOUS, FILLS_UNVERIFIED, UNRECONCILED, INCOMPLETE |
| 8 | **H** export and Codex reconstruction | offline + GitHub | none | Codex reconstructs one POST per approved leg, fills and L-3 coverage | Chain broken, or reconstruction disagrees |

**Timing:**
- Steps 2–7 fall inside **one 24-hour window** from the accepted report.
- Steps 2–5 typically take an hour, but depend on Codex's turnaround for step 4.
- Steps 6–7 take about 20 minutes: a 120 s hold plus attended approvals.

**Redundancy considered and kept:**
- **D's account-number self-check** duplicates the whitelist regex. It stays because it is the only check against a real identifier value. It costs one typed entry and saves nothing to disk.
- **E's local digest recompute** duplicates Codex's. It stays because step 5 needs both: the Founder's check and the independent one.
- Nothing else in steps 1–8 can be removed without dropping a gate or a verification.

## 5. Gates

| Gate | State |
|---|---|
| Codex independent closure | **OUTSTANDING** |
| D11 | HOLD |
| D2 | HOLD |
| D15 | HOLD |
| D13 | HOLD |

Each needs its own authorization. Nothing in this record authorizes any of them.
