# G2-SELECTION-001 · 1 · Formal G2′ selection record

Sentinel Labs / Subutai · Claude · 24 December 2026. This records the founder's adjudication, given in chat. It is
not a cryptographic signature. Activation NONE.

## Founder adjudication, as given

1. METHOD-FIRST-001's result, NONE (`4f39483`), is **accepted**.
2. AKR-10 stays **PARKED under HOLD** (`claude/akr-10-lit-002`, `64b629a`).
3. **MARKET-COUNTERPOSITION-001-A is selected as the provisional G2′ study,** subject to protocol feasibility and
   independent design verification. It continues as **001-B** under the protocol in this packet.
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
| **Evidence for the selection** | A complete design (001-A, `cfa2befa`): fixed rule, controls, an illusion check and planning power. It has a verified access path (MARKET-014-A-C2 PASS `0d3f1151`) and free historical data. Planning power is about 0.3 to 0.5 bp net, on over 10,000 events |
| **Evidence against** | The closest published tests are negative (001-A Stage 1), and my prior for P is under 10%. Free SIP access is unproven on the account. In 001-A I recommended MARKET-EDGE-001-C1 ahead of this study. That candidate is now parked |
| **Expected compute** | One pass over about 1.07 million regular-session bars. Seconds to minutes on a laptop, founder-local |
| **Expected cost** | $0 (free Basic plan). At most 44 plus 393 requests |
| **Reason** | It is the most completion-ready eligible candidate. G2′ is judged on completion, not on a positive result |

## Feasibility judgement

**Feasible, conditional on E0.** The design is complete, the compute is trivial and the cost is zero. The weak point is
data access. If the probe fails, no zero-cost route remains, and G2′ ends as partial. **I recommend authorizing E0 in
early January**, so that a failure is known with time left.

## Execution stages, each needing its own founder authorization

| Stage | Action | Who | Gate |
|---|---|---|---|
| V | Independent design verification of this packet | Codex | None. Documentary |
| E0 | One founder-local run of the MARKET-014-A-C2 probe, Blocks A and B, 44 requests; plus the 403-rule ruling | Founder | V PASS recommended first |
| E1 | Implement the evaluator and acquisition wrapper; test on synthetic data only | Claude | V PASS and E0 all PASS |
| E2 | Independent check of the E1 code against the protocol: a planted-edge test, a no-edge test and the illusion test | Codex | E1 committed |
| E3 | One founder-local acquisition of SPY bars, at most 393 requests | Founder | E2 PASS |
| E4 | One founder-local evaluation run at the verified hash. Sanitized report only | Founder | E3 completeness PASS |
| E5 | Independent result check (founder-local recomputation, as for HFX-001) | Codex, founder | E4 committed |

## Governance state

- **Active study (G4: one at most):** MARKET-COUNTERPOSITION-001-B, design phase. No other study is active.
- **Review queue (at most 3):** (1) R4 outside readership; (2) this packet's design verification. That is **2 of 3**.
  The selection decision item is closed by this record.
- **Charter checkpoint 2027-02-19:** G2′ selected, protocol frozen and design verified. This packet meets the first
  two; the third waits on V.
- **Preserved:** every STOP and HOLD, including HFX-001, the ANTIHYDRA and FRONTIER closures, AKR-10 HOLD and the
  MARKET-15M-001-A study HOLD.

## Packet hashes

| File | SHA-256 |
|---|---|
| `2_PROPOSITION.md` | `5300c2f99edb7fa6650943de471defc61e8453ccb556795193c6fc7c70430483` |
| `3_PROTOCOL.md` | `f62dd29e8dcaf9bd854290f697746646cc568572ccbc30093c42752fcc88f09a` |
| `4_DATA_REQUIREMENTS.md` | `c188ea5d40e5c96a66e92e8f9427b7bab9fdb8fd6bbf5731b291db13e9c1a9ab` |
| `5_STOPPING_CRITERIA.md` | `32228cb532ec2ccd8040c3a0a1217b4b803c88f3f0ac1e7184561c920c9cf2b9` |
