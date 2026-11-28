# SL-PT-001 Strike I-4, Part 1: First Genuine Scan Readiness (D12) and Admissibility Correction

**Date:** 2026-11-28 · **Author:** Claude · **Baseline:** `ae5e184` · **Patch:** EAR-0007 (not pushed)
**Boundary:** offline only. No network access, credentials, orders or push. The live scan and its follow-up run only on the Founder's machine, after separate authorisation.
**Scope:** Strike I-4 §§3–5 only. §7 (the order-capable path) is not started: the dispatch text received ends mid-sentence at "In" after the §7 list (see §8 below).

## 1. Pre-authorisation checks (§3)

| Check | Result | Evidence |
|---|---|---|
| Repository HEAD | `origin/main` = `ae5e1841c6da3b69b23c34f60ce1c3a1a03345c0`, tree `da93f612…`, identical to the tree Claude built for EAR-0005 + EAR-0006 | `git rev-parse` on a fetch from GitHub |
| Latest Windows regression | 126/126 + 214/214 on EAR-0005, plus offline pre-flight `PREFLIGHT_PASS` (report hash identical to Linux). **The Founder has not reported a Windows run after EAR-0006 or after this patch.** Step 1 below obtains it | Founder output 2026-11-28 |
| Read-only entry point cannot submit, modify or cancel | **Structural:** the transport has one HTTP call, with the literal `"GET"` and no body. `POST`/`PUT`/`PATCH`/`DELETE` are refused before a connection exists, and those words appear nowhere in `transport.py` or `preflight.py`. **Runtime (new):** `check`, `scan`, `outcomes` and `longitudinal package` were run with every order-capable class rigged to fail on construction; none was touched. `longitudinal.py` imports no network module (AST) | `Structural`, `Guard`, `ReadOnlyEntryPointRuntime` tests |
| Artifacts outside the repository | `--out` inside the repo is refused before any I/O. Each run writes a new folder with a random suffix | `test_out_inside_repo_refused` |
| Credential handling | Keys come from `APCA_API_KEY_ID` / `APCA_API_SECRET_KEY`. They are attached only for `paper-api.alpaca.markets`, never sent to the data host, never logged (headers redacted) and never written. Credential headers supplied by a caller are refused. No proxy is used. Live mode without keys stops before any I/O. Account `id` and `account_number` are stored only as hash prefixes | `Credentials`, `test_pass`, `test_live_without_keys_refused_before_io` |
| These results are author-reported | Yes. Per §2 they are **not** independent verification. The mutation check (32/32 planted defects detected) shows the tests can fail; it does not show the code is correct | — |

## 2. Admissibility correction (§5)

GPT's point is correct. Under the old rule, an assessment counted for a horizon if it was committed before that horizon matured. So an assessment committed 14 minutes after a scan earned 15-minute credit, even though the assessor could have watched 14 minutes of the market first. That rule is removed.

What replaces it:

| Requirement | Implementation |
|---|---|
| Common information cutoff | `common_information_cutoff_ns` = the scan's cutoff, the same for A, B and C |
| Explicit common decision deadline | `decision_deadline_ns` = cutoff + **300 s** (PROPOSED) |
| Recorded information supplied | `information_package()` builds one common package: the population, reasons, scores, metrics, reference prices, costs and the task. It is hashed (`common_information_package_digest`), and `longitudinal package` writes it to disk for handing to an assessor. Each assessment lists `information_supplied` (`COMMON_PACKAGE`, plus `SENTINEL_HISTORY` items for C) |
| Commitment before the forward period begins | The forward evaluation period for **every** comparator begins **at the deadline**. `comparison_outcomes()` re-references each member to the last 1-minute close completed by the deadline. The tally refuses outcomes measured from any other start |
| Late assessments retained but inadmissible | Kept in full, marked `INADMISSIBLE` with reasons. Other reasons for inadmissibility: the common package is missing, extra market information was supplied, Sentinel history was given to B, or exposure was not disclosed |
| Disclosure of uncontrolled model exposure | `uncontrolled_exposure` is required for B and C; when it is empty the assessment is inadmissible |
| No backdating | `attach` stamps the commit time when it runs; a time written in the file is ignored |
| Integrity vs independence | Every record carries: "hashes establish record integrity, not informational independence". B's lack of citations is not treated as proof of isolation |

**First scan:** it records comparator A plus the cutoff, package digest and deadline. **B and C are deferred**, as `b_c_status` in the scan report says. That keeps the comparison controls from delaying market-data collection.

## 3. What the first genuine scan records (§3)

`scan_report.json` holds:

| Item | Fields |
|---|---|
| Instruments discovered / eligible | `assets_listed`, `eligible` |
| Valid observation coverage | `scan.coverage` (eligible, valid, fraction, rejected future observations) |
| Market-data timestamps | `market_data_timestamps`: last bar time and quote time per eligible symbol |
| Acquisition failures and exclusions | `acquisition[]` (pagination status, conflicts, invalid bars, quotes class, per-symbol completeness); `scan.population[]` reasons for every INELIGIBLE / NO_VALID_DATA / EXCLUDED member |
| Complete ranked population | `scan.ranked`, `scan.population`, `population_record.members` (every listed asset) |
| Top five | `scan.shortlist`; terminal snapshot |
| Costs, RS, momentum, volume, volatility, liquidity | per member `metrics`: `cost_bps_roundtrip`, `cost_burden`, `rs_btc`, `rs_universe`, `r1/r5/r15`, `relvol`, `rv15_bps`/`rv30_bps`, `top_liquidity_usd`, `spread_bps` |
| Scan duration and acquisition latency | `timing.scan_wall_s` and `timing.latency_ms` (min / median / max), plus `elapsed_ms` on every response |
| Longitudinal anchor | `population_record` (`PROSPECTIVE_REALTIME`), `information_package_digest`, `longitudinal_record` (A only) |

