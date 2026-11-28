# SL-PT-001: Intraday mission supersession, implementation plan

**Dispatch:** SL-PT-001 Intraday Mission Supersession (Founder → Claude, 2026-11-28) | **Author:** Claude | **Activation:** NONE
**Status:** plan for Founder adoption. Nothing here is implemented, and no credential, broker connection or order is authorised.
Labels: [OBS] observed in repo or docs · [DER] derived · [ASM] assumed · [UNV] unverified · [PROP] proposal requiring adoption.

**Preserved unchanged:** frozen R4.2i, TER-1 contracts, P-0.2, run-stage-a-1 and run-stage-a-2 chains, the M1 audit scope and the seed reveal (28d1cea), and the harness at the run-2 listing (hash `87b833b6…`). **The M1 campaign stays FAILED; nothing here reinterprets it.**
*Gap [OBS]:* the repo has no committed M1 verdict record (the latest commit is the seed reveal). Commit one before the supersession record, so the failure is on file first.

---

## 1. Reusable capabilities [OBS: harness/sl_pt_001, 214 tests, Windows-verified]

| Module | Capability | Reuse |
|---|---|---|
| `exact.py` | Fraction-only arithmetic; named rounding (floor_q, round_limit, ceil_cent); ns instants; RFC 3339 parsing; slot clocks | **As is** |
| `market.py` | Keyless, read-only data client: GET only, pinned bars and quote paths, host allowlist `data.alpaca.markets`, no redirects or proxy, t_send / t_recv | **As is** (market data) |
| `validate.py` | V1–V12b bar checks with the V1/V2 dependency rule and CC-03 partition retention; Q1–Q5 quote checks; bar-store revision handling (§4.9); clock check | **As is** |
| `decide.py` | SMA-20/50 indicators, crossover, signal mapping, P-0.2 rule predicates R1–R16, deterministic evaluation order | **Indicators, crossover, rules: as is.** Shadow ledger and proposal: replaced by the typed ledger |
| `evidence.py` | RFC 8785 canonical JSON, record hashing, append-only chain with verification, content-addressed artifacts, manifest validation | **As is**; new record types added (§2) |
| `controller.py` | OS append lock, single writer, run token, hard slot boundary | **Lock and single writer reused**; shadow-cycle procedure replaced by the session loop |
| `wrapper.py`, `cli.py` | Invocation log; CLI dispatch | Extended with new commands |
| Tests + coverage matrix | 214 tests; 110-row coverage record | **Regression baseline** (OAT-0) |
| R4.2i §8.2–8.6, §9, §12 | Typed ledger, approval / issuance, STOP conditions, reconciliation L-1..L-4 (Stage B drafts) | **Design basis**, simplified in §3 |

**Where the code goes [PROP]:** a new package `harness/sl_pt_001i/` that *imports* exact, market, validate, evidence and the decide indicators unchanged. The run-2 harness stays byte-identical as M1 evidence.

**"V1/V2 correction" [UNV]:** I read this as the R4.2i §4.7 dependency rule (a V1 or V2 failure leaves V3–V11 NOT_EVALUATED) plus CC-03 (evidence partitions kept on V1/V2 failure). Both are retained. **If the Founder means a correction found in the M1 audit, cite its record:** it isn't in the repo.

## 2. Minimum remaining implementation

1. **`broker.py`: paper-only trading client.**
   - Host allowlist is exactly `paper-api.alpaca.markets`. `api.alpaca.markets` (live) is refused **before any network I/O**, a structural guarantee and tested.
   - Endpoints: POST/GET/DELETE `/v2/orders` and GET by `client_order_id`; GET `/v2/account`, `/v2/positions`, `/v2/assets/BTC%2FUSD`, `/v2/account/activities` (FILL).
   - Keys come from environment variables only, are never written to chain, artifact or log, and are redacted in header artifacts.
2. **`ledger.py`: typed ledger** per R4.2i §8.2–8.5, single writer, append-only events, and the §8.6 invariants checked on every append.
3. **Proposal / approval / pre-send / submit chain** (record types: PROPOSAL, APPROVAL, PRESEND_CHECK, SEND_INTENT, ORDER_ACK, FILL, TERMINAL, RECONCILE, STOP).
   - Approval is entered at the console by the Founder, bound to the proposal's canonical hash (§3, row S6).
   - SEND_INTENT is fsynced **before** the request is sent.
   - The COID is the authorisation id.
4. **`session.py`: attended intraday loop.** On each completed 5-minute bar: fetch → validate → signal → exit/entry rules → proposal → audible alert plus prompt → approval timeout → pre-send → submit → poll to terminal → reconcile. No scheduled task is needed.
5. **Reconciliation:** L-1 (request = approved fields), L-2 (cash, BTC and open orders against the broker), L-3 (every broker order ↔ one COID) at each terminal state.
   - The L-2 fee leg is deferred to T+1: Alpaca documents fees as posted at end of day [OBS], and whether paper accounts charge fees is UNVERIFIED.
   - L-4: independent post-trade reconstruction (§7, FD-I9).
