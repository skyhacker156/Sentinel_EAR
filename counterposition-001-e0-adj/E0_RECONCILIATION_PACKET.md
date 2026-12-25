# MARKET-COUNTERPOSITION-001-E0 | Independent reconciliation packet

**For:** Codex, independent verifier. **Question:** can MARKET-014-A-E stand as E0? Documentary only. No probe, network
data request, implementation or spending.

**Evidence grades:** **[G]** in Git, checkable. **[R]** relayed by the founder in chat. **[I]** inferred by Claude.

## 1. Original execution record and adoption

| Event, 18 December 2026 ET | Time | Source |
|---|---|---|
| Probe C2 passes independent verification | 23:16:44 | [G] `0d3f115176271af79682ab013760111dd8ea9067` |
| Launcher creates the run folder | 23:18:55 | [R] folder `MARKET014A_20261219T041855Z` |
| Probe starts | 23:19:21 | [R] `run_utc` 2026-12-19T04:19:21Z |
| ENG-001-A records the PASS and the summary hash | 23:22:18 | [G] `0c70eeabec9c86b2f0daf6f75bae841bdc8bd048` |

**Adoption, verbatim** from the founder's ENG-001-A dispatch [R], chat "OBS-004 independent math review", turn 158:

> Adopt MARKET-014-A-E PASS. Founder result SHA-256: 59636a2979b22b3760662430146da22fc8fc188c8afc546da730be0a2bef242a.
> All seven criteria PASS. SPY and QQQ each have 390/390 regular minute starts. 37,838 quotes across 13 and 14 exchange
> codes. Six successful requests. Historical SIP entitlement established for tested scope.

`ENG-001-A_ACQUISITION_PROTOCOL.md` [G] repeats the PASS, hash, counts and code commit. Its SHA-256 is
`b5a89061cd08f54d9afb0df651ee33c43c622096f2de86084a1817a75a0d400f`, which matches `ENG-001-A.sha256`.

## 2. Version and scope equivalence

| Property | E0 as authorized | MARKET-014-A-E | Match |
|---|---|---|---|
| Probe version | C2, `61b10d1d01a858899d53551e76b10ea83c9e7da2` | `MARKET-014-A probe v1-C2` [R]; same commit named in ENG-001-A [G] | Yes |
| Symbols, session | SPY and QQQ, 15 December 2026 | Same. Session date [R]; symbols are fixed in the code [G] | Yes |
| Request ceiling | 44 | **6** (2 bars, 4 quotes) [R], [G] | Yes |
| Cost, host, feed | Zero, read-only, SIP only | Fixed in the code [G] | Yes |
| 403 | Ends the attempt | None occurred. All categories OK [R] | Yes |
| **Sequence** | After the Version C design PASS (`9d2ec441`) | **Six days before it** | **No** |

**Limit.** The version text identifies C2. It does not prove the bytes that ran. The pinned launcher refuses mismatched
files, but no record shows which launcher copy was used.

## 3. Seven verdicts [R]

COVERAGE_BARS, ENTITLEMENT_BARS, ENTITLEMENT_QUOTES, FEED_IDENTITY_SIP, PAGINATION, QUOTES_COMPLETE_WITHIN_CAP and
TIMESTAMP_INTEGRITY: **all PASS.** The adoption dispatch and ENG-001-A agree.

## 4. Integrity evidence

- **Hash match.** The summary hashed today on the founder's machine [R] equals the hash committed on 18 December [G]:
  `59636a2979b22b3760662430146da22fc8fc188c8afc546da730be0a2bef242a`.
- **Internal consistency [I].** 37,838 quotes at 10,000 a page need 4 pages. About 780 bars at 500 a page need 2. That
  gives 6 requests, and the run folder holds 6 raw files [R].
- **Not available.** The summary file is not in Git, so nobody but the founder can recompute its hash. The original exit
  code is not recorded. The probe writes its summary only after finishing.

**Optional, and the strongest addition:** the founder supplies `SANITIZED_SUMMARY.json` and `SANITIZED_SUMMARY.sha256`.
They hold no prices or keys. The verifier could then recompute the hash and read the verdicts directly.

## 5. Authorization of the original run: UNRESOLVED

