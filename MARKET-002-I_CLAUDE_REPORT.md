# MARKET-002-I — Offline synthetic implementation report (Claude)

Sentinel Labs / Subutai / MARKET-002-I · 17 December 2026 · Bounded offline synthetic implementation. Normative closure: 06d6efe (`MARKET-002-B-C2_CLAUDE_CLOSURE.md`, SHA-256 b2e0da1e…b4be), with MARKET-001-D-C1 8c9f9db and C2 2482b8e inherited.

- No live feed, connections, data acquisition, credentials, broker access, orders or execution.
- No threshold optimization and no new features.
- MINI closed. HFX-001 economic STOP. Activation NONE.

## 1. Y fixture correction (resolved before implementation)

**Defect.** With the C2-closure history, Y's 300-share trade at 10:05:05 lay outside W2 = (u − 150, u] for samples u = 10:05:00 … 10:05:04. So V2 = $3k, below the floor, and Δρ = 0. S_B(Y) = 12.4095 then ranks below Z (12.9459), and Y is not in RETAIN's top 5 for those samples. It cannot have 15 consecutive qualifying samples by 10:05:14.

Test `test_original_c2_y_history_fails` reproduces the defect: at 10:05:00, V2 = 3.0, Δρ = 0, Y is outside RETAIN's top 5, and there is no RETAIN alert on Y at 10:05:14.

**Minimal correction.** Two edits:

1. Move the 300-share trade from **10:05:05 to 10:04:50.**
2. Add a 300-share **post-alert** trade at **10:05:50.**

Every other Y input is unchanged.

| Receipt | Shares | Role |
|---|---|---|
| 10:01:30 | 2,000 | W1 ($20k) |
| 10:03:30 | 150 | W2 |
| 10:04:30 | 150 | W2 |
| **10:04:50** | 300 | W2 (moved) |
| **10:05:50** | 300 | Bucket (10:05, 10:06], after p + 30 |
| 10:06:30 | 300 | Bucket (10:06, 10:07] |
| 10:07:30 | 100 | Bucket (10:07, 10:08] |

Plus history: 31 shares every 37.5 s until 10:00:00, which gives Bn = 8 exactly for every sample.

**Continuous qualification.** For every u in [10:05:00, 10:05:14]:

- W2 = (u − 150, u] contains 10:03:30, 10:04:30 and 10:04:50, so V2 = **$6k**.
- W1 contains 10:01:30, so V1 = $20k.
- n5 = 4 and Bn = 8.
- The midpoints at u, u − 150 and u − 300 are constant.

So S_A = **12.4095** and Δρ = 3 (raw 3.4969, clipped), giving S_B = **15.4095** at every sample. RETAIN's top 5 is {H1–H4, Y} at all 15 samples (`test_qualification_all_15_samples`, `test_y_v2_above_floor_every_sample`).

**Outcome preserved.**

- Buckets (10:05, 10:06] = 300 (from 10:05:50) and (10:06, 10:07] = 300 against 3·Q60 = 300 give **onset 10:05:00.**
- (10:07, 10:08] = 100 < 150 gives **end 10:07:00.**
- Nothing trades in (10:05:14, 10:05:44], so Y is **matched, credited and not useful.**
- U counts are unchanged: Example 1 gives U_A = 4 and U_B = 5; Example 2 gives U_A = 5 and U_B = 4 (`test_u_counts`, `test_y_matched_not_useful`).

**Realization notes.** These are implementation choices that leave C2's intent unchanged:

- Y's history 20th percentile is $1.24k, so the floor is $5k, not the $5.5k quoted in C2. V2 = $6k still clears it.
- U and H1–H4 use base trades of 200 shares every 10 s, so Q60 = 1,200 rather than 1,000. Their post-alert volumes were scaled to meet the 1,200 thresholds.
- U's episode end (bucket (10:08, 10:09]) is not observed within the fixture follow-up to 10:09:15. Credit is unaffected, because onset is confirmed at 10:07:00.

## 2. Implementation

The package is `market002/`: Python 3.12 standard library only, with no network code.

| File | Implements |
|---|---|
| `engine.py` | Deterministic replay; receipt-clock state; quote freshness and skew; trade windows with as-of corrections; eligibility; resets (gap, reconnect, halt resume); local 2100-second invalidation; S_A and Δρ; the three arms with independent qualification, budget, cap and cooldown; the event ordering of C2 §5; the admissibility cutoff; outcomes (M, SA, signed, O2 at fees 0/1/2 cents); OUTCOME and NOTE lines |
| `ledger.py` | Canonical JSON (ASCII, sorted keys, no whitespace); fixed-place decimal strings; the hash chain and its verifier; the reproducible placebo index |
| `fixtures.py` | Synthetic message builder (quotes every second; evenly spaced base trades); C2 Examples 1 and 2 with the corrected Y |
| `m001.py` | MARKET-001 episodes (complete-Q60 onset rule), useful@30 and one-to-one U credit, used to verify the fixtures |
| `report.py` | Deterministic pairwise matching; paired exclusion; per-session D_s for M and SA; the selection/timing decomposition; aggregation with a t interval on S′ − 1 degrees of freedom |
| `run_synthetic.py` | Offline command-line run that writes `ledger.jsonl` and `report.json` to a new or empty directory |
| `test_market002.py` | 31 synthetic tests |

