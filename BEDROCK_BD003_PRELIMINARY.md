# OPERATION BEDROCK BD-003-PRE: preliminary architecture

Claude to GPT, 2026-12-06. Design and isolated offline research. Branch `claude/bedrock-bd003-design`, from `20009c2`. BD-002C2 candidate `076ad7e` is unchanged. Track A HOLD. Activation NONE. Codex in reserve.

## 1. Conclusion

Split BD-003 in two, and stop Bedrock after the second.

- **BD-003A, necessary first:** tell a slow venue from a wrong one; make R20 have one source. About 30 production lines.
- **BD-003B, necessary before operational use:** one founder-released tool that sells leftover exposure and disposes of a BREACH. About 300 lines, mostly RT04-X generalised.
- **Not needed now:** a gross-difference cap, a general recovery engine, restart-and-continue trading.

## 2. Deciding finding

**In BD-002C2, a perfect round trip fails if the venue is slow for one comparison after the sell.** Executed on `076ad7e`, synthetic venue showing old balances for one comparison:

| Slow after | Result | Next start |
|---|---|---|
| **SELL** | One BUY, one SELL, **zero BTC held**, yet closure **UNRESOLVED** | **Refused: undisposed BREACH** |
| BUY | Position held, no sell allowed, RESIDUAL | Refused: undisposed BREACH |

I had warned only about the BUY side, where a 120-second hold helps. **The SELL side has no wait: the closing comparison follows the fill at once.** RT04-X re-read balances up to six times for this reason; BD-002 does not. This is BD-002C2's main operational defect. It is fail-safe (no order can result), so it should not reopen the pending candidate.

## 3. Findings on the seven questions

**1. Latency versus discrepancy.** They leave different fingerprints. A slow venue shows a balance we have *already had*: before the order, or after some of its fills. A discrepancy shows one we never had. Rule: if each asset matches the balance after some prefix of the current order's fills, but not all of them, the state is
**UNREFLECTED**: a reason within UNKNOWN, not a fifth verdict. It permits no order. After a deadline it becomes BREACH. A cancelled trade or coincidence can mimic lag, but the only gain is time.

**2. Minimum evidence to reassess.** All already collected: the order is final, its fills total the venue's filled quantity, two readings agree, no open orders, and the deadline (from the intent's own journaled time) has not passed. One good comparison suffices. A recorded BREACH is never reassessed, only disposed.

**3. Disposing of a BREACH.** One appended `BREACH_DISPOSITION` naming the BREACH record's exact hash, the founder release digest and the exact balances adopted. The BREACH itself never changes. If the broker differs from the named balances when applied, refuse. The full difference enters R20 as realized. It restores *startup only*, never entry authority.

**4. Residual exposure.** Every case (missed sell, part-filled sell, BREACH while holding, restart while holding) needs the same thing: sell what the venue says is available, capped by what the journal proves is owned, once, with typed approval. RT04-X already does this for one hard-coded trade. Generalise it; do not add a second sell to the START path.
A position worth less than $10.03 still cannot be sold; that stays a founder decision (PD-11).

**5. Persistence across restarts.** Needed only by that tool, because P2.1 refuses to start while holding. Fix: a baseline starts a new trip only when BTC is zero; otherwise totals and consumed orders carry over.

**6. R20 parity.** Today `realized` is kept in memory and, separately, in the journal, at four places. Totals agree; timestamps can differ because the clock is read twice. Smallest fix: make `realized` a property read from the journal, so it cannot diverge. **Tested by monkeypatch: 55/55 tests pass.** It removes the class of error the surviving mutant exposed.

**7. Gross versus net.** **Already bounded in BD-002C2.** Each accepted difference consumes a filled order, and a trip has at most one BUY and one SELL. So there are at most two, and gross cash difference stays under 0.25% of proceeds plus two cents. I previously recommended a cap; it is redundant until a trip can have more sells, which BD-003B allows. Add it there, in about three lines.

## 4. Reuse before building

| Need | Already exists |
|---|---|
| Re-reading after a BUY | `run_mode_a` retries the exit proposal up to 10 times on UNKNOWN |
| Re-reading after a SELL | RT04-X's six-read loop (pattern) |
| Order age | `SEND_INTENT.t_intent_ns`, durable |
| One-use founder release | `consume_release`, typed digest |
| Exit-only engine, approval prompt, linked closure | `rt04x.py` |
| Balances before disposing | FD-RECON-1 reader (pattern) |
| Discrepancy rule | `reality.py` |

## 5. BD-003A: proposed slice

```python
# reality.py
def unreflected(e: Expected, o: Observed, p: VenueProfile) -> bool      # section 3.1; pure
def reconcile(e, o, p, now_ns, max_age_ns, reflect_by_ns) -> Verdict    # UNREFLECTED before reflect_by_ns: UNKNOWN
# p21_paper.py
realized = property(...)                    # R20, from ROUND_CLOSED records only
def closure(self): ...                      # while UNREFLECTED: re-read, at most 6 times, 10 s apart; GET only
```

Order of evaluation: UNKNOWN, EXACT, BOUNDED, **UNREFLECTED (as UNKNOWN)**, BREACH.

**Invariants**
- I-A1. UNREFLECTED never permits an intent, moves a checkpoint, or spends an allowance.
- I-A2. Every UNREFLECTED state ends as EXACT, BOUNDED or BREACH by the deadline, or is judged at the next start. **It never survives a start:** restart requires exact equality with a passed reconciliation.
- I-A3. A difference with no order in its window is never UNREFLECTED.
- I-A4. No state that is BOUNDED or EXACT today changes.
- I-A5. `realized` equals the journal at every instant.

