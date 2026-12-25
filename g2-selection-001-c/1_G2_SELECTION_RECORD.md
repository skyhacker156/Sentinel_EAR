# G2-SELECTION-001 · 1 · Formal G2′ selection record · Version C

Sentinel Labs / Subutai · Claude · 24 December 2026. This records the founder's adjudication, given in chat. It is
not a cryptographic signature. Activation NONE.

**Version C** corrects 001-B (`60ff3d4c7faca1ebcc109f6b233c6e90403c919a`) after the independent HOLD at
`baf91f100d7d51792d0c9e3200b640f58bbc761c`. The founder authorized targeted documentary correction only. The selection
itself is unchanged and still provisional.

## Founder adjudication, as given

1. METHOD-FIRST-001's result, NONE (`4f39483`), is **accepted**.
2. AKR-10 stays **PARKED under HOLD** (`claude/akr-10-lit-002`, `64b629a`).
3. **MARKET-COUNTERPOSITION-001-A is selected as the provisional G2′ study,** subject to protocol feasibility and
   independent design verification. It continued as **001-B** and now stands as **001-C** under the protocol in this
   packet.
4. **One bounded historical scientific investigation** of the specified phenomenon is permitted, including evaluation
   against declared transaction costs.
5. **HFX-001 STOP stays binding on its original scope.** This does not reopen HFX-001, authorize trading, establish
   an economic edge or permit strategy optimization.
6. **MARKET-15M-001 is restored solely as the data-access dependency.**
7. Zero incremental expenditure. No data acquisition, probe execution, backtest execution or financial exposure.
   **Each execution stage needs separate founder authorization.**

## A6′ selection requirements

| Requirement | Entry |
|---|---|
| **Candidates considered** | MARKET-COUNTERPOSITION-001-A (selected); AKR-10 (HOLD, journal text unavailable); METHOD-FIRST-001 (NONE); MARKET-15M-001 (dependency only, its study stays HOLD); MARKET-EDGE-001 (PARKED, FOUNDER-ADJUDICATION-001) |
| **Evidence for the selection** | A complete design (001-A, `cfa2befa`): fixed rule, controls, an illusion check and planning power. It has a verified access path (MARKET-014-A-C2 PASS `0d3f1151`) and historical data documented as free. Planning power is about 0.3 to 0.5 bp net, on over 10,000 events |
| **Evidence against** | The closest published tests are negative (001-A Stage 1), and my prior for P is under 10%. Free SIP access is unproven on the account. In 001-A I recommended MARKET-EDGE-001-C1 ahead of this study. That candidate is now parked |
| **Comparative evidence** | See "Comparison of candidates" below |
| **Expected compute** | One pass over about 1.07 million regular-session bars. Seconds to minutes on a laptop, founder-local |
| **Expected cost** | $0 (free Basic plan). At most 44 plus 393 requests |
| **Reason** | The founder selected it from the eligible candidates. It has a complete design and a zero-cost data route, and G2′ is judged on completion, not on a positive result. **It was not selected because its evidence is stronger than MARKET-EDGE's. It is weaker** |

## Comparison of candidates

| | COUNTERPOSITION-001 (selected) | MARKET-EDGE-001-C1 (parked) | MARKET-15M-001 (dependency) |
|---|---|---|---|
| **Record** | `cfa2befa` | `44e1696a` | A `2dfed956`, B `d07a69ab`, C `28dbbc33` |
| **Question** | Failed 30-minute breakout, next nine minutes, SPY | Early return predicts the last half hour, SPY, with QQQ able only to downgrade | Do 15-minute moves clear trading cost? |
| **Published support** | **Weak to negative.** The three closest tests found no dependable edge | **Stronger.** Peer-reviewed support in SPY for 1993 to 2013 and in 60+ futures. Later decline is reported second-hand | None for a signal |
| **Author's prior** | Under 10% | "Low to moderate" | A recommended against acquiring data at current fees |
| **Design state** | Complete, now at C | Complete. It answers an independent review of the first version. I found no committed independent check of C1 itself | A has a protocol for crypto. B and C are cost and access studies. **No SPY hypothesis exists to test** |
| **Observations** | Over 10,000 failures planned, about 5 a session | One decision a session, about 2,070 sessions | Not applicable |
| **Assumed base cost** | 1.0 bp | 2.0 bp | Alpaca crypto 52.9 bp against an average move of about 14 bp. SPY 0.5 to 0.6 bp |
| **Data** | SPY bars, at most 393 requests | SPY and QQQ bars, same source. No request budget in its design | Supplies the verified access probe |
| **Depends on free SIP access** | Yes | Yes | It is the E0 path |
| **Governance** | HOLD, then selected 24 December | **PARKED** by FOUNDER-ADJUDICATION-001 (`d36eb17`). Its amendment A6 was never adopted | Study on HOLD. Access path restored only |

**What the comparison shows**

- **On published evidence, MARKET-EDGE is the stronger candidate.** I said so in 001-A, and nothing since has changed it.
- **On readiness they are close.** Both have complete designs and both need the same unproven SIP access. My earlier description of
  COUNTERPOSITION as the most completion-ready holds only because MARKET-EDGE is parked and so not eligible.