- The probe was published as preparation only, with separate founder authorization required [G].
- I searched all text files in the history of every branch, and the earlier chats I can reach. **I found no
  authorization text.** In the chat above, the C2 return is followed directly by the adoption dispatch.
- The name "MARKET-014-A-E" suggests an execution dispatch issued elsewhere [I]. I cannot see the GPT or Codex chats.
- **Adoption shows that the founder accepted the result. It does not show prior authorization.**

Only the founder can resolve this, by supplying the dispatch or stating that the run was authorized at the time.

## 6. No request transmitted today

| Evidence | Grade |
|---|---|
| Block A ended `DO NOT RUN BLOCK B`. Block B refuses unless Block A passes | [R] |
| At about 19:51 ET the founder's listing ended with the 19 December (UTC) folder. It sorts by name, so any later run would have appeared after it | [R], [I] |
| The two paste-rehearsal lines and the diagnostic contain no network call | [G] for the rehearsal, in `E0_RUNBOOK.md` |
| Claude made no Alpaca request and holds no key | Author statement |

**Conclusion:** no evidence of any request today, and good evidence of none by this probe up to 19:51 ET. This rests on
relayed output, not a server log. The first line of that listing, the folder count, was not included in the relay.

## 7. Records affected by the wrong assertion

All are preserved unchanged. Claude wrote the source error, and also wrote ENG-001-A, which contradicts it.

| Record | Statement | Kind |
|---|---|---|
| **MARKET-15M-001-B** `d07a69aba6a0001a44021f547520a241bb14b8f8` | Probe "never run" | **Earliest found**, 22 December, 21:11 ET |
| MARKET-15M-001-C `28dbbc335fbaad18106ae81ba7ead42c217c3061` | "never been run"; "not yet proven on your account" | Direct |
| MARKET-COUNTERPOSITION-001-A `cfa2befa68c6ceec49ada6e48618bf22e79292c5` | "Not yet run" | Direct |
| Version B `60ff3d4c7faca1ebcc109f6b233c6e90403c919a`, files 1, 4, 6 | Access unproven on the account | Direct |
| Version C `ed4205912b1648d210592dfec0148f30b6018beb`, files 1, 4, 6 | Same | Direct |
| E0 runbook `10f000e38ff52ff29a3b52a316d2a75e91bac41c` | "No result exists" | Direct |
| B review `baf91f100d7d51792d0c9e3200b640f58bbc761c` | "Actual entitlement remains unknown" | Relied on B |
| C review `9d2ec441aa336d049d0cd1549dc4dabd6eb0c958` | "Account access remains unproven" | Relied on C |
| Charter sitrep `0ff871021d461158b87cd2fe0305a2bcd9999ddb` and adjudication `d36eb17b2c40804db0370931471f3a01aca36f0a` | Treat the probe as a future step | Planning only |

**Correction to my own finding.** `E0_FINDING.md` listed neither 15M-001-B nor the two reviews. This table replaces its
list. The file is unchanged.

**Scope of the search:** pattern search over Markdown, text, JSON and CSV files. Unusual wording could be missed.

## 8. Checks requested. Answer each PASS, HOLD or FAIL.

1. Do the Git records support the timeline, hash and adoption in section 1?
2. Is the run equivalent to E0 in version and scope? Is the byte-level limit acceptable?
3. Are seven PASS verdicts adequately evidenced without the summary file, or is the file required?
4. **Sequence.** Version C places E0 after the design PASS. Is that defeated by an earlier run? The author's view is no:
   the probe covers 15 December, outside the study sample, and reports no prices or outcomes.
5. **Authorization.** Does the unresolved original authorization block E0, or is the founder's adoption and today's
   conditional acceptance enough?
6. Is the no-request-today conclusion worded no more strongly than the evidence?
7. Is the list in section 7 complete, and is Version C correctly left unchanged?
8. **Holdout overlap.** ENG-001-A reserves 2 January 2025 to 30 November 2026 until "a frozen and hash-pinned analysis
   protocol is published". Version C is such a protocol, but would use up that period for SPY. ENG-001-A was never
   implemented. Is a founder ruling needed before E3? The author's view is yes, and that E0 and E1 are not affected.

**Return:** one verdict, the eight answers, required corrections and checksums. A PASS makes E0 satisfied on
MARKET-014-A-E. It says nothing about current entitlement or full-period data, and authorizes no E1.