6. **Policy P-1.0 file (intraday):** P-0.2's R1–R16 values unchanged, plus R17–R21 (§4).
7. **SITF observer hook:** writes a sealed note per proposal (§4.6). It has no read path into decisions.

## 3. Superseded requirements and their replacements

| # | Superseded (R4.2i / FD record) | Replacement [PROP] |
|---|---|---|
| S1 | §0.1 milestone: one governed BUY, "not a round trip" | **First completed governed intraday trade:** a filled BUY (partial fills accepted), then a governed EXIT that leaves the account flat, both terminal and L-1..L-3 reconciled, followed by L-4 |
| S2 | §11 M1 counter, slot classification, run-set completeness, N-cycle shadow runs | Bounded operational acceptance (§5). M1 is retained as a FAILED historical campaign |
| S3 | §2.2 Stage A: no credential, no submit path, data host only | Two clients: the keyless data client (unchanged) **and** the paper-only trading client. The live host is refused by construction |
| S4 | §6.1 Windows scheduled-task timer, fixed N slots | Founder-attended session loop inside declared windows. The invocation log is kept per session |
| S5 | §8.1 shadow ledger and shadow reservation | Typed ledger, §8.2–8.5 (implemented) |
| S6 | §9.3 four checkpoints (a)–(d) and the G-07 K3/K5 / LP-CONSUME split | **Two checkpoints in one process:** (a) at proposal creation, all rules; (p) at pre-send, a fresh quote, Q1–Q5, R4, R5 on the bound L and q, and R6–R11, R16 on a freshly reconciled ledger. Any failure kills the authorisation; no repricing |
| S7 | §9.4 δ_send DEFERRED | δ_send = 10 s; a send that has not begun → NOT_SENT; any uncertain outcome → AMBIGUOUS, query by COID only |
| S8 | §9.5 TIF DEFERRED (GTC or IOC) | **IOC** for BUY and EXIT. No resting orders, so no cancel timers, and no order can outlive an attended session. Alpaca supports gtc and ioc for crypto [OBS] |
| S9 | §6.5 injection campaign, commit-reveal seed, injection plan | Replaced by stub-venue fault tests (OAT-1) before any paper order |
| S10 | FD-6: GPT as blind cycle auditor (TER-1 v2.3) | GPT as independent **post-trade** reconstructor from committed artifacts (L-4), under FD-I9 |
| S11 | §0.1 "EXIT outside milestone"; §8.3 EXIT as draft | The EXIT path is required and implemented |

**Safeguards retained without change:**
- exact arithmetic;
- V1–V12b and Q1–Q5, including the V1/V2 dependency rule;
- quote freshness 15 s (R4);
- the ±1% limit band (R5);
- caps R6–R12;
- one open order (R11);
- R16 blocking on open, partial or AMBIGUOUS orders;
- limit price fixed at proposal, never repriced;
- the AMBIGUOUS no-resubmission rule;
- reservation from cumulative fills only;
- halt on any DISCREPANCY, with no automatic correction;
- an append-only hashed chain;
- the §9.8 claim language (G7-I5 not established, G7-I8 known false);
- long-only, limit-only, no leverage, no shorting, paper only, and a manual approval for every order.

## 4. Proposed intraday operating parameters [PROP]

**4.1 Sessions (R17)**
- The Founder declares a session (start, end, at most 4 h) in a session manifest at open. Trading happens only inside declared, attended sessions.
- Warm-up comes from history (51 bars at open); there is no waiting period.
- **No entries in the last 30 min.** Forced flatten begins 15 min before the session end.

**4.2 Entry**
- SMA-20 crosses above SMA-50 on a completed bar, the account is flat, and every rule passes.
- If the IOC entry gets no fill, the entry may be re-proposed **once** on the next bar if SMA-20 > SMA-50 still holds. Otherwise the signal is forfeited.

**4.3 Exits, in priority order** (each is a proposal that needs approval):

| # | Exit | Condition |
|---|---|---|
| E1 | Session flatten | from session end − 15 min |
| E2 | Time stop (**R18**) | holding ≥ 4 h (48 bars) |
| E3 | Adverse-move soft stop | bid ≤ average entry × (1 − 1.5%) |
| E4 | Signal exit | SMA-20 crosses below SMA-50 |

- There is no take-profit, which keeps the baseline as specified.
- An unfilled IOC exit is re-proposed every bar until flat.

**4.4 Exposure**

| Limit | Value |
|---|---|
| Per-BUY reservation (R7) | ≤ $150 |
| BTC notional (R8) | ≤ $300 |
| Positions and open orders (R11) | one of each |
| Equity buy gate (R12) | $450 |
| Entries (**R19**) | ≤ 3 per session, ≤ 6 per UTC day |
| Daily stop (**R20**) | realised P&L ≤ −$15 → no new entries that UTC day (exits still allowed) |

