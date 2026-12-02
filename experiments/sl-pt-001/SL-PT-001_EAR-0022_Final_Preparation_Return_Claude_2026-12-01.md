# SL-PT-001 EAR-0022 Return: Operation First Governed Trade, Final Preparation

**From:** Claude, Implementation Lead  **To:** Founder  **CC:** Codex, GPT
**Base:** `49b9715` (EAR-0020) → EAR-0021 `707f17f9` → **EAR-0022 `9b2b5a4f`** (code and tests; tree `63931f95`) → this return (documents only)
**Branch:** `claude/ear-0022-final-preparation`, which contains both commits.
**Activation: NONE.** No broker connection, credentials, orders or adoption. D2, D15 and D13 remain HOLD.

Labels: OBSERVED · COMPUTED · VERIFIED · DOCUMENTED · INFERRED · UNVERIFIED. Every check below was made by the author. Codex review (package: `SL-PT-001_EAR-0022_Codex_Review_Package_2026-12-01.md`) is the independent step.

## 1. Patch and test evidence

| | |
|---|---|
| EAR-0021 | Applied on its pinned base `49b9715`; unchanged commit `707f17f98abd2147011f9724cc56f81324f8e97f` |
| EAR-0022 | A separate commit `9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65`, tree `63931f9554fba5b333abe5e2243255cb4a932b26`. Production code: `lifecycle.py`, `mode_a.py`, `terminal.py`. The return and the Codex package follow in a documents-only commit. |
| tests_i | **307/307** on Python 3.12.3 and 3.13.18 (285 + 22 new) (OBSERVED) |
| Frozen Stage A suite | **214/214** on both; no frozen path touched (OBSERVED) |
| Mutations | **125/126 detected on both Pythons** against a clean control of 307 (126 mutants: 115 earlier, 2 re-targeted, 11 new for EAR-0021/0022). The single miss is the known equivalent I-9 mutant. Transcripts: `tests_i/results/mutation_EAR0022_py3.1{2,3}.txt` (OBSERVED) |
| Hashes | Commit, tree and `harness/SHA256SUMS_EAR0022.txt`: see §5 A–C |

## 2. Founder decisions implemented

**F03, option A** (`terminal.py`):
- Every Mode A proposal shows `SIGNAL: NONE — OPERATIONAL TEST`.
- Size stays the smallest exitable; the hold stays 120 s.
- The hold only delays the **offer** of an exit. Each exit is a new proposal with its own token.
- New falsifier: BUY approved, every EXIT declined, and no sell request leaves the process.
- The em dash is in the Windows ANSI code page (tested). The console print falls back if a console cannot show it; the artifact keeps the exact text.
- No predictive, economic or profitability claim attaches to a Mode A result. The run result already states "operational verification only".

**F01, correction** (`lifecycle.py`, `mode_a.py`). There is no persisted account-derived value of any kind.

- **Continuity anchors.** The anchors are the Sentinel orders this journal knows the venue accepted: COID → venue order id from `ORDER_ACK`, plus COID-only for orders found on recovery.
- **Resume check.** At every resume, each anchor must be present in this account's order history.
- **Folder.** The state folder is `sl_pt_001i_state_paper`, or `_offline` for fixtures, under `--journal-dir`. Use **one `--journal-dir` per paper account.**

