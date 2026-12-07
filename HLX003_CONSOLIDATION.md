# HLX-003: engineering consolidation

Claude, 2026-12-07. Hub `053b57e`. Reading, plus one traced run of an existing Bedrock test scenario. No code changed, no private case run.

## Conclusion

1. **Keep Bedrock's core. Stop enlarging it.** Do not replace it with the simple script.
2. **Bedrock cannot make another trip as written.** Its code is locked to RT04, which is spent. Earlier attempts needed the same kind of code change. This, not missing safety logic, is the main obstacle to repeatable trips.
3. **Skip the benchmark.** It would not change points 1 or 2.
4. **Next action: FP-01**, open from Dec 8, 7:00 PM ET.

None of this is progress toward profit by itself. No trading edge has been found, so a next trip can measure only reliability and cost.

## 1. HLX-002 closure

**ADMISSION FAILED — NOT EXECUTED.** No comparative result exists and neither arm is shown to be better. The overlap limit is not waived. Everything listed in section 8 is preserved unchanged.

## 2. What has been shown

| Attempt | Result |
|---|---|
| RT01, RT02 | BUY sent, not filled |
| RT03 | Stopped before sending |
| RT04 | BUY filled; exit refused 11 times; BTC left held |
| RT04-X | A separate one-off tool sold it: flat, $3,000.00 to $3,000.04, certified=no |

**No attempt has finished a round trip without that extra tool.** Bedrock's fix (`076ad7e`) passed Codex's offline check (`27cbfef`) but has never met the real paper venue.

## 3. Necessary, or only assumed?

| Mechanism | Standing | Why |
|---|---|---|
| Small-difference allowance (`reality.py`) | **Demonstrated** | Its absence stranded RT04 |
| Sell what the venue shows, not what was bought | **Demonstrated** | RT04 held less BTC than it bought |
| BUY limit slightly above the ask | **Supported** | RT02 missed at the ask; RT04 filled with it. One of each |
| Durable journal and final fill evidence | **Demonstrated** | RT04 could not have been diagnosed without it |
| $15 cap, exact approval, one send, no resend | **Required by policy** | Never tested by a real fault; cheap, keep |
| Waiting for slow balances | **Assumed** | Bedrock fails without it offline; real delay never measured |
| 25 bp bound | **Assumed** | One documentation line and one trade |
| Trip locks written into code | **Not shown necessary** | One-use releases already stop reuse |
| Closed-trip-to-closed-trip proof chain | **Not shown necessary** | Never prevented a fault |

**What the simple script already supplies:** sizing, cap, exact approval, one BUY and one SELL, intent saved before sending, no sending after restart. All in 120 lines.

**What Bedrock adds with practical value:** real paper-account connection code, order identity and fill checks, and a comparison of expected against observed balances.

That last one matters. From its source, the simple script can report FLAT while still holding BTC, if balances lag after a confirmed BUY. It also has no broker connection and the wrong SELL price. **It is a useful reference, not a replacement.**

## 4. Retain, simplify, remove

| | What | Note |
|---|---|---|
| **Retain** | Broker and order connection, journal, ledger, `reality.py`, cap, approvals, one-use releases | Rewriting would discard verification already paid for |
| **Simplify** | Trip locks: move trip identity from code into the founder's release | One release per trip, no new code per trip |
| **Simplify** | Slow balances: re-read for up to a minute before declaring a breach | BD-003A; needs the HOLD lifted for this alone |
| **Remove from plan** | BD-003B recovery tool, about 300 lines | On a $15 paper position the founder can sell by hand in the dashboard |
| **Leave alone** | Research modules and other code a trip did not touch | Deleting them adds risk and saves nothing now |

**Size check.** One ordinary trip in the existing offline test used 14 of the package's 33 files and executed about 2,000 of its 9,295 lines. The rest is not all waste: it includes refusal paths and live connections the test replaces.

## 5. Defects blocking safe, repeatable trips

| # | Defect at `076ad7e` | Severity |
|---|---|---|
| D1 | START accepts only experiment RT04 after RT03 (`p21_paper.py` 69–81, 187); any filled BUY in the journal bars another (`lifecycle.py` 709–711) | **Blocks every next trip** |
| D2 | One slow reading after a fill: no exit, or a flat trip marked unresolved; next start refused | **High if the venue lags**; fail-safe |
| D3 | A recorded breach, or a hand sale, leaves the journal unable to restart | **High, but only after a fault** |
| D4 | Daily loss record kept twice, in memory and in the journal (R20) | Low; open before operation |

## 6. Minimum viable architecture

**One release, one journal, one trip.**

1. The founder's one-use release names the trip and the previous trip's closure hash.
2. Each trip gets its own journal. It starts only if the account reads exactly flat.
3. Existing Bedrock does the BUY, hold, comparison and SELL.
4. Slow balances get a bounded re-read. Anything else unexplained stops the trip.
5. If it stops while holding, the founder sells by hand. That trip stays uncertified, and the next needs a fresh founder release.

This addresses D1 to D3 with one idea plus the re-read. **Rough estimate: 100–150 changed lines**, no new modules, then one targeted Codex check. Not designed in detail.

**Main risk:** today's locks also carry the session, entry-count and loss limits (R17, R19, R20) from one trip to the next. Separate journals must not reset them. If that cannot be done simply, keep one journal and change only the locks.

## 7. Benchmark: do not proceed

It needs a harness of up to 200 lines, a corrected comparator and an independent run. The most likely uses of a result, "keep the core" and "fix slow balances", are already supported. And nine of twelve cases repeat faults Bedrock was tuned on. Keep the package sealed.

## 8. Unresolved, and pins

**Unresolved:** real balance delay; the fee; whether paper resembles live; whether a hand sale is an acceptable fallback (founder); the line estimate.

| Item | Pin |
|---|---|
| Bedrock, frozen | `076ad7ec1becc50a41eb29e18fdaa3952a4315d6` |
| Codex offline PASS | `27cbfef714b541075d5c2a44d4469f4c6e6b3df1` |
| Simple comparator, frozen | `5fbb8c88a6624062839fecb07fd7aafe44bc2117` |
| HLX-002 protocol | `ed2ab68cbee40949d2723c68c6875c4b76dfb2aa` |
| HLX-002 admission | `91a39fb3635446b3799afc34c1037df14623856a` |
| RT04-X result | `7153c6a360710efcbd0735a79198bb53b7cd2ddd` |
| BD-003 design, HOLD | `422be1f0e8083896d861bac44a5cce3e88ed36c8` |
| Private package, SHA-256 | `65a1e3f1a88f2aaea22cd84eaafd95a71bbac4cce0f7af3a1bf8e59ec9a6767e` |
| Private overlap map, SHA-256 | `aaf70363316b9d27952cac1e14f3eb9db0906c4e8398e512cd47092adaaddc60` |

## 9. Single next action

**Founder performs FP-01**, already authorized, from Dec 8, 7:00 PM ET. About ten minutes, no code. It checks the fee behind Bedrock's bounds and whether the account is still flat, which the next trip depends on either way.

- **If it finds no conflict:** decide whether to authorize section 6.
- **If it finds a conflict:** stop. Section 6 would inherit a wrong bound.

Operational activation NONE. Track A HOLD. BD-003 HOLD.
