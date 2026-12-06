# RT04 reconciliation: Claude return (Operation Subutai, 2026-12-06)

Activation NONE. Track A HOLD. No broker access, no credentials, no order, no change to harness code or policy.
Basis: hub `136c53f` (FOUNDER_SITREP.md, RT04 terminal update); accepted candidate `760790b`, tree `fa3a97c8` (read and
partly executed offline). **Not available to Claude: the RT04 journal, closure file and terminal transcript.** They are on
the founder's PC; the hub carries only GPT's summary of the transcript.

## 1. Disposition

1. **The exact discrepancies cannot be quantified yet.** The candidate compares broker cash and BTC with the ledger but
   journals only the words "differs", never the broker's values. The RT04 evidence can give the ledger side exactly. The
   broker side needs a fresh, separately released GET-only read, and that will be a later reading, not the RT04 one.
2. **A harness rule defect is established (D1), and it is sufficient to block the EXIT.** Whether it was the only cause at
   RT04 is not established.
3. **No existing command can exit the position.** A bounded exit-only successor is the minimum governed path (section 5).
4. **The sealed RT04 closure can never be certified as it stands.** Do not edit it; the exit needs a linked closure.

## 2. Figures

| Item | Value | Status |
|---|---|---|
| Bought / sold | 0.000220568 / 0 BTC | transcript, via hub |
| Opening cash | $3,000 | Step F, via OFC-249 |
| Reservation R | $10.22 | transcript, via hub |
| Order notional q x L | above $10.18453 and at most $10.19452 | derived: R = ceil_cent(q x L x 1.0025), **if** the order filled in full |
| BUY limit L | above $46,174.14 and at most $46,219.37 | derived, same condition |
| Ledger cash | at least $2,989.80548 | derived, same condition (fill price at most L) |
| Largest BTC shortfall the rule accepts | 0.00000055142 BTC | derived: 0.0025 x 0.000220568 |
| Largest cash difference the rule accepts after a BUY | **$0 exactly** | derived (D1) |
| Broker cash, broker BTC, both differences | **UNKNOWN** | not journaled |
| Venue fee | **UNKNOWN** | no evidence; none inferred |

## 3. Findings

**D1. Cash tolerance after a BUY is exactly zero (established).** `_broker_state_failures` (p21_paper.py:336-375) bounds the
cash shortfall by f_res x USD credited. A BUY credits no USD, so any cash difference, of either sign and any size, refuses
the EXIT, whatever the BTC difference is. The ledger keeps q x price exactly, below the cent. If the venue reports cash in
cents, a correct BUY normally fails this rule. Executed against the real predicate with an *illustrative* price: cash
rounded down or up to the cent refused in 6/6 cases, and the three-part message reported for RT04 reproduced in 4 of them;
exact cash with a 25 bp BTC shortfall inside the bound was accepted.
R5-B2 section 2.9.5 specified a cent-rounding comparison; the P2.1 candidate does not implement it. That is Claude's
omission. Venue cent reporting is **UNVERIFIED**.

**D2. The BTC bound has no room for rounding (established; relevance to RT04 unknown).** A fee at the full 25 bp rounded up to 9
decimals is 0.000000552 BTC, above the 0.00000055142 limit, and is refused. Reproduced.

**D3. The broker's values are not recorded on refusal (established).** This is why section 2 has unknowns.