| Required case | Behaviour | Falsifier |
|---|---|---|
| First use, no historical orders | GENESIS: authority granted; a `CONTINUITY` record holds counts only. Unrelated prior orders are allowed. | `FirstUse` ×3 |
| Account substitution | Refused once the journal has any acknowledged order: an anchor is absent, or its venue id differs | `Substitution` ×3, `test_i5_closure` (rewritten) |
| Missing or inaccessible order history | Refused (unreadable or truncated listing), including at first use | `History` ×3 |
| Journal reset | Refused: Sentinel orders at the broker are absent from the journal | `JournalStates.test_reset_refused` |
| Journal copy | A stale copy is refused once the original has moved on; an exact current copy on the same account resumes, which is harmless because it holds the same state | `test_stale_copy_refused_after_divergence` |
| Journal corruption | Hash-chain failure or a torn line: the engine never starts | `test_corrupted…`, `test_torn_last_line…` |
| Legacy identifier-bearing journal | Refused; start a new folder | `test_legacy_account_tag_journal_refused` |
| Restart after an ambiguous submission | Accepted but unseen: recovered by a positive report, then an anchor. Never reached the venue: authority refused on every restart, reservation held. | `AmbiguousRestart` ×2 |
| Existing positions | Authority granted; ledger taken from the broker; entry blocked (exact flat required); exits are offered and need approval | `ExistingState` ×1 |
| Unresolved orders | An open broker order is refused; unresolved journal intents are refused unless positively resolved | `ExistingState` ×1, existing G05 tests |
| Privacy | The account id and number, and their SHA-256 full, 16-hex and 12-hex forms, are absent from every state file and folder name | `Privacy` ×2 |

**Residual, disclosed (INFERRED).**
- Before the first acknowledged order, continuity is vacuous. A GENESIS journal pointed at another account resumes there.
- It then holds no venue state: the ledger is re-read from the broker, and the counters carry over conservatively.
- Codex is asked to challenge this (package §1, Q1).

## 3. Policy reconciliation: R20 daily loss stop, $15 versus $90

**Founder decision required. Neither value is selected here.**

**Governing source.** No R20 value has ever been adopted (OBSERVED: no adoption record).

| Source | Content | Status |
|---|---|---|
| Intraday supersession plan §4.4 and FD-I5, 2026-11-28 | An absolute **−$15** stop, written for the **$500** account (its R12 gate was $450, i.e. 90% of $500) | PROPOSED, never adopted |
| Strike I-3 §5 (`f42175e`), implemented in `freeze_policy_from_account` | R20 = **3% of verified equity**; this gave $15 at $500, the same figure | Part of D2, PROPOSED |
| Your I-5 continuation instruction (new $3,000 account, 2026-11-28) | The full $3,000 is not automatically deployable: execution policy is recalculated from verified account values and adopted by you explicitly | Given in dispatch; **not in the repository** (UNVERIFIED there) |

Whether the I-3 dispatch itself specified "3%" is UNVERIFIED: the dispatch text is not in the repository.

**Calculation (COMPUTED):**
- 3% × $3,000 = **$90**.
- $15 = **0.5%** of $3,000.
- The two figures agreed at $500 and diverged only when the account became $3,000.

**Practical effect on the first trade (COMPUTED):** none. The Mode A notional is about $18. A round trip costs about 50 bp of fees (≈ $0.09) plus the spread. Either stop is far away.

**Options:**

| | Option | Change |
|---|---|---|
| **(a)** | Keep 3% of equity, so **$90** at $3,000 | No code change. Matches the rule that every capital limit derives from verified equity. |
| **(b)** | Restore **$15** | One line in `freeze_policy_from_account`, `daily_loss_stop = min($15, 3% of equity)`, plus a test (EAR-0023) |

**Timing.** Decide R20 **before D11** if possible. The digest D11 proposes embeds R20, so choosing (b) after D11 means repeating D11. That repeat is read-only and takes minutes.

## 4. Readiness matrix (updated)

| Gate | State | Evidence or blocker |
|---|---|---|
| G0 Base | CLOSED | `49b9715` (OBSERVED) |
| G1 Regression | CLOSED (author) | 307/214 on 3.12.3 and 3.13.18. Windows: §5 B. |
| G2 Paper-only, GET-only boundary | CLOSED (author) | Code + tests; Codex package items 3 and 7 |
| G5 F03 doctrine | **CLOSED** (Founder: A) | Implemented; falsifiers |
| G7 F01 identifiers | **CLOSED in EAR-0022** (author) | Falsifiers; Codex package item 1 |
| G8 F02/F05 approval screen, body hash | CLOSED in EAR-0021 (author) | Codex package item 2 |
| G-R20 R20 value | **OPEN: Founder decision** | §3 |
| G3 D11 pre-flight | **OPEN: Founder action** | §5 D |
| G4 D2 adoption | HOLD | Needs D11 PASS, the R20 decision, and Codex's digest recompute |
| G-CX Codex review | OPEN | Package delivered |
| G9 D15 smoke | HOLD | Needs G3, G4, G-CX, and a separate authorization |
| G10 D13 | HOLD | Separate authorization |
| G11/G12 First order, round trip, L-4 | Not started | FD-I9 (L-4 reconstructor) is needed after the trade, not before |

