# OFC-235 — Claude return: RT03 R19 session-cap block (offline assessment only)

Activation NONE. No implementation, session reset, journal change, release, broker I/O or order. Inspected pin:
`b9b9a0ef49643bd78b299fb87bd11c77014dfdf4` (the RT03 candidate).

**Provenance.** The founder relayed these facts:
- SESSION_OPEN at seq3, with no expiration;
- BUY SEND_INTENTs at seq20, seq125 and seq162;
- RT03 blocked at seq199 after a marketable proposal.

No OFC-235 dispatch was published at the time of work. I have not read the private journal.

## 1. Mechanism (exact)

**The cap.** R19 is part of the adopted policy (D2R `700c4ad4…`): `max_entries_per_session = 3`,
`max_entries_per_day = 6` (rolling 24 h), `entry_cutoff_s = 1800`.

**Where it is checked.** At send, `lifecycle._rule_failures` refuses a BUY if `session_entries >= 3`. That check runs
before SEND_INTENT; the refusal is AUTHORIZATION_KILLED, nothing is sent, and the run ends NO_ENTRY.

**What counts.** `session_entries` is rebuilt by `_restore` on every invocation. It counts each BUY `SEND_INTENT`
recorded after the **latest** `SESSION_OPEN`, except those closed `NOT_SENT`. A canceled ZERO IOC therefore **counts**,
because the count is taken at intent. This is conservative by design: an IOC that was sent could have filled.

**Count at RT03:**

| BUY intent | Counted |
|---|---|
| seq20 | 1 |
| RT01 seq125 (canceled ZERO) | 2 |
| RT02 seq162 (canceled ZERO) | 3 |

So the count reached 3 = cap, and RT03 was refused **after** its 5 bp limit was already marketable. FD-MKT-1 did what
it should; R19 is a separate gate.

**How the session was established.** Only one code path writes `SESSION_OPEN`: `mode_a.build_engine`. It writes it
on the account journal's first invocation (when no SESSION_OPEN exists) or with `--new-session` (help text: "journal
a new session (daily caps still apply)"). It writes `end_ns` empty, so:
- the session **never expires**;
- the R17 cutoff is inactive;
- there is no time-based rollover anywhere in the code.

The P2.1 paper path (`p21_paper.paper_invocation`) only resumes. It never opens or ends a session. Under existing code,
the seq3 session is therefore the account's lifetime session. The R19 session cap behaves as a **lifetime limit of
three sent BUY intents** on this journal. Waiting does not help: only the daily cap rolls.

The seq3 record is consistent with a first Mode A invocation on this journal. That is an inference from the code; I
have not inspected it.

**Reproduced offline.** I used the RT03 candidate and the exact checker, with the actual RT02 quotes. The fixture
history was D15R, then a sent-and-canceled historical BUY (standing in for seq20), then RT01 and RT02 (both sent and
canceled ZERO), then RT03. The result:
- the RT03 proposal reached L 43737.01758 against send ask 43717.82;
- the authorization was then killed with `session entry cap (R19)`, and nothing was sent.

With the same history minus the seq20 stand-in, RT03 fills and exits.

## 2. Why readiness omitted R19 capacity

1. **PRE_START feasibility** (`p21.check_feasibility`) checks only quote freshness and R6/R7/R8/R12. R19, R20, R17,
   flatness and reconciliation are first evaluated at the send-time rule check, after the START authority is consumed.
2. **The checkers** (`succ_check` / `rt03_check` in `pre`, `stepf-post` and `admit`) never computed session or daily
   entry counts.
3. **My rehearsals and tests did not reproduce the real BUY-intent history.**
   - The fixture journals had no SESSION_OPEN.
   - Their RT01 analog was **declined at the prompt (never sent)**, while the real RT01 was sent and canceled.
   - They had no seq20 analog.
   - So the fixture showed 1 prior counted intent where the real journal had 3.
   - In OFC-216/218/220 I did not ask for, or account for, the real journal's prior BUY-intent count. That was my
     omission.

## 3. Options (risk limits preserved in all of them; history never altered)

| Option | Assessment |
|---|---|
| **A. Founder-released new session at the next single START** (recommended) | Smallest legitimate route; detailed below. |
| B. Existing Mode A `--new-session` (no code change) | **Not recommended.** It is the only existing SESSION_OPEN writer, but it runs a different route: Track A P2 is on HOLD, it uses its own policy load, and its smoke appends PROPOSAL/DECLINED records to the account journal. It has no FD release gate in the current governance, and its interaction with the P2.1 invariants is unverified. Using it would be a side door, not a governed act. |
| C. Wait | Ineffective. The session never expires; only the daily cap rolls. |
| D. Change R19 values, or stop counting canceled IOCs | **Rejected.** That is a risk-limit or policy amendment and changes the D2R digest. |
| E. Reset or edit the journal | **Rejected** (prohibited). |

**Option A in detail:**
- The next FD-D13S release carries an exact field, e.g. `"session": "NEW"`.
- After all admission and predecessor checks, and before PRE_START, `start` journals exactly one `SESSION_OPEN` with
  `end_ns` empty (via the existing `open_session`).
- The design comment says a new session is an explicit, journaled act. This keeps it one.

What Option A preserves:
- **Policy values:** 3 per session and 6 per day are unchanged.
- **Daily cap:** with the new session, RT04 would be the first counted entry in that session. The rolling 24 h total
  stays ≤ 4 < 6.
- **Records:** SESSION_OPEN is in neither the after-renewal forbidden set nor the predecessor's later-trading set, so
  no existing record rules are touched.

**Caution — R17.** `end_ns` must stay empty. If it were set to the exit deadline (issued + 1500 s), R17 (cutoff
1800 s) would refuse the entry immediately.

**Readiness fix, same cycle.** Evaluate R19/R20 capacity at PRE_START. Have the checker `pre`/`admit` print session
and 24 h entry counts and FAIL when at the cap. Add a rehearsal history with sent-and-canceled intents matching the
real count.

## 4. Founder decisions required (nothing proceeds without them)

1. Adopt session establishment by explicit START-release field (Option A), or reject it.
2. **Successor scope.** RT03's START authority is consumed: its experiment marker exists and it closed NO_ENTRY.
   Current admission binds `SLPT001-P21-RT03` exactly, and the no-chaining rule allows no START beyond the RT02
   predecessor. The next attempt therefore needs an explicit new identity (e.g. RT04), bound to the exact RT03
   closure. Please confirm the RT03 closure digest and its NO_ENTRY / nothing-sent outcome.
3. Authorize a bounded implementation cycle. It would cover:
   - the release field and the SESSION_OPEN at START;
   - the PRE_START R19/R20 check;
   - the checker counts;
   - the RT04 binding;
   - tests including the real-shape history (3 counted intents → refused without the field, filled with it).
4. Separate FD-STEP-F and FD-D13S releases for the successor.

## 5. Limits

The seq20 origin and the seq3 writer are inferred from code, not from the private journal. The rehearsal's seq20
stand-in was a D13 attempt, so its post-check count of D13 attempts differs from the real journal; this does not
affect the R19 mechanism. No fill is guaranteed. Author analysis only.
