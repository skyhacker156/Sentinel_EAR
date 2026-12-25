# MARKET-COUNTERPOSITION-001-E3-R | Execution readiness decision

Sentinel Labs / Subutai · Claude · 25 December 2026. Assessment only. ENG-001-A sealed. HFX-001 STOP preserved. Activation NONE.

**Recommendation: keep the seal. End the sample at 31 December 2024 in a new Version D.** It costs about a day and 10% of
precision. It keeps an untouched 475-session test that this study would itself need if it finds anything. Release is also
admissible and is the fastest route, so this is a judgement, not a requirement.

## 1. What was reserved, and why

| Item | Finding |
|---|---|
| Source | `ENG-001-A_ACQUISITION_PROTOCOL.md`, commit `0c70eeabec9c86b2f0daf6f75bae841bdc8bd048`, SHA-256 `b5a89061cd08f54d9afb0df651ee33c43c622096f2de86084a1817a75a0d400f`, 18 December 2026 |
| Founder's request | "Specify chronological development and sealed holdout partitions" |
| Reserved | 2 January 2025 to 30 November 2026, ten ETFs: SPY, QQQ, IWM, DIA, XLF, XLK, XLE, XLV, TLT, GLD |
| Purpose | A minute-bar and quote archive for realistic trading-cost estimates, with a last period kept to test a later frozen analysis |
| Its own release condition | "Only after a frozen and hash-pinned analysis protocol is published", plus separate founder authorization (stage U1) |
| Status | "Design only." Never implemented. No data was acquired under it |

Version C literally meets the first half of that condition. It was not built with this holdout in mind: I wrote both documents and
missed the overlap until E0-ADJ.

**The 2024 partition matters too.** ENG-001-A calls 2024 "outcome-blind until the development protocol is frozen". Both routes use SPY's
2024 sessions, so the ruling should say so.

## 2. What depends on the seal

I searched every branch of the repository for ENG-001, and ran one search of past chats.

| Commitment | Depends on the seal? |
|---|---|
| ENG-001-A's later stages (I1, C0, E1, U1) | Yes, by design. None was authorized or started |
| COUNTERPOSITION E0-ADJ, E0-V, E1 to E2 | They record the seal and require a founder ruling before E3. They need the ruling, not the isolation |
| MARKET-EDGE-001-C1 (parked) | No. Its own SPY and QQQ sample also runs to 30 November 2026, so reviving it would need the same ruling |
| MARKET-15M, MARKET-COLLECTIVE, charter A6′ | No dependence found |

**No active study needs it.** Its value is what it could still be used for. I found no sign that the period's minute bars were ever acquired.
Daily SPY history is public knowledge, so it is unopened, not unknown.

## 3. If the 475 sessions are released

- **Lost for good:** the holdout as a clean test of breakout and reversal rules on SPY, and partly on QQQ, IWM and DIA, which move
  with it. "Impossible to contaminate" becomes "forbidden to look", because SPY's raw bars would sit on your machine.
- **Mostly kept:** SPY for unrelated questions, since the report shows only pooled figures, and the other nine ETFs, still unacquired.
- **The main waste:** Version C pools these sessions with the rest and never reports them separately. The holdout would be spent
  without giving a holdout result.
- **Gained:** the latest 23 months, 17% of the sample, in the main test.

## 4. Release against shortening

| | A. Release, run Version C | B. Preserve, run Version D |
|---|---|---|
| Sessions | 2,721 | 2,246 |
| Expected failures (floor 3,000) | about 14,100 | about 11,700 |
| Planning SE of the mean | 0.103 bp | 0.113 bp |
| Smallest effect seen 80% of the time | 0.32 bp | 0.35 bp |
| Same, for failures minus holds | 0.41 bp | 0.45 bp |
| Verified code | Runs as it is | Dates and counts change, then a delta check |
| Extra time | None | About a day, two at most |
| Covers 2025 and 2026 | Yes | No, not until a confirmation |
| If P is supported | New data needed: about 274 trading days for a true 1.0 bp effect, 122 for 1.5 bp | The sealed 475 sessions can test it at once |
| If P fails | Study ends. Holdout spent | Study ends. Holdout intact |

- Figures scale 001-A's random-walk planning value. They are not market results. The contrast row uses the ratio seen in synthetic tests.
- The holdout alone would detect a true 1.0 bp effect about 96% of the time at t ≥ 2.24. It would miss effects well below 0.76 bp.
- The time estimate comes from the record: Version B to the C2 PASS took 19 hours, including three HOLDs.

## 5. Why B

1. **Statistics do not decide it.** Both samples are far above every floor. B gives up 0.03 bp of sensitivity.
2. **Time barely decides it.** The charter checkpoints are 19 February and 19 March 2027. The Windows check below is needed on either
   route and can run while Version D is prepared.
3. **Release cannot be undone.** A preserved holdout can be released next month. A spent one cannot be resealed.
4. **The likely user of the holdout is this study.** I put P at under 10%. If it does hold, B can test it straight away, where A
   waits roughly six to thirteen months.

**The case for A** is real: nothing else needs the seal, the code is verified, every edit carries some risk, and a negative result
over the full period is more final. Choose A if running today matters more to you than having a confirmation set.

**Not acceptable on either route:** choosing the end date after seeing any result, or running C and D both.

## 6. Risks on both routes

- **There is one acquisition.** A wrong but well-formed key, a dropped connection or a sleeping laptop ends the study at A3.
- **Full history is untested.** Only 15 December 2026 has been seen. If Alpaca lacks even one required session, I6 fails and the study
  ends with no conclusion. Its documentation says coverage starts in 2016.
- **Windows PowerShell 5.1 is still untested.**

## Decisions for the founder

1. Route **A** or **B**, naming SPY's 2024 sessions in the ruling.
2. Whether to authorize the Windows check now (`2_WINDOWS_CHECK.md`). It downloads two pinned packages from PyPI.
3. Then the matching dispatch from `3_DISPATCHES_AND_CUSTODY.md`.
