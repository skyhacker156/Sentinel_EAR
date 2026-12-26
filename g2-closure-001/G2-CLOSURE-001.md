# G2-CLOSURE-001 | Closure memorandum, MARKET-COUNTERPOSITION-001-D

Sentinel Labs / Subutai · Claude · 25 December 2026. Founder dispatch, chat-relayed. Documentary only. **Activation NONE.**

## 1. Disposition

**CLOSED: VERIFIED STOP, B2 / MEAN.** Insufficient support for reversal after a confirmed failed breakout.

Verified at `0e5c0794f4acf2ce07d622f0f40639c9992d43a1`, file SHA-256 `c6101204571a137ee3397d904085c18e17d655f52d4dc62b5bfc88d3939bb27b`.

## 2. Findings

**Question.** When SPY broke its 30-minute range and closed back inside five minutes later, did price keep moving against the breakout, from the open of
minute 6 to the close of minute 15? Sample: 4 January 2016 to 31 December 2024.

| Measure | Result | Requirement |
|---|---|---|
| Usable sessions | 2,241 of 2,246 (99.78%) | at least 98% |
| Confirmed failures | 10,006 | at least 3,000 |
| Clustered standard error | 0.119 bp | at most 0.5 bp |
| **Mean, before costs** | **-0.053 bp** | **above 0: failed** |
| t | -0.44 | at least 2.24 |

The quality gates passed, so this is a STOP and not a NO CONCLUSION. The cost stage was not reached.

**Limits**
- It covers one rule, one fund, one period and one data vendor.
- It shows insufficient support. It does not show that the effect is zero, or that no breakout pattern exists.
- The population is retrospective: some membership conditions use bars after the entry. Nothing is claimed about what a trader could have known.
- Every t assumes negligible covariance between sessions. That was not tested.
- The history overlaps published research, so it was not unseen data.
- The long-only (+0.31 bp, t 1.83) and "reverse everything" (+0.22 bp, t 2.44) figures are descriptive. They are not findings and not leads.
- **The statistics were not recomputed independently from prices.** Codex verified the design, the code, custody, the report's arithmetic and the decision. The
  original plan named a founder-local recomputation as stage E5 (`g2-selection-001-c/1_G2_SELECTION_RECORD.md`). It was not done, and E5 was completed as a
  documentary check. A6′ does not require a recomputation.

## 3. Verification references

| Stage | Object | Independent review |
|---|---|---|
| Selection | `60ff3d4` | None required |
| Design, Version C | `ed4205912b1648d210592dfec0148f30b6018beb` | HOLD on B `baf91f1`; PASS `9d2ec441aa336d049d0cd1549dc4dabd6eb0c958` |
| Data access, E0 | `7d72ed1c4b3f2308a7f70b887148e1103be3b5bf` | PASS `8d70f4f9bfe649dedf855da878c5003cf56f379a` |
| Implementation, Version C | `682bc4b17c46a7968530b82c29240b43174fe6ba` | HOLD `31c41e2`, HOLD `bbd48f9`, then PASS `7a19b3ff6b608603c3618420252ceb88d7bf7935` |
| Design, Version D | `ca34294b8a78034ee31cbfafb89c95287995c785` | HOLD in chat on `3569e1b6`; PASS `f01ecfe0767fe67e347d45ae6deff251ac7d5aaa` |
| Implementation, Version D | `63a0a1240b4ec30c6381a69ce169811dc346ab04` | PASS `03fcec07dc5b0673ab1a28ff118e86c2d1308e93` |
| Windows readiness | `dfd1ffa075d2c7fed24706b5848b8ecb1decaa6b` | None. Founder-run |
| Acquisition, E3 | `458967f1d6efe619aaea564f8fc5425c689d59fd` | Custody PASS `ffd3819a801c0b7968474d701b80bd1b0ab1ad08` |
| Result, E4 | `d65d4173c09066dae3d7ba1d46f3879c1cc07a28` | PASS `0e5c0794f4acf2ce07d622f0f40639c9992d43a1` |

`REPORT.json` SHA-256: `40e40ed258865f9a4c8e89d2cc50d17be51becb687c02490d05f4a3e6afc6f7a`. Four HOLDs were raised and corrected before any study data was acquired.

## 4. G2′ under A6′: MET

Charter `c74e345`, section A6′ item 2. Success "is judged by completion, not by a positive result".

| Requirement | Evidence |
|---|---|
| Chosen by written selection: candidates, evidence, compute, cost, reason | `60ff3d4` |
| Eligible domain | Markets, admitted by A6′ |
| Protocol frozen before data | `ca34294b`, PASS `f01ecfe0`, before the acquisition |
| Run once | One acquisition and one evaluation. Version C was never run |
| Independent verification | Section 3. "Independent" means a different model in the Codex role, not an outside institution |
| Result in Git whatever the verdict | `d65d4173` |
| By 2027-03-19 | 25 December 2026, 84 days early |

**What was achieved:** one frozen, verified, real-data study, finished with a negative result and no added cost.

**What was not:** a discovery, a trading edge, a commercial product or a scientific novelty. The closest published tests were already negative, and the prior recorded
before data was under 10%. The protocol was frozen in Git, not in an outside registry.

## 5. Spent

E3 and E4 are **permanently spent**. No rerun, no changed numbers, windows, instruments or costs, and no test of a pattern noticed in this report. Version C must never run.
The founder's raw data and run folders stay local and closed. Any later use needs a separate founder decision.

## 6. Preserved

- **ENG-001-A holdout:** 2 January 2025 to 30 November 2026, ten symbols, sealed and unspent. This study may not be confirmed on it.
- **HFX-001 economic STOP,** and every other STOP and HOLD on record. None is reopened, and this result is not evidence for or against any of them.
- PILOT-001-B: ten December 2026 sessions, counts only. Its returns stay uncalculated.

## 7. Reusable parts

Available for a later authorized study, each needing its own review there: the bounded one-pass downloader with a hard request ceiling and date window; integrity checks and
custody chain; single-use locks and code-bound authorization records; the frozen decision order; synthetic fixtures and deliberate-fault tests; and the Windows procedure.

**No acceleration is claimed.** No comparison was made with another way of working, so there is no evidence that this process is faster, cheaper or more reliable.

## 8. Status update

- **Active research study: none.** The G4 slot is free. Nothing is authorized to fill it.
- The charter ledger is updated in `knowledge/SL-CHARTER-90D_STATUS.md` on `claude/sl-charter-90d`. The charter text is unchanged.
- The Command Center board is the official review queue. I cannot write to it. `BOARD_ENTRY.md` holds the text for the founder to file.