**Genuine blockers to the first governed paper trade, in order:**
1. R20 decision.
2. D11 PASS.
3. Codex review (EAR-0021/0022) and digest recompute.
4. D2 adoption.
5. D15 authorization and run.
6. D13 authorization.

No code work remains on the critical path, unless R20 option (b) is chosen (one line) or Codex finds a defect.

## 5. Founder commands (Windows PowerShell)

Run in one PowerShell window. Credentials stay on your machine.

**A. Get EAR-0021 and EAR-0022, and verify the repository.**

```powershell
Set-Location C:\Users\gosur\Sentinel_EAR
git status --short                                   # expect: no output
git fetch origin
git switch --detach origin/claude/ear-0022-final-preparation
git log --format="%H %s" -4
#   expect: <any>                                     SL-PT-001 EAR-0022 return ... (documents only)
#           9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65  SL-PT-001 EAR-0022: account continuity ...
#           707f17f98abd2147011f9724cc56f81324f8e97f  SL-PT-001 EAR-0021 ...
#           49b9715fde2775fcf2ef51d81892c44a04d0056a  SL-PT-001 EAR-0020 ...
git rev-parse "9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65^{tree}"   # expect: 63931f9554fba5b333abe5e2243255cb4a932b26
git diff --stat 9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65 HEAD       # expect: only the two EAR-0022 documents under experiments\sl-pt-001
```

If you merge the pull request on GitHub first, use `git switch main; git pull --ff-only` instead. The commit ids may differ after a squash or merge commit. Then check instead that `git diff --stat 9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65 HEAD` lists only the two EAR-0022 documents, and run step C.

**B. Run the test suites.**

```powershell
Set-Location harness
py -3.12 -B -I -m unittest discover -s tests_i       # expect: Ran 307 tests ... OK
py -3.12 -B -I -m unittest discover -s tests         # expect: Ran 214 tests ... OK
# optional, about 25 min: py -3.12 -B tests_i\mutate_i5.py (Get-Location).Path   -> expect the SUMMARY in §1
Set-Location ..
```

**C. Verify the changed files' hashes.** The repo sets `* -text`, so Windows checkouts are byte-identical.

```powershell
Get-Content harness\SHA256SUMS_EAR0022.txt | ForEach-Object {
    $h, $f = $_ -split '\s+', 2
    $a = (Get-FileHash -Algorithm SHA256 $f.Trim()).Hash.ToLower()
    if ($a -eq $h) { "OK    $f" } else { "FAIL  $f" }
}                                                    # expect: every line OK
```

**D. Read-only pre-flight (D11).** Ideally run this after the R20 decision. Use the **$3,000 paper account's** keys.