There is no code path that manufactures an opportunity:
- `NO_QUALIFYING_OPPORTUNITY` is a valid economic observation.
- `INSUFFICIENT_COVERAGE` is reported as a separate acquisition finding.

`outcome_report.json`, from the later follow-up, holds:
- `outcome_record`: measured from the scan, for ranked and rejected members alike;
- `comparison_outcome_record`: measured from the deadline;
- `outcome_kinds`: what gross, net, executable-assumption, data-limitation and paper-fill (none) each mean.

## 4. Exact commands

### Step 1: apply, regress and dry-run (offline; authorised now)

Download `EAR-0007_strikeI4_scan_readiness.patch` to Downloads, then run:

```powershell
cd $HOME\Sentinel_EAR
git status --short
git log --oneline -1
git am "$HOME\Downloads\EAR-0007_strikeI4_scan_readiness.patch"
git rev-parse "HEAD^{tree}"
cd harness
py -3.12 -B -I -m unittest discover -s tests_i
py -3.12 -B -I -m unittest discover -s tests
py -3.12 -B -m sl_pt_001i.preflight scan --offline-fixture tests_i\fixtures\preflight_offline.json --out "$HOME\sentinel_preflight"
```

What to expect:
- `git status --short` prints nothing.
- `git log` shows `ae5e184`.
- The tree check prints the tree hash given in Claude's message.
- The first test suite ends with `Ran 140 tests ... OK`; the second with `Ran 214 tests ... OK`.
- The dry-run scan prints `OPPORTUNITIES  source=OFFLINE_FIXTURE`.

**Send back:** the two `Ran … OK` lines. They are the Windows regression result §3 asks for.

### Step 2: the first genuine scan (only after you authorise D12)

```powershell
cd $HOME\Sentinel_EAR\harness
$env:APCA_API_KEY_ID = Read-Host "Alpaca PAPER key id"
$s = Read-Host "Alpaca PAPER secret" -AsSecureString
$env:APCA_API_SECRET_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s))
py -3.12 -B -m sl_pt_001i.preflight scan --live-read-only --out "$HOME\sentinel_preflight"
Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY; Remove-Variable s
```

- The keys are needed only for the asset listing (`/v2/assets?asset_class=crypto`). Bars and quotes come from the keyless data host.
- Nothing in this command can create, change or cancel an order.
- **Send back** the new `scan_*` folder's `scan_report.json`, `terminal_snapshot.txt` and `SHA256SUMS.txt`. Keep the original as it is.

### Step 3: outcome follow-up (separately authorised; at least 36 minutes after step 2, later is fine)

36 minutes is the 5-minute deadline, plus the 30-minute horizon, plus a margin. The bars are historical, so a later run observes the same data.

```powershell
cd $HOME\Sentinel_EAR\harness
$scan = Get-ChildItem "$HOME\sentinel_preflight\scan_*\scan_report.json" | Sort-Object LastWriteTime | Select-Object -Last 1
$scan.FullName
py -3.12 -B -m sl_pt_001i.preflight outcomes --scan-report $scan.FullName --live-read-only --out "$HOME\sentinel_preflight"
```

- **Check before running:** `$scan.FullName` must be the **live** scan folder, not the offline dry-run.
- **No keys are needed.** The outcome follow-up loads no credentials and reads bars from the keyless data host only (test `test_live_outcomes_loads_no_credentials`).
- **Send back:** `outcome_report.json` and its `SHA256SUMS.txt`.

## 5. Proposed for immediate adoption (§4)

The proposal is recorded in `SL-PT-001_Outcome_Horizons_and_Decision_Window_PROPOSED_2026-11-28.txt`:
- 5, 15 and 30-minute horizons;
- a 300-second decision window;
- the proposed comparison metric (not frozen).

The first scan is retained unmodified whether or not you adopt these; adoption re-scores nothing.

## 6. Standing

| | |
|---|---|
| New suite | **140/140** on Python 3.12.3 and 3.13.18 |
| Frozen suite | **214/214** on both; frozen listing verifies |
| Mutations | **32/32 detected** (`results/mutation_strikeI4.txt`): 27 earlier, 5 new for admissibility |
| Samples | `sample_longitudinal_record_FIXTURE.json` (A, B, C admissible; B and C are labelled **placeholders**); `sample_longitudinal_record_LATE_B_FIXTURE.json` (B committed at +14 min is **INADMISSIBLE** and retained); `sample_outcome_report_FIXTURE.json` (both outcome records). All market data is synthetic |

## 7. Decisions requested

| ID | Decision |
|---|---|
| D12 | Authorise step 2, one live read-only scan |
| D12a | Authorise step 3, the read-only outcome follow-up |
| D14 | Adopt the 5/15/30-minute horizons and the 300-second decision window (proposal file) |
| D10 | Push EAR-0007 when ready |

## 8. Dispatch text received is truncated

The uploaded dispatch ends at §7 with the word "In", followed by nothing. Any text after that point has not been seen, including the return requirements, further constraints or a §8. §7 work has **not** started. Claude needs the remainder before building the order-capable path.