## 3. Verification

All **31 tests pass** under Python 3.12.8 and 3.13 on Linux. Ledger hashes are identical across both versions.

| Requirement | Tests |
|---|---|
| Exact fixture arithmetic (to 1e-4) | `test_scores_at_p`, `test_y_inputs`, `test_y_raw_delta_rho`, `test_u_counts` |
| 15-sample qualification; Y defect and fix | `test_qualification_all_15_samples`, `test_y_v2_above_floor_every_sample`, `test_original_c2_y_history_fails` |
| Deterministic replay | `test_deterministic` (byte-identical ledgers and SHA-256) |
| No future-information leakage | `test_no_future_leakage`: a ledger cut at 10:09 is an exact prefix of a run with added post-10:09 trades and a reconnect |
| Correction cutoffs | `test_correction_cutoff` (a cancel at the cutoff applies; at cutoff + 1 µs it does not); `test_late_correction_note` (NOTE written, outcome unchanged) |
| Reset behaviour | `test_unknown_correction_window` (ineligible over [10:20:00, 10:55:00), eligible at 10:55:00, local only); `test_close_and_realert` (close cause `invalidated`, re-alert at 10:55:14); `test_pending_outcome_censored` (CORRECTION_UNRESOLVED); `test_halt_reset`; `test_gap_and_reconnect` |
| Event ordering | `test_event_order`, `test_arm_order_within_alerts` |
| Arm independence | `test_arm_independence`: REMOVE's records are identical with and without the other arms, excluding placebo, which by specification depends on every arm's alerts |
| Ledger serialization and placebo | `test_serialization_and_chain` (tamper detected), `test_placebo` |
| Episodes and C2 counterexamples | `test_w_false`, `test_counterexample_useful_without_episode`, `test_c2_4_timing` |
| Matching and missingness | `test_tie_order`, `test_window_inclusive_15s`, `test_paired_exclusion`, `test_session_report_ex1` |
| Admissibility boundary | `test_admissibility_boundary` (15:54:30 admissible, 15:54:31 not) |

**Reference ledger SHA-256** (Python 3.12 and 3.13, Linux):

- example1: `210c38a526f91445609aa555da6a8d907c3d8a98962a54efe9a3104c336f55fb` (37 lines)
- example2: `622429bb7103bd7c0e1bebceffa696db285807b33f761674b40c7ce2f2756148` (39 lines)

## 4. Founder-local commands (Windows PowerShell 5.1, repository root)

```powershell
git fetch origin claude/market-002-i
git checkout claude/market-002-i
py -3.12 -m unittest -v market002.test_market002
py -3.12 -m market002.run_synthetic --fixture example1 --out "$env:TEMP\m002_ex1_$(Get-Date -Format yyyyMMddHHmmss)"
py -3.12 -m market002.run_synthetic --fixture example2 --out "$env:TEMP\m002_ex2_$(Get-Date -Format yyyyMMddHHmmss)"
Get-FileHash -Algorithm SHA256 market002\*.py, MARKET-002-I_CLAUDE_REPORT.md
```

The expected output is `OK` for 31 tests. Each run prints `chain valid : True` and the ledger SHA-256 above. The run refuses a non-empty output directory.

## 5. Behaviour notes

- **Stale quotes come before gaps.** A feed outage first makes symbols ineligible through the 2-second quote rule (close cause `ineligible`, at age > 2 s). The 30-second gap reset is declared afterwards.
- **Alerts after the scoring interval.** After a slot frees, an arm may use its sixth budget unit later in the fixture. Those alerts fall outside the C2 scoring interval [10:05:00, 10:05:15) and are reported as pending at the fixture end.
- **REVERSE in these fixtures** selects the same symbols as REMOVE, because Δρ ≥ 0 for every candidate.

## 6. Remaining limitations

1. **Synthetic only.** The message schema is a simplified, Alpaca-like synthetic format. No real IEX message has been parsed. IEX Basic delivery of `c`, `x`, `s` and `l`, the symbol limit, and correction-timestamp content remain unverified.
2. **Cross-platform byte reproducibility** is verified on Linux only, for Python 3.12 and 3.13. Windows has not been run. Ledger hashes rely on identical IEEE-754 results from `math.log` and on fixed-place formatting.
3. **Full-session performance has not been measured.** Fixtures cover about 40–100 minutes. Correction handling in windows is linear in the number of corrections.
4. **Fixture realism.** Trade prices are constant per symbol, base trades are evenly spaced, and Q60 values are engineered. These are tests of arithmetic and rules, not of market behaviour.
5. **NOTE lines** are written only for late corrections to trades inside an already written outcome window. Other late corrections change nothing and are not logged.
6. **t critical values** come from a table (df 1–20, 25, 30; 1.96 beyond 30).
7. **Fees** are unverified assumptions (0, 1 or 2 cents per side). No O2 value is an executable bound. **O3 is none.**
8. **No evaluation, recording or live use is authorized.** The MARKET-002-B §7 evidence requirements and STOP conditions remain in force.
