# MVA-001 return: offline candidate complete

Claude, 2026-12-07. Hub `24a7b35cb146626e37a9622ffb9aabff32213296`. **Author-tested only. Not independently verified, not fee-accepted, not for operation.**

## Result

In the simulator, **two different trips ran back to back from flat to flat with the same code**, each order typed in by the founder role. A third test starts from the real situation's shape: RT04 left open, then closed by RT04-X.

| Item | Value |
|---|---|
| Candidate commit | `5416ce30df3f54484d81a80cfabf11dd58ba4db0` |
| Tree | `2f57d9062216f2fbd46fd4af8cccf840d0c1e82c` |
| Branch, base | `claude/mva-001`, `076ad7ec1becc50a41eb29e18fdaa3952a4315d6` |
| Production change | **126 lines added, 32 removed**, 3 files; within 100–150 |

## What changed

Two new commands. The old `run` and `start` keep their spent locks, so no self-approving path reopens.

| | Change |
|---|---|
| **D1** | `trip` (release gate FD-TRIP): the release names the trip, its predecessor, the cap (at most $15) and its session. A used release or trip name is refused. Entry pricing is RT04's, unchanged. Every order needs typed approval |
| **D2** | During a trip only: if cash, BTC or both still show their exact pre-fill value, re-read up to 5 times, 10 s apart, 60 s at most. Any other difference is a breach at once. No resend and no added tolerance |
| **D3** | A trip starts only after the last one is proven closed. Otherwise the founder must first use `dispose` (FD-DISPOSE), a separate one-use, read-only release. It needs a flat account and no unresolved order, and counts any cash lost toward the daily loss limit |
| **D4** | Entry and loss limits are recomputed from the journal at each BUY. A new session may open only after the last one ends (35 minutes after its release), so it cannot reset a live count |

## Tests

| Test set | Result |
|---|---|
| New, `bedrock/test_mva001.py` | 31 of 31 |
| Affected existing sets (BD-002, RT04-X, RT04 session, headroom, START, paper, pre-use checks) | 158 of 158 |
| Deliberate code breaks | 20 of 23 caught; the other 3 disable checks another check backs up |

One existing assertion, listing the order commands, was updated to include `trip`. Run from `harness/` with Python 3.12 and the path in the test file's header.

Not tested: real Alpaca, Windows, the command line end to end, and real private records. RT04-X's real closure was not available here.

## Decisions before RT05

1. **The policy must be re-adopted whenever cash changes.** The adopted policy is tied to the account's exact equity, so $3,000.04 already differs from $3,000.00. This needs no code: rerun the existing read-only D11R step and adopt the new digest. But it also **resets the 90%-of-equity entry floor each time**. Small losses over many trips would lower that floor. Founder should accept this or set a fixed floor.
2. **One session per trip.** FD-SESSION-1 was one-use. Without a successor rule, no trip could ever start again. The candidate's rule leaves the three-per-session limit rarely binding; six entries per 24 hours does the work.
3. **`dispose`, and hand sale as the emergency exit.** Both need explicit acceptance.
4. **Fees.** Unchanged and provisional until FP-01.

## Known limits

- **Approve quickly.** Besides the 90-second limit, an approval is refused once the next one-minute price bar appears. A late BUY approval ends the trip with nothing bought. A late SELL approval gets one fresh proposal, then BTC can be left held.
- **A crash during a trip** may leave no closure file, and then nothing here restarts. That is deliberate.
- **Each balance must be fully old or fully updated.** Cash and BTC may update at different times, but a value in between is a breach. *(Corrected: this line wrongly said that both balances had to lag together. See below.)*
- A failed `dispose` still uses up its release.

## File hashes

```
3c6f9164f099dcc2c5574762c208aef8a63b3cfa20a74b4e5190b9a8ca9c11ba  harness/sl_pt_001i/p21_paper.py
ddd8a1448bbf8d6de3394188c81eb6b990bea78cadbdf855e01d8684633a3866  harness/sl_pt_001i/reality.py
a7c9c18b0420908b268e7f7b99a76b40da2936e4163e833e94beb424116952e0  harness/sl_pt_001i/lifecycle.py
19bc00837ee71af23aadcd85fb3dbd1f419153c461bb72cbc6692113f2e1d15e  bedrock/test_mva001.py
e62c5859b1a170883b466e2d24faa8079a63db39cdf85a0c9d2692f35b83b116  experiments/sl-pt-001/state_collector/EAR-0025/ofc164/test_p21_paper.py
```

Next: GPT review, then a separate Codex dispatch (WP-04). FP-01 stays mandatory. Operational activation NONE. Track A HOLD.