```powershell
Set-Location C:\Users\gosur\Sentinel_EAR\harness
$out = "$HOME\sentinel_preflight"; New-Item -ItemType Directory -Force -Path $out | Out-Null
$env:APCA_API_KEY_ID = Read-Host 'Alpaca PAPER key id (the 3000 USD account)'
$s = Read-Host 'Alpaca PAPER secret' -AsSecureString
$b = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($s)
$env:APCA_API_SECRET_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b)
[Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b)
try {
    py -3.12 -B -m sl_pt_001i.preflight check --live-read-only --out $out
} finally {
    Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
    Remove-Variable s, b -ErrorAction SilentlyContinue
}
$dir = (Get-ChildItem $out -Directory -Filter 'check_*' | Sort-Object Name | Select-Object -Last 1).FullName
$r = Get-Content "$dir\preflight_report.json" -Raw | ConvertFrom-Json
$r.verdict; $r.source; $r.failed
$r.data.account | Format-List
$r.data.asset | Format-List
$r.proposed_policy.digest
$r.proposed_policy.fields | Format-List
# the pre-flight's own artifact hash
$want = ((Get-Content "$dir\SHA256SUMS.txt" | Select-String 'preflight_report.json').ToString() -split '\s+')[0]
$have = (Get-FileHash -Algorithm SHA256 "$dir\preflight_report.json").Hash.ToLower()
"artifact hash " + $(if ($want -eq $have) { 'OK' } else { 'MISMATCH' })
# identifier self-check: typed here, compared locally, never saved
$acct = Read-Host 'Paper account number as shown on the Alpaca dashboard'
if (Select-String -Path "$dir\*" -SimpleMatch -Pattern $acct) { 'IDENTIFIER FOUND - do not send' } else { 'clean' }
Remove-Variable acct
```

**Expected:** `PREFLIGHT_PASS`, `LIVE_READ_ONLY_PAPER`, equity about 3000, `artifact hash OK`, `clean`.

**If it fails only on freshness** (`quote age <= 15 s`, and readiness missing `fresh_quote`): wait 60 s or more and repeat from `$env:APCA_API_KEY_ID`. Make at most 3 attempts and report every one. **Any other failure: stop and send it.**

**E. Prepare the D2 adoption record.** This produces a draft only. Adoption is your act, and stays HOLD until Codex has recomputed the digest.

```powershell
$recompute = py -3.12 -I -c "import json,hashlib,sys; p=json.load(open(sys.argv[1]))['proposed_policy']; f={k:str(v) for k,v in p['fields'].items()}; print(hashlib.sha256(json.dumps(f,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==p['digest'])" "$dir\preflight_report.json"
$f = $r.proposed_policy.fields
$txt = @"
SL-PT-001 FOUNDER DECISION D2 (DRAFT - not adopted until signed below)
Pre-flight folder: $(Split-Path $dir -Leaf)
Pre-flight report SHA-256: $have   verdict: $($r.verdict)   source: $($r.source)
Policy digest: $($r.proposed_policy.digest)
Digest recomputed without Sentinel code (Founder): $recompute
Digest recomputed by Codex: <PENDING>
Equity $($r.data.account.equity); R7 $($f.max_buy_reservation); R8 $($f.max_btc_notional); R12 $($f.equity_buy_gate); R20 $($f.daily_loss_stop)
Asset: min_order_size $($f.min_order_size); qty_increment $($f.qty_increment); price_increment $($f.price_increment)
Mode A size $($r.proposed_policy.mode_a_q_btc) BTC; reservation at ask USD $($r.proposed_policy.mode_a_reservation_usd_at_ask)
R20 decision: <FOUNDER: (a) 3% of equity | (b) USD 15 - if (b), EAR-0023 and a new pre-flight first>
Also adopted: D16 (marketable limits), D18 (I4-G01..G03 rules; D8 = strict flat).
F03 = option A (operational test, SIGNAL: NONE - OPERATIONAL TEST). F01 = EAR-0022 continuity.
No order is authorized by this record. D15 and D13 require separate authorization. Activation: NONE.
Founder: <SIGN>   Date: <DATE>
"@
[IO.File]::WriteAllText("$out\SL-PT-001_Founder_Decision_D2_DRAFT.txt", $txt, (New-Object Text.UTF8Encoding $false))
Get-Content "$out\SL-PT-001_Founder_Decision_D2_DRAFT.txt"
```

**Send back:**
- the console output of B and C;
- from D, the folder's `preflight_report.json` and `SHA256SUMS.txt`, the self-check line, and the artifact-hash line;
- the D2 draft.

Codex needs the report to recompute the digest.

## 6. Unchanged

- Thresholds, weights, setups, strategy scope and research dependencies are unchanged.
- The order path's gates are unchanged, except that the continuity check replaces the account-tag check.
- The frozen Stage A code is untouched.
- The I-9 survivor stays classified as equivalent, P2 (Codex package §8).