**4.5 Orders and timing**
- BUY L = ask rounded down to the price increment; EXIT L = bid rounded up (§7.2).
- The increments come from the pre-flight asset query; they are UNVERIFIED in P-0.2.
- Approval deadline = proposal time + 90 s (R13, W = 90 s). Pre-send at ≤ 15 s quote age; δ_send = 10 s.
- **R21:** if a proposal's bar is superseded by a newly completed bar before send, the proposal dies.

**4.6 SITF parallel observer**
- For each proposal, SITF writes a note: crypto catalysts in the prior 6 h (sources with timestamps), a directional lean, a confidence level, and *"would this have changed the proposed trade, and how?"*
- The note is committed to the **SITF repo** with its hash **before the approval decision**. It is **sealed from the Founder until the trade closes** and then scored descriptively.
- *Rationale [DER]:* if the Founder reads it before approving, SITF gains a de facto veto, which contradicts "no execution authority". Approval therefore remains a governance check, not a market opinion.
- No incremental value is assumed. Results feed SL-MI-002 only as exploratory data, not as confirmatory evidence.

## 5. Targeted operational acceptance tests (bounded)

| Test | Scope | Pass criterion |
|---|---|---|
| OAT-0 | Existing 214 tests, Windows | all pass, unchanged |
| OAT-1 | Stub venue, full lifecycle: BUY fill → EXIT fill; partial fill; reject; IOC no-fill; timeout → AMBIGUOUS → COID query; duplicate fill idempotent; Q_f decrease → halt | every path ends in the specified state with complete chain records |
| OAT-2 | Host allowlist | live host, unknown host and non-allowlisted path refused before I/O; data client sends no auth header |
| OAT-3 | Approval binding | mismatched hash, late approval or missing approval → no SEND_INTENT |
| OAT-4 | Pre-send checks | stale quote, band breach, superseded bar or ledger mismatch → authorisation dies, nothing sent |
| OAT-5 | Ledger | §8.6 invariants hold; each falsifier is constructed and detected |
| OAT-6 | **Pre-flight, read-only, paper keys** | account 1×, shorting off, crypto enabled; asset min size and increments recorded (R10 resolved); open orders empty; never-used COID → not-found |
| OAT-7 | One attended **dry session** (at most 2 h, orders disabled by a flag) | each bar produces a chained cycle; any proposal is displayed and resolved by approval, decline or timeout; no order calls made |
| OAT-8 | **First governed trade** | the S1 milestone, plus claim language per §9.8 |

OAT-1 to OAT-5 run offline in a sandbox and then on Windows. Only OAT-6 to OAT-8 touch Alpaca paper.

## 6. Shortest compliant path to the first completed paper trade

1. **Founder adopts** §3 and §4 (FD-I1..I10) and commits the M1 verdict record.
2. **Strike I-1 (Claude):** broker.py (stubbed), ledger.py, P-1.0, OAT-1, OAT-2, OAT-5.
3. **Strike I-2 (Claude):** session loop, approval, pre-send, submit, reconcile; OAT-3, OAT-4.
4. **Windows run:** OAT-0 to OAT-5.
5. **Founder** sets the paper keys as environment variables; **OAT-6** pre-flight; P-1.0 increments frozen from it.
6. **OAT-7** dry session.
7. **Trading sessions** until the first entry signal: approve → IOC fill → exit proposal → approve → flat → reconcile → L-4.

Steps 2–6 are about four working sessions [ASM]. **Step 7 is unbounded**: it waits for an SMA-20/50 crossover inside an attended window. The crossover frequency on 5-minute BTC bars is not measured here [UNV], and the strategy must not be altered to shorten the wait.

## 7. Founder decisions required

| ID | Decision |
|---|---|
| FD-I1 | Adopt the supersession (§3, S1–S11) and commit the M1 FAILED verdict record first |
| FD-I2 | Definition of a completed trade (S1: round trip to flat, reconciled) |
| FD-I3 | Session rules: declared attended windows, at most 4 h, no entries in the last 30 min, flatten at −15 min |
| FD-I4 | Exits E1–E4 and their order; the 1.5% soft stop; the 4 h time stop; no take-profit |
| FD-I5 | Exposure: R7, R8, R11, R12 unchanged; R19 entry caps; R20 −$15 daily stop |
| FD-I6 | IOC for all orders; one re-proposal on an entry miss |
| FD-I7 | Checkpoint simplification (S6) and δ_send = 10 s |
| FD-I8 | Code location: new `sl_pt_001i` package; Stage A harness frozen |
| FD-I9 | L-4 reconstructor: GPT post-trade from committed artifacts, or an independent script; and whether archived Stage A evidence may now be exposed to GPT |
| FD-I10 | SITF observer: sealed notes, committed before approval, unsealed at trade close |
| FD-I11 | Confirm what "the V1/V2 correction" refers to (§1) |

**Required claim language for the first trade (retained, §9.8):** a paper order was submitted through the Sentinel workflow under recorded approval and reconciled against Alpaca paper records. This deployment does not satisfy G7-I5 or G7-I8. It does not demonstrate that external actions on the account can occur only through Sentinel.
