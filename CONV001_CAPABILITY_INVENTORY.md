# CONV-001: capability inventory

Claude, 2026-12-07. Hub `1168c074d1dc0184aeed127a4e4bbe59d4f64a3c`. Existing evidence only; nothing was re-run, recalculated or re-reviewed.

## Conclusion

**Sentinel can place one small, governed paper trade and account for it. It has not shown it can finish one without a special-purpose fix, repeat one, or profit from one.**

Next action: **FP-01**. Nothing else useful can proceed first. Standby.

## 1. Inventory

Evidence classes, strongest first: **Paper** (founder-run on the real paper account), **Independent** (checked by running code written or run by a non-author), **Documentary** (records compared), **Author** (Claude's report), **Hypothesis**.

| Capability | Class | Evidence | Limits | Use now |
|---|---|---|---|---|
| Send and fill one capped BUY under a founder release | Paper | RT04, in `7153c6a` | One fill, three earlier attempts without one | Retain |
| Refuse to act when balances disagree | Paper | RT04 exit refusals, HLX-003 `1455d84` | It also stranded the position | Retain, as corrected in BD-002C2 |
| Close a stuck position | Paper; pins Documentary | `7153c6a`; Codex `9b83949` | One use, RT04-only tool, certified=no; private records not independently inspected | None; authority spent |
| Corrected balance handling, BD-002C2 | Independent, offline | `076ad7e`; Codex 15/15 selected tests, `27cbfef` | Never met the real venue; a slow balance can still strand a position | RT05 baseline |
| Screen out an idea before spending on it | Independent, founder-run | HFX-001 `90215c8`; verifier `cc4d75d` | One 90-day archive, assumed fee. STOP was about 1% from a weaker verdict | Retain the STOP |
| Simple 120-line trading script | Author and hash check only | `5fbb8c8` | No broker link, wrong SELL price, can falsely report FLAT | Reference only |
| 25 bp fee per side | Hypothesis, well supported | `9daeb78` | One documentation source, one trade | FP-01 tests it |
| Simpler repeatable trip (MVA) | Hypothesis | HLX-003 `1455d84` | Rough estimate; not designed or built | Founder decision at WP-02 |
| AI improves trading decisions | Hypothesis | ETM-001, `Sentinel_SITF` `079bbd7` | Selected literature, mostly read through summaries | Parked |

**Unproven:** native round-trip completion, repeatability, economic edge, and whether Bedrock beats anything simpler. HLX-002 produced no comparison.

**One author, mostly.** Claude wrote Bedrock, most of these reports and this inventory. Agreement among models reading the same records is not extra evidence.

## 2. Retain, simplify, park

| Decision | What | Need |
|---|---|---|
| **Retain** | Balance handling, selling what the venue shows, durable journal | **Demonstrated** by RT04 |
| **Retain** | $15 cap, per-order approval, one-use release, no resend | **Founder policy**; cheap |
| **Simplify**, if adopted at WP-02 | Trip locks in code, replaced by the founder's release | **Demonstrated**: START accepts only RT04, which is spent |
| **Simplify**, if adopted at WP-02 | Re-read slow balances (BD-003A) | **Assumed**: real delay never measured |
| **Park** | BD-003B recovery tool, HLX-002 benchmark, STR-002, CHART-002, OBS-001, AI price prediction | No current blocker depends on them |
| **Closed, keep** | HFX-001 STOP, CSL-001 in its tested scope, HLX-002 not executed | Negative results still count |

## 3. Anti-sprawl rule

For any assignment proposed under Subutai:

> **Do it only if it removes a named current blocker or establishes a named, measurable capability. State in one sentence each: (1) the smallest deliverable, (2) what evidence would count, (3) its scope and budget, (4) when to stop, and (5) why what we already have is not enough. If any is missing, park it.**

Parking needs no report. The rule adds no file, review or metric.

## 4. Next action

**Founder performs FP-01** (WP-01), from Dec 8, 7:00 PM ET. It removes a named blocker: WP-02 cannot open without it.

**Before then: standby.** Everything else either waits on FP-01, is held, or fails the rule above.

A fee surprise would not reopen HFX-001. That result was adopted with the fee unverified and no rerun.

The six-waypoint roadmap is unchanged. Research activation ends with this return. Operational activation NONE. Track A HOLD. BD-003 and MVA HOLD.