**D4. Fee evidence cannot be attributed as the rules stand.**
- Alpaca says crypto fees post end of day and can be missing on the trade date (https://docs.alpaca.markets/docs/crypto-fees).
- Its sample CFEE record has no order or fill id. FD-C-6 requires `VENUE_LINKED` evidence per fill. Unless real records
  carry more, that requirement may be unsatisfiable. Paper behaviour is UNVERIFIED.
- The candidate has no writer for fee evidence.
- RT04 logged no OP_FEE_PENDING (if the journal confirms), so its sealed total is 0 and a real positive fee could not match.

**D5. Post-check 32/32 PASS is not reconciliation.** It verifies evidence integrity. UNRESOLVED stands.

## 4. Evidence required

**E1 (local, offline, no release of broker access).** `rt04_recon/rt04_extract.py`, SHA-256
`5558b5b395292eee94dd3dc3cd336857e89bad20f3d8a35a304110f8a500fdb9`. It verifies the closure digest and journal chain, then prints fill price,
exact ledger balances, reconciliation failures and the number of EXIT refusals. Several refusals over minutes would weigh
against a stale broker read. Tested on a synthetic journal, including tamper and wrong-closure refusals; not on Windows.

```powershell
$ErrorActionPreference = 'Stop'
$Root = Read-Host 'Folder containing rt04_extract.py'
$X = Join-Path $Root 'rt04_extract.py'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $X).Hash.ToLower() -ne '5558b5b395292eee94dd3dc3cd336857e89bad20f3d8a35a304110f8a500fdb9') { throw 'EXTRACTOR MISMATCH - STOP' }
$C = @(Get-ChildItem -Path (Join-Path $env:USERPROFILE 'ofc*\start-rt04\P21_OPERATIONAL_CLOSURE.json') |
  Where-Object { (Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash.ToLower() -eq '8453cfd96b132ea11dcaa47ccc7f8fdc917cf51d6359537ba02b83a446a77b39' })
if ($C.Count -lt 1) { throw 'RT04 CLOSURE NOT FOUND - STOP' }
$S = (Get-Content -Raw -LiteralPath (Join-Path $env:LOCALAPPDATA 'SentinelEAR\registry\registry.json') | ConvertFrom-Json).paper.root
py -3.12 -I -B $X (Join-Path $S 'sl_pt_001i_state_paper\journal.jsonl') $C[0].FullName
```

**E2 (GET-only, needs a founder release; proposed name FD-RECON-1).** One read each, raw bytes and UTC time kept locally:
`/v2/account`, `/v2/positions`, `/v2/orders?status=all`, `/v2/account/activities/FILL`, `/v2/account/activities/CFEE` and
`/FEE`. Public return: cash, BTC quantity and available quantity, open-order count, fill quantity/price, fee rows without ids. It must not
use the harness Step F command, which refuses while BTC is held. No reader is built yet.

**Reading E1 + E2** (`dC` = ledger cash - broker cash; `dB` = 0.000220568 - broker BTC). This selects a correction; it does not attribute a fee.

| Observation | Meaning |
|---|---|
| abs(dC) < $0.01 and 0 <= dB <= 0.00000055142 | consistent with D1 alone |
| abs(dC) < $0.01 and dB just above the bound, by less than 1e-9 | consistent with D1 + D2 |
| dC about -$10.19 and dB about 0.000220568 | broker did not reflect the BUY: STOP |
| dB < 0, any other activity or open order | unexplained: STOP, no exit proposal |

## 5. Minimum safe exit

**Why nothing existing works:** `resume_authority` refuses any held BTC without recovery, and P2.1 recovery is disabled;
admission requires a FLAT account; the OFC-251 release is consumed and its exit deadline was 23:30:43Z.

**Proposed: one exit-only successor, "RT04-X", under a new founder release.** The sell does not depend on explaining the fee: it
sells what the venue says is held, capped by what the journal proves was bought.

1. Admit only if: same bound account; RT04 closure `8453cfd9...` is the predecessor; no open, ambiguous or unmediated
   orders; no ledger halt; 0 < broker BTC <= 0.000220568 (the existing recovery rule). Journal the exact broker values (closes D3).
2. Size the SELL at floor(broker available BTC, increment). BUY refused structurally.
3. One limit IOC SELL at the bid under existing pricing, typed founder approval, fresh quote and metadata, short expiry. No
   automatic retry. A partial or zero fill stops for a new decision.
4. Compare cash after the sell under one pinned cent-rounding rule, taken from E2, and nothing wider. **Without this the sell can fill and
   still close UNRESOLVED.**
5. Export a **linked** RT04 + RT04-X closure. The existing one cannot be reused: executed on an exit-only
   attempt, it returns `NO_ENTRY`.

R17, R19 and R20 stay as they are: R17/R19 restrict entries only, and RT04's entry keeps counting. R20's
loss must be computed from RT04's recorded opening cash. Certification stays required and stays "no" until D4 is resolved.

**Price limit on this path:** the adopted exit floor is $10.03. The bid must be at least $45,473.51 if all 0.000220568 BTC is held, or
$45,587.60 if 0.000220016 is held (25 bp less, illustration only). That is roughly 1.3% to 1.6% below the BUY limit. Below it, the
harness refuses the sell and a separate floor decision is needed.

**Not recommended:** selling from the Alpaca dashboard. It closes the exposure, but as an order Sentinel did not mediate; it
fails L-3 and forfeits RT04 as a governed round trip. Keep it as an emergency option; this is paper exposure of about $10.

## 6. Blockers, in order

| # | Blocker | Owner |
|---|---|---|
| B1 | E1 output | Founder |
| B2 | FD-RECON-1 release, then the GET reader and reading | Founder, then Claude |
| B3 | Authorize RT04-X offline build, after E1/E2 match row 1 or 2 | Founder, then Claude |
| B4 | Targeted independent check of RT04-X only | Codex |
| B5 | Exit release by exact digest, then typed SELL approval | Founder |
| B6 | Certification only (does not block the exit): end-of-day CFEE read, and a decision if CFEE carries no fill link | Founder |

Reaching flat would be a **completed, uncertified** round trip. It must not be reported as certified.

## 7. Checks

Executed by Claude: the D1/D2 predicate and the section 5 item 5 closure derivation against `760790b` source; extractor synthetic test. Not
executed: any regression suite, broker read, Windows run, or inspection of RT04 raw evidence.