## D2 clarification (hub `74c0d0f`, answering `15c09c4`)

**The code and test are right; my description was wrong.** Nothing changed in the candidate.

| What the venue shows after a fill | What happens |
|---|---|
| Both balances still at their pre-fill values | Re-read |
| One still at its pre-fill value; the other reconciles under the existing rule | Re-read |
| Either balance at any other value, such as half updated | Breach at once |
| Balances disagree again after having reconciled | Breach at once |
| Reading unstable or unusable | Stop; fail closed |

Existing BD-002 differences are still accepted as before, and nothing more.

**This fits FD-MVA-001 as I read it: "delayed reflection only".** Cash and BTC are separate venue reports, so one arriving first is a delay, not a contradiction. Nothing is masked: a re-read accepts nothing and sends nothing, both balances must reconcile in full before the trip continues, and if they do not in time, the breach is recorded. A recorded breach is never cleared.

One thing to know: while waiting, the mismatch is journaled as `REALITY_PENDING`, not as a breach.

**Test gap:** one-balance-late is tested after a BUY, not after a SELL. Codex could cover it in WP-04.

**Founder decision needed: none.** No blocker.

## C1: reread deadline corrected (hub `36bb359`, Codex `5aa7179`)

**Codex was right.** The old code checked the 60-second limit before waiting but not after. **This candidate replaces `5416ce3`**; its commit, tree and the two hashes below supersede those above.

| Item | Value |
|---|---|
| Candidate commit | `07d8f0746b1c0637b28049f44529aad4fb2fa4dd` |
| Tree | `282a76abcc1c94283839cb328d8c50a0d3c38db6` |
| This change | 7 production lines added, 4 removed, in `p21_paper.py` |
| Total against `076ad7e` |  3 files changed, 129 insertions(+), 32 deletions(-) |

**Fix:** the limit, the earlier of 60 seconds or the exit deadline, is now checked before each wait, on waking, and after the read finishes. If time has run out, the last on-time verdict, a breach, is recorded. A later clean balance is not accepted and clears nothing; Step F, and so the next trip, is refused.

**Tests run:** 71 of 71 (35 MVA, all 3 of Codex's controls unchanged, 33 BD-002). Of the four new tests, the three for late cases fail on the old code; the fourth covers on-time reads after a SELL, cash or BTC alone.

**Limit:** the 60 seconds start when the mismatch is first found, not at the fill. The system clock is assumed to run forward. Other earlier tests were not rerun.

```
001eaa0d00d5c8b7e2e50b22b44401dbade0033ab3f0ac591ae7be45ccb1a088  harness/sl_pt_001i/p21_paper.py
036691f920c626054f68aa813bac381c01f6148258b70f18a2aed32e46d96021  bedrock/test_mva001.py
```

## C2: disposition losses counted exactly once (hub `9bb7d3c`, Codex `5c06bbf`)

**Codex was right, and I found a related gap.** A failed disposition moved the cash baseline, so the retry lost the loss. Separately, a crash after its reconciliation passed but before the loss was booked could have let a BUY through with the loss uncounted.

**This candidate replaces `07d8f07`.**

| Item | Value |
|---|---|
| Candidate commit | `547fe3394df21fb812af53ad06461b14af7726aa` |
| Tree | `424f71245cbaa291963fed258e75f3feef74d72c` |
| This change | 23 production lines added, 5 removed, in `p21_paper.py` |
| Total against `076ad7e` |  3 files changed, 147 insertions(+), 32 deletions(-) |

**Fix:**

- **Baseline:** the last round's opening cash plus results booked since, or a completed disposition's cash. If there has been no BUY, the first passed reconciliation. A failed reading never moves it. With no baseline, disposition is refused.
- **Order:** the loss is booked before reconciliation. A failure afterwards neither drops nor repeats it.

**Tests run:** 41 of 41 (39 MVA, both of Codex's loss controls unchanged). They cover failed history reads, a crash at each record, repeated dispositions, and the $15 daily stop refusing the next trip. On the old code, three of the four new tests and Codex's retry control fail.

**Limits:**

- On a retry, `cash_before` in the disposition record is the cash already accounted for, so it can equal `cash_now`. The loss is in the earlier `ROUND_CLOSED` record.
- A temporary false low cash reading could be booked as a loss. That errs toward blocking trades.
- Other suites were not rerun.

```
4cd8d8c260c1b02c3ac81e45210b968af0cbb0a3eee338aa6ebf928b563271b5  harness/sl_pt_001i/p21_paper.py
e572590273f783fb12213c3a3580a7d75d74a3c076626c1457eb3002e5d14f0e  bedrock/test_mva001.py
```
