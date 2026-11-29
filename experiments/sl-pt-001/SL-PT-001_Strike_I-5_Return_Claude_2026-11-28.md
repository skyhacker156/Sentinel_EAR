# SL-PT-001 Strike I-5 Return: First Market Contact (Readiness) and I4-G Closure

**Date:** 2026-11-28 · **Author:** Claude · **Baseline:** `7d5540b` · **Patch:** EAR-0009 (not pushed)
**Boundary:** offline only. No network, credentials, orders or push. The genuine scan has **not** been run. Items 2–4 of the required return need the Founder's artifacts and are prepared below, not reported. All results are author-reported, not independent verification.

The two workstreams are kept separate: **Part A** is market contact and does not depend on Part B; **Part B** is execution closure.

---

## PART A: MARKET CONTACT (read-only)

### A1. First-scan authorisation and command readiness

The scanner is unchanged. EAR-0009 touches no scanner, ranking, indicator or dependency code. Its only market-side addition is an **offline** arithmetic tool, `economics.py`, which reads a saved scan report.

**What the scan needs:**
- **D12:** your authorisation.
- **Paper keys:** used only for the asset listing `/v2/assets?asset_class=crypto`. Bars and quotes come from the keyless data host.
- **No order code:** the scan entry point cannot submit, change or cancel an order. This is verified structurally and at runtime, as in I-4 Part 1.

**Commands (Windows PowerShell).** Run from `harness\`. Keys are typed in, never echoed, never written, and removed at the end; `Read-Host` input is not saved to PowerShell history.

```powershell
cd $HOME\Sentinel_EAR\harness
git log --oneline -1

# 1. secure local credential entry
$env:APCA_API_KEY_ID = Read-Host "Alpaca PAPER key id"
$s = Read-Host "Alpaca PAPER secret" -AsSecureString
$env:APCA_API_SECRET_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s))

# 2. one genuine read-only universe scan (D12)
py -3.12 -B -m sl_pt_001i.preflight scan --live-read-only --out "$HOME\sentinel_preflight"

# 3. credential removal (immediately; the follow-up and the economics need no keys)
Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY; Remove-Variable s