- **COUNTERPOSITION's own advantages** are more observations per session, one instrument and a set request ceiling.
- **The adjudication that parked MARKET-EDGE gives no reason.** I record that gap and do not supply one. The founder has
  since kept COUNTERPOSITION as the sole active G2 study.
- **MARKET-15M is not a rival.** Its crypto case failed on cost before any data. Its SPY work found that cost was no longer
  the barrier and that a signal was missing. What remains useful is the access path.
- **AKR-10** (`64b629a`) lacks a readable primary source. **METHOD-FIRST-001** (`4f39483`) returned no candidate.

MARKET-EDGE stays PARKED. This comparison does not reopen it.

## HFX-001 record

| Item | Finding |
|---|---|
| **Founder clarification** (this dispatch, 24 December 2026) | "HFX-001 STOP remains preserved; its 10% threshold is not adopted as a gate for this separate SPY investigation." This governs |
| **Original reference** | `90215c84` = `90215c848a36fd124dde21333fa5d6e44bf64367`, recorded as a result commit in the separate **Ripeness** repository, branch `claude/hfx001-protocol`, files `HFX001_RESULT.md` and `HFX001_RESULT.json` |
| **Status of the original** | **UNRESOLVED here.** It is not an object in Sentinel_EAR, and it was not retrieved or checked for this version |
| **Retrievable record of adoption** | `FOUNDER_SITREP.md` at Sentinel_EAR commit `3e226ecb11fefe47bd00bc026940664f97ce70ca`, SHA-256 `f13bae85ece0adbfabe65785631bd745e1db7b28e1f3cff8f85b9d6f741ccd7e`, entry FD-HFX-001-ADOPT, 7 December 2026 |
| **Retrievable record of scope** | `CCR-001-B-C2.md` at `d062995689ed5f92f06610c074409b5d01319927` quotes the consequence as "stop selector and complexity research on BTC/USD at these horizons and this assumed cost". Second-hand |

The adoption entry also says "PRESERVE THE 10% SCREENING POLICY" and does not say which instruments the policy covers.
That is why the clarification was needed. It settles the point for this SPY study only.

**Planning ratio.** At the 1.0 bp base cost it is 1 ÷ 9.67 = **0.10341**, above 0.10. It is hypothetical and implies no
economic feasibility.

## Feasibility judgement

**Feasible to complete, conditional on E0.** This says nothing about economic feasibility. The design is complete, the
compute is trivial and the cost is zero. The weak point is
data access. If the probe fails, no zero-cost route remains, and G2′ ends as partial. **I recommend authorizing E0 in
early January**, so that a failure is known with time left.

## Execution stages, each needing its own founder authorization

| Stage | Action | Who | Gate |
|---|---|---|---|
| V | Independent targeted delta verification of Version C | Codex | None. Documentary |
| E0 | One founder-local run of the MARKET-014-A-C2 probe, Blocks A and B, 44 requests. Strict 403 STOP | Founder | **V PASS required** |
| E1 | Implement the evaluator and acquisition wrapper; test on synthetic data only | Claude | V PASS and E0 all PASS |
| E2 | Independent check of the E1 code against the protocol: a planted-edge test, a no-edge test, the illusion test and every undefined-statistic row; the pinned list of 𝒮 | Codex | E1 committed |
| E3 | One founder-local acquisition of SPY bars, at most 393 requests | Founder | E2 PASS |
| E4 | One founder-local evaluation run at the verified hash. Sanitized report only | Founder | E3 integrity checks I1 to I7 PASS |
| E5 | Independent result check (founder-local recomputation, as for HFX-001) | Codex, founder | E4 committed |

## Governance state

- **Active study (G4: one at most):** MARKET-COUNTERPOSITION-001-C, design phase. No other study is active.
- **Review queue (at most 3):** (1) R4 outside readership; (2) Version C's delta verification, which replaces
  B's. That is **2 of 3**.
  The selection decision item is closed by this record.
- **Charter checkpoint 2027-02-19:** G2′ selected, protocol frozen and design verified. The first is met,
  provisionally. The second and third wait on V.
- **Preserved:** every STOP and HOLD, including HFX-001, the ANTIHYDRA and FRONTIER closures, AKR-10 HOLD and the
  MARKET-15M-001-A study HOLD.

## Packet hashes

| File | SHA-256 |
|---|---|
| `2_PROPOSITION.md` | `052da863a07705adfabefb8094e834542ef3508e8e7f48313fb30965b0258f03` |
| `3_PROTOCOL.md` | `9a55663c8b809ddbb5ee23fa4f9b0b2dd0105aa23f7efa1576e42e77c694e8e3` |
| `4_DATA_REQUIREMENTS.md` | `dd7bec5acf0f366a63c4b9eae139fe4d6bbd512ca6f654e405a8e4c5de241b64` |
| `5_STOPPING_CRITERIA.md` | `e9fbbdbb22c7aef44f5580dae8ad115f107853f06b8b4bce3ec7e1aa7ee4d6da` |