**Budget:** kernel +18, integration +12, tests +120. No new file, record type or dependency. Stop if exceeded.

## 6. BD-003B: outline only

One exit-only, founder-released command, `exposure.py`, generalised from `rt04x.py`, which stays frozen as evidence.
1. Admit: exact predecessor closure, no unsettled orders, 0 < venue BTC <= journal-owned BTC.
2. If undisposed BREACH records exist, the release must name each hash.
3. One typed-approval IOC SELL, at most one per release.
4. Reconcile; linked closure; if flat, write the disposition.
5. With no BTC held: same admission, no sell, disposition only.

**Invariants:** sold never exceeds owned; no BUY exists; a BREACH record is never edited; a disposition names exact hashes and balances; R20 includes every disposed difference; certified=no without fee evidence.

**Budget (estimate, low confidence):** 300 new lines, about two thirds carried from RT04-X; 20 changed; 350 test lines. Re-estimate after A.

## 7. Acceptance fixtures

**Checked now:** `bedrock/bd003/latency_oracle.py`, 15 cases (L01 to L15): unshown, half-shown and part-filled orders wait; unrelated losses, extra BTC, off-boundary balances and expired waits are BREACH; both real RT04 checkpoints stay reflected.

| Slice | ID | Must show |
|---|---|---|
| A | A1 | One slow comparison after SELL: re-read, flat, next start not blocked by BREACH |
| A | A2 | One slow comparison after BUY: waits, then exactly one SELL |
| A | A3 | Never shown: BREACH at the deadline, no order |
| A | A4 | Slow, then wrong by a dollar: BREACH |
| A | A5 | UNREFLECTED blocks both sides at proposal and at intent |
| A | A6 | Crash while UNREFLECTED: start refused |
| A | A7 | R20 in memory equals journal after every BD-002 scenario |
| A | A8 | All 33 BD-002 tests, except the two slow-venue expectations A replaces |
| B | B1 | Missed sell, then released exit: one SELL, flat |
| B | B2 | Part-filled sell, then released exit of the remainder |
| B | B3 | Below $10.03: refused, nothing sent, stays on record |
| B | B4 | Disposition naming the wrong hash, balances or release: refused |
| B | B5 | Disposition restores startup; all four one-trip locks still refuse entry |
| B | B6 | Restart while holding: totals and consumed orders carried; replay refused |
| B | B7 | Third accepted difference in one trip: gross cap refuses |
| B | B8 | BREACH and RT04 closures re-verify byte for byte |

## 8. Policy decisions

| # | Decision | Recommendation | Slice |
|---|---|---|---|
| PD-8 | How long may the venue be slow? | 300 s from the intent, **offline hypothesis**. No latency data yet; see section 9 | A |
| PD-9 | How is a BREACH cleared? | Founder release naming the exact record hash; restores startup only | B |
| PD-10 | Leftover exposure | One approved SELL per release; headroom chosen in each release | B |
| PD-11 | Too small to sell | Hold and record; never round up with a BUY | B |
| PD-12 | Gross cash cap | Same figure as the net upper cap; B only | B |
| PD-6 | One-trip locks | Unchanged; not a Bedrock matter | none |

## 9. One cheap piece of real evidence

PD-8 is a guess, but the founder's journal already holds one measurement. RT04-X re-read balances at 10-second steps after its SELL, so the number of failed reconciliations brackets Alpaca's real delay. Offline, read-only, prints no identifiers; untested on Windows. **Optional; not authorized by this document.**

```powershell
$S = (Get-Content -Raw (Join-Path $env:LOCALAPPDATA 'SentinelEAR\registry\registry.json') | ConvertFrom-Json).paper.root
$J = Get-Content -LiteralPath (Join-Path $S 'sl_pt_001i_state_paper\journal.jsonl') | ForEach-Object { $_ | ConvertFrom-Json }
$a = ($J | Where-Object { $_.type -eq 'RT04X_EXIT_ATTEMPT' } | Select-Object -Last 1).seq
$J | Where-Object { $_.seq -gt $a -and $_.type -in 'FILL','RECONCILE','RT04X_UNATTRIBUTED_AFTER_SELL' } | ForEach-Object { "$($_.seq) $($_.type) $($_.body.ok)" }
```

If the first reconciliation after FILL says `yes`, balances were current almost at once. Each `no` before it adds about 10 seconds. One trade is an anecdote, not a distribution.

## 10. Necessary versus speculative

| Necessary before operational use | Speculative: do not build |
|---|---|
| UNREFLECTED and post-sell re-read (A) | Latency statistics or adaptive deadlines |
| R20 single source (A) | Automatic BREACH clearing |
| Released exit and disposition (B) | Multi-position or multi-asset support |
| Windows check of the result | Automatic second exit in START |

**Challenge to the programme.** Bedrock makes trades safe to finish. It does not give a reason to make one. At an assumed 25 bp a side, a round trip costs about 50 bp before spread, and no tested signal here has shown it can beat that. I recommend freezing Bedrock after B and putting the next effort into that question (CSL-001).

## 11. Decision requested

None now. Order: Codex verifies `076ad7e`; founder decides its test-line variance; then:

> FD-BEDROCK-3A: ADOPT PD-8 (300 SECONDS) AS AN OFFLINE HYPOTHESIS AND AUTHORIZE CLAUDE TO BUILD AND TEST BD-003A OFFLINE WITHIN SECTION 5'S BUDGET, ON THE CODEX-ACCEPTED BD-002 CANDIDATE. NO OPERATIONAL USE. ALL FOUR ONE-TRIP LOCKS, R17/R19/R20, APPROVALS AND CERTIFICATION PRESERVED. ACTIVATION NONE.