# 4. artifact retention: identify the LIVE folder, verify, freeze, archive
$scanDir = (Get-ChildItem "$HOME\sentinel_preflight" -Directory -Filter "scan_*" | Sort-Object LastWriteTime | Select-Object -Last 1).FullName
(Get-Content "$scanDir\scan_report.json" -Raw | ConvertFrom-Json).source
Get-Content "$scanDir\SHA256SUMS.txt"
Get-FileHash "$scanDir\scan_report.json", "$scanDir\terminal_snapshot.txt" -Algorithm SHA256 | Format-Table Hash, Path
Get-ChildItem $scanDir -File | ForEach-Object { $_.IsReadOnly = $true }
Compress-Archive -Path "$scanDir\*" -DestinationPath "$scanDir.zip"
```

**What to check:**
- `git log` should show the EAR-0009 commit, once applied and pushed.
- The `source` line must print `LIVE_READ_ONLY_PAPER`. If it prints `OFFLINE_FIXTURE`, `$scanDir` is a dry-run folder: pick the live one by hand.
- The hashes from `Get-FileHash` must equal the lines in `SHA256SUMS.txt`.
- Marking the files read-only keeps the original scan unchanged (§6).

**Send back:** `scan_report.json`, `terminal_snapshot.txt` and `SHA256SUMS.txt`. None of them contains credentials or account identifiers.

### A2–A3. Observed universe and opportunity assessment

These are **pending your artifacts.** When they arrive, Claude reports each §4 item directly from `scan_report.json`:

| §4 item | Source field |
|---|---|
| Discovered universe | `assets_listed`; `scan.population` with status `INELIGIBLE` and the reasons |
| Eligible USD spot | `eligible`, `scan.universe` |
| Valid coverage | `scan.coverage` |
| Latency and duration | `timing` |
| Data-quality failures | `acquisition[]` (pagination, conflicts, invalid bars, quotes class, per-symbol completeness); `NO_VALID_DATA` members |
| Rankings and exclusions | `scan.ranked`, and `scan.population` with `EXCLUDED` and the reasons |
| Top candidates | `scan.shortlist` |
| Cost burden | `metrics.cost_bps_roundtrip`, `metrics.cost_burden` |
| Conditions that prevented qualification | the exclusion reasons, tallied |

`INSUFFICIENT_COVERAGE` (an acquisition finding) is reported separately from `NO_QUALIFYING_OPPORTUNITY` (an economic observation). No threshold is changed to produce candidates.

### A4. Economic cost analysis (prepared, offline)

```powershell
$pre = Get-ChildItem "$HOME\sentinel_preflight\check_*\preflight_report.json" | Sort-Object LastWriteTime | Select-Object -Last 1
py -3.12 -B -m sl_pt_001i.economics --scan-report "$scanDir\scan_report.json" --preflight-report $pre.FullName --out "$HOME\sentinel_preflight\economics_first_scan.json"
```

`--preflight-report` is optional. Without it, the actual paper limits are not shown.

**Method.** The calculation is exact; a test checks it against a direct round-trip simulation for every spread, size and target.
- The position is bought at the **ask** and sold at the **bid**, as taker, with 25 bps per leg [OBS docs].
- The buy fee is taken in the asset and the sell fee in USD.
- Required favourable move of the bid: **r = (A/B)(1 + T/N)/(1 − f)² − 1**, with A/B taken from the scan's spread.
- Assumptions: the spread is unchanged at exit; there is no slippage and no partial fill; minimum-size and increment rounding are ignored.

**Sizes:**
- **$3,000 research reference.**
- **$150 research-draft R7 cap.**
- **The actual paper R7** from the pre-flight. It is $25 on a $500 account and stays PROPOSED until D2.

**Fixture illustration** (synthetic, 2 bp spread):

| Size | Break-even | $1 net | $2 net | $3 net |
|---|---|---|---|---|
| $3,000 | 52.2 bp | 55.5 bp | 58.9 bp | 62.3 bp |
| $150 | 52.2 bp | 119.2 bp | 186.2 bp | 253.2 bp |
| $25 (actual paper R7) | 52.2 bp | 454 bp | 856 bp | 1,259 bp |

**What the fixture shows, and what it does not.** At the paper account's adopted size, $1–$3 net needs moves several times larger than typical 30-minute volatility. At $3,000, the fixed ~50 bp of fees dominates and each extra dollar costs only about 3.3 bp. Volatility appears only for scale: **it is not expected favourable movement, and a qualified candidate does not establish positive expectancy.**

### A5. Outcome follow-up readiness (D12a, D14)

- **D14:** adopt the 5/15/30-minute horizons and the 300-second decision window. The proposal is recorded in `SL-PT-001_Outcome_Horizons_and_Decision_Window_PROPOSED_2026-11-28.txt`.
- **D12a:** the follow-up command needs **no keys**. Run it at least 36 minutes after the scan; a later run is fine.

  ```powershell
  py -3.12 -B -m sl_pt_001i.preflight outcomes --scan-report "$scanDir\scan_report.json" --live-read-only --out "$HOME\sentinel_preflight"
  ```

- **What it records** (`outcome_report.json`), for the **entire valid population**, ranked and rejected alike, with dispositions taken from the original population record:
  - `outcome_record`: measured from the scan;
  - `comparison_outcome_record`: measured from the decision deadline;
  - per member and horizon: gross hypothetical return, net of estimated cost, and `PENDING` / `NOT_APPLICABLE` / `NO_REFERENCE_AT_START` where data is missing;
  - `outcome_kinds`: the executable assumptions, data limitations and paper fills (`NONE`).
- The scan file is read, never written. Rankings cannot change after outcomes are known: the outcome report carries the population record's own ID.
- **Comparators:** A only. B and C stay deferred.

---

## PART B: EXECUTION CLOSURE (offline)

### B1. I4-G01–G03 closure standing

| Finding | Correction | Falsifiers |
|---|---|---|
| **I4-G01** Uncertain reservation release | **`release_absent` is removed**, and there is no release path for an unresolved order. `record_incident_disposition(coid, text)` journals the Founder's disposition with `reservation: HELD` and `evidence_of_nonacceptance: NONE`. The order stays AMBIGUOUS, exposure stays `UNRESOLVED` and entries stay blocked. The **only** resolution is a positive venue report (`FOUND` → terminal settlement). | 4 tests in `test_i4_execution` and `test_i5_closure`, including a lost order held across a disposition, a second order refused, and a new invocation refused |
| **I4-G02** Cross-invocation continuity | `mode_a` keeps **one account-bound journal**, `sl_pt_001i_state_<sha256(account id)[:16]>/journal.jsonl`, reused by every smoke and run invocation; each invocation's artifacts go to their own folder, with a `journal_snapshot.jsonl`. Startup restores everything and **fails closed** on any of these:<br>• an unresolved intent without a positive terminal venue report;<br>• Sentinel `SL1I-` orders at the broker that are absent from the journal (state lost or replaced);<br>• a journal bound to a different account;<br>• open orders, or a truncated listing.<br>A new session is only an explicit, journaled `--new-session`; daily caps and the loss stop survive it. Recovery records `FOUND_ON_RECOVERY`, and the ledger is re-synchronised from the broker, which is authoritative. | 4 tests over separate invocations against one fake venue: counters (session, day, realised), a settling order restarted, a deleted journal, and a wrong account |
| **I4-G03** Dust and closure | `closure()` separates:<br>• `positive_entry_fill` / `positive_exit_fill`;<br>• `execution_sequence`: `COMPLETED_EXACT_FLAT`, `COMPLETED_WITH_RESIDUAL_DUST`, `NO_ENTRY` or `INCOMPLETE`;<br>• `economic_closure`: `EXACT_FLAT`, `RESIDUAL_DUST_NOT_ECONOMICALLY_CLOSED`, `OPEN_EXPOSURE` or `UNRESOLVED_EXPOSURE`;<br>• `entries_permitted`;<br>• `accounting_final: no`.<br>The milestone `ROUND_TRIP_COMPLETED` now means **exact flat**; dust gives `ROUND_TRIP_EXECUTED_RESIDUAL_DUST`. **New entries need exact flatness:** `DUST_ACK` is recorded but no longer permits entry. This is the conservative default for D8. | 3 tests: exact flat; dust is not closure and blocks entry even after acknowledgement; unresolved vs open exposure |

**Regression:**
- **New suite:** 182/182 on Python 3.12.3 and 3.13.18. New test files are `test_i5_closure.py` (8 tests) and `test_i5_economics.py` (4 tests).
- **Frozen suite:** 214/214; the frozen listing verifies.
- **Mutations:** 51/51 detected (`results/mutation_strikeI5.txt`). 8 are new: disposition releases, orphan orders ignored, account binding ignored, a journal per invocation, recovery without a positive report, dust permits entry, dust reported as completed, and the economics using a single fee leg.

**Changed code:** `lifecycle.py` (+97/−39), `mode_a.py` (+37), `ledger.py` (+5), `operational.py` (+9), plus the new `economics.py`.

**Consequence to note:** a truly lost order now blocks further orders on that account until the venue reports it. There is no software override, by design (I4-G01). Any resolution outside the system would have to be a separate, recorded Founder decision.

### B2. Remaining blockers

**To the live read-only pre-flight:** only **D11**, network authorisation. The command is unchanged from EAR-0005:

```powershell
py -3.12 -B -m sl_pt_001i.preflight check --live-read-only --out "$HOME\sentinel_preflight"
```

Use the same key entry and removal as in A1.

**To the first governed paper round trip:**

| Step | Requires |
|---|---|
| 1. Live pre-flight → `PREFLIGHT_PASS` | D11 |
| 2. Adopt the policy by typing its digest | D2 |
| 3. Accept the corrections | D16 (marketable limits) and the I4-G01/G03 rules (replacing D17; D8 resolved conservatively unless you decide otherwise) |
| 4. Bounded smoke test | D15 |
| 5. Attended Mode A | D13 |

The smoke and run commands are the same as in the I-4 Part 2 return, §4 C and D. Both now use the account-bound state journal under `--journal-dir` automatically.

Still unverified until live paper contact:
- FILL activity fields and how far they lag;
- paper IOC terminal statuses;
- end-of-day fee posting;
- clock skew.

Each of these produces a refusal or halt, never a silent error.

### Decisions requested

| ID | Decision |
|---|---|
| D12 | Authorise the first genuine read-only universe scan (A1) |
| D12a | Authorise the keyless outcome follow-up (A5) |
| D14 | Adopt the horizons and the decision window |
| D11 | Authorise the live read-only pre-flight |
| D18 | Accept the I4-G01–G03 rules: no release without a positive venue report; one account-bound journal; entries only from exact flat |
| D10 | Push EAR-0009 |
